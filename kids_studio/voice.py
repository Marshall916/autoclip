"""التعليق الصوتي ومزامنة الشفاه.

مستورد من المصادر المفتوحة:
- Piper TTS (piper-tts على PyPI، GPL-3.0، OHF-Voice/piper1-gpl): برنامج منفصل يُستدعى من سطر الأوامر (الأمر `piper`)
  لتحويل النص العربي إلى كلام؛ لا يُستورد في كودنا (قاعدة GPL في TOOL_RADAR). الاستيراد كمكتبة بقي اختيارياً
  بـKIDS_STUDIO_PIPER_LIB=1 للمقارنة فقط.
  الصوت: ar_JO-kareem-medium (من إصدار tts-models في k2-fsa/sherpa-onnx). صوت رجل بالغ أردني،
  فنرفع طبقته لكل شخصية بمرشح rubberband في ffmpeg.
- libtashkeel (MIT): تشكيل النص آلياً قبل القراءة (tashkeel.py).
- تنظيف الصوت وغرفة صغيرة في polish.py (numpy + scipy، BSD)؛ حلّت محل pedalboard (GPL-3.0) في 2026-12-18.
- Rhubarb Lip Sync (DanielSWolf، رخصة MIT مع مكونات أخرى): يُستدعى كبرنامج خارجي، يحلل الصوت (-r phonetic
  لأنه لا يعرف العربية) ويعطي أشكال الفم A–H وX، ويرسمها المحرك (mouthShape).

الغناء: Piper لا يغني. الأسطر المغناة تعزفها الأصوات البشرية (Voice Oohs) في music.py،
وتتحرك أفواه المغنين على نوتات اللحن نفسها (sung_lipsync).
"""
from __future__ import annotations

import json
import os
import shutil
import sys
import subprocess
import tarfile
import tempfile
import urllib.request
import wave
import zipfile
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

from .music import SR, read_wav, shot_times, write_wav

CACHE = Path(os.environ.get("KIDS_STUDIO_CACHE", Path.home() / ".cache" / "kids_studio"))
VOICE_URL = "https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/vits-piper-ar_JO-kareem-medium.tar.bz2"
RHUBARB_URL = "https://github.com/DanielSWolf/rhubarb-lip-sync/releases/download/v1.14.0/Rhubarb-Lip-Sync-1.14.0-Linux.zip"
VOICE_NAME = "ar_JO-kareem-medium"

# صوت كل شخصية: رفع الطبقة (rubberband pitch)، والبطء (length_scale في Piper)، والحفاظ على الرنين
VOICES: dict[str, dict] = {
    "nono":     dict(pitch=1.38, length=1.05, formant=False),   # طفل متحمس
    "mishmish": dict(pitch=1.48, length=1.12, formant=False),   # طفلة هادئة
    "dabdoub":  dict(pitch=1.12, length=1.28, formant=False),   # دب بطيء طيب
    "lamaa":    dict(pitch=1.62, length=1.15, formant=False),   # الأصغر
    "mama":     dict(pitch=1.30, length=1.22, formant=True),    # بالغة حنونة
    "narrator": dict(pitch=1.00, length=1.18, formant=True),
}
START = 0.45      # أول كلام بعد بداية اللقطة
GAP = 0.30        # بين سطرين
TAIL = 0.35       # فراغ قبل نهاية اللقطة
MAX_SPEEDUP = 1.22


def voice_model() -> Path | None:
    for p in (os.environ.get("KIDS_STUDIO_VOICE"), CACHE / VOICE_NAME / f"{VOICE_NAME}.onnx",
              CACHE / f"vits-piper-{VOICE_NAME}" / f"{VOICE_NAME}.onnx"):
        if p and Path(p).is_file():
            return Path(p)
    return None


def rhubarb_bin() -> str | None:
    for p in (os.environ.get("KIDS_STUDIO_RHUBARB"), CACHE / "Rhubarb-Lip-Sync-1.14.0-Linux" / "rhubarb", shutil.which("rhubarb")):
        if p and Path(p).is_file():
            return str(p)
    return None


