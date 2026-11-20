---
name: motion-design-principles
description: Motion-design rules for the Remotion render of the Shorts factory - determinism, springs, camera, masked text, beat map, critique loop and delivery checklist. Use when writing or reviewing Remotion compositions or when a short feels flat.
---
<!-- Origin: howseen-ai/claude-motion-design/skill/motion-design/SKILL.md @ 3d90d349ef3f | License: MIT, Copyright (c) 2026 Howseen AI (Raphael Aubry) (see .claude/skills/LICENSES/) | Factory agent: 03-the-video-creator | ADAPTED: condensed knowledge only, rewritten for Remotion. The original Python/Playwright render scripts, Mixkit/Unsplash downloads, yt-dlp meme fetching and personal paths are NOT installed. -->

# Motion design principles (Remotion)

Applies to the existing `remotion/` project. Do not add another render engine and do not download assets: use only the source clips and assets that `config/rights.json` allows.

## Non-negotiables
- No fabrication on screen: a real figure is sourced on screen; anything illustrative is labelled "Example" or "Illustration". Captions must stay true.
- Determinism: everything derives from the frame number (`useCurrentFrame`). No `Math.random` (use a seeded PRNG such as mulberry32), no CSS transitions, no timers, no state between frames. The same frame rendered twice must be identical.

## Flow
1. Inputs: pick sensible defaults, say so.
2. Beat map: tempo gives beat length; every scene lands on a beat; the music drop lands on the key visual moment. Nothing still for more than 1 second.
3. Render 4 stills (one per beat sheet), look at them, fix, then render fully.
4. Scan for pops, check audio, deliver with the real file path and a true caption.

## Motion rules
- Use `spring()` for UI, containers and camera; linear motion is never acceptable. Presets (stiffness/damping): snappy UI 320/30, default containers and camera 170/26, heavy type and logos 120/24, playful 180/12.
- Camera = one transform on a container with keys [t, zoom, x, y]; interpolate zoom in log space; never zoom in then out back-to-back. Small beat punches (+0.012 per beat) with exponential decay.
- Shared elements for handoffs between scenes (the object carries its content into the next scene).
- Masked text rise (translateY 105% inside overflow hidden), word-by-word stagger around 55 ms with slight rotation.
- Circle wipes must clear the farthest corner (hypot to the 4 corners x 1.05) in about 0.3 s.
- Set explicit zIndex on every layer.
- Write scenes against a layout function and reframe per format instead of cropping.

## Critique loop (before and after the full render)
Extract a contact sheet (`ffmpeg -vf "fps=2,scale=270:-1,tile=6x5"`) and a phone-width sheet (`fps=1,scale=360:-1,tile=5x3`), look at them and score 1-10: hook in the first 2 s, readability at 360 px, motion quality, variety (something new every 2-4 s), composition, data accuracy, sound sync. List the 3 worst problems with timestamps, fix, re-render only the affected seconds, re-score until every score is 8+. Be a harsh director, not a proud author.

## Delivery checklist
Stills approved, no unexplained pops, drop on the key moment, loudness -14 LUFS, captions true, "Example" labels present, file path given. Delivery stops there: publishing is a separate step governed by `config/publishing.json`.
