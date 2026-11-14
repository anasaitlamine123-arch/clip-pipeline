---
name: clip-shorts-fast
description: End-to-end fast pipeline to turn ONE long YouTube video (stream, podcast, reaction) into several finished vertical Shorts for the user's UNOCLIPS channel - word-level transcript, moment picking, glowing multi-colour captions, music placed on its drop, real popular SFX, speaker-following 9:16 reframe from 4K, -12 LUFS master, private upload then public in YouTube Studio. Use this skill whenever the user gives a YouTube link and asks for shorts, clips, "fait 3 shorts", sous-titres, sound effects, musique, "poste-les sur ma chaine", or asks to redo/improve one of those Shorts, even if they do not name the skill. Also use it at the END of every Shorts job to update itself (see "Daily improvement").
---

# clip-shorts-fast

Built from the first run (Jamal pizza Shorts, 2026-11-08). The reusable code lives in `scripts/`; the lessons in `references/lessons.md`. Read the lessons once at the start: every line there cost real time the first time.

## Rules that never change
- Work in `D:\CLAUDE_SETUP\CLIPS\<job-name>\` if drive D: exists, otherwise in `C:\Users\Anas Ait Lamine\clip-pipeline\jobs\<job-name>\clip\` (13 Nov 2026 decision: everything lives in the repo; the USB key is optional). Set `PYTHONPATH=D:\CLAUDE_SETUP\tools\pylibs` only if that folder exists (numpy, yt-dlp, google libs live there); otherwise use the PC's Python.
- `assets/sfx_real` is NOT in the repo (checked 14 Nov 2026) and mode clip has never run end to end: the real SFX files must be supplied there before the first clip job, otherwise stop and say so instead of using other sounds.
- Never delete a clip, source or render without the user naming the files. Keep old versions in `out\old\`.
- Captions and hook text are in English. Chat with the user in French.
- Upload private first. Public only when the user says so, and then set it in YouTube Studio (see step 8).
- Be honest in the final message: say what was measured and what was not heard or seen.

## Model per step (ceiling: Sonnet 5.5, set by the user 8 Nov 2026)
Use the `model-router` skill (`D:\CLAUDE_SETUP\skills\model-router`, capped at Sonnet by `CAP` in `scripts\route.py`). Never Opus or Fable for this job. When a step is delegated to a subagent, pass its `model` explicitly:
- **Haiku** (`model: haiku`): mechanical, checkable work. Search for a candidate video's title/views, list files, merge the whisper chunks, read the frame sheet names, fill `upload_meta.json` from a template, check `qa.json` numbers, count SFX per 12 s, format titles and hashtags.
- **Sonnet** (`model: sonnet`): judgment. Channel analysis (step 0), picking the moments and hook (step 4), writing the caption and SFX config (steps 6-7), diagnosing a broken render, the final title and description, and the skill update (step 9).
- The main session runs on the model it was started with; keep the parent on Sonnet for a clip job.
- Escalation rule: if a Haiku step fails once, redo it on Sonnet. Do not try Opus.

## Workflow (about 45 min of machine time for 3 Shorts; most of it can run in the background)
1. **Preferences first.** Search claude-mem (`search`) and read the project memory; they hold the user's caption look and SFX complaints. This skill folder has a `graphify-out/` (graph of `scripts/`, built 2026-11-08): before reading the scripts, ask it, e.g. `cd D:\CLAUDE_SETUP\skills\clip-shorts-fast; python -m graphify query "how is X done"` (PYTHONPATH as above; graphify itself is installed in the PC's Python). Rebuild after changing scripts with `--update`; the job folder `D:\CLAUDE_SETUP\CLIPS\jamal_piazza\graphify-out` has the same for its `tools\`.
2. **Get the source.** If yt-dlp is blocked by the YouTube bot check, read the 10 Nov 2026 lessons (reuse a source already on the key, or ask the user to drop the file in Downloads) before trying anything long. `yt-dlp -f "bv*[height<=1080]+ba/b" ... source.mp4` into the job folder. This 1080p file is also the audio source.
3. **Transcribe in parallel.** `scripts\asr_parallel.ps1 -Video source.mp4 -OutDir _work\asr -Seconds <duration>` (4 chunks at once, about 10 min for 12 min of video). Merge the chunks into `_work\words.json` (snippet in lessons). While it runs, build an overview contact sheet (`fps=1/20,scale=256:144,tile=7x5`) to see who is where.
4. **Pick the moments.** For a 2 h stream use the loudness-peak plus short whisper windows method in lessons.md instead of transcribing everything. For stream footage with HUD and webcams use `layout='stack'` (`scripts/shorts_config_stack.example.py`). Read the transcript, choose 3 moments with a payoff line (a reveal, a reaction, a punchline). 15-25 s each, jump-cut dead air (gaps over 1 s) by using several `parts`. Hook = the payoff phrase, in the first 2 s.
5. **Download 4K sections only for those moments** with `scripts\dl_sections.ps1` (a 34 s section takes about 3 min). Use them for the picture only; the audio of the sections is truncated.
6. **Write the config** by copying `scripts\shorts_config.example.py` to the job's `tools\shorts_config.py` (and the other scripts next to it, fonts to `..\fonts`). Per Short: parts (absolute times), hook, hand-written captions with the colour legend, focus keys (who is in frame, from a sheet of frames), SFX on word times, punch/shake on the big hits, music and its start offset. Hand-written captions beat auto-chunking: auto chunks glued different sentences together.
7. **Music and SFX.** Place music by loudness, not by guess: run `scripts\music_probe.py` and print the 1 s envelope around the drop; set `music_start = drop_in_track - local_time_of_the_payoff`. Use only real, popular SFX from `audio\custom` (vine boom, bruh, record scratch, air horn, wow, boing, sting, risers, whooshes, crowd laugh). Never use `whoosh_up` (the user calls it AI slop, 8 Nov 2026). One SFX per accent word (colour word, payoff, cut), dense on purpose: about 9 per 12 s or 13-15 per 20 s, gains 0.3-0.95. Music sits loud under the voice (about -2 to -2.5 in the job configs; the user asked for more music on 8 Nov 2026).
8. **Render, check, publish.**
   - `python render_shorts_fast.py SHORT_02` first as a test (about 5-7 min), then the rest in the background. After a framing or caption fix, re-render the picture only with `--no-audio` (reuses the audio master); after an audio fix use `--no-video`.
   - Check: loudness -12 LUFS and true peak at or below -1.7 dBTP (the script prints and stores `qa.json`), then ONE contact sheet per Short (`fps=1/2.5,scale=270:480,tile=4x2`). Look for: person cut at the frame edge, stream chat strip at the right edge, hook over a face, caption legibility.
   - Upload: fill `upload_meta.json` (see `assets\upload_meta.example.json`: title with #shorts, description with source link, music credit lines, tags) and run `scripts\upload_batch.py --privacy private`. The upload token only has the upload scope, so it cannot change visibility.
- Public (10 Nov 2026, no browser needed): with the `youtube-studio-publisher` MCP call `upload_video` (privacy private, confirm true, expected_channel_id UCiqwtYd7L72hpsLVSa9NqIQ), wait for `check_video` to say processed, then `update_video` privacy=public, then `recent_uploads` to verify. Studio in the built-in browser is only the fallback (click "Modifier l'état de visibilité", pick "Publique").
9. **Daily improvement** (the user asked for this every day): at the end of each Shorts job, update this skill. Add new lessons to `references/lessons.md`, fix scripts that broke, copy improved scripts back from the job folder into `scripts\`, and add the time each step took. Tell the user in one line what changed.

## Caption looks
- `classic` (Segoe UI Black, dark keyline) is the older BBQ look.
- `ref` = the user's reference screenshot ("YOU LOOK TIRED!" with LOOK in glowing red): Montserrat ExtraBold, slight negative tracking, no outline, soft white halo, darker colour halo so the accent letters stay crisp. Set `cap_style='ref'` on a clip. It is the style the user asked for on Short 1; ask before switching other Shorts.
- Accent colour legend (one colour per chunk, always for the same reason): yellow = brand/name/number, red = wrong/shock, blue = surprise/disbelief, green = win/vindication, pink = funny/roast/hype, cyan = food/the object.

## Geometry (1080x1920)
Hook centre y=330, captions centre y=1170, crop window = 1/1.25 of the source height (25% of the width), top-aligned, so heads stay in frame. In a wide two-person static shot, pan to the speaker with smoothstep pans (0.3 s) and snap on part joins.
