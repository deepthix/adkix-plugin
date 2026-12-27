# adkix — step by step playbook

The state's `step` tells where the content is. Steps in order for a new content:
`marque → (inspiration) → format → angle → narration → medium → options → style → casting → script → voix → qualite → tournage → son → reel`
(the Style flow « genre puis rendu »: the Genre — who speaks, `narration` —, then the Rendu — the texture,
`medium`, among those of that genre —, then the options, then the 4 « Ambiances », `style`).
Some contents differ: contents made before 2026-11-09 go texture first (`medium → narration → options → style`),
older ones `medium → style → narration` with no `options`; a few contents (`context.styleFlow.about` says
« genre, rendu, puis idées ») go `format → narration → medium → angle → options → style`, `start_reel` being
sent at `format`. `elements` is mostly folded into `angle`. `rail` shows each step as `todo`, `active`,
`done` or `error`; `context.styleFlow.steps` lists the steps of this content and `context.styleFlow.about`
which action fits each screen. Follow `step`, `actions` and `context`, not this list.
New contents since 2026-12-17 (style catalogue): `marque → produit → format → medium (Style: one card) → angle →
options → casting → script → voix → (musique) → qualite → tournage → reel`; `context.styleFlow.about` says so.

At every step:
1. If `busy` is set, wait (`?waitSec=25`, in the background when you can). Say what runs (`busy.label`).
2. When `busy` is null, read `context` + `previews`, look at the pictures, then show the step to the
   user in a few lines with the `shareUrl` links, propose `suggested` as default and ask.
3. Send the action the user chose (only names listed in `actions`, args as in their `hint`).
4. A `quote` comes back for anything paid: ask « … — je lance ? » and confirm only after a yes.

"Paid" and "free" below are a guide only: the answer decides. A `quote` back means it costs (ask);
`{ ok }` means it ran. The price is always the one in the quote, never one you remember.

## marque — the brand

Show: `context.brandDraft` (`name`, `promise`, `description`, `audience`, `colors`, `fonts`,
`hasLogo`, `missing`). `context.brandInProgress: true` means a brand is being read: wait, never start
another. A `notice` (site down, blocked) means adkix could not read the site.

Ask: « C'est bien ta marque ? Quelque chose à corriger ? » List what is `missing`.

`context.brandDraft.factsFromDocuments` (when present): what adkix read in the documents the person added
to the brand (brand book, product screens, photos, PDF). Documents are added on the site only (the brand's
« Ajoute tes documents » zone, via `webUrl`): offer it when the site says little about the business.

Actions:
- `set_brand_field { field, value }` (free): fixes the brand (name, promise, description, audience,
  features[], cta, url, language, colors, fonts, pronunciations). It changes the brand for later videos too.
- `set_brand_logo { url } | { base64 }` (free): the brand's logo from a public https link or the image in
  base64 (a data: URL works); PNG, JPG or SVG, 2 MB max. Later videos too; this content gets it at once.
- `keep_brand {}`: the brand is right, go on. Only after the user agreed.
- `brand_from_site { url }`: read another site. `manual_brand { name, description?, promise?, audience? }`:
  no site, the user describes the business.
- `pick_brand { brandId }`: an existing brand of the account.

## produit — what the video promotes (when `context.products` is there)

Show: `context.products` (`id`, `name`, `source`: brand elements, the site, the app). Ask the
person what to put forward, never pick for them.

- `pick_products { ids }` (free, 1 to 3 ids): each product is shown exactly as on its photo.
- `skip_products {}` (free): nothing specific, go on.

## inspiration — the video this content starts from

Only when the content was created from a trend (the Trends tab of adkix): `step` goes `marque` →
`inspiration`. `context.inspiration` gives the original video (`platform`, `url`, `author`, `metric`,
`because` = why it worked, `caption`). Show the link and say in one line why it worked; the idea is
already chosen (`context.angle`) and is the brand's own version, never a copy.

- `finish_inspiration {}` (free): go on.

## elements — what the video must show or say

Products, dishes, offers saved on the brand. Ask if the video must feature one (3 at most) or say a
sentence word for word.

- `set_reel_elements { elementIds, mustInclude? }`, `set_must_include { text }` (≤ 200 characters).
- `add_element { name, kind?, description?, check? }` (free): a brand element from a name alone, no photo
  (kind: product, offer, place, person, event, service, other); ticked for this video unless `check: false`.
