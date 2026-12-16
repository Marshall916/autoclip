"""صيغة الحلقة (episode.json) وأدوات النص العربي.

مثال مختصر:
{
  "id": "ep003", "title": "لعبة واحدة وثلاثة أصدقاء",
  "age_band": "2-5", "language": "ar-msa", "target_seconds": 300,
  "value": "المشاركة", "new_word": "دَوْر", "place": "garden", "time": "day", "lead": "nono",
  "song": {"title": "...", "hook": "...", "bpm": 108, "key": "major", "gestures": ["..."]},
  "segments": [
    {"kind": "hook", "shots": [
      {"seconds": 5, "note": "ما يحدث", "place": "garden", "time": "day",
       "camera": {"zoom": [1, 1.08], "pan": [0, 300]},
       "actors": [{"who": "nono", "x": 0.4, "from": -0.2, "mood": "happy", "action": "walk", "bubble": "?"}],
       "lines": [{"who": "nono", "kind": "say|sing|ask|narrate", "text": "...", "pause_after": 0}],
       "effects": ["sparkles"], "sfx": ["boing"], "music": "happy",
       "transition": "cut|iris|wipe|page"}   # اختياري: الانتقال إلى اللقطة التالية (وإلا يختاره director)
    ]}
  ]
}
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Iterator

_TASHKEEL = re.compile(r"[ؐ-ًؚ-ٰٟۖ-ۭـ]")
_PUNCT = re.compile(r"[^\w\s]", re.UNICODE)
_PREFIXES = ("وال", "بال", "فال", "كال", "لل", "ال", "و", "ف", "ب", "ل", "ك")
_SUFFIXES = ("ها", "نا", "كم", "هم", "ي", "ك", "ه")


def normalize(text: str) -> str:
    """يزيل التشكيل والتطويل وعلامات الترقيم، ويوحد الألف والياء والتاء المربوطة."""
    t = _TASHKEEL.sub("", text)
    t = re.sub("[أإآٱ]", "ا", t).replace("ى", "ي").replace("ة", "ه").replace("ؤ", "و").replace("ئ", "ي")
    t = _PUNCT.sub(" ", t)
    return re.sub(r"\s+", " ", t).strip()


def words(text: str) -> list[str]:
    return normalize(text).split()


def _stems(token: str) -> set[str]:
    out = {token}
    for p in _PREFIXES:
        if token.startswith(p) and len(token) - len(p) >= 2:
            out.add(token[len(p):])
    for t in list(out):
        for s in _SUFFIXES:
            if t.endswith(s) and len(t) - len(s) >= 2:
                out.add(t[: -len(s)])
    return out


def count_word(text: str, word: str) -> int:
    """عدد مرات ورود كلمة مع السوابق واللواحق الشائعة (والدور، بدوري، دورك...)."""
    target = normalize(word)
    if " " in target:
        return count_phrase(text, word)
    return sum(1 for tok in words(text) if target in _stems(tok))


def count_phrase(text: str, phrase: str) -> int:
    hay, needle = f" {normalize(text)} ", f" {normalize(phrase)} "
    return hay.count(needle) if needle.strip() else 0


def load(path: str | Path) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def save(ep: dict, path: str | Path) -> None:
    Path(path).write_text(json.dumps(ep, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def iter_shots(ep: dict) -> Iterator[tuple[str, int, dict]]:
    for seg in ep.get("segments", []):
        for i, shot in enumerate(seg.get("shots", [])):
            yield seg.get("kind", "?"), i, shot


def iter_lines(ep: dict) -> Iterator[tuple[str, int, dict]]:
    for kind, i, shot in iter_shots(ep):
        for line in shot.get("lines", []):
            yield kind, i, line


def shot_seconds(ep: dict) -> list[float]:
    return [float(s.get("seconds", 0)) for _, _, s in iter_shots(ep)]


def total_seconds(ep: dict) -> float:
    return sum(shot_seconds(ep))


def all_text(ep: dict, kinds: tuple[str, ...] | None = None) -> str:
    return " \n".join(l.get("text", "") for _, _, l in iter_lines(ep) if kinds is None or l.get("kind", "say") in kinds)
