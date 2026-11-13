# Lessons (each one cost time the first time)

## Audio
- 4K section files from `yt-dlp --download-sections --force-keyframes-at-cuts` came with TRUNCATED audio (13 s of 24 s, 4 s of 29 s) while the video was complete. Use the full 1080p `source.mp4` as `audio_src` with absolute times. Symptom if you forget: voice.wav shorter than the clip and a numpy broadcast error in the SFX mix.
- whisper word timings on slow, overlapping speech jump around; they are fine for caption starts but check long gaps (a 10 s hole in the middle of a sentence means re-transcribe that window alone, it fixed a missing sentence).
- Final master: -12 LUFS, true peak <= -1.7 dBTP; the renderer iterates the gain and limiter until both hold. Measured results of the first run: -12.1 to -12.3 LUFS, -1.8 to -1.9 dBTP.
- SFX anchors are automatic: whoosh = loudest point, riser = its end, others = the hit. Give the riser and the hit the SAME time so the riser ends on the hit.
- Music placement: the track's loudness jumps (drop) are easy to find from a 1 s RMS envelope. NCS Roxbury drops at about 29.3 s, NCS whatdoyousee enters at about 5.0 s, the Mixkit EDM bed builds slowly to full energy by 13 s. Tracks and credits live in `D:\CLAUDE_SETUP\BIBLIOTHEQUE_CLIPPING\Audio`. NCS tracks need the credit line in the description (see `Audio\LICENCES\NCS_credits.txt`).

## Picture
- Source is a fixed wide camera with two people far apart: one 9:16 window cannot hold both. Key the window per speaker: Speed (standing) about 0.37 of the width, the seated person about 0.785 (0.80 let a narrow stream-chat strip leak in at the right edge).
- People walk: check a 1 fps sheet of the first seconds before fixing the first key (Speed started at 0.30, not 0.37) and again near the end (he walked to 0.50 and left the frame).
- A video can end with a disclaimer card: find it with `select='gt(scene,0.25)',showinfo` and stop the last part before it (here at 697.37 s).
- The 1080p stream has a counter and donation popups at the left edge: keep the window centre above 0.24.

## Speed
- 4K section download: about 0.17x real time (3 min per 34 s). ASR of a 700 s video in 4 parallel chunks: about 10 min. One render: 4-8 min per Short, longer when two jobs run together. Re-render picture only after framing/caption edits (`--no-audio`), audio only after sound edits (`--no-video`).
- Long commands move to the background after 2 minutes; wait with a short loop that tests for the output file instead of re-launching them. A "completed" notification for a waiting loop does not mean the job finished: check the output file.
- PowerShell: French locale writes decimals with commas (31,4) into text and CSV; parse with the invariant culture or keep the numbers in Python.

## YouTube
- Upload via the API (token scope `youtube.upload`) always works but `videos.update` returns 403 insufficient scopes: set visibility in YouTube Studio instead.
- Studio in the built-in browser is already signed in to UNOCLIPS (channel UCiqwtYd7L72hpsLVSa9NqIQ). Studio's visibility dialog kept its "Publique" choice when navigating to another video and one extra Short became public that way: always verify every video's status in the channel list afterwards.
- A published video cannot be replaced; a re-render means a new upload (and the old one stays until the user decides).

## Merging whisper chunks (snippet)
```powershell
$words=@(); foreach($i in 0..3){ $j=Get-Content "_work\asr\c$i.json" -Raw | ConvertFrom-Json; foreach($s in $j.transcription){ $t=$s.text.Trim(); if($t -and $t -notmatch '^\['){ $words += [pscustomobject]@{ t0=[math]::Round($i*$len+$s.offsets.from/1000,2); t1=[math]::Round($i*$len+$s.offsets.to/1000,2); w=$t } } } }
$words | ConvertTo-Json -Compress | Out-File _work\words.json -Encoding utf8   # read it in Python with encoding='utf-8-sig'
```