- `finish_elements { skip?: true }`: nothing special, go on.
- Since 2026-10-29 this step is folded into `angle`: `step` goes `format` → `angle`, and the three actions above
  (not `finish_elements`) are also allowed at `angle`, where `context.elements` lists the brand's elements
  (`{ id, name, kind, checked }`) and `context.mustInclude` the phrase. A product the person names in their
  idea: `add_element` first, then `custom_angle` with their words — never ask « which line should it say? ».

## format — length, platforms, language

Show: `context.formats`, `context.language`, `context.durationSec`.

- `set_formats { platforms?, language?, duration?, series? }` (free). Platforms: all vertical
  (`tiktok`, `instagram`, `shorts`) or only `youtube`, never both. Duration: 15, 20, 30, 35, 40, 45, 50 or 60.
  The brief given at creation is already in `suggested`.
- `series: true` makes the content an episode of a series (a story that goes on from one video to the
  next, same cast, place and gimmick). The angle step then asks which series first (below). Offer it
  when the person wants « a series », « episodes », « a recurring character ».

## angle — the story idea

Show: `context.ideas` (`n`, `id`, `type`, `title`, `funnel?`, `fromLibrary?`, `chosen?`, `earlier?`), numbered
as on screen. Ideas come in three groups by `funnel`: `tofu` Découverte (to be discovered by new people),
`mofu` Réflexion (people who hesitate), `bofu` Décision (people ready to buy); show them grouped that way.
`fromLibrary: true` is an idea kept from an earlier content of the brand. Read the titles, give your pick
and why in one line.

- Series content (`context.series.wanted: true` and `context.series.projectId` null): before any idea,
  show `context.series.existing` (`projectId`, `title`, `lastEpisode`) and ask: continue one of them or
  start a new series, or write their own. `pick_series { projectId }` (free) prepares episode
  `lastEpisode + 1` and proposes its 5 ideas; `pick_series { new: true }` (free) proposes 5 series
  concepts as ideas (`context.series.conceptsOnScreen: true`): `pick_angle` on one creates the series
  and its first episode. `custom_angle { text }` with the person's own series idea (may cost) writes
  that series (bible + episode 1) and picks it; in a picked series it is their idea of the episode.
  `propose_angles` refuses until the series is picked or written.
- Series ideas come 5 by 5, from the wisest to the wildest: `propose_angles { madness: 1..5 }`
  (1 wise, 3 bold, 5 no limits; `context.series.madness` shows the current level, kept for the next
  rounds). Ask the person how wild they want it before a new round.
- `set_reaction { reaction }` (free): the one reaction the video must get from the viewer, `laugh`,
  `learn` (one takeaway), `debate` (a bold claim) or `feel` (an emotional moment), `null` for none;
  `context.reaction` shows it. The next ideas, the script and its critique aim at it. Ask the person
  what they want the viewer to do before the first round when it is not obvious from the goal.
- `propose_angles { note?, madness?, reaction? }` (may cost): new ideas, steered by the note.
- `pick_angle { proposalId }`: `proposalId` is the idea's `id`.
- `custom_angle { text }`: the user's own idea (may cost).
- The idea's questions (only when `context.ideaWizard` is set): after `pick_angle`, the app asks one
  question at a time — a product to show (`set_reel_elements`), the story, then titles / logo / end line.
  `write_story {}` (paid, one Opus call: quote first; handed back if no story comes out) writes the
  idea's story in 3 beats (start, then, end, each with the line said and who says it); poll until
  `context.ideaStory.status` is `ready`, show the 3 beats and ask if it is right. `edit_story { beats?,
  instruction? }`: beats typed by hand (free) and/or a change asked in words that adkix rewrites (priced).
  `approve_story { beats? }` (free) only when the person says the story is good: the script will tell it.
  `save_options { titles, logo, cta, ctaText? }` (free) saves the options without drawing anything.
  When `context.ideaWizardOrder` is set the questions come right after the idea and `start_reel` follows;
  `back_to_ideas {}` (free) leaves the questions and shows the ideas again (the story is forgotten).
  Otherwise `set_options` (Style flow) waits for the validated story.
- `start_reel {}` (paid): starts the video on the chosen idea. This is the first big "je lance ?".
  The quote's price is a ceiling ("au plus"): credits are taken at real cost as each step runs,
  never above the accepted quote, nothing is reserved up front. Say before the shoot that the
  duration can no longer be changed afterwards, and that titles "on" are drawn inside the images,
  on top of the subtitles. If the balance runs out on the way, `error` says « crédits insuffisants (X
  requis, solde Y) »: send the user to https://adkix.ai/credits, then `relaunch {}` once they bought.

