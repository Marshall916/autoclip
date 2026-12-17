---
name: kids-watch
description: "Watch and review a finished kids_studio video the way a viewer would: timestamped frame batches tied to the story (shot, segment, narration), QA-flagged moments and per-segment loudness. Combines the letmewatch method with this repo's QA. Use after every render, and whenever the user asks to watch, check, review or compare an episode video («راجع الفيديو»، «شاهد الحلقة»)."
---

# kids-watch — look at the video, not just the numbers

From `letmewatch`: frames stamped with their time, read in batches of 8, then a timestamped summary. Added here: every frame is tied to its shot in the episode JSON, so the question is always "does the picture show what the narrator says?".

1. `python -m kids_studio watch <video.mp4> --episode <ep.json> -o <dir>` (reads `<video>.qa.json` next to the video, or `--qa`).
2. Read `<dir>/watch.md` first (timeline: time, segment, what we should see, narration, character lines; QA-flagged moments; loudness per segment).
3. Read `watch_01.jpg`, `watch_02.jpg`, … in order (8 frames each, label `#shot mm:ss segment`; red `! QA` = a moment the video check flagged). For each frame note:
   - the picture matches its narration line and the action reads without sound;
   - every face whole and unblocked (half faces at the frame edge, a prop over a face, the second character cut in a two-shot);
   - expressions fit the moment (worried when worried, no smug or scary faces); characters not thin slivers mid-spin;
   - effects not covering faces; text/bubbles readable; night scenes not too dark.
4. Loudness: a segment more than 4 LU from the median is marked — listen-check it by reasoning about its music/narration (e.g. the calm segment should be the softest, not the loudest).
5. Write a timestamped summary (`01:52 — …`) and put real problems in `kids_studio/LESSONS.md` with the cause and the tool fix. Also make the per-shot contact sheet when useful: frames at 55 % of each shot.

For a quick look at an arbitrary video (no episode JSON), the letmewatch skill's own extractor works too.
