#!/usr/bin/env python3
"""adkix API helper for the adkix skill (Python 3.8+, standard library only).

The key is read from $ADKIX_API_KEY or ~/.config/adkix/key and only ever sent in the
Authorization header: it is never printed, logged or put in a URL.

  python3 adkix.py signup <email> [--name Ada] [--lang fr]   # no key yet: a 6-digit code leaves by mail
  python3 adkix.py verify <code>                   # saves the key to ~/.config/adkix/key (600), never prints it
  python3 adkix.py me
  python3 adkix.py list
  python3 adkix.py create --url joespasta.fr [--idea "…"] [--free] [--ig-consent]
                          [--duration 30] [--language fr] [--platforms instagram,tiktok] [--note "…"]
  python3 adkix.py state <id> [--wait 25] [--json]
  python3 adkix.py wait <id> [--max 540]          # long poll until the user has something to see
  python3 adkix.py act <id> <action> ['{"key": "value"}']
  python3 adkix.py confirm <id> <proposalId>       # spends: only after the user's explicit yes
  python3 adkix.py cancel <id> <proposalId>
  python3 adkix.py get <id> <path> -o <file>       # path: files/frames/1, video?download=1, export/srt…

Output: a short summary for `state` / `wait` (use --json for everything), JSON otherwise.
Exit code 0 on success, 1 on an HTTP error (its status and JSON are printed), 2 without a key.
ADKIX_BASE_URL overrides https://adkix.ai (tests).
"""
import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.request

BASE = os.environ.get("ADKIX_BASE_URL", "https://adkix.ai").rstrip("/")
KEY_FILE = os.path.expanduser("~/.config/adkix/key")
PENDING_FILE = os.path.expanduser("~/.config/adkix/pending")
UA = "adkix-skill/3.1 (+https://adkix.ai/developers)"


def log(*parts):
    """Progress lines go to stderr so stdout stays clean JSON / summary."""
    print("[adkix]", *parts, file=sys.stderr, flush=True)


def read_key():
    key = os.environ.get("ADKIX_API_KEY", "").strip()
    if not key and os.path.exists(KEY_FILE):
        with open(KEY_FILE, encoding="utf-8") as f:
            key = f.read().strip()
    if not key:
        print(json.dumps({"error": "Pas de clé adkix : `adkix.py signup <email>` puis `adkix.py verify <code>` (ou https://adkix.ai/compte → Clés API)", "code": "no_key"}, ensure_ascii=False))
        sys.exit(2)
    return key


def call(method, path, body=None, timeout=60, raw=False, retry=False, auth=True):
    """One API call. Returns (status, parsed JSON or bytes, headers). Never raises on HTTP errors."""
    if path.startswith("http") and not path.startswith(BASE + "/"):
        # the key only ever goes to adkix
        print(json.dumps({"error": "adresse hors d'adkix refusée", "code": "bad_url"}, ensure_ascii=False))
        sys.exit(1)
    url = path if path.startswith("http") else f"{BASE}/api/v1/{path.lstrip('/')}"
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method=method)
    if auth:
        req.add_header("Authorization", "Bearer " + read_key())
    req.add_header("User-Agent", UA)
    if data is not None:
        req.add_header("Content-Type", "application/json")
    t0 = time.time()
    try:
        with urllib.request.urlopen(req, timeout=timeout) as res:
            status, payload, headers = res.status, res.read(), res.headers
    except urllib.error.HTTPError as err:
        status, payload, headers = err.code, err.read(), err.headers
    except urllib.error.URLError as err:
        if retry:
            raise OSError(f"adkix injoignable : {err.reason}")
        print(json.dumps({"error": f"adkix injoignable : {err.reason}", "code": "network"}, ensure_ascii=False))
        sys.exit(1)
    except TimeoutError:
        if retry:
            raise
        print(json.dumps({"error": "adkix ne répond pas (délai dépassé)", "code": "network"}, ensure_ascii=False))
        sys.exit(1)
    log(method, url.replace(BASE, ""), status, f"{int((time.time() - t0) * 1000)} ms")
    if raw and status < 400:
        return status, payload, headers
    try:
        return status, json.loads(payload.decode() or "null"), headers
    except ValueError:
        return status, {"error": payload[:200].decode(errors="replace")}, headers


def out(status, data, headers=None):
    if status >= 400:
        if status == 429 and headers is not None and headers.get("Retry-After"):
            data = {**(data or {}), "retryAfterSec": int(headers.get("Retry-After"))}
        print(f"HTTP {status}")
        print(json.dumps(data, ensure_ascii=False, indent=1))
        sys.exit(1)
    print(json.dumps(data, ensure_ascii=False, indent=1))


