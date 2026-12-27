# adkix API v1 — reference for the skill

Base URL: `https://adkix.ai/api/v1`. Full docs: https://adkix.ai/developers.
OpenAPI 3.1: https://adkix.ai/api/v1/openapi.json (`?profile=gpt` for a ChatGPT GPT's Actions).

## Auth

`Authorization: Bearer adk_live_…` on every call (header only, never in the URL). A key is personal,
made on https://adkix.ai/compte → Clés API → Créer une clé, revocable there at any time. It acts as
its owner: same contents, same credits, same prices as the site. Never print it.

No key yet: the agent gets one by email, without the site (sign-up or sign-in, same path):
`POST /auth/start { email, name?, lang? }` → `{ requestId, expiresInSec: 900 }` and a 6-digit code
by mail; `POST /auth/verify { requestId, code, keyName? }` → `201` (new account, verified; `freeVideo` on `/me` says
whether a free video is on offer) or `200` `{ key, created, email, balance }`. The key comes once: write it to
`~/.config/adkix/key`, never show it. Errors: `400 email`, `401 bad_code` / `expired` (5 tries, 15 min,
one use), `409 too_many_keys` (5 active keys: revoke one on /compte), `429` (3 mails / address / hour),
`502 mail_not_sent`.

## Endpoints

| Method | Path | What |
|---|---|---|
| POST | `/auth/start` | no key: mail a 6-digit code `{ email, name?, lang? }` → `{ requestId }` |
| POST | `/auth/verify` | no key: `{ requestId, code }` → `{ key, created, balance }` (key shown once) |
| GET | `/me` | `{ id, name, balance, plan, freeVideo, startFree }` (`startFree: true`: can start now without paying, whatever the balance says) |
| GET | `/contents` | the 50 latest contents `{ contents: [{ id, projectId, title, brand, site, idea, status, step, createdAt, thumbUrl, videoReady }] }` |
| POST | `/contents` | create from `{ source: { url } \| { idea, name }, offer: "paid"\|"free", igConsent, brief }` (`"free"` only when `/me` says `freeVideo: "available"`) → `201 { contentId, projectId, webUrl, firstStep, state }` (`firstStep: { action, started, error?, code? }`: `started: false` = the brand is not being read, say `error`) |
| GET | `/contents/{id}` | the state; `?waitSec=1..25` holds until something moves (long poll) |
| POST | `/contents/{id}/actions` | `{ action, args }` → `{ ok, note?, follow? }` or `{ quote }`; also `{ action: "confirm" \| "cancel", proposalId }` |
| POST | `/contents/{id}/confirm` | `{ proposalId }`: the call that spends (same as action `confirm`) |
| GET | `/contents/{id}/files/{kind}/{name}` | a preview: `moodboard`, `frames`, `videos`, `audio` |
| GET | `/contents/{id}/video` | the film (`?aspect=16:9`, `?download=1`) |
| GET | `/contents/{id}/export/{kind}` | `srt`, `cover`, `audio`, `clean` |
| GET | `/links/{token}` | a signed link (no key needed, 24 h) |
| GET POST | `/webhooks` | list / add a webhook endpoint |
| DELETE | `/webhooks/{id}` | remove one |
| GET | `/brands` | your brands and your team's (`shared: true`), with `hasLogo` |
| GET PATCH | `/brands/{id}` | one brand; PATCH `{ <field>: value }` with the fields of `set_brand_field` (owner only) |
| POST | `/brands/{id}/logo` | set the logo: multipart `file`, or JSON `{ url }` (public https) or `{ base64 }`; PNG, JPG or SVG, 2 MB max |
| GET | `/social-accounts` | the social accounts connected on adkix (`?contentId=` for a team content) → `{ accounts: [{ id, platform, network, username }], canPublish, connectUrl }` |
| GET | `/posts` | the publications, upcoming first → `{ posts: [{ id, contentId, state, scheduledAt, caption, accounts, results, cancellable }] }` |
| POST | `/posts` | prepare a publication `{ contentId, accountIds, scheduledAt (with its zone) \| publishNow: true, caption?, title?, aspect? }` → `{ sent: false, confirm: { confirmId, … } }`; nothing is sent |
| POST | `/posts/confirm` | `{ confirmId }`: the call that publishes or schedules, only after the person's yes (recap valid 10 min, once) |
| POST | `/posts/{id}/cancel` | cancel a publication still scheduled |
| GET | `/brands/{id}/images` | a brand's still images, newest first → `{ images: [{ id, state, format, width, height, prompt, versions, credits, fileUrl, shareUrl }], refs: [{ id, group, label }], price: { low, high }, balance, formats }` |
| POST | `/brands/{id}/images` | prepare an image `{ prompt, format?, refIds? }`, a correction `{ prompt, imageId }` or another format `{ reformatOf, format }` → `{ started: false, confirm: { confirmId, kind, prompt, format, price, balance } }`; nothing is drawn |
| POST | `/images/confirm` | `{ confirmId }`: the call that draws and spends, only after the person's yes (recap valid 10 min, once) → `202 { started: true, image }` |
| GET POST | `/voices` | the person's own voices (on activation) → `{ connected, key: { last4 } \| null, voices: [{ id, name, kind }], cloneMax }`; POST `{ action: "connect", key }` \| `{ action: "disconnect" }` \| `{ action: "share", url }` \| `{ action: "remove", voiceId }` |
| POST | `/voices/clone` | their OWN voice from a recording (45 s–4 min, mp3/wav/m4a, 20 MB): multipart `file` or JSON `{ url }` \| `{ base64 }`, plus `name?` and `consent: true` → `{ voiceId, … }` |
| POST | `/contents/{id}/music` | their own music (mp3/wav, 20 MB), once the script exists: multipart `file` or JSON `{ url }` \| `{ base64 }`, plus `rights: true` → `{ candidateId: "own-1", seconds, looped }`, then `pick_music` |
| GET | `/brands/{id}/images/{imageId}` | one image; `?waitSec=1..25` holds until it is no longer being drawn |
| GET | `/brands/{id}/images/{imageId}/file` | its file (`?w=thumb`, `?dl=1`) |
| GET | `/image-links/{token}` | an image's signed link (no key needed, 24 h) |

