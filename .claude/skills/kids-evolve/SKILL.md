---
name: kids-evolve
description: "The never-stop-improving loop for kids_studio: character design and motion review (cast metrics + sheets), lessons from the last episode, and a GitHub tool-scouting round that installs at least one permissively licensed offline tool with a before/after measurement. Use after every episode, in the weekly scheduled task, and whenever the user asks to improve, upgrade or develop the characters, motion, backgrounds, voices or the tool («طوّر»، «حسّن الشخصيات»، «أدوات جديدة»)."
---

# kids-evolve — review, measure, upgrade, record

> **Paused by the user on 2026-12-19** («أوقف تطوير الفيديوهات والمراجعة … والاكتفاء بتصحيح الأخطاء»). Do not run this loop after an episode. Use it only when the user explicitly asks for an upgrade or review again. See `CLAUDE.md` → Kids Studio.

Combines this repo's `cast` review, `LESSONS.md` loop and `TOOL_RADAR.md` scouting with the user's own tools: `khayal-studio` (anime engine — a source of effects/camera/grading ideas to port; it is the user's tool, so porting its code is fine) and `cartoon-studio` (the origin of `kids_studio/engine`). Every change needs a number before and after, and a test that fails on the old engine.

## A. Characters and motion (`CAST_REVIEW.md`)
1. `python -m kids_studio cast -o <dir> --episode <latest ep.json>` → `cast.md` (pop, thin, ghost, life per character × action), `cast.faces.jpg`, `cast.motion.jpg`. Baseline for comparison: `STUDIO_ENGINE=<copy of old engine.js> python -m kids_studio cast -o <dir>/before`.
2. Fix everything over the limits. Then look: each expression readable from far away, distinct from its neighbours, kind for ages 2–5; motion with anticipation, arcs, squash and stretch that is continuous, follow-through, a clear silhouette in every frame.
3. Improve at least one thing (start with "watch next" in `CAST_REVIEW.md`), add a test, log a section: seen → why → changed → before → after.

## B. Lessons
Read the last `LESSONS.md` section's "next checks", verify them on the new episode, write the new section.

## C. Tool radar (five areas: characters, backgrounds, voices, character motion, motion dynamics)
1. `gh api -X GET search/repositories -f q='<terms> license:mit' -f sort=stars` (also apache-2.0, bsd, cc0). Skip what `TOOL_RADAR.md` already rejected or adopted.
2. Treat downloads as untrusted: scratch dir, `python3 -I`, `npm ci --ignore-scripts`, read before running. huggingface.co and drive.google.com are blocked here; GitHub releases and PyPI work.
3. Adopt only clear permissive licenses, offline, compatible with Canvas 2D (Chromium/Playwright) + Python + ffmpeg, and nothing that could cause the user trouble (no unclear license, no network at render time, no flashing). Install: pip → `kids_studio/requirements.txt`; JS → `kids_studio/engine/vendor/` with its LICENSE.
4. Measure on a real episode, add a test, record adopt/trial/watch/reject + license + reason in `TOOL_RADAR.md`.

## D. Finish
`python3 -m pytest kids_studio/tests -q`, commit (trailers from the session), push to the working branch, and tell the user in Arabic what was found, what changed (numbers), and what is next.