## narration — the Genre: who speaks

Show: `context.narrationOptions` (`id`, `label`, `voices`) and `context.narrationAdvice`. On the Genre
screen they are grouped in three genres: Raconté (`voix-off`, `histoire`, `voix-interieure`, `fondateur` —
the brand speaks), Face caméra (`ugc`, `interview`), Joué (`joue` — a played scene: characters of the
casting say one or two lines per shot, 30 s or more —, `dialogue`, `mix`). `dialogue` and
`interview` take 2 voices. The genre filters the renders offered next.

- `choose_narration { mode, settings? }`; settings `{ titles, cta, ctaText, logo }`.
- Style flow only: `back_style_flow { to: "medium" | "narration" }`.
- An episode of a series has no narration step: it speaks in the series mix (voice-over, thought,
  dialogue, to camera, mixed scene by scene, set by the series bible); `narrationOptions` is null,
  `choose_narration` / `change_narration` are refused, the flow goes texture → options.

## medium — the Rendu: the look family

With the style catalogue (`context.styleCatalog` is there): one screen of cards, `advised` (3 picked for the
brand, each with its why), `trends`, and `families[].cards`. A card brings the render, who speaks and the tone
at once: there is no separate Genre screen. Show the advised ones first and ask; send
`choose_medium { preset: "<card id>" }`. Then one ambiance is drawn and validated on its own (no 4 boards).
`back_style_flow { to: "medium" }` goes back to the cards.

Otherwise:

Show: `context.packOptions` (ready-made packs: medium + narration + look, pick by `index`) or
`context.mediumOptions` (`id`, `label`, `family`, `trend?`; after the Genre, only the renders of that genre),
plus `context.mediumAdvice` (adkix's advice).

- `choose_medium { pack }` (0-based index) or `choose_medium { medium }` (an id like `tournage`,
  `ugc`, `motion-design`, `dessin-anime`, `anime`, `3d-clay`, `style:<id>` for a style created on adkix — published or the user's own —, or the user's own words).
- A series only offers series textures, 30 of them sorted by trend (hot first: `serie-drama` vertical
  micro-drama, `serie-fruits` fruit reality show, `serie-brainrot`, `serie-vlog`, `serie-manju`,
  `serie-anime`… then rising: `serie-faux-trailer`, `serie-vhs`, `serie-pov`… then the safe bets:
  `serie-sitcom`, `serie-podcast`, `serie-rpg`…): `mediumOptions` lists them in that order, pick one of those.
- `change_medium {}`: back to this grid later.

## options — titles, logo, call to action (Style flow)

- `set_options { titles, logo: "never"|"end"|"corner"|"worn", cta, ctaText }` (`worn` = the logo inside the
  story, on a garment, a cup, a sign; only when offered) (ctaText ≤ 60 characters,
  empty = written from the site). This draws the 4 ambiances next.

## style — « Ambiances », 4 boards to choose from

Show: `context.styleOptions` (`index`, `name`, `summary`, `realPeople`) and the `style-option`
previews (one picture per ambiance). Look at all 4 pictures before giving your pick.

- `approve_style { index }` (0-based).
- When `set_emotion` is in `actions`: ask which emotion the film gives off (`epique`, `drame`, `emouvant`,
  `drole`, `suspense`, `feelgood`; `context.emotionOptions` lists them) and send `set_emotion { emotion }` (free)
  before `approve_style`. It shapes the script, the framing, the light, the camera, the music and the rhythm.
- `regenerate_moodboard { note? }` (paid): 4 new ambiances. `redo_board { index: 1..4 }` (paid):
  redraw one board. `redo_typecard { note? }`: the type card again.

## casting — characters, places, objects

Show: the `cast` previews (one sheet per character or place, label `Casting <unit>`). Ask if the
faces, outfits and places fit the brand.

- `approve_casting {}`: keeps the cast; the script is written with it.
- `set_cast_field { id, fields, redraw? }` (free without `redraw`): « Joe s'appelle Gino » →
  `{ "id": "joe", "fields": { "name": "Gino" } }`.
- `add_cast { name, kind: "character"|"place"|"object", description }`, `remove_cast { id }`.
- `redraw_cast_unit { id, note? }` (paid): redraw one sheet from the user's words (`id` as in `set_cast_field`).
- `set_cast_photo { id, imageUrl }` (a public https URL) or `{ id, imageBase64 }` (JPEG, PNG or WebP, 5 MB
  max), free: the person's own photo becomes the element's reference; the answer's `follow` names
  `redraw_cast_unit { id }` to draw the sheet from it (a quote). `context.cast[].photo { set, shareUrl }`
  says which element has one (`shareUrl`: 24 h link to the photo).

## script — the words of the video

Show: `context.script` (`id`, `text`, `highlight`, `shotId`): print every phrase, numbered, with
the highlighted word. Also `context.scenes` (what each scene shows, its on-screen text). Frames
(`frame` previews) may already be drawn: give a few `shareUrl`.

The script can come in two steps (`textHold` set in the state): first the text alone, no picture
drawn. Phrase edits are free then. Ask the person whether the words are right; on their yes,
`sketch_scenes {}` is the « validate the text and draw the plans » step (a quote: 15 credits per
scene). After that, changing a phrase draws its plan again (in the `edit_phrase` quote).

- `edit_phrase { phraseId, text?, highlight?, retake? }` (free, unless a drawn plan must be drawn again or a filmed spoken plan refilmed: the quote says it): the user's exact words. After the shoot, the same words again redo nothing; a word swallowed or badly heard = `retake: true` (a new voice take of the same words).
- `rewrite_script { note }` (may cost): the scenes that exist rewritten from the note; it never adds nor removes a scene.
- `add_scene { afterShotId, text?, note? }` (costs): ONE scene inserted after a scene, the others untouched; `text` is kept letter for letter. The film gets about 2.5 s longer, the shoot counts one more scene, a voice already made has to be made again. Not after the last scene, before the shoot only.
- `set_scene_text { shotId, textMode, keywords? }`, `set_layout { shotId, layout }`.
- `sketch_scenes { shotIds?, force? }` (15 credits per scene): draws the frames that are missing; with
  `force: true` the named scenes are drawn again even when their frame is there (old picture kept
  aside), the others untouched — for « refais le plan 9 » before the shoot.
- `change_narration`, `change_options` still work here.
- `open_voice {}` (free): the script is validated, on to the voice. Validating the script is NOT the shoot.

## voix — the voice

Show: `context.voice` (current), `context.voices` (the ones to pick, with ids), and the `voice`
previews (one audio per phrase): give 1–2 `shareUrl` so the user hears it.

- `pick_voice { voiceId, speaker? }` (free): reads the script with that voice. `speaker: "b"` for the
  second voice of a dialogue.
- The person's own voices (their ElevenLabs account, a share link, or their recorded voice):
  `context.ownVoices.voices` (`id`, `name`, `kind`: `clone`, `shared`, `account`). Pick one with
  `pick_voice { voiceId, own: true }` (free). `accountError`: their ElevenLabs key must be connected again.
  Setting them up, free, on the site or by key (api.md, « Own voices and music »): connect their
  ElevenLabs API key (ask them to paste it; never repeat it), add a share link, or clone their voice from
  a recording (45 s to 4 min) ONLY after they say in their own words that it is their voice and they
  agree to the clone (`consent: true`). Never someone else's voice.
- `set_pronunciations { list: [{ word, say }] }` (free): fix how a word is said.
- `set_scene_pronunciation { phraseId, word, say }` (free unless a spoken plan already shot is refilmed; also after the shoot): one phrase only; on a finished video it records a new take of that phrase (a brand name read with a gap or wrong).
- `open_quality {}` (free): on to the quality step.
- A HappyWan film in one sound has a `musique` step right after the voice: `open_music {}` (free), then ask
  what music they want. `new_music_candidates { prompt }` (paid: new tracks following their words), then
  `pick_music { candidateId }` (free) and `open_quality {}`. Voice and music go into the shoot together.

## qualite — video quality (sets the shoot's price)

- `choose_quality { id }` (free): `grok15-720` (default), `h3-768`, `h3-2k`, `sd2-720`, `kling4-1080`,
  `sd2-1080`, `sd25-1080` (and `hw-720`, `hw-1080`, or `hw1-480`, `hw1-720`, `hw1-1080`: HappyWan, one film for the whole content, when listed in `context`; `upscale1080: true` enlarges a 480p or 720p HappyWan film to 1080p, extra credits) when nobody speaks on camera; when someone does: `grok15-720` (default),
  Grok says the line (lips move) and the chosen voice is synced to it, or `omni-1080`, Gemini Omni says the line. Narration `fondateur` (the brand speaks, a told genre): every model; on all but Grok and Gemini Omni the voice is laid over the shot (lips do not follow).
  `suggested` holds adkix's default.

Then the shoot: **`approve_script {}` (paid, the biggest spend: films every scene)**. Only when the user
asks to film / tourner / lancer. Show the quote's text and price, ask « je lance ? », confirm on yes.

## tournage — the shoot (10–15 min for 30 s)

Wait in the background. `frame` and `clip` previews appear as scenes are drawn and filmed: share a
few `shareUrl` while it runs if the user wants to watch.

- `redo_scene { shotId, note? }`, `redo_scenes { scenes: [...] }`, `redo_clip { shotId, note? }` (paid; `note` = what this clip must do differently, in the person's words, kept for its later refilms, `""` removes it).
- `change_quality { id }` (paid): after the shoot, every clip filmed again in another
  quality of the content's gauge (same pictures, voice, music); priced like refilming every clip in that model.
- `retry_task { taskId }` for a failed task in `context.tasks`.

## son — music and sound

Show: `context.music.candidates` (`id`, `label`) and the `music` previews (audio `shareUrl`).

- `pick_music { candidateId }` (free). `new_music_candidates {}` / `rewrite_music_briefs { note? }` (paid).
- The person's own music (mp3 or wav, uploaded on the site or by key: `POST /contents/{id}/music`,
  `adkix_upload_music`, with `rights: true` once they said they hold the rights) is the candidate
  `own-1`: `pick_music { candidateId: "own-1" }` (free).
- `toggle_sfx { on }`, `redo_sfx { note? }`.

## reel — the film

`video.ready: true`: give `video.shareUrl`, download with `video?download=1` when you have a shell.

- Montage: `edit_montage { … }` (free: scene padding, music volume, captions, sound effects, `speed` 1..2 for the whole video (1.2 when never set, 1 = normal speed)
  sped up, e.g. 1.2; see the
  `hint`), `set_caption_style { style: "karaoke"|"pop"|"clean"|"none" }`, `rerender {}`.
- `open_export {}` then exports: `export/srt`, `export/cover`, `export/audio`, `export/clean`
  (`export_clean {}` makes the version without text).
- `share_video { on? }` (free): opens the public link of the video, a page on adkix anyone can watch
  without an account, with no expiry. The address is then `video.publicUrl`. `{ on: false }` closes it.
  Ask first: the video becomes visible to whoever has the address.
- Publishing on the person's social accounts (from the Pro plan) is not an action: see « Publishing » in
  SKILL.md (`/social-accounts`, `/posts`, `/posts/confirm`, `/posts/{id}/cancel`). MCP:
  `adkix_list_social_accounts`, `adkix_schedule_post` (recap, sends nothing), `adkix_confirm_post` (after
  a yes), `adkix_list_posts`, `adkix_cancel_post`.
- `add_landscape {}` (paid): a 16:9 version. `write_post { note? }` (paid): a post text for the network;
  it lands in `context.post` (`{ text, hashtags, language, at }`, `context.postWriting` meanwhile).
- `derive_reel { language?, aspect?, quality? }` (paid): the SAME video again as a new content — same story
  and pictures in another language (script adapted, voice re-read, painted titles redrawn), in the other
  format, or filmed again in a quality picked anew. The reply names the new content (`contentId`,
  `projectId`, `webUrl`); it waits at its script step: follow it with `GET /contents/<contentId>`.
  Use it when the person wants « the same video in English », never a new content from the site.
- `next_episode {}` (free to send; the new content asks its own prices): on a finished episode of a
  series (`series` not null in the state), creates the next episode (`episode + 1`) with the same brand
  and direction. The reply names the new content (`contentId`, `webUrl`): follow it with
  `GET /contents/<contentId>`, it starts at its ideas step with the 3 ideas of that episode.

## Anywhere

- `relaunch {}`: retry after an `error` (a quote if it costs).
- `goto_step { step }`: says which step the person is looking at (rail navigation); it changes nothing.
- `forget_constraint { id }`: drop a constraint listed in `context.constraints`.
- Not in the API (give `webUrl`): turbo mode, the AI chat, scene edits with photos, brand documents
  (brand book, screens, PDF), the Trends tab, creating a style (a style created on the site is then
  usable with `choose_medium { medium: "style:<id>" }`). A cast photo goes through `set_cast_photo`;
  the same video in another language or format through `derive_reel`.
