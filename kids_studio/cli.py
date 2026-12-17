"""واجهة سطر الأوامر: python -m kids_studio <أمر>

  ideas                              بنك الأفكار
  skeleton ep003 -o ep.json          هيكل حلقة فارغ من فكرة (رقم من البنك أو ملف JSON)
  prompt ep003                       موجّه الكاتب الكامل
  write ep003 -o ep.json             كتابة بـ LLM (مدير نماذج AutoClip) مع حلقة إصلاح
  check ep.json                      فحص السيناريو
  direct ep.json -o story.json       تحويل لصيغة محرك cartoon-studio
  preview ep.json -o shots/          صورة لكل لقطة + لوحة مصغرات
  make ep.json -o out.mp4 [--voice]  فحص ← موسيقى ← صوت ← إخراج ← إصلاح العلو ← فحص الفيديو
  fetch-voice                        تنزيل صوت Piper العربي وRhubarb من GitHub
  install-iris                       بناء IRIS من EA لفحص الصرع الضوئي (يُشغَّل مع qa وmake تلقائياً)
  install-orchestra                  آلات أوركسترا حقيقية (sfizz + عيّنات CC0) وصدى Dragonfly للموسيقى
  qa video.mp4                       فحص فيديو جاهز
  fix-audio in.mp4 out.mp4           ضبط العلو على ‎-14 LUFS
"""
from __future__ import annotations

import argparse
import json
import sys
import tempfile
from pathlib import Path

from . import director, ideas, media_qa, music, narration, render, script_qa, voice, writer
from . import template as T
from .episode import load, save

EPISODES_DIR = Path(__file__).parent / "episodes"


def _idea(arg: str) -> dict:
    if arg in ideas.BY_ID:
        return ideas.BY_ID[arg]
    return load(arg)


def _history(dir_: str | None, exclude_id: str | None, adapted_from: str | None = None) -> list[dict]:
    """الحلقات السابقة لفحص التكرار. نسخة الشورتس المقتبسة من حلقة لا تُقارن بأصلها ولا الأصل بها."""
    d = Path(dir_) if dir_ else EPISODES_DIR
    eps = [load(p) for p in sorted(d.glob("*.json"))] if d.exists() else []
    return [e for e in eps if e.get("id") != exclude_id and e.get("segments")
            and e.get("id") != adapted_from and e.get("adapted_from") != exclude_id]


def _print(report, as_json: bool, label: str) -> None:
    print(json.dumps(report.to_dict(), ensure_ascii=False, indent=1) if as_json else report.text(label))


def _direct_with_audio(ep: dict, adir: Path, use_voice: bool, synth_music: bool) -> tuple[dict, list[str]]:
    """الموسيقى (FluidSynth) ثم الصوت (Piper + Rhubarb) ثم الإخراج مع مزامنة الشفاه."""
    audio: dict = {}
    extra: list[str] = []
    mt = None
    if not synth_music:
        ok, why = music.available()
        if ok:
            mt = music.build(ep, adir / "music.wav")
            audio["music"] = str(adir / "music.wav")
            from . import orchestra
            how = "أوركسترا مسجّلة sfizz + صدى Dragonfly" if orchestra.available()[0] else "FluidSynth"
            extra.append(f"موسيقى بآلات حقيقية ({how}): {mt.bpm:g} نبضة/د، {len(mt.sung_notes)} نوتة غناء")
        else:
            extra.append("موسيقى المحرك المولّدة: " + why)
    vt = None
    if use_voice and narration.is_narrated(ep):
        vt = narration.build(ep, adir / "voice.wav", mt.sung_notes if mt else None)
        audio["voice"] = str(adir / "voice.wav")
        audio["dialogue_report"] = str(adir / "dialogue.json")   # الراوي فوق الموسيقى لكل جملة (pyloudnorm)
        extra += vt.warnings
    elif use_voice:
        ok, why = voice.available()
        if ok:
            vt = voice.build(ep, adir / "voice.wav", mt.sung_notes if mt else None)
            audio["voice"] = str(adir / "voice.wav")
            extra.append(f"تعليق صوتي: {vt.lines} سطر بصوت Piper، ومزامنة شفاه Rhubarb في {len(vt.lipsync)} لقطة")
            extra += vt.warnings
        else:
            extra.append("بلا تعليق صوتي: " + why)
    if vt is None and mt is not None:
        vt = voice.lipsync_only(ep, mt.sung_notes)
    story, notes = director.direct(ep, voice=vt)
    if audio:
        story["audio"] = audio
    return story, extra + notes


