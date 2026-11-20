# Production workflow - four agents

Agents live in `.claude/agents/`:
- `01-the-scout.md` (Haiku): research, weekly report, moment discovery.
- `02-the-viral-producer.md` (Sonnet): hooks, structure, brief, packaging.
- `03-the-video-creator.md` (Sonnet): editing, music, SFX, subtitles, render, QA.
- `04-the-publisher.md` (Haiku): metadata, private upload, verification, history.

Claude coordinates them. No fifth agent.

## Pipeline
1. Scout writes `queue/ideas/<source_id>.json`.
2. Producer writes `queue/briefs/<candidate_id>.json` from approved candidates.
3. Creator writes `renders/<candidate_id>.mp4` and its report. Render is verified before handoff.
4. Publisher uploads as private, verifies, and logs to `reports/publication/history.json`.

Each stage has one owner. A stage starts only when the previous output is ready.

## Approval gates (owner decides)
- Public publication and scheduling: off until written approval in `config/publishing.json`.
- YouTube token: stored as a cloud secret, never in the repo. Needs explicit approval.
- Paid services (music generation, voice, AI video): none active. Each needs approval first.
- Source videos: only owned or authorized material.

## Archive
The six previous agents from `plugins/unoclips-shorts/agents/` are kept under `archive/agents-retired/`. Their history stays in git.