`brief`: `{ duration: 15|20|30|35|40|45|50|60, language: "fr"|"en"|"es"|"de"|"it"|"pt", platforms: ["instagram","tiktok","shorts"] | ["youtube"], note: "free text: tone, story wish, call to action" }`. All optional.

## The state

```
id, projectId, webUrl, title, status,
step            marque … reel (see steps.md)
rail            { <step>: "todo" | "active" | "done" | "error" }
busy            { label } | null        a task runs: wait
progress        { pct, label, waiting }  rough progress of the whole video
error           { step, message } | null
notice          { kind: "error", text } | null   e.g. the site does not answer
free, balance
context         what adkix shows at this step (brandDraft, ideas, styleOptions, script, voices, music, post, series…)
actions         [{ name, hint }]         what may be sent now, hint = args shape
suggested       { action, args, price } | null   adkix's default next click
previews        [{ kind, label, url, shareUrl }]   kind: style-option, board, type, cast, frame, voice, music, clip
video           { ready, url, aspects, shareUrl, downloadUrl, linkExpiresInSec, publicUrl? } | null   publicUrl: the public page once share_video opened it
series          { title, episode, previous } | null   the series this content is an episode of (previous = content id of the episode before, null for the pilot)
pendingQuote    { proposalId, action, price, text } | null   a price card waiting for a yes
pollAfterSec    10 while busy, else 30
```

`url` fields need the Bearer key; `shareUrl` / `downloadUrl` open in any browser for 24 h and die
when the key is revoked: give those to the user. `video.publicUrl` (after `share_video`) is the lasting
link: a public page with no expiry, until `share_video { on: false }`.

## Quotes (how spending works)

1. Send the action. Anything that costs answers `200 { quote: { proposalId, action, price, text, free, expiresInSec: 600 } }`
   and spends nothing.
