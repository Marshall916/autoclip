---
name: kids-episode
description: "Full production routine for a new Arabic kids cartoon video in this repo (kids_studio): new story, 5-minute landscape episode + 170 s Shorts, render, QA, YouTube package (Arabic title, description, tags, thumbnail), post-episode review, tool upgrades and the Arabic report. Use it whenever the user asks for a new video, episode, Shorts, cartoon or story («فيديو جديد»، «حلقة جديدة»، «قصة جديدة»، «شورتس») even if they name only one version. Inside this repository it takes precedence over the account skills cartoon-studio and cartoon-video-routine, whose routines it already contains."
---

# kids-episode — new video, start to finish

A combined skill: the routine discipline of the user's `cartoon-video-routine` (do every step without asking again, render in the background, check, deliver), the story rules of `cartoon-studio`, the packaging rules of `vidiq-packaging-studio`, the watching method of `letmewatch` (via `kids-watch`), and this repo's own rules in `CLAUDE.md` → "Kids Studio". If anything here disagrees with `CLAUDE.md`, `CLAUDE.md` wins. Reply to the user in Arabic.

## 0. Fixed rules
- A NEW story every time (never redo an old plot), two versions: `epNNN.json` (`"format":"episode"`, 1920×1080, 300 s, 9 segments) and `epNNNs.json` (`"format":"shorts"`, 1080×1920, 170 s, `"adapted_from":"epNNN"`).
- Cast: نونو (rabbit, red scarf), مشمش (cat, purple), دبدوب (bear, blue), لمعة (small star), ماما نجمة (big star). One narrator (Modern Standard Arabic, Piper "kareem"). No paid service (vidIQ costs credits) without the user's explicit yes.
- Ages 2–5: one gentle value, one new word, short sentences, no flashing (IRIS must pass), no scary moments.

## 1. Story (one gentle value, a problem, cooperation, a happy ending)
1. `python -m kids_studio ideas`; read the last two `episodes/epNNN.json` + `LESSONS.md` "next checks". Pick a new value, place and lead character (the checker rejects repeats of the previous episode).
2. Write both JSONs (segments → shots with `seconds`, `note`, `actors`, `narration`, `lines`, `time`, `effects`, `props`, `camera`). Effects available: see `bible.EFFECTS` (incl. `petals`, `snow`, `shooting_star` from the user's khayal-studio).
3. Give the hard words author marks (tashkeel): `python -m kids_studio check episodes/epNNN.json` lists doubtful words — fix every real error (add to `tashkeel.STEMS` when general).
4. `python -m kids_studio review` and `preview -o shots/` for both; LOOK at the sheet: half faces at the frame edge in two-character medium shots (the review misses some), props over faces, crowding. Fix positions (`x`), `camera` wide, or remove the prop.

## 2. Render (background, then poll — never block the session)
`nohup python -m kids_studio make episodes/epNNNs.json -o <scratch>/epNNNs.mp4 --voice --keep-audio <scratch>/audio_s > render_s.log 2>&1 &` (same for the full version). Poll with short sleeps. `make` refuses on script errors and writes `<video>.qa.json`; a rejected video (IRIS, short shot, loudness) is fixed in the tool, then re-rendered.

## 3. Deliver
1. Compress: `ffmpeg -i in.mp4 -c:v libx264 -crf 21 -preset slow -tune animation -pix_fmt yuv420p -c:a copy -movflags +faststart out.mp4`, then `python -m kids_studio qa out.mp4 --target 300|170 --format episode|shorts --episode ep.json` on the delivered file itself.
2. `python -m kids_studio youtube ep.json -o <dir>` for each version (make does it for Shorts). Read `.youtube.md`: title ≤70 chars with the keyword in the first 40 and one emoji, 15–20 mostly-Arabic tags ≤500 chars with no other channel/brand names, description for parents with chapters (full version). View `<id>.thumbnails.jpg`: big clear characters, eyes open, no text over a face, faces and text out of the bottom 20 %.
3. Send each mp4 + thumbnail with SendUserFile.

## 4. After delivery (same turn, never skipped)
1. **Watch** both videos with the `kids-watch` skill.
2. **Characters & motion**: `python -m kids_studio cast -o <dir> --episode ep.json` (see `kids-evolve`).
3. **Lessons**: a section in `kids_studio/LESSONS.md` (seen → why → changed), fix 1–3 issues in the tool with tests; `CAST_REVIEW.md` for character/motion work.
4. **Tool radar**: one scouting round (five areas), install at least one tool with a measurement (see `kids-evolve`).
5. `python3 -m pytest kids_studio/tests -q`, commit, `git push -u origin <branch>`.

## 5. Report to the user (Arabic)
For each version: title, description, tags, thumbnail, the `.youtube.md` notes, QA numbers (length, cuts, IRIS, LUFS). Remind them to set «مخصّص للأطفال» (Made for Kids). Then: what this episode taught us, what the tool learned (before → after numbers), what the tool round found and installed, what is still open.
