"""وضع الراوي: صوت واحد يروي القصة، والشخصيات تمثّل معه بلا أصوات خاصة بها.

- النص: حقل narration في كل لقطة (يكتبه الكاتب بضمير الغائب، ويقتبس كلام الشخصيات: «قال نونو: ...»).
- الأصوات المحفوظة: voices/bank.json (أصوات vidIQ العربية بمعرّفاتها، وصوت Piper المحلي المجاني).
- التسجيلات المحفوظة: voices/recordings/<الحلقة>/<الصوت>/ — كل سطر ملف مستقل باسم بصمة نصه،
  فلا يُدفع ثمن السطر مرتين، ويُعاد تسجيل السطر الذي تغيّر نصه فقط.
- ما لا تسجيل له يُقرأ محلياً بـ Piper بلا رفع طبقة (صوت راوٍ بالغ).
- المحرك: لا حركة أفواه في الكلام؛ الشخصية التي يروي عنها الراوي تمثّل (إيماءات يد وهزّ رأس) طوال جملتها.
"""
from __future__ import annotations

import hashlib
import json
import subprocess
import tempfile
import urllib.request
from functools import lru_cache
from pathlib import Path

import numpy as np

from . import voice
from .music import SR, read_wav, shot_times, write_wav

HERE = Path(__file__).parent
BANK = HERE / "voices" / "bank.json"
RECORDINGS = HERE / "voices" / "recordings"
START, TAIL, MAX_SPEEDUP = 0.35, 0.3, 1.18
CHARS_PER_SEC = 8.3    # قيس على صوت kareem في ep006 (حروف بلا تشكيل/ثانية). كان 11 فقلّل التقدير الثلث


def spoken_chars(text: str) -> int:
    """طول النص بلا تشكيل: الحركات التي يكتبها المؤلف لا تطيل القراءة."""
    from .tashkeel import DIACRITICS
    return sum(1 for c in text.strip() if c not in DIACRITICS)


def estimate(text: str) -> float:
    return spoken_chars(text) / CHARS_PER_SEC


def measure(text: str) -> float | None:
    """المدة الفعلية بصوت Piper المحلي (بعد قص الصمت)، أو None إن لم يتوفر. نحو ربع ثانية للجملة."""
    return _measure(text.strip())


@lru_cache(maxsize=512)
def _measure(text: str) -> float | None:
    ok, _ = voice.available()
    if not ok or not text:
        return None
    Piper, Cfg = voice._piper()
    with tempfile.TemporaryDirectory() as d:
        f = Path(d) / "m.wav"
        voice._tts(_piper_voice(), Cfg, voice.prepare_text(text), bank()["voices"]["kareem"].get("length", 1.12), f)
        return len(_trim(read_wav(f).mean(1))) / SR


@lru_cache(maxsize=1)
def _piper_voice():
    Piper, _ = voice._piper()
    return Piper.load(voice.voice_model())


def bank() -> dict:
    return json.loads(BANK.read_text(encoding="utf-8"))


def is_narrated(ep: dict) -> bool:
    return ep.get("voice_mode") == "narrator"


def key(text: str) -> str:
    return hashlib.sha1(text.strip().encode("utf-8")).hexdigest()[:12]


def script(ep: dict) -> list[tuple[int, str]]:
    """(رقم اللقطة، نص الراوي) بالترتيب."""
    return [(n, shot["narration"].strip()) for n, (_, shot, _, _) in enumerate(shot_times(ep)) if shot.get("narration", "").strip()]


def rec_dir(ep: dict, voice_key: str) -> Path:
    return RECORDINGS / ep.get("id", "episode") / voice_key


def saved(ep: dict, voice_key: str) -> dict[str, Path]:
    d = rec_dir(ep, voice_key)
    return {p.stem: p for p in d.glob("*.mp3")} if d.is_dir() else {}


def missing(ep: dict, voice_key: str | None = None) -> list[str]:
    vk = voice_key or bank()["narrator"]
    have = saved(ep, vk)
    return [t for _, t in script(ep) if key(t) not in have]


def import_lines(ep: dict, voice_key: str, lines: list[dict]) -> int:
    """يحفظ تسجيلات vidIQ (scriptLines): كل عنصر {text, audioUrl أو path}. يعيد عدد الأسطر المحفوظة."""
    d = rec_dir(ep, voice_key)
    d.mkdir(parents=True, exist_ok=True)
    n = 0
    for ln in lines:
        dst = d / f"{key(ln['text'])}.mp3"
        if ln.get("path"):
            dst.write_bytes(Path(ln["path"]).read_bytes())
        else:
            with urllib.request.urlopen(ln["audioUrl"], timeout=60) as r:
                dst.write_bytes(r.read())
        n += 1
    index = d / "index.json"
    known = json.loads(index.read_text(encoding="utf-8")) if index.is_file() else {}
    known.update({key(ln["text"]): ln["text"] for ln in lines})
    index.write_text(json.dumps(known, ensure_ascii=False, indent=1), encoding="utf-8")
    return n


