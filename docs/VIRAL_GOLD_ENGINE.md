# VIRAL GOLD ENGINE

Creative intelligence layer of the FACTORY. It adds no agents: it governs the four existing ones (01 Scout/Haiku, 02 Viral Producer/Sonnet, 03 Video Creator/Sonnet, 04 Publisher/Haiku).

## Mission
Every video must earn attention, keep it and reward it. Optimise the whole viewer experience, not raw views. No guarantee of virality, views, likes or subscribers is claimed.

## Five pillars
1. Stop the scroll: first frame, first sound, first words, first on-screen text, clarity, curiosity.
2. Maintain attention: story progression, events, pacing, emotional development.
3. Deliver satisfaction: resolution, reveal or demonstration that matches the promise.
4. Inspire authentic engagement: a moment that deserves a reaction (surprise, usefulness, humour, emotion).
5. Build returning viewers: channel identity, recurring format, a reason to subscribe.
Never optimise one pillar by damaging another. A hook without payoff is a failure.

## Agent responsibilities
- 01 Scout (Haiku): trends, public competitor videos, outliers, audience questions, channel analytics. Separates verified data from speculation. Needs at least three independent creators before calling a pattern recurring; one video is inspiration, not proof. Never claims private retention data. Visual conclusions without visual evidence are marked unverified.
- 02 Viral Producer (Sonnet): picks the concept; writes three substantially different hooks (visual surprise, curiosity, immediate storytelling) and keeps the strongest; designs the retention map, emotional timeline, payoff, comment and like triggers, packaging. Runs the quality score and the viewer simulation before production.
- 03 Video Creator (Sonnet): executes the approved brief (edit, captions, music, SFX, motion graphics, mix, render). Inspects the actual rendered output and runs the viewer simulation again. A technically valid MP4 is not automatically a good Short.
- 04 Publisher (Haiku): metadata, timing, uploads (private first), analytics retrieval after publication.

## Research rules
- Start from "what would a specific viewer genuinely want to watch?", not "what can we make?".
- For each topic answer: what the viewer knows, does not know, would find surprising, curious, emotionally invested or valuable, would share, and why they would want another video from the channel.
- Target one motivation: entertainment, curiosity, learning, suspense, humour, discovery, emotion, inspiration, surprise, usefulness or social discussion.
- Transform, do not copy: identify the mechanism, then change subject, story, wording, visuals, ending and payoff. No copied scripts and no reuploads of other creators' content (see config/rights.json).

## Hook laboratory
Hook types: curiosity, mystery, visual surprise, unexpected event, contradiction, emotional opening, question, result-first, challenge, suspense, transformation, demonstration.
First-frame spec required: what is visible, what moves, the main subject, what the viewer should notice, what the first sound says, which question forms in the viewer's mind. No decorative logo as opening; no unrelated generic footage.

## Story and retention
- Each sequence must introduce information, develop the situation, raise stakes, create a question, give a discovery, produce an emotion, demonstrate something, or move toward the payoff. Otherwise remove it.
- Open loops must be closed. Micro-rewards at regular intervals. Pacing follows purpose; there is no rigid cut-every-N-seconds rule.
- Drop-off fixes target the real weakness (late explanation, repetition, slow transition), not more zooms or sound effects.

## Emotion, like, comment, share, subscribe
- One primary emotion, optionally one secondary, with an emotional timeline that matches the real story. No forced fear, sadness or controversy.
- Like: earned by a real moment (surprise, usefulness, humour, satisfaction). A light, natural CTA only if it fits.
- Comment: one discussion mechanism (prediction, opinion, choice, interpretation, experience, knowledge, next episode). No "comment YES", no fake controversy.
- Share: only with a real social reason. No artificial share requests.
- Subscribe: a natural reason to return, never an automatic end-card line.

## Quality score (internal, not a view prediction)
Audience fit 10, promise clarity 10, opening hook 15, interesting actual event 10, narrative progression 15, retention design 15, payoff and satisfaction 10, emotional and share value 5, genuine comment opportunity 5, channel and subscriber fit 5 = 100.
Target 85 or more. Below 75: rework or reject unless there is a specific test reason.

Hard gates, whatever the score. Reject if:
- source rights are uncertain;
- the title misrepresents the content;
- the hook does not match the payoff;
- the story does not make sense;
- the ending is unsatisfying;
- visuals have major errors;
- audio is unusable;
- there is no original contribution.

## Viewer simulation (before production)
Answer: do I understand immediately; is there a reason to continue; is the opening distinctive; what question is created; does the next moment answer or develop it; does something actually happen; is the middle necessary; is the payoff worth it; does the ending make sense; would I recommend it; would I comment; would I watch another video from this channel. Name the weakest part and fix it before production.

## Analytics and learning
- Metrics to track once YouTube Analytics access is authorised: views, engaged views, stayed to watch, swiped away, average view duration, average percentage viewed, watch time, likes, comments, shares, subscribers gained, returning viewers, traffic sources.
- Derived ratios (internal only, sample size always shown): likes, comments, shares and subscribers per 1,000 engaged views. Compare only comparable formats and ages.
- Every diagnosis is a hypothesis. Use channel-specific baselines, not universal thresholds.
- Learnings go in reports/learning/ (templates included). Never turn one successful video into a universal rule. Record what happened, evidence, date, metrics, confidence, alternative explanations and the next test.

## Integrity (non-negotiable)
No bought views, likes or subscribers; no bots; no sub-for-sub; no manufactured comments; no fake rewards; no misrepresented person; no fake controversy; no repeated engagement bait. Original or verified-rights footage, music and voices only. YouTube policies apply.

## Publishing gate
Uploads stay private until the owner explicitly authorises public automatic publishing in config/publishing.json. No result is guaranteed.

## Status
- Written: this document and the learning templates in reports/learning/.
- Not built yet: YouTube OAuth for Analytics, the FACTORY command and its approval button, automated quality-score tooling, post-render inspection pipeline.
