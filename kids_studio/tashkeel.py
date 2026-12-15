"""تشكيل النص العربي آلياً قبل قراءته بصوت Piper.

نقل إلى Python لمنطق libtashkeel (MIT، github.com/mush42/libtashkeel، commit 9b91c2d):
النموذج model.onnx وجداول الرموز منسوخة كما هي في third_party/libtashkeel مع رخصتها.
التشكيل الذي كتبه المؤلف يُمرَّر للنموذج «تلميحاً» فيبقى كما هو، ويكمل النموذج الباقي.

لماذا: Piper يقرأ العربية عبر espeak، والنص غير المشكول يُنطق بتخمين (الحركات والتنوين وأواخر الكلمات).
"""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

import numpy as np

DATA = Path(__file__).resolve().parent / "third_party" / "libtashkeel"
DIACRITICS = {chr(c) for c in (1618, 1617, 1614, 1615, 1616, 1611, 1612, 1613)}
NUMERALS = set("0123456789٠١٢٣٤٥٦٧٨٩")
NORMALIZED = {"َّ": "َّ", "ًّ": "ًّ", "ُّ": "ُّ", "ٌّ": "ٌّ", "ِّ": "ِّ", "ٍّ": "ٍّ"}


@lru_cache(maxsize=1)
def _model():
    import onnxruntime as ort
    load = lambda n: json.loads((DATA / n).read_text(encoding="utf-8"))
    inp, hint, tgt = load("input_id_map.json"), load("hint_id_map.json"), load("target_id_map.json")
    opts = ort.SessionOptions()
    opts.log_severity_level = 3
    sess = ort.InferenceSession(str(DATA / "model.onnx"), opts, providers=["CPUExecutionProvider"])
    return sess, inp, hint, {v: k for k, v in tgt.items()}


def available() -> bool:
    try:
        import onnxruntime  # noqa: F401
    except ImportError:
        return False
    return (DATA / "model.onnx").is_file()


def _split(text: str, hint_map: dict) -> tuple[str, list[str]]:
    """الحروف بلا حركات، والحركة المكتوبة بعد كل حرف (تلميح)."""
    text = text.lstrip("".join(DIACRITICS))
    chars, diacs, pending = [], [], ""
    for c in text + " ":
        if c in DIACRITICS:
            pending += c
        else:
            chars.append(c)
            diacs.append(pending)
            pending = ""
    chars.pop()
    diacs.pop(0)
    def fit(d: str) -> str:
        if d in hint_map:
            return d
        if d[::-1] in hint_map:   # الشدة قبل الحركة أو بعدها: الترتيب لا يغيّر النطق
            return d[::-1]
        d = NORMALIZED.get(d, "")
        return d if d in hint_map else ""
    diacs = [fit(d) for d in diacs]
    return "".join(chars), diacs


def tashkeel(text: str) -> str:
    """يعيد النص مشكولاً. ما لا يعرفه النموذج (لاتيني، رموز) يبقى كما هو."""
    text = text.strip()
    if not text:
        return text
    sess, inp, hint, tgt = _model()
    valid, removed = [], set()
    for c in text:
        if c in inp or c in DIACRITICS:
            valid.append(c)
        elif c in NUMERALS:
            valid.append("#")
        else:
            removed.add(c)
    chars, diacs = _split("".join(valid), hint)
    if not chars:
        return text
    ids = np.array([[inp[c] for c in chars]], dtype=np.int64)
    hints = np.array([[hint[d] for d in diacs]], dtype=np.int64)
    pred, _ = sess.run(None, {"char_inputs": ids, "diac_inputs": hints,
                              "input_lengths": np.array([ids.shape[1]], dtype=np.int64)})
    out_diacs = iter(tgt[int(i)] for i in pred[0] if int(i) != inp["_"])
    out = []
    for c in text:
        if c in DIACRITICS:
            continue
        out.append(c)
        if c not in removed:
            out.append(next(out_diacs, ""))
    return "".join(out)