def write_private(path, text):
    """A file only its owner reads (0600), its folder created if needed."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        f.write(text)
    os.chmod(path, 0o600)


def summary(s):
    """What the assistant needs to talk to the user, without the whole state."""
    lines = [f"{s.get('title') or s.get('id')} · étape {s.get('step')} · {s.get('status')}"]
    if s.get("busy"):
        lines.append(f"en cours : {s['busy'].get('label')} ({(s.get('progress') or {}).get('pct', '?')} %)")
    if s.get("error"):
        lines.append(f"ERREUR ({s['error'].get('step')}) : {s['error'].get('message')}")
    if s.get("notice"):
        lines.append(f"avis : {s['notice'].get('text')}")
    q = s.get("pendingQuote")
    if q:
        lines.append(f"DEVIS EN ATTENTE : {q.get('text')} · {q.get('price')} crédits · proposalId {q.get('proposalId')}")
    sug = s.get("suggested")
    if sug:
        lines.append(f"suggéré : {sug.get('action')} {json.dumps(sug.get('args') or {}, ensure_ascii=False)} · {sug.get('price')} crédits")
    lines.append("actions : " + ", ".join(a.get("name", "") for a in s.get("actions") or []))
    for p in s.get("previews") or []:
        lines.append(f"aperçu {p.get('kind')} « {p.get('label')} » : {p.get('url')}" + (f" · à partager : {p['shareUrl']}" if p.get("shareUrl") else ""))
    v = s.get("video")
    if v:
        lines.append(f"FILM PRÊT : {v.get('shareUrl') or v.get('url')} · formats {', '.join(v.get('aspects') or [])}")
    lines.append(f"solde {s.get('balance')} crédits · suivi sur adkix : {s.get('webUrl')}")
    lines.append("contexte : " + json.dumps(s.get("context") or {}, ensure_ascii=False)[:6000])
    return "\n".join(lines)


def settled(s):
    """The user has something to see or decide: stop waiting."""
    return s.get("busy") is None or bool(s.get("pendingQuote") or s.get("error") or s.get("video") or s.get("notice"))


def main():
    ap = argparse.ArgumentParser(description="adkix API helper (the key is never printed)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    su = sub.add_parser("signup")
    su.add_argument("email")
    su.add_argument("--name")
    su.add_argument("--lang", choices=["fr", "en", "es"])
    ve = sub.add_parser("verify")
    ve.add_argument("code")
    sub.add_parser("me")
    sub.add_parser("list")
    c = sub.add_parser("create")
    c.add_argument("--url")
    c.add_argument("--idea")
    c.add_argument("--free", action="store_true")
    c.add_argument("--ig-consent", action="store_true")
    c.add_argument("--duration", type=int, choices=[15, 30, 60])
    c.add_argument("--language")
    c.add_argument("--platforms")
    c.add_argument("--note")
    st = sub.add_parser("state")
    st.add_argument("id")
    st.add_argument("--wait", type=int, default=0)
    st.add_argument("--json", action="store_true")
    w = sub.add_parser("wait")
    w.add_argument("id")
    w.add_argument("--max", type=int, default=540)
    w.add_argument("--json", action="store_true")
    a = sub.add_parser("act")
    a.add_argument("id")
    a.add_argument("action")
    a.add_argument("args", nargs="?", default="{}")
    for name in ("confirm", "cancel"):
        p = sub.add_parser(name)
        p.add_argument("id")
        p.add_argument("proposalId")
    g = sub.add_parser("get")
    g.add_argument("id")
    g.add_argument("path")
    g.add_argument("-o", "--output", required=True)
    o = ap.parse_args()

    if o.cmd == "signup":
        body = {k: v for k, v in {"email": o.email, "name": o.name, "lang": o.lang}.items() if v}
        status, data, headers = call("POST", "auth/start", body, auth=False)
        if status >= 400:
            return out(status, data, headers)
        write_private(PENDING_FILE, data["requestId"])
        print(json.dumps({"ok": True, "email": data.get("email"), "expiresInSec": data.get("expiresInSec"), "next": "ask the user for the 6-digit code from the mail, then: adkix.py verify <code>"}, ensure_ascii=False))
        return
    if o.cmd == "verify":
        if not os.path.exists(PENDING_FILE):
            print(json.dumps({"error": "Pas de demande en cours : adkix.py signup <email> d'abord", "code": "no_request"}, ensure_ascii=False))
            sys.exit(1)
        with open(PENDING_FILE, encoding="utf-8") as f:
            request_id = f.read().strip()
        status, data, headers = call("POST", "auth/verify", {"requestId": request_id, "code": o.code.strip(), "keyName": "Claude"}, auth=False)
        if status >= 400:
            if isinstance(data, dict) and data.get("code") == "expired":
                os.remove(PENDING_FILE)
            return out(status, data, headers)
        write_private(KEY_FILE, data["key"])
        os.remove(PENDING_FILE)
        # the key itself is never printed
        print(json.dumps({"ok": True, "created": data.get("created"), "email": data.get("email"), "balance": data.get("balance"), "keySavedTo": KEY_FILE}, ensure_ascii=False))
        return
    if o.cmd == "me":
        return out(*call("GET", "me"))
    if o.cmd == "list":
        return out(*call("GET", "contents"))
    if o.cmd == "create":
        if not o.url and not o.idea:
            ap.error("--url ou --idea")
        brief = {k: v for k, v in {
            "duration": o.duration, "language": o.language, "note": o.note,
            "platforms": [p.strip() for p in o.platforms.split(",")] if o.platforms else None,
        }.items() if v is not None}
        body = {"source": {"url": o.url} if o.url else {"idea": o.idea}, "offer": "free" if o.free else "paid", "igConsent": bool(o.ig_consent), "brief": brief}
        status, data, headers = call("POST", "contents", body)
        if status < 400 and isinstance(data, dict) and data.get("state"):
            print(f"contentId {data.get('contentId')} · suivi sur adkix : {data.get('webUrl')}")
            print(summary(data["state"]))
            return
        return out(status, data, headers)
    if o.cmd == "state":
        q = f"?waitSec={min(25, o.wait)}" if o.wait > 0 else ""
        status, data, headers = call("GET", f"contents/{o.id}{q}", timeout=60)
        if status >= 400 or o.json:
            return out(status, data, headers)
        print(summary(data))
        return
    if o.cmd == "wait":
        end, last, data = time.time() + o.max, None, None
        while time.time() < end:
            try:
                status, data, headers = call("GET", f"contents/{o.id}?waitSec=25", timeout=60, retry=True)
            except (TimeoutError, OSError) as err:
                # a long poll cut by the network: wait a bit and read again, the content keeps running
                log("lecture coupée, nouvel essai dans 10 s", str(err))
                time.sleep(10)
                continue
            if status in (429, 502, 503, 504):
                try:
                    pause = int(headers.get("Retry-After") or (30 if status == 429 else 10))
                except (TypeError, ValueError):
                    pause = 30 if status == 429 else 10
                log("adkix occupé", status, f"nouvel essai dans {pause} s")
                time.sleep(min(pause, 120))
                continue
            if status >= 400:
                return out(status, data, headers)
            now = " · ".join([data.get("step") or "", (data.get("busy") or {}).get("label", "libre"), (data.get("error") or {}).get("message", "")])
            if now != last:
                log(now)
                last = now
            if settled(data):
                break
        if data is not None:
            print(json.dumps(data, ensure_ascii=False, indent=1) if o.json else summary(data))
        return
    if o.cmd == "act":
        try:
            args = json.loads(o.args)
        except ValueError:
            ap.error("args : un objet JSON, ex. '{\"index\": 1}'")
        return out(*call("POST", f"contents/{o.id}/actions", {"action": o.action, "args": args}))
    if o.cmd == "confirm":
        return out(*call("POST", f"contents/{o.id}/confirm", {"proposalId": o.proposalId}))
    if o.cmd == "cancel":
        return out(*call("POST", f"contents/{o.id}/actions", {"action": "cancel", "proposalId": o.proposalId}))
    if o.cmd == "get":
        if o.path.startswith("http"):
            path = o.path
        elif o.path.startswith("/api/v1/"):
            path = o.path[len("/api/v1/"):]  # a preview `url` as the state gives it
        else:
            path = f"contents/{o.id}/{o.path.lstrip('/')}"
        status, data, headers = call("GET", path, timeout=300, raw=True)
        if status >= 400:
            return out(status, data, headers)
        with open(o.output, "wb") as f:
            f.write(data)
        print(json.dumps({"saved": o.output, "bytes": len(data), "type": headers.get("Content-Type")}))
        return


if __name__ == "__main__":
    main()