2. Ask the user with `text` and `price`. Only on a yes: `POST /contents/{id}/confirm { proposalId }`.
3. The confirm may answer a new `quote` with `requoted: true` (the price moved): ask again.
4. `{ action: "cancel", proposalId }` drops it. A quote lives 10 minutes.

## Errors

JSON `{ error, code }`, `error` in French, written for a person.

| HTTP | code | What to do |
|---|---|---|
| 400 | `bad_action`, `bad_source`, `bad_brief` | fix the call (read `error`) |
| 400 | `not_in_api` | done on the site only: give `webUrl` |
| 400 | `bad_image` | `set_cast_photo` refused the picture (JPEG/PNG/WebP, 5 MB max, reachable public https URL): say `error` |
| 400 | `free_refused` (+ `reason`) | the free video is not available: say `reason` |
| 401 | `auth` | key missing, wrong or revoked: new key on /compte |
| 402 | `notEnoughCredits` | credits on https://adkix.ai/credits |
| 402 | `no_credits` (+ `price`, `balance`, `plansUrl`) | an image costs more than the balance: say so, give `plansUrl` |
| 409 | `image_busy`, `confirm_gone` | images already being drawn: wait / the recap is gone: ask for a new one |
| 404 | `not_found`, `link_invalid` | wrong id / expired link: read the state again |
| 409 | `proposalExpired`, `proposalSuperseded` | read the state, ask again |
| 429 | `rate` | wait `Retry-After` seconds |
| 503 | `service_unavailable`, `site_down`, `site_blocked` | retry later / another address / `manual_brand` |

## Limits

Per key: 120 reads / min, 30 actions / min, 10 creations / day (20 per account). 20 failed auths per
10 min per IP. `waitSec` at most 25. Signed links: 24 h.

## Webhooks (optional)

`POST /webhooks { url: "https://…", events?: [...] }` (all events when left out) → `201` with a `secret` shown once (5 endpoints
max, public https only, no redirects). Events: `content.step_ready`, `content.quote_pending`,
`content.video_ready`, `content.failed`. Each POST carries `Adkix-Signature: t=<unix>,v1=<hex>` where
`v1 = HMAC-SHA256(secret, "<t>.<raw body>")`, plus `Adkix-Event-Id` and `Adkix-Event-Type`. 3 tries
(now, +1 min, +10 min). An endpoint belongs to the key that made it: revoking the key stops it.
Useful for a server or an automation; a chat assistant uses `waitSec` instead.

## MCP server (optional)

`https://adkix.ai/api/mcp` (Streamable HTTP, same Bearer key). Tools: `adkix_get_account`,
`adkix_list_contents`, `adkix_create_content`, `adkix_get_content` (`waitSec`), `adkix_view_preview`
(a 1024 px JPEG of a style or a frame, for the model to look at), `adkix_confirm_quote` (the only
one that spends), `adkix_cancel_quote`, and one tool per action, `adkix_<action>` (e.g.
`adkix_pick_voice`; the shoot, action `approve_script`, is `adkix_shoot_video`), with its own arguments and annotations: it posts that action like
`POST /contents/{id}/actions` and works only when the action is in `state.actions`.
Images of a brand: `adkix_list_brands`, `adkix_list_images`, `adkix_create_image` (a recap with the price,
draws nothing), `adkix_confirm_image` (draws and spends, after a yes), `adkix_get_image` (`waitSec`),
`adkix_view_image`.
Own voices and music (on activation): `adkix_my_voices`, `adkix_connect_elevenlabs { key }`,
`adkix_disconnect_elevenlabs`, `adkix_add_shared_voice { url }`, `adkix_clone_voice { url | base64, name?, consent }`,
`adkix_remove_voice { voiceId }`, `adkix_upload_music { id, url | base64, rights }`. All free. The ElevenLabs
key is the person's secret: never repeat it, never write it anywhere (adkix only answers its last 4
characters). A clone needs the person's own words that it is their voice and that they agree to it; music needs
their word that they hold the rights.

Claude Code: `claude mcp add --transport http adkix https://adkix.ai/api/mcp --header "Authorization: Bearer $ADKIX_API_KEY"`.
