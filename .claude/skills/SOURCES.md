# Skill sources

Every installed skill, where it comes from, its license, and which of the four agents owns it.
Skills never spawn agents. Nothing here publishes or deletes: publishing stays private-only until the owner authorizes it in `config/publishing.json`.
Original license texts are in `.claude/skills/LICENSES/`. Each SKILL.md carries an `Origin` comment with repo, commit and a PATCHED/ADAPTED note.

## Installed

| Skill | Origin repo | Commit SHA | License | Agent | Change |
|---|---|---|---|---|---|
| writing-plans | obra/superpowers | 22f0b463e7a5e579904dd6211a520321035526f7 | MIT | 02 Viral Producer | patched: subagent handoff removed |
| systematic-debugging | obra/superpowers | 22f0b463e7a5e579904dd6211a520321035526f7 | MIT | 03 Video Creator | patched: skill name prefixes; .ts and .sh helpers not installed |
| test-driven-development | obra/superpowers | 22f0b463e7a5e579904dd6211a520321035526f7 | MIT | 03 Video Creator | unchanged |
| verification-before-completion | obra/superpowers | 22f0b463e7a5e579904dd6211a520321035526f7 | MIT | 04 Publisher | unchanged |
| yt-script | Jakeschincariol/youtube-agent-skill | a2feb2104981a375ffd4f87ee04f4f5344ac43c6 | MIT | 02 Viral Producer | voice path patched; hookscore.py + hooks.json (stdlib only) |
| yt-shorts | same | same | MIT | 02 Viral Producer | voice path patched |
| yt-package | same | same | MIT | 02 Viral Producer | title.py (stdlib only) |
| yt-retention | same | same | MIT | 02 Viral Producer | retention.py + deadair.py copy (stdlib only) |
| yt-viral | same | same | MIT | 01 Scout | swipe.py (stdlib only, reads ../yt-script/hooks.json) |
| yt-seo | same | same | MIT | 04 Publisher | text only |
| yt-edit | same | same | MIT | 03 Video Creator | deadair.py (stdlib only) |
| shorts-format-codes | Melvynx/video-agent-skills (short-editing/references/shorts-codes.md) | f4542923f7f796a1fa0e544cbfc1109d5eec87d8 | MIT | 03 Video Creator | adapted: knowledge only, engine not installed |
| motion-design-principles | howseen-ai/claude-motion-design | 3d90d349ef3fdde9b7e89de4df4a2159c9e8697f | MIT | 03 Video Creator | adapted: condensed and rewritten for the existing Remotion render |
| token-optimization | bm629/agent-skills | 7f3a7ecc18621deac40b5c366bcceeb84089d912 | MIT | 01 Scout (advisory for all) | patched: factory override, no sub-agent advice |

## Rejected

| Candidate | Reason |
|---|---|
| superpowers: subagent-driven-development, dispatching-parallel-agents, requesting-code-review, using-git-worktrees, executing-plans, brainstorming (local server), writing-skills, others | create subagents, or off-scope (outside planning/debugging/TDD/verification) |
| ultimate-youtube-skill (e5f1bf87209c28a5cc1710a21adc91c772f28dc2) | Contains upload, update, delete, comments and playlist write commands with the `youtube.force-ssl` write scope, needs Google OAuth secrets and Google client libraries. Conflicts with private-only publishing and no-secrets rules. Reference only. |
| youtube-agent-skill: yt-comment, yt-audit, yt-chapters, yt-plan | Not needed for the Shorts factory (replies to comments, long-form audit/chapters) or duplicates writing-plans and the Scout's research. |
| Melvynx video-agent-skills: short-editing, studio-script, publish, clips, others | Engine-bound (Node, Chrome, whisper.cpp, 0.5 GB downloads), depend on yt-dlp media downloads, paid Treg or ElevenLabs keys, and a publish skill. Only the format-rules reference was kept. |
| claude-motion-design raw SKILL.md and scripts | Personal pipeline with Python/Playwright render, Mixkit/Unsplash/yt-dlp downloads and personal paths. Principles adapted instead. |
| bm629/agent-skills (all other skills) | Off-scope (Atlassian, Jenkins, Cloudflare, GitHub secrets scripts). Only token-optimization kept. |

## Reference only (license unclear, nothing copied)

- **anthropics/skills** (e4bb5d960d87126ff3b3a8af1a104b7db67560ba): no root LICENSE; licensing varies per skill (some LICENSE.txt are proprietary or Apache, e.g. pdf/docx). Not installed.
- **remotion-dev/skills** (6f55706d1069e512430582ad86e4e57dc07afe1b): no LICENSE file and no license field in package.json. Not installed. Remotion itself is already set up in `remotion/`; the remotion plugin skills available to Claude Code cover the same ground.
- **Graphify** (Apache-2.0): already in use through `.github/workflows/graphify.yml`, not reinstalled.

## Verification status

Run in a scratch folder: `hookscore.py` and `title.py` (sample inputs, worked), `deadair.py` (usage and sample input). **Not run:** `retention.py` and `swipe.py` (need a retention CSV and a collected-videos JSON the factory does not have yet); all SKILL.md instructions (never executed by an agent end to end); `motion-design-principles` and `shorts-format-codes` (not tested against the Remotion render). The agent files in `.claude/agents/` were not edited, so agents do not yet list these skills; the assignment above is documentation until the owner approves wiring it.