def piper_bin() -> str | None:
    """الأمر `piper` الذي تثبته حزمة piper-tts: بجوار مفسّر بايثون الحالي، أو من KIDS_STUDIO_PIPER، أو من PATH."""
    for p in (os.environ.get("KIDS_STUDIO_PIPER"), Path(sys.executable).with_name("piper"), shutil.which("piper")):
        if p and Path(p).is_file():
            return str(p)
    return None


@dataclass
class _CliConfig:
    """ما نمرّره لسطر أوامر piper؛ الأسماء نفسها التي في SynthesisConfig."""
    length_scale: float = 1.0
    noise_scale: float = 0.667
    noise_w_scale: float = 0.8


class _CliVoice:
    """Piper كبرنامج منفصل (GPL-3.0): يُشغَّل بـsubprocess ويكتب WAV، فلا تُربط مكتبته بكودنا."""

    def __init__(self, model: Path, binary: str):
        self.model, self.binary = Path(model), binary

    @classmethod
    def load(cls, model) -> "_CliVoice":
        binary = piper_bin()
        if not binary:
            raise FileNotFoundError("الأمر piper غير موجود")
        return cls(model, binary)

    def command(self, out: Path, cfg: _CliConfig) -> list[str]:
        return [self.binary, "-m", str(self.model), "-f", str(out),
                "--length-scale", f"{cfg.length_scale:g}", "--noise-scale", f"{cfg.noise_scale:g}",
                "--noise-w-scale", f"{cfg.noise_w_scale:g}"]

    def synthesize_wav(self, text: str, wf, syn_config: _CliConfig | None = None) -> None:
        cfg = syn_config or _CliConfig()
        with tempfile.TemporaryDirectory() as d:
            out = Path(d) / "p.wav"
            subprocess.run(self.command(out, cfg), input=" ".join(text.split()) + "\n", text=True,
                           capture_output=True, check=True)
            with wave.open(str(out), "rb") as r:
                wf.setparams(r.getparams())
                wf.writeframes(r.readframes(r.getnframes()))


def _piper():
    """(فئة الصوت، فئة الإعدادات). الافتراضي سطر الأوامر؛ KIDS_STUDIO_PIPER_LIB=1 يعيد استيراد المكتبة للمقارنة."""
    if os.environ.get("KIDS_STUDIO_PIPER_LIB") == "1":
        try:
            from piper_tts import PiperVoice, SynthesisConfig
        except ImportError:
            import warnings
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                from piper import PiperVoice, SynthesisConfig
        return PiperVoice, SynthesisConfig
    if not piper_bin():
        raise ImportError("piper")
    return _CliVoice, _CliConfig


def available() -> tuple[bool, str]:
    try:
        _piper()
    except ImportError:
        return False, "الأمر piper غير موجود (pip install piper-tts يثبته بجوار بايثون)"
    if not voice_model():
        return False, "نموذج الصوت غير موجود: شغّل kids-studio fetch-voice"
    if not rhubarb_bin():
        return False, "Rhubarb غير موجود: شغّل kids-studio fetch-voice"
    if "rubberband" not in subprocess.run(["ffmpeg", "-hide_banner", "-filters"], capture_output=True, text=True).stdout:
        return False, "ffmpeg بلا مرشح rubberband"
    return True, ""


def fetch(log=print) -> None:
    """ينزّل نموذج الصوت وRhubarb من إصدارات GitHub إلى ذاكرة التخزين."""
    CACHE.mkdir(parents=True, exist_ok=True)
    if not voice_model():
        log("تنزيل صوت Piper العربي…")
        with tempfile.TemporaryDirectory() as tmp:
            arc = Path(tmp) / "v.tar.bz2"
            urllib.request.urlretrieve(VOICE_URL, arc)
            with tarfile.open(arc) as t:
                t.extractall(CACHE, filter="data")
    if not rhubarb_bin():
        log("تنزيل Rhubarb Lip Sync…")
        with tempfile.TemporaryDirectory() as tmp:
            arc = Path(tmp) / "r.zip"
            urllib.request.urlretrieve(RHUBARB_URL, arc)
            with zipfile.ZipFile(arc) as z:
                z.extractall(CACHE)
        os.chmod(CACHE / "Rhubarb-Lip-Sync-1.14.0-Linux" / "rhubarb", 0o755)
    from .music import GENERALUSER, GENERALUSER_URL
    if not GENERALUSER.is_file():
        log("تنزيل SoundFont GeneralUser GS…")
        urllib.request.urlretrieve(GENERALUSER_URL, GENERALUSER)
    log(f"جاهز: {voice_model()} و{rhubarb_bin()} و{GENERALUSER}")