## Added in the second session (caption restyle of Short 1)
- Caption style `ref` (user's "YOU LOOK TIRED!" screenshot): compare the font by width/cap-height ratio against the reference before rendering (Montserrat 800 = 13.6, reference about 12.5-13.2; Segoe UI Black 12.6; Arial Black 13.9). A halo in the same colour as the letters blurs them; use a darker colour halo and glow 1.5 so it stays visible on bright backgrounds. Test on a still of the real frame (3 glow values side by side) before the 8-11 min render.
- Montserrat variable font is bundled in `assets/fonts` (SIL OFL). `captions_ref.py` looks for it in `..\fonts` first, then in this skill's assets.
- Picture-only re-render (`--no-audio`) took 6.5 to 11 min per Short depending on what else was running; do not run two renders and an install at the same time.
- A re-render means a new upload. Upload it private, then let the user choose between swapping (delete the old public video) or keeping both.
- 8 Nov 2026, user rule: `whoosh_up` is banned (it was the opening SFX of Short 1 and sounds AI-generated). Removed from the BBQ job's config (`CLIPS\jamal_piazza\tools\shorts_config.py`) and from `scripts\shorts_config.example.py`. Do not reintroduce it in any job.
- 8 Nov 2026, user rule: Shorts must feel addictive, so more music and more SFX. BBQ job: music raised from -5/-4.5/-4 to -2.5/-2/-2.5, and about 9 SFX per 12 s on Short 1 (was 3), 9 on Short 2 (was 4). Sounds used: punch, gasp, sad_trombone, cheer, boom, wow, air_horn, crowd_laugh, boing, sting. Not yet listened to or rendered.
- graphify: installed in the PC's system Python (not in pylibs). `python -m graphify query "..."` works from a folder with `graphify-out/`; building the graph of a pure code folder is free and takes seconds (AST only, no key).

## Added 10 Nov 2026 (Tower of Hell job, IShowSpeed x Kai, 3 Shorts, about 2 h incl. blocked downloads)
- **YouTube blocks yt-dlp ("Sign in to confirm you're not a bot")**: from this PC only the `android`/`android_vr` clients sometimes list formats, and only 360p. Do not lose time on it: (1) reuse a source already on the key if one exists, (2) ask the user to drop the file in Downloads, (3) cookies from Chrome only work with Chrome fully closed. The bgutil PO-token plugin needs `npm install` of about 320 packages; on the USB it was cut and corrupted (missing `lib` folders, "ENOTEMPTY", "Access denied"). If tried again, install the Node server on `C:\` (not the key). The Claude auto-mode classifier blocks Bash `npm install` / `git clone` of external code: the user has to run those in their own PowerShell (use `npm.cmd`, `;` instead of `&&`, and `cd` on the same line).
- **Old partial downloads can still be usable**: `source.f399.mp4` (video only, AV1) and `source.f251.webm` (audio) were both complete and valid up to about 1 h 52 of 2 h 07; check where decoding breaks with `ffmpeg -v error -ss T -i file -frames:v 1 -f null -` at several T. The AV1 decode errors flood the log: always `-v error ... | wc -l`.
- **Finding moments in a 2 h stream cheaply**: convert the audio to 16 kHz mono (100 s), compute 1 s RMS and take the 15 s smoothed loudness peaks 150 s apart (numpy, seconds), then whisper only 100 s windows around the 12 best peaks (`-osrt`, 4 in parallel; each 100 s window takes about 6 min when 4 run together). SRT times are relative to the window start (`start = peak - 50`): add it back. Then run whisper word-level (`-ojf -ml 1 -sow`) on 25-45 s cuts only. Kill the remaining windows once enough moments are found.
- **Stream footage with HUD and 2 webcams**: new layout `layout='stack'` in `render_shorts_fast.py`: game crop on top, the streamer's webcam crop below, the other webcam as a 380 px inset with a white border (config in `scripts/shorts_config_stack.example.py`, crops from a 640 px preview frame x3). Captions at `cap_cy=1050` (join of the two panels). The renderer now also seeks with `-ss src_start` before `-i`, so a 2 h source costs no extra decode time.
- **True peak**: SHORT_03 mixed with loud SFX came out at +0.1 dBTP after AAC even though the master was -1.7. `TP_LIMIT` is now -2.6 (finals -2.5 dBTP, -12.2 LUFS). Voice from streams is quiet (-16 to -17 LUFS): master gain +5 dB is normal.
- **Publishing without the browser**: the `youtube-studio-publisher` MCP (token scope `youtube`, restored in `D:\CLAUDE_SETUP\YouTubeStudioPublisher`) does `upload_video` (private) then `update_video` privacy=public, then `recent_uploads` to check. No Studio clicking needed (the older `youtube.upload` scope limit no longer applies).
- Whisper mishears (names and slurs): read word-level lines before writing captions and drop any slur or profanity from the captions; cut the part from the clip if it is spoken.
- Channel data read with yt-dlp `--flat-playlist` on `/shorts`: Kai Cenat Shorts 1.6k-8.8k views, Speed x Cole Palmer 1.1-1.3k, food/BBQ Shorts 20-44, quiz Shorts under 600. Pick Kai or Speed moments with a roast or rage payoff.
- Times, Tower of Hell job: audio conversion 1.7 min, peaks 5 s, 14 whisper windows (about 25 min, killed after 8), word-level 4 cuts 4 min, render 2 Shorts 5 min, one Short 4 min, uploads 3 min.

## Added 10 Nov 2026 (« reclip » and « analyse » test)

**Reclip = sharper captions.** The old captions were drawn at 1x, then scaled with BICUBIC on each pop frame, so the letters looked soft. Fix now in the skill:
- `captions_ref.make_chunk` draws at 2x (`SS = 2`) with every pixel constant doubled, then downscales with LANCZOS. Colours, halo and bloom are unchanged.
- `captions.render_sequence` uses LANCZOS for the pop scale (was BICUBIC).
- Test: a 1:1 crop of v1 and v2 on the same frame (`ANALYSE\reclip_test\compare_v1.png` and `compare_v2.png`): v2 edges are visibly cleaner, same colours.
- Old pipeline kept as `captions_v1.py` / `captions_ref_v1.py` in the job's tools folder for rollback.
- Lesson: keep the source file until the user has seen the Shorts. The Tower of Hell source was deleted after upload, so the sharper captions could not be re-rendered on those three Shorts. Re-rendering needs the 1080p source again (see the job notes).
- `shorts_config.py` takes `OUT_NAME` (env var) so a re-render goes to `out_v2` and never overwrites the published files.

**Analyse = 20 clipper Shorts (test).** Search with `yt-dlp --flat-playlist --dump-json "ytsearch20:..."` works without the bot block. Downloads of short clips at 720p also worked. Measured in `ANALYSE\stats.csv`:
- Cuts per second: 0 to 1.3. Many clips have 0 to 2 cuts; the rhythm comes from zoom, captions and sound.
- Loudness: from -0 to -30 LUFS. One clip clips at 0 LUFS. Keep -12 LUFS with a true peak below -2.
- Layout: the streamer's face stays visible (big or inset) over the full-screen game. Reaction close-up on each peak, then back to the game.
- Captions: white or yellow uppercase, in a game-style font on some clips; watermark on others.
Full report: `ANALYSE\analyse_report.md`. Limit: 8 of 20 contact sheets viewed, no listening to the sound.
