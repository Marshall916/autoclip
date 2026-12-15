"""واجهة سطر الأوامر: python -m kids_studio <أمر>

  ideas                              بنك الأفكار
  skeleton ep003 -o ep.json          هيكل حلقة فارغ من فكرة (رقم من البنك أو ملف JSON)
  prompt ep003                       موجّه الكاتب الكامل
  write ep003 -o ep.json             كتابة بـ LLM (مدير نماذج AutoClip) مع حلقة إصلاح
  check ep.json                      فحص السيناريو
  direct ep.json -o story.json       تحويل لصيغة محرك cartoon-studio
  preview ep.json -o shots/          صورة لكل لقطة + لوحة مصغرات
  make ep.json -o out.mp4            فحص ← إخراج ← إصلاح العلو ← فحص الفيديو
  qa video.mp4                       فحص فيديو جاهز
  fix-audio in.mp4 out.mp4           ضبط العلو على ‎-14 LUFS
"""
from __future__ import annotations

import argparse
import json
import sys
import tempfile
from pathlib import Path

from . import director, ideas, media_qa, render, script_qa, writer
from .episode import load, save

EPISODES_DIR = Path(__file__).parent / "episodes"


def _idea(arg: str) -> dict:
    if arg in ideas.BY_ID:
        return ideas.BY_ID[arg]
    return load(arg)


def _history(dir_: str | None, exclude_id: str | None) -> list[dict]:
    d = Path(dir_) if dir_ else EPISODES_DIR
    eps = [load(p) for p in sorted(d.glob("*.json"))] if d.exists() else []
    return [e for e in eps if e.get("id") != exclude_id and e.get("segments")]


def _print(report, as_json: bool, label: str) -> None:
    print(json.dumps(report.to_dict(), ensure_ascii=False, indent=1) if as_json else report.text(label))


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="kids_studio", description="أداة حلقات الأطفال (المرحلة 1)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("ideas")
    for name in ("skeleton", "prompt", "write"):
        p = sub.add_parser(name)
        p.add_argument("idea")
        p.add_argument("-o", "--out")
        p.add_argument("--history")
    p = sub.add_parser("check"); p.add_argument("episode"); p.add_argument("--history"); p.add_argument("--json", action="store_true")
    p = sub.add_parser("direct"); p.add_argument("episode"); p.add_argument("-o", "--out", required=True); p.add_argument("--captions", action="store_true")
    p = sub.add_parser("preview"); p.add_argument("episode"); p.add_argument("-o", "--out", required=True); p.add_argument("--captions", action="store_true")
    p = sub.add_parser("make"); p.add_argument("episode"); p.add_argument("-o", "--out", required=True); p.add_argument("--history"); p.add_argument("--force", action="store_true")
    p = sub.add_parser("qa"); p.add_argument("video"); p.add_argument("--target", type=float, default=300); p.add_argument("--age", default="2-5"); p.add_argument("--json", action="store_true")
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
        rep = script_qa.check(ep, _history(a.history, ep.get("id")))
        _print(rep, a.json, "السيناريو")
        return 0 if rep.ok else 1
    if a.cmd in ("direct", "preview"):
        story, notes = director.direct(load(a.episode), captions=a.captions)
        for n in notes:
            print("•", n)
        if a.cmd == "direct":
            Path(a.out).write_text(json.dumps(story, ensure_ascii=False, indent=1), encoding="utf-8")
        else:
            print("لوحة المصغرات:", render.preview(story, a.out))
        return 0
    if a.cmd == "make":
        ep = load(a.episode)
        rep = script_qa.check(ep, _history(a.history, ep.get("id")))
        print(rep.text())
        if not rep.ok and not a.force:
            print("أوقفت الإخراج: أصلح أخطاء السيناريو أو استعمل --force")
            return 1
        story, notes = director.direct(ep)
        for n in notes:
            print("•", n)
        out = Path(a.out)
        with tempfile.TemporaryDirectory() as tmp:
            raw = Path(tmp) / "raw.mp4"
            render.render(story, raw)
            m = media_qa.fix_loudness(raw, out)
            print(f"العلو بعد الإصلاح: {m['input_i']} LUFS، الذروة {m['input_tp']} dBTP")
        vrep = media_qa.check(out, float(ep.get("target_seconds", 300)), ep.get("age_band", "2-5"))
        print(vrep.text("الفيديو"))
        (out.with_suffix(".qa.json")).write_text(json.dumps({"script": rep.to_dict(), "video": vrep.to_dict(), "notes": notes},
                                                            ensure_ascii=False, indent=1), encoding="utf-8")
        return 0 if vrep.ok else 1
    if a.cmd == "qa":
        rep = media_qa.check(a.video, a.target, a.age)
        _print(rep, a.json, "الفيديو")
        return 0 if rep.ok else 1
    if a.cmd == "fix-audio":
        m = media_qa.fix_loudness(a.src, a.dst)
        print(f"تم: {m['input_i']} LUFS، الذروة {m['input_tp']} dBTP")
        return 0
    return 2


if __name__ == "__main__":
    sys.exit(main())