def _load(path: Path, tmp: Path) -> np.ndarray:
    wav = tmp / (path.stem + ".wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(path), "-ac", "1", "-ar", str(SR), str(wav)], check=True)
    return read_wav(wav).mean(1)


def _trim(sig: np.ndarray, thr: float = 0.01) -> np.ndarray:
    idx = np.flatnonzero(np.abs(sig) > thr * (np.abs(sig).max() or 1))
    return sig[max(0, idx[0] - int(.03 * SR)): idx[-1] + int(.08 * SR)] if len(idx) else sig


def _speed(sig: np.ndarray, factor: float, tmp: Path, name: str) -> np.ndarray:
    a, b = tmp / f"{name}_in.wav", tmp / f"{name}_out.wav"
    write_wav(a, np.stack([sig, sig], 1))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(a), "-af", f"atempo={factor:.3f}", str(b)], check=True)
    return read_wav(b).mean(1)


# قوس الصوت عبر الحلقة (من أول «مشاهدة» لـep008s: جزء الهدوء كان الأعلى صوتاً، ‎−13.4 LUFS مقابل ‎−15.5 في الخطّاف):
# الراوي يخفض صوته قليلاً في الهدوء قبل النوم وفي الوداع، فيكون الهدوء الأهدأ لا الأعلى
NARR_RMS = 0.12
NARR_GAIN_DB = {"calm": -2.5, "outro": -1.5}


def level(sig: np.ndarray, kind: str) -> np.ndarray:
    """يسوّي علوّ الجملة على NARR_RMS ثم يطبّق قوس الصوت حسب الجزء."""
    rms = np.sqrt((sig ** 2).mean()) if len(sig) else 0
    if rms > 0:
        sig = sig * (NARR_RMS / rms) * 10 ** (NARR_GAIN_DB.get(kind, 0.0) / 20)
    return sig


def build(ep: dict, out: Path, sung_notes=None, voice_key: str | None = None, log=print) -> voice.VoiceTrack:
    """يركّب صوت الراوي على زمن الحلقة، ويعيد أزمنة التمثيل لكل لقطة (acting)."""
    vk = voice_key or bank()["narrator"]
    have = saved(ep, vk)
    times = shot_times(ep)
    total = times[-1][3]
    mix = np.zeros(int((total + 1) * SR))
    track = voice.VoiceTrack(out)
    local, used_saved = None, 0
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        for n, (kind, shot, a, b) in enumerate(times):
            text = shot.get("narration", "").strip()
            if text:
                if key(text) in have:
                    sig = _trim(_load(have[key(text)], tmp))
                    used_saved += 1
                else:
                    if local is None:
                        ok, why = voice.available()
                        if not ok:
                            raise RuntimeError(why)
                        Piper, Cfg = voice._piper()
                        local = (Piper.load(voice.voice_model()), Cfg)
                    raw = tmp / f"{n}.wav"
                    voice._tts(local[0], local[1], voice.prepare_text(text), bank()["voices"]["kareem"].get("length", 1.12), raw)
                    sig = _trim(read_wav(raw).mean(1))
                room = (b - a) - START - TAIL
                d = len(sig) / SR
                if d > room:
                    f = min(MAX_SPEEDUP, d / room * 1.02)
                    sig = _speed(sig, f, tmp, str(n))
                    if len(sig) / SR > room:
                        track.warnings.append(f"{kind} لقطة {n + 1}: الرواية {d:.1f}ث أطول من اللقطة ({room:.1f}ث) فستُقطع؛ اختصر النص")
                        sig = sig[: int(room * SR)]
                        sig[-int(.06 * SR):] *= np.linspace(1, 0, int(.06 * SR))
                sig = voice.polish(sig, "narrator")
                sig = level(sig, kind)
                i0 = int((a + START) * SR)
                mix[i0:i0 + len(sig)] += sig[: len(mix) - i0]
                track.lines += 1
                # التمثيل: الشخصيات المقتبس كلامها تتناوب على مدة الجملة بالترتيب
                who = [l["who"] for l in shot.get("lines", []) if l.get("who") and l.get("kind") in ("say", "ask")]
                # من طول النص لا من التسجيل: تبديل الصوت لاحقاً (Piper ← vidIQ) لا يحتاج إعادة رسم الفيديو
                t0, t1 = START, START + min(room, estimate(text))
                if who:
                    step = (t1 - t0) / len(who)
                    track.acting[n] = [[w, round(t0 + i * step, 3), round(t0 + (i + 1) * step, 3)] for i, w in enumerate(who)]
            if sung_notes:
                lips = voice.sung_lipsync(shot, a, b, sung_notes)
                if lips:
                    track.lipsync[n] = lips
    mix = mix[: int(total * SR)]
    pk = np.abs(mix).max() or 1.0
    if pk > .95:
        mix *= .95 / pk
    write_wav(out, np.stack([mix, mix], 1))
    name = bank()["voices"][vk]["name"]
    src = f"{used_saved} سطر بصوت {name} المحفوظ" + (f"، و{track.lines - used_saved} بصوت Piper المحلي" if track.lines - used_saved else "")
    track.warnings.insert(0, f"راوٍ واحد: {track.lines} جملة ({src})")
    return track