def _narration_timing(ep: dict) -> None:
    """درس ep006: التقدير من عدد الحروف قلّل مدة الرواية الحقيقية حتى ثلثها، فقُطعت جملة في الإخراج.
    هنا نقرأ كل جملة بصوت Piper فعلاً (ثوانٍ قليلة) ونقارنها بمساحة اللقطة قبل إخراج يستغرق 25 دقيقة."""
    from . import narration
    from . import template as T
    from .episode import iter_shots
    rows = []
    for kind, n, sh in iter_shots(ep):
        text = sh.get("narration", "").strip()
        if not text or T.SEGMENTS[kind].song:
            continue
        d = narration.measure(text)
        if d is None:
            return
        room = max(sh["seconds"], 4) - narration.START - narration.TAIL
        if d > room * narration.MAX_SPEEDUP:
            rows.append(f"✗ {kind} لقطة {n + 1}: {d:.1f}ث والمساحة {room:.1f}ث (ستُقطع): «{text}»")
        elif d > room:
            rows.append(f"! {kind} لقطة {n + 1}: {d:.1f}ث ستُسرَّع ×{d / room:.2f} لتتسع لـ{room:.1f}ث: «{text}»")
    print(f"{'!' if rows else '✓'} مدة الرواية الفعلية (Piper): {len(rows)} جملة أطول من لقطتها")
    for r in rows:
        print("  " + r)


def _tashkeel_review(ep: dict) -> None:
    """درس ep006: المحرّكان أخطآ في أفعال جديدة (غضِب، عانَق) وفي كلمات ملتبسة (عَلَم). نعرض ما يحتاج نظر المؤلف."""
    from . import tashkeel
    from .episode import iter_shots
    words: list[str] = []
    for _, _, sh in iter_shots(ep):
        if sh.get("narration"):
            words += [w for w in tashkeel.uncertain(sh["narration"]) if w not in words]
    if words:
        print(f"! التشكيل: {len(words)} كلمة يختلف فيها المحرّكان أو تلتبس؛ شكّل الخطأ منها في نص الرواية:")
        print("  " + "، ".join(words))
        amb = [f"{w}: {tashkeel.HOMOGRAPHS[w]}" for w in words if w in tashkeel.HOMOGRAPHS]
        for x in amb:
            print("  - ملتبسة:", x)


