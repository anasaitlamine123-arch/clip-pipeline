# FACTORY batch 002 — publishing pack and quality report

Status: RENDERED, PRIVATE ONLY. Nothing uploaded. Public publishing NOT authorised (config/publishing.json not on main).
Every video is original: drawn in Remotion, facts listed in docs/batch-002-facts.md, SFX CC0 (Wyzowl SFX Kit). No third-party footage, no music.

## Exports (GitHub Actions artifacts, kept 7 days)
| Video | Run | Artifact | Duration | Resolution | Audio |
|---|---|---|---|---|---|
| FactoryBanana | 44744185672 | FactoryBanana (MP4) + FactoryBanana-qc-frames | 18.00 s | 1080x1920 | 1 stream |
| FactorySilence | 44744200354 | FactorySilence + FactorySilence-qc-frames | 15.02 s | 1080x1920 | 1 stream (impact, then silence by design) |
| FactoryUpsideDown | 44744213934 | FactoryUpsideDown + FactoryUpsideDown-qc-frames | 16.00 s | 1080x1920 | 1 stream |

## Internal quality score (estimate, not a performance prediction; target 85, reject below 75)
- Banana: 80 — strongest hook (ordinary object, surprising fact), clear payoff (4 000 Bq in your body). Weak point: the counter is a tally that reaches 15 at 14 s; the caption says "environ 15" earlier.
- UpsideDown: 76 — clear visual event (MONDE flips). Weak point: the middle explanation is short, and the payoff is abstract.
- Silence: 72 — BELOW 75. Visually simple, the silence is deliberate, but the payoff is thin for 15 s. Recommend rework or drop before any publication.

Best clip: FactoryBanana (80).

## Visual QC (frames checked at 1 s, 6 s, 12 s, extracted by the cloud workflow)
- Layout: title top, caption lower-centre, no red boxes, no clutter. Passed.
- Font: Impact is not on the Linux render runner; switched to bold sans (Liberation Sans). Passed.
- Banana counter overlapped the emoji at 12 s; moved below. Passed on second render.
- Silence and UpsideDown: no overlap, captions readable. Passed.
- NOT checked: audio by ear (only stream presence and duration checked by the workflow), caption timing against spoken audio (there is no voice-over; captions are timed by frame).

## Titles, descriptions, hashtags (not uploaded)

### FactoryBanana — YouTube Shorts
Title: Ta banane est radioactive (c'est normal)
Description: Une banane contient du potassium 40, un isotope naturel. Environ 15 becquerels. Ton corps en contient environ 4 000, comme tout le monde. Valeurs d'ordre de grandeur, à vérifier avant publication (voir docs/batch-002-facts.md).
Hashtags: #shorts #science #banane #radioactivité #potassium

### FactoryBanana — TikTok
Caption: Ta banane est radioactive. Et c'est normal. #science #banane #radioactivite #apprendre #fyp

### FactorySilence — YouTube Shorts (NOT RECOMMENDED until reworked, score 72)
Title: Dans l'espace, personne ne t'entend crier
Description: Le son a besoin d'un milieu (air, eau, métal). Le vide n'en a pas, donc pas de son.
Hashtags: #shorts #espace #science #physique

### FactorySilence — TikTok (NOT RECOMMENDED until reworked)
Caption: Dans l'espace, personne ne t'entend. #espace #science #physique #fyp

### FactoryUpsideDown — YouTube Shorts
Title: Ton cerveau remet le monde à l'endroit
Description: L'image sur la rétine est à l'envers. Le cerveau la corrige en permanence, tu ne vois donc jamais le monde à l'envers.
Hashtags: #shorts #cerveau #vision #science

### FactoryUpsideDown — TikTok
Caption: Ton cerveau te ment (pour ton bien). #cerveau #vision #science #fyp

## Thumbnails
NOT produced: there is no thumbnail module yet. Needed before any publication.

## Blockers before publication
1. Your approval of each video (one approval screen, as specified).
2. config/publishing.json authorised and on main (PR #4 not merged).
3. Thumbnails module (not built).
4. Silence: rework or drop.
5. Audio check by ear.