@dataclass
class VoiceTrack:
    path: Path | None
    lipsync: dict[int, dict[str, list[list]]] = field(default_factory=dict)   # رقم اللقطة ← {من: [[t0، t1، شكل]]}
    lines: int = 0
    warnings: list[str] = field(default_factory=list)
    acting: dict[int, list[list]] = field(default_factory=dict)   # وضع الراوي: رقم اللقطة ← [[من، t0، t1]]


def prepare_text(text: str) -> str:
    """تشكيل آلي (libtashkeel) يحفظ تشكيل المؤلف ويكمله، فينطق Piper الحركات وأواخر الكلمات."""
    from . import tashkeel
    return tashkeel.tashkeel(text) if tashkeel.available() else text


def polish(sig: np.ndarray, who: str) -> np.ndarray:
    """تنظيف الصوت (polish.py، بلا GPL): إزالة الهدير، وحضور أوضح، وضغط لطيف، وغرفة صغيرة.
    KIDS_STUDIO_POLISH=pedalboard يعيد السلسلة القديمة للمقارنة إن كانت المكتبة مثبتة."""
    if os.environ.get("KIDS_STUDIO_POLISH") == "pedalboard":
        try:
            import pedalboard as pb
        except ImportError:
            return sig
        room = 0.10 if who != "narrator" else 0.05
        board = pb.Pedalboard([
            pb.HighpassFilter(cutoff_frequency_hz=100),
            pb.PeakFilter(cutoff_frequency_hz=300, gain_db=-2.0, q=1.0),
            pb.PeakFilter(cutoff_frequency_hz=3200, gain_db=3.0, q=0.9),
            pb.HighShelfFilter(cutoff_frequency_hz=9000, gain_db=-3.0),
            pb.Compressor(threshold_db=-20, ratio=3, attack_ms=5, release_ms=90),
            pb.Reverb(room_size=0.18, damping=0.6, wet_level=room, dry_level=1.0, width=0.6),
        ])
        return board(sig.astype(np.float32)[None, :], SR)[0].astype(np.float64)
    from . import polish as _polish
    return _polish.polish(sig, SR, who)


def _tts(voice, cfg_cls, text: str, length: float, out: Path) -> None:
    with wave.open(str(out), "wb") as wf:
        voice.synthesize_wav(text, wf, syn_config=cfg_cls(length_scale=length, noise_scale=.55, noise_w_scale=.7))


def _ff(src: Path, dst: Path, af: str) -> None:
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-af", af, "-ar", str(SR), "-ac", "1", str(dst)], check=True)


def _rhubarb(wav: Path, binary: str) -> list[list]:
    r = subprocess.run([binary, "-q", "-r", "phonetic", "-f", "json", str(wav)], capture_output=True, text=True, check=True)
    return [[c["start"], c["end"], c["value"]] for c in json.loads(r.stdout)["mouthCues"]]


def _dur(wav: Path) -> float:
    with wave.open(str(wav)) as w:
        return w.getnframes() / w.getframerate()


def sung_lipsync(shot: dict, a: float, b: float, notes: list[tuple[float, float]]) -> dict[str, list[list]]:
    """أفواه المغنين على نوتات اللحن: تُقسم اللقطة بين أسطر الغناء بالترتيب."""
    sing = [l for l in shot.get("lines", []) if l.get("kind") == "sing" and l.get("who")]
    if not sing:
        return {}
    out: dict[str, list[list]] = {}
    span = (b - a) / len(sing)
    for k, line in enumerate(sing):
        w0, w1 = a + k * span, a + (k + 1) * span
        cues = out.setdefault(line["who"], [])
        for s, e in notes:
            if s >= w0 and s < w1:
                t0, t1 = s - a, min(e, w1) - a
                shape = "D" if t1 - t0 > .4 else "C"
                cues.append([round(t0, 3), round(t0 + (t1 - t0) * .75, 3), shape])
                cues.append([round(t0 + (t1 - t0) * .75, 3), round(t1, 3), "B"])
    return {w: c for w, c in out.items() if c}


