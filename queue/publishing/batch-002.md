# FACTORY batch 002 — publishing pack and quality report

Status: RENDERED (round 3), PRIVATE ONLY. Nothing uploaded. Public publishing NOT authorised (config/publishing.json not on main).
Every video is original: drawn in Remotion, facts listed in docs/batch-002-facts.md, SFX CC0 (Wyzowl SFX Kit). No third-party footage, no music.

## Exports (GitHub Actions artifacts, kept 7 days) — round 3, branch factory-batch-002
| Video | Run | Artifacts | Duration | Resolution | Audio |
|---|---|---|---|---|---|
| FactoryBanana | 44754680102 | FactoryBanana (MP4) + FactoryBanana-qc-frames (t1s, t6s, t12s, thumbnail 1080x1920 at 6 s) | 18.00 s | 1080x1920 | 1 stream |
| FactorySilence | 44754696380 | FactorySilence + FactorySilence-qc-frames (same set) | 18.00 s | 1080x1920 | 1 stream (impact at 0 s, then silence by design) |
| FactoryUpsideDown | 44754711839 | FactoryUpsideDown + FactoryUpsideDown-qc-frames (same set) | 16.00 s | 1080x1920 | 1 stream |

Superseded runs (do not use): Banana 44744185672, Silence 44744200354 (15 s, before rework), UpsideDown 44744213934; earlier 44742587175, 44742598438, 44742959702, failed 44742608365.

## Internal quality score (estimate, not a performance prediction; target 85, reject below 75)
- Banana: 80 — strongest hook (ordinary object, surprising fact), clear payoff (about 4 000 Bq in your body). Tally reaches 15 at 14 s, caption "Environ 15 becquerels" appears at 10 s.
- UpsideDown: 76 — clear visual event (MONDE flips at 8–11 s). Weak point: the middle explanation is short, and the payoff is abstract.
- Silence: 72 — NOT RE-SCORED. The rework adds the payoff caption ("Pourtant, les astronautes se parlent.", then "Ils se touchent le casque : le son passe par la matière.") for 11–18 s. That payoff is not yet checked on a frame (see below), so the score stays 72 and it is below 75. Not recommended until that check passes and the score is re-issued.

Best clip: FactoryBanana (80).

## Visual QC (round 3, frames from the cloud workflow)
- Banana t12s: title on two lines, emoji clear, "8 Bq" tally below the emoji with no overlap, caption "Environ 15 becquerels." readable. Passed.
- Silence t6s: title on two lines, "0 dB" centred, caption "Le son a besoin d'un milieu." readable. Passed.
- Silence t12s: caption "Pourtant, les astronautes se parlent." (3 lines) readable, no overlap with "0 dB". Passed.
- UpsideDown t6s: title on three lines, "MONDE" not yet rotated (rotation starts at 8 s), caption readable. Passed.
- Thumbnail frames (6 s, full resolution) produced for all three; they are raw frames, not designed thumbnails.
- NOT checked: Silence 14–18 s (caption "Ils se touchent le casque : le son passe par la matière.", 3–4 lines at the lower-centre position). No frame in the current QC set covers it. Add a 16 s frame to the workflow or check it in a later run before any Silence decision.
- NOT checked: UpsideDown 9–11 s (rotation mid-way) and 13–16 s; Banana 15–18 s (end caption "Ton corps en a environ 4 000.").
- NOT checked: audio by ear (only stream presence and duration checked by the workflow), caption timing against spoken audio (there is no voice-over; captions are timed by frame).

## Titles, descriptions, hashtags (not uploaded)

### FactoryBanana — YouTube Shorts
Title: Ta banane est radioactive (c'est normal)
Description: Une banane contient du potassium 40, un isotope naturel. Environ 15 becquerels. Ton corps en contient environ 4 000, comme tout le monde. Valeurs d'ordre de grandeur, à vérifier avant publication (voir docs/batch-002-facts.md).
Hashtags: #shorts #science #banane #radioactivité #potassium

### FactoryBanana — TikTok
Caption: Ta banane est radioactive. Et c'est normal. #science #banane #radioactivite #apprendre #fyp

### FactorySilence — YouTube Shorts (NOT RECOMMENDED until the 14–18 s frame is checked and re-scored, score 72)
Title: Dans l'espace, personne ne t'entend crier
Description: Le son a besoin d'un milieu (air, eau, métal). Le vide n'en a pas, donc pas de son. Les astronautes se parlent en se touchant le casque : le son passe par la matière.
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
No thumbnail designer module. The 6 s full-resolution frame from the workflow is a raw frame, usable only as a placeholder. Needed before any publication.

## Blockers before publication
1. Your approval of each video (one approval screen, as specified).
2. config/publishing.json authorised and on main (PR #4 not merged).
3. Thumbnails module (not built).
4. Silence: check the 14–18 s frame, re-score, then decide (rework is in; score still 72).
5. Audio check by ear.
6. PRs #11 and #13 not merged.