def _edits(story: dict) -> list[float]:
    """مواضع القطع الحقيقية (بداية كل مشهد بعد الأول) بالثواني، لفحص الفيديو."""
    t, out = 0.0, []
    for sc in story["scenes"][:-1]:
        t += float(sc["duration"])
        out.append(round(t, 3))
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="kids_studio", description="أداة حلقات الأطفال (المرحلة 1)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("ideas")
    p = sub.add_parser("remix", help="تبديل الصوت (مثلاً بعد حفظ تسجيلات الراوي) على فيديو مرسوم دون إعادة رسمه")
    p.add_argument("episode"); p.add_argument("video"); p.add_argument("-o", "--out", required=True); p.add_argument("--keep-audio")
    p = sub.add_parser("voices", help="الأصوات المحفوظة، وما ينقص الحلقة من تسجيلات الراوي")
    p.add_argument("episode", nargs="?"); p.add_argument("--voice"); p.add_argument("--json", action="store_true")
    p = sub.add_parser("import-narration", help="حفظ تسجيلات الراوي من vidIQ (scriptLines) في voices/recordings")
    p.add_argument("episode"); p.add_argument("lines", help="JSON: [{text, audioUrl|path}]"); p.add_argument("--voice")
    for name in ("skeleton", "prompt", "write"):
        p = sub.add_parser(name)
        p.add_argument("idea")
        p.add_argument("-o", "--out")
        p.add_argument("--history")
    p = sub.add_parser("check"); p.add_argument("episode"); p.add_argument("--history"); p.add_argument("--json", action="store_true")
    p = sub.add_parser("direct"); p.add_argument("episode"); p.add_argument("-o", "--out", required=True); p.add_argument("--captions", action="store_true")
    p = sub.add_parser("watch", help="مشاهدة الحلقة بعد الإخراج: دفعات إطارات مربوطة بالقصة + علوّ الصوت لكل جزء"); p.add_argument("video"); p.add_argument("--episode", required=True); p.add_argument("-o", "--out", required=True); p.add_argument("--qa")
    p = sub.add_parser("cast", help="مراجعة تصميم الشخصيات وديناميكية الحركة (بعد كل حلقة)"); p.add_argument("-o", "--out", required=True); p.add_argument("--episode")
    p = sub.add_parser("review", help="هل تظهر الوجوه كاملة وواضحة في كل لقطة وفي الصورة المصغّرة؟"); p.add_argument("episode")
    p = sub.add_parser("preview"); p.add_argument("episode"); p.add_argument("-o", "--out", required=True); p.add_argument("--captions", action="store_true")
    p = sub.add_parser("make"); p.add_argument("episode"); p.add_argument("-o", "--out", required=True); p.add_argument("--history"); p.add_argument("--force", action="store_true")
    p.add_argument("--voice", action="store_true", help="تعليق صوتي بـPiper ومزامنة شفاه بـRhubarb (يحتاج fetch-voice)")
    p.add_argument("--synth-music", action="store_true", help="موسيقى المحرك المولّدة بدل FluidSynth")
    p.add_argument("--keep-audio", help="مجلد يُحفظ فيه music.wav وvoice.wav")
    sub.add_parser("fetch-voice")
    sub.add_parser("install-iris", help="بناء IRIS (EA) لفحص الصرع الضوئي")
    sub.add_parser("install-orchestra", help="sfizz وعيّنات VSCO-2-CE وVCSL (CC0) وصدى Dragonfly")
    p = sub.add_parser("youtube", help="عنوان يوتيوب وصورة مصغّرة ووسوم الشورتس من الحلقة"); p.add_argument("episode"); p.add_argument("-o", "--out", default=".")
    p = sub.add_parser("qa"); p.add_argument("video"); p.add_argument("--target", type=float); p.add_argument("--format", choices=sorted(T.FORMATS), default=T.DEFAULT_FORMAT); p.add_argument("--age", default="2-5"); p.add_argument("--json", action="store_true")
    p.add_argument("--episode", help="الحلقة: مواضع القطع الحقيقية منها (حركة كبيرة داخل لقطة ليست قطعاً)")
    p = sub.add_parser("fix-audio"); p.add_argument("src"); p.add_argument("dst")
    a = ap.parse_args(argv)

    if a.cmd == "ideas":
        for i in ideas.IDEAS:
            print(f"{i['id']}  {i['title']}  | {i['value']} | «{i['new_word']}» | {i['place']} | {i['lead']}")
        return 0
    if a.cmd == "skeleton":
        ep = writer.skeleton(_idea(a.idea))
        save(ep, a.out) if a.out else print(json.dumps(ep, ensure_ascii=False, indent=1))
        return 0
    if a.cmd == "prompt":
        idea = _idea(a.idea)
        print(writer.build_prompt(idea, _history(a.history, idea.get("id"))))
        return 0
    if a.cmd == "write":
        idea = _idea(a.idea)
        ep, rep = writer.write(idea, _history(a.history, idea.get("id")))
        save(ep, a.out or EPISODES_DIR / f"{ep['id']}.json")
        print(rep.text())
        return 0 if rep.ok else 1
    if a.cmd == "check":
        ep = load(a.episode)
        rep = script_qa.check(ep, _history(a.history, ep.get("id"), ep.get("adapted_from")))
        _print(rep, a.json, "السيناريو")
        if not a.json:
            _tashkeel_review(ep)
            _narration_timing(ep)
        return 0 if rep.ok else 1
    if a.cmd in ("direct", "preview"):
        story, notes = director.direct(load(a.episode), captions=a.captions)
        from . import review
        notes += review.direct_fixes(story)
        for n in notes:
            print("•", n)
        if a.cmd == "direct":
            Path(a.out).write_text(json.dumps(story, ensure_ascii=False, indent=1), encoding="utf-8")
        else:
            print("لوحة المصغرات:", render.preview(story, a.out))
            from . import review
            print(review.report(review.check_story(story)))
        return 0
    if a.cmd == "watch":
        from . import watch
        qa = a.qa or str(Path(a.video).with_suffix(".qa.json"))
        md = watch.run(a.video, load(a.episode), a.out, json.loads(Path(qa).read_text(encoding="utf-8")) if Path(qa).is_file() else None)
        print(md.read_text(encoding="utf-8").split("## لحظات")[1] if "## لحظات" in md.read_text(encoding="utf-8") else "")
        print("الدفعات والخط الزمني في:", a.out)
        return 0
    if a.cmd == "cast":
        from . import cast
        md, found = cast.run(a.out, load(a.episode) if a.episode else None)
        print(md.read_text(encoding="utf-8").split("## المقاييس")[0])
        print("التقرير والصور في:", a.out)
        return 0 if not found else 1
    if a.cmd == "review":
        from . import review
        ep = load(a.episode)
        story, _ = director.direct(ep)
        for n in review.direct_fixes(story):
            print("•", n)
        issues = review.check_story(story)
        print(review.report(issues))
        thumb = review.check_thumbnail(ep)
        print(review.report(thumb, "الصورة المصغّرة"))
        return 0 if not issues and not thumb else 1
    if a.cmd == "make":
        ep = load(a.episode)
        rep = script_qa.check(ep, _history(a.history, ep.get("id"), ep.get("adapted_from")))
        print(rep.text())
        if not rep.ok and not a.force:
            print("أوقفت الإخراج: أصلح أخطاء السيناريو أو استعمل --force")
            return 1
        out = Path(a.out)
        with tempfile.TemporaryDirectory() as tmp:
            adir = Path(a.keep_audio) if a.keep_audio else Path(tmp)
            adir.mkdir(parents=True, exist_ok=True)
            story, notes = _direct_with_audio(ep, adir, a.voice, a.synth_music)
            from . import review
            notes += review.direct_fixes(story)   # قياس على الشاشة: لا قطع قافز
            for n in notes:
                print("•", n)
            print(review.report(review.check_story(story)))   # تحذير فقط: لا يوقف الإخراج
            raw = Path(tmp) / "raw.mp4"
            render.render(story, raw)
            m = media_qa.fix_loudness(raw, out)
            print(f"العلو بعد الإصلاح: {m['input_i']} LUFS، الذروة {m['input_tp']} dBTP")
            dlg = adir / "dialogue.json"
            dialogue = json.loads(dlg.read_text(encoding="utf-8")) if dlg.exists() else None
        vrep = media_qa.check(out, float(ep.get("target_seconds", T.fmt(ep).target_seconds)), ep.get("age_band", "2-5"),
                              fmt=T.fmt(ep).name, dialogue=dialogue, edits=_edits(story))
        print(vrep.text("الفيديو"))
        if (ep.get("youtube") or {}).get("title") or T.fmt(ep).name == "shorts":   # كل نسخة: عنوان وصورة مصغّرة ووسوم بجانب الفيديو
            from . import thumbnail
            bad = thumbnail.problems(ep)
            if bad:
                print("! بيانات يوتيوب ناقصة: " + "؛ ".join(bad))
            else:
                img, md = thumbnail.publish(ep, out.parent)
                print(f"• يوتيوب: {md.name} و{img.name}")
                from . import review
                print(review.report(review.check_thumbnail(ep), "الصورة المصغّرة"))
        (out.with_suffix(".qa.json")).write_text(json.dumps({"script": rep.to_dict(), "video": vrep.to_dict(), "notes": notes},
                                                            ensure_ascii=False, indent=1), encoding="utf-8")
        return 0 if vrep.ok else 1
    if a.cmd == "youtube":
        from . import thumbnail
        ep = load(a.episode)
        bad = thumbnail.problems(ep)
        if bad:
            print("✗ بيانات يوتيوب ناقصة: " + "؛ ".join(bad))
            return 1
        img, md = thumbnail.publish(ep, a.out)
        print(md.read_text(encoding="utf-8"))
        print(f"الصورة المصغّرة: {img}")
        from . import review
        print(review.report(review.check_thumbnail(ep), "الصورة المصغّرة"))
        return 0
    if a.cmd == "qa":
        edits = None
        if a.episode:
            ep = json.loads(Path(a.episode).read_text(encoding="utf-8"))
            edits = _edits({"scenes": [{"duration": sh["seconds"]} for seg in ep["segments"] for sh in seg["shots"]]})
        rep = media_qa.check(a.video, a.target or T.fmt(a.format).target_seconds, a.age, fmt=a.format, edits=edits)
        _print(rep, a.json, "الفيديو")
        return 0 if rep.ok else 1
    if a.cmd == "remix":
        ep = load(a.episode)
        with tempfile.TemporaryDirectory() as tmp:
            adir = Path(a.keep_audio) if a.keep_audio else Path(tmp)
            adir.mkdir(parents=True, exist_ok=True)
            story, notes = _direct_with_audio(ep, adir, True, False)
            for n in notes[:3]:
                print("•", n)
            raw = Path(tmp) / "remix.mp4"
            render.remix(story, a.video, raw)
            m = media_qa.fix_loudness(raw, a.out)
        print(f"تم: {a.out} ({m['input_i']} LUFS)")
        return 0
    if a.cmd == "voices":
        b = narration.bank()
        for k, v in b["voices"].items():
            print(f"{'★' if k == b['narrator'] else ' '} {k:9} {v['provider']:6} {v['name']} — {v['style']}")
        if a.episode:
            ep = load(a.episode)
            miss = narration.missing(ep, a.voice)
            print(f"\n{len(narration.script(ep))} جملة رواية، غير مسجلة بصوت {a.voice or b['narrator']}: {len(miss)} ({sum(map(len, miss))} حرفاً)")
            if a.json:
                print(json.dumps(miss, ensure_ascii=False))
        return 0
    if a.cmd == "import-narration":
        ep = load(a.episode)
        data = json.loads(Path(a.lines).read_text(encoding="utf-8"))
        lines = data.get("lines", data) if isinstance(data, dict) else data
        print("حُفظ", narration.import_lines(ep, a.voice or narration.bank()["narrator"], lines), "سطر")
        return 0
    if a.cmd == "install-iris":
        from . import iris
        iris.install()
        return 0
    if a.cmd == "install-orchestra":
        from . import orchestra
        orchestra.install()
        print(orchestra.status())
        return 0
    if a.cmd == "fetch-voice":
        voice.fetch()
        return 0
    if a.cmd == "fix-audio":
        m = media_qa.fix_loudness(a.src, a.dst)
        print(f"تم: {m['input_i']} LUFS، الذروة {m['input_tp']} dBTP")
        return 0
    return 2


if __name__ == "__main__":
    sys.exit(main())