def build(ep: dict, out: Path, sung_notes: list[tuple[float, float]] | None = None, log=print) -> VoiceTrack:
    """يقرأ كل أسطر الكلام بصوت كل شخصية، ويضعها في زمن اللقطة، ويحسب أشكال الفم."""
    ok, why = available()
    if not ok:
        raise RuntimeError(why)
    PiperVoice, Cfg = _piper()
    voice = PiperVoice.load(voice_model())
    rb = rhubarb_bin()
    times = shot_times(ep)
    total = times[-1][3]
    mix = np.zeros(int((total + 1) * SR))
    track = VoiceTrack(out)
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        for n, (kind, shot, a, b) in enumerate(times):
            lips: dict[str, list[list]] = {}
            spoken = [l for l in shot.get("lines", []) if l.get("kind") in ("say", "ask", "narrate") and l.get("text")]
            clips = []
            for j, line in enumerate(spoken):
                who = line.get("who") if line.get("kind") != "narrate" else "narrator"
                v = VOICES.get(who, VOICES["narrator"])
                raw = tmp / f"{n}_{j}_raw.wav"
                _tts(voice, Cfg, prepare_text(line["text"]), v["length"], raw)
                clips.append((line, who, v, raw, _dur(raw)))
            need = sum(c[4] for c in clips) + GAP * max(0, len(clips) - 1) + sum(float(c[0].get("pause_after", 0)) for c in clips[:-1])
            room = (b - a) - START - TAIL
            speed = 1.0 if need <= room or not clips else min(MAX_SPEEDUP, need / room)
            if clips and need / speed > room:
                track.warnings.append(f"{kind} لقطة {n + 1}: الكلام {need:.1f}ث أطول من اللقطة ({room:.1f}ث متاحة) فسيُقطع")
            t = START
            for line, who, v, raw, d in clips:
                fin = tmp / f"{raw.stem}_fin.wav"
                tempo = tmp / f"{raw.stem}_t.wav"
                _ff(raw, tempo, f"atempo={speed:.3f}" if speed != 1.0 else "anull")
                formant = ":formant=preserved" if v["formant"] else ""
                _ff(tempo, fin, f"rubberband=pitch={v['pitch']}{formant}")
                sig = polish(read_wav(fin).mean(1), who)
                at = a + t
                room_left = int((b - TAIL - at) * SR)
                sig = sig[:max(0, room_left)]
                if len(sig) > int(.05 * SR):
                    sig[-int(.05 * SR):] *= np.linspace(1, 0, int(.05 * SR))
                rms = np.sqrt((sig ** 2).mean()) if len(sig) else 0
                if rms > 0:
                    sig *= 0.12 / rms
                i0 = int(at * SR)
                mix[i0:i0 + len(sig)] += sig[: len(mix) - i0]
                if who != "narrator":
                    for c0, c1, shape in _rhubarb(tempo, rb):
                        if c0 + t < (b - a) - TAIL:
                            lips.setdefault(who, []).append([round(c0 + t, 3), round(min(c1 + t, (b - a) - TAIL), 3), shape])
                t += len(sig) / SR + GAP + float(line.get("pause_after", 0))
                track.lines += 1
            if sung_notes:
                for w, cues in sung_lipsync(shot, a, b, sung_notes).items():
                    lips.setdefault(w, []).extend(cues)
            if lips:
                track.lipsync[n] = lips
            if spoken:
                log(f"  صوت لقطة {n + 1} ({kind}): {len(spoken)} سطر")
    mix = mix[: int(total * SR)]
    pk = np.abs(mix).max() or 1.0
    if pk > .95:
        mix *= .95 / pk
    write_wav(out, np.stack([mix, mix], 1))
    return track


def lipsync_only(ep: dict, sung_notes: list[tuple[float, float]]) -> VoiceTrack:
    """بلا تعليق صوتي: أفواه المغنين فقط على لحن الأغنية."""
    track = VoiceTrack(None)
    for n, (kind, shot, a, b) in enumerate(shot_times(ep)):
        lips = sung_lipsync(shot, a, b, sung_notes)
        if lips:
            track.lipsync[n] = lips
    return track
