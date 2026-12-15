"""الموسيقى بآلات حقيقية: أغنية الحلقة وموسيقى المقاطع.

مستورد من المصادر المفتوحة:
- pretty_midi (MIT) لكتابة النوتة MIDI.
- FluidSynth (LGPL-2.1) يُستدعى كبرنامج خارجي لتحويل MIDI إلى صوت.
- SoundFont GeneralUser GS (mrbumpy409، رخصة حرة تسمح بالاستعمال التجاري) إن نُزّل بـ fetch-voice،
  وإلا FluidR3_GM (MIT) من حزمة fluid-soundfont-gm.
- orchestra.py: آلات مسجّلة حقيقية (sfizz + VSCO-2-CE وVCSL بـCC0) وصدى Dragonfly، بعد install-orchestra.

ما يفعله:
- لحن للأغنية خاص بكل حلقة (البذرة = رقم الحلقة): مقطع (verse) ولازمة (chorus) قصيرة تتكرر بنفس اللحن،
  بالسرعة song.bpm، وتبدأ الموازير مع بداية المقطع الغنائي حتى يطابق رقص المحرك (director.song_beat).
- موسيقى خلفية لكل مقطع حسب نوعه (هادئة، غامضة، انتصار، تهويدة...) مستمرة عبر اللقطات بدل البدء من جديد كل لقطة.
- لحن القناة (نفس نغمات المحرك) على الجلوكنشبيل في الخطّاف والشارة والخاتمة.
- يعيد أزمنة نوتات اللحن الغنائي لتحريك أفواه المغنين عليها (voice.sung_lipsync).
"""
from __future__ import annotations

import hashlib
import os
import shutil
import subprocess
import tempfile
import wave
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

from . import template as T
from .episode import iter_shots

SR = 44100
FPS = 30
SF2_CANDIDATES = (
    "/usr/share/sounds/sf2/FluidR3_GM.sf2",
    "/usr/share/soundfonts/FluidR3_GM.sf2",
    "/usr/share/sounds/sf2/default-GM.sf2",
)

MAJOR = [0, 2, 4, 5, 7, 9, 11]
MINOR = [0, 2, 3, 5, 7, 8, 10]
PENTA = [0, 2, 4, 7, 9]
THEME = [(0, 1), (2, 1), (4, 1.5), (2, .5), (1, 1), (2, 1), (0, 1), (4, 2)]  # لحن القناة: (درجة خماسية، نبضات)

# آلات General MIDI
GLOCK, MUSICBOX, XYLO, CELESTA = 9, 10, 13, 8
NYLON, ACBASS, STRINGS, SLOWSTR, PIZZ, HARP = 24, 32, 48, 49, 45, 46
VOICE_OOHS, FLUTE, OBOE, HORN, MARIMBA = 53, 73, 68, 60, 12

# الأسلوب لكل موسيقى في المحرك: سرعة، سلّم، تآلفات (درجات)، آلات، نمط المرافقة، طبول، كثافة اللحن
STYLES: dict[str, dict] = {
    "happy":     dict(bpm=112, mode=MAJOR, prog=[0, 4, 5, 3], lead=XYLO, comp=NYLON, pattern="strum", drums="light", dens=.55),
    "party":     dict(bpm=None, mode=MAJOR, prog=[0, 3, 4, 0], lead=GLOCK, comp=NYLON, pattern="strum", drums="full", dens=.7),
    "calm":      dict(bpm=84, mode=MAJOR, prog=[0, 3, 0, 4], lead=FLUTE, comp=NYLON, pattern="arp", drums=None, dens=.35),
    "mystery":   dict(bpm=90, mode=MINOR, prog=[0, 5, 3, 4], lead=CELESTA, comp=PIZZ, pattern="pizz", drums=None, dens=.4),
    "triumph":   dict(bpm=116, mode=MAJOR, prog=[0, 3, 4, 0], lead=HORN, comp=STRINGS, pattern="pad", drums="full", dens=.6),
    "lullaby":   dict(bpm=66, mode=MAJOR, prog=[0, 3, 0, 4], lead=MUSICBOX, comp=HARP, pattern="arp", drums=None, dens=.45),
    "sad":       dict(bpm=72, mode=MINOR, prog=[0, 5, 3, 4], lead=OBOE, comp=HARP, pattern="arp", drums=None, dens=.35),
    "adventure": dict(bpm=120, mode=MAJOR, prog=[0, 4, 5, 3], lead=FLUTE, comp=STRINGS, pattern="pizz", drums="light", dens=.6),
}
KEYS = (60, 62, 65, 67)  # دو، ري، فا، صول: مدى مريح لصوت طفل


GENERALUSER_URL = "https://raw.githubusercontent.com/mrbumpy409/GeneralUser-GS/main/GeneralUser-GS.sf2"
GENERALUSER = Path(os.environ.get("KIDS_STUDIO_CACHE", Path.home() / ".cache" / "kids_studio")) / "GeneralUser-GS.sf2"


def soundfont() -> str | None:
    """أفضل SoundFont متاح: GeneralUser GS (آلات أنعم وأدق، حر للاستعمال التجاري) ثم FluidR3_GM."""
    for p in (os.environ.get("KIDS_STUDIO_SF2"), GENERALUSER, *SF2_CANDIDATES):
        if p and Path(p).is_file():
            return p
    return None


def available() -> tuple[bool, str]:
    if not shutil.which("fluidsynth"):
        return False, "fluidsynth غير مثبت (apt install fluidsynth)"
    if not soundfont():
        return False, "لا يوجد SoundFont (apt install fluid-soundfont-gm أو KIDS_STUDIO_SF2)"
    try:
        import pretty_midi  # noqa: F401
    except ImportError:
        return False, "pretty_midi غير مثبت (pip install pretty_midi)"
    return True, ""


@dataclass
class Run:
    kind: str
    music: str
    start: float
    end: float
    theme: bool
    song: bool


@dataclass
class MusicTrack:
    path: Path
    bpm: float
    key: int
    sung_notes: list[tuple[float, float]] = field(default_factory=list)  # (بداية، نهاية) مطلقة لنوتات اللحن الغنائي
    runs: list[Run] = field(default_factory=list)


def shot_times(ep: dict) -> list[tuple[str, dict, float, float]]:
    """(نوع المقطع، اللقطة، البداية، النهاية) بنفس تقريب المحرك (إطار 1/30 وحد أدنى 4ث)."""
    out, t = [], 0.0
    for kind, _, shot in iter_shots(ep):
        d = round(max(float(shot["seconds"]), 4) * FPS) / FPS
        out.append((kind, shot, t, t + d))
        t += d
    return out


def plan_runs(ep: dict) -> list[Run]:
    runs: list[Run] = []
    prev_kind = None
    for kind, shot, a, b in shot_times(ep):
        spec = T.SEGMENTS[kind]
        music = spec.music if spec.song else shot.get("music", spec.music)
        if runs and runs[-1].kind == kind and runs[-1].music == music:
            runs[-1].end = b
        else:
            runs.append(Run(kind, music, a, b, theme=spec.theme and kind != prev_kind, song=spec.song))
        prev_kind = kind
    return runs


# ---------- التأليف

def _triad(mode: list[int], deg: int, root: int) -> list[int]:
    return [root + mode[(deg + k) % 7] + 12 * ((deg + k) // 7) for k in (0, 2, 4)]


RHYTHMS = ([1, 1, 2], [1, 1, 1, 1], [.5, .5, 1, 2], [2, 1, 1], [1, .5, .5, 2], [1, 1, 1, .5, .5])


def _phrase(rng: np.random.Generator, root: int, prog: list[int], mode: list[int], end_deg: int) -> list[tuple[float, float, int]]:
    """جملة من 4 موازير: (بداية بالنبضات، طول، نغمة). الموازير 1 و3 متطابقة ليسهل حفظها."""
    pool = sorted(root + o * 12 + p for o in (0, 1) for p in PENTA) + [root + 24]
    motif_r = RHYTHMS[int(rng.integers(len(RHYTHMS)))]
    notes: list[tuple[float, float, int]] = []
    idx = int(rng.integers(2, 6))
    first_bar: list[tuple[float, int]] = []
    for bar in range(4):
        chord = _triad(mode, prog[bar % len(prog)], root)
        if bar == 2:
            for b, n in first_bar:
                notes.append((bar * 4 + b[0], b[1], n))
            continue
        rhythm = motif_r if bar == 0 else (RHYTHMS[int(rng.integers(len(RHYTHMS)))] if bar == 1 else [1, 1, 2])
        at = 0.0
        for j, ln in enumerate(rhythm):
            if bar == 3 and j == len(rhythm) - 1:
                target = root + mode[end_deg % 7] + (12 if end_deg >= 7 else 0)
                n = min(pool, key=lambda p: abs(p - target))
            else:
                idx = int(np.clip(idx + rng.choice([-2, -1, -1, 1, 1, 2, 0]), 0, len(pool) - 1))
                if j == 0:  # أول نوتة في المازورة من نغمات التآلف
                    idx = min(range(len(pool)), key=lambda k: ((pool[k] - root) % 12 not in [(c - root) % 12 for c in chord], abs(k - idx)))
                n = pool[idx]
            notes.append((bar * 4 + at, ln, n))
            if bar == 0:
                first_bar.append(((at, ln), n))
            at += ln
    return notes


@dataclass
class Song:
    root: int
    bpm: float
    verse: list[tuple[float, float, int]]
    chorus: list[tuple[float, float, int]]


def compose_song(ep: dict) -> Song:
    seed = int(hashlib.sha1(str(ep.get("id", "ep")).encode()).hexdigest()[:8], 16)
    rng = np.random.default_rng(seed)
    root = KEYS[seed % len(KEYS)]
    bpm = float(ep.get("song", {}).get("bpm", 108) or 108)
    chorus = _phrase(rng, root, [0, 4, 5, 3], MAJOR, end_deg=0)   # اللازمة تنتهي على القرار
    verse = _phrase(rng, root, [0, 3, 0, 4], MAJOR, end_deg=4)    # المقطع ينتهي معلّقاً على الخامسة
    return Song(root, max(60.0, min(180.0, bpm)), verse, chorus)


def _song_sections(bars: int, kind: str) -> list[str]:
    """ترتيب الأغنية: song_a مقطع + لازمة، song_b كاملة باللازمة 3 مرات على الأقل."""
    plan = ["intro"] * (2 if bars >= 12 else 1)
    order = ["V", "C", "V", "C", "C", "C", "V", "C"] if kind == "song_b" else ["V", "C", "V", "C", "C"]
    for s in order:
        if sum(4 if x in "VC" else 1 for x in plan) + 4 <= bars:
            plan.append(s)
    while sum(4 if x in "VC" else 1 for x in plan) < bars:
        plan.append("end")
    return plan


class _Midi:
    def __init__(self, bpm: float, rng: np.random.Generator):
        import pretty_midi
        self.pm = pretty_midi.PrettyMIDI(initial_tempo=bpm)
        self.pmod = pretty_midi
        self.ins: dict[tuple[int, bool], object] = {}
        self.rng = rng

    def inst(self, program: int, drum: bool = False):
        key = (program, drum)
        if key not in self.ins:
            self.ins[key] = self.pmod.Instrument(program=program, is_drum=drum)
            self.pm.instruments.append(self.ins[key])
        return self.ins[key]

    def note(self, program: int, pitch: int, start: float, end: float, vel: int, drum: bool = False, human: bool = True):
        if end <= start:
            return
        if human:
            start = max(0.0, start + float(self.rng.normal(0, .006)))
            vel = int(np.clip(vel + self.rng.integers(-7, 8), 1, 127))
        self.inst(program, drum).notes.append(self.pmod.Note(velocity=vel, pitch=int(pitch), start=start, end=end))


def _accomp(m: _Midi, st: dict, root: int, t0: float, bars: int, beat: float, vel: float = 1.0, pattern: str | None = None):
    mode, prog = st["mode"], st["prog"]
    pattern = pattern or st["pattern"]
    for bar in range(bars):
        chord = _triad(mode, prog[bar % len(prog)], root - 12)
        b0 = t0 + bar * 4 * beat
        m.note(ACBASS, chord[0] - 12, b0, b0 + 1.8 * beat, int(78 * vel))
        m.note(ACBASS, chord[0] - 12 + 7, b0 + 2 * beat, b0 + 3.8 * beat, int(68 * vel))
        if pattern == "strum":
            for k in range(4):
                for j, p in enumerate(chord + [chord[0] + 12]):
                    m.note(st["comp"], p, b0 + k * beat + j * .014, b0 + (k + .9) * beat, int((70 if k % 2 == 0 else 56) * vel))
        elif pattern == "arp":
            seq = chord + [chord[0] + 12, chord[2] + 12, chord[0] + 12, chord[2], chord[1]]
            for k, p in enumerate(seq):
                m.note(st["comp"], p, b0 + k * beat / 2, b0 + (k + 1.6) * beat / 2, int(58 * vel))
        elif pattern == "pizz":
            for k, p in enumerate([chord[0], chord[2], chord[1], chord[2]]):
                m.note(st["comp"], p + 12, b0 + k * beat, b0 + (k + .5) * beat, int(64 * vel))
        else:  # pad
            for p in chord:
                m.note(st["comp"], p + 12, b0, b0 + 4 * beat - .05, int(54 * vel), human=False)


def _drums(m: _Midi, style: str | None, t0: float, bars: int, beat: float, vel: float = 1.0):
    if not style:
        return
    for bar in range(bars):
        b0 = t0 + bar * 4 * beat
        for k in range(8):
            at = b0 + k * beat / 2
            m.note(0, 42, at, at + .05, int((52 if k % 2 else 64) * vel), drum=True)
        for k in range(4):
            at = b0 + k * beat
            if k in (0, 2) and (style == "full" or k == 0):
                m.note(0, 36, at, at + .1, int(88 * vel), drum=True)
            if k in (1, 3):
                m.note(0, 38 if style == "full" else 39, at, at + .1, int((74 if style == "full" else 62) * vel), drum=True)
        if style == "full":
            m.note(0, 54, b0 + 3.5 * beat, b0 + 3.6 * beat, int(50 * vel), drum=True)


def _theme(m: _Midi, root: int, t0: float, beat: float) -> float:
    at = t0
    for deg, nb in THEME:
        p = root + 12 + PENTA[deg]
        m.note(GLOCK, p, at, at + nb * beat * .95, 92)
        m.note(MARIMBA, p - 12, at, at + nb * beat * .9, 60)
        at += nb * beat
    return at - t0


def _background(m: _Midi, st: dict, root: int, start: float, end: float, theme: bool, rng: np.random.Generator):
    beat = 60.0 / st["bpm"]
    bars = max(1, int(np.ceil((end - start) / (4 * beat))))
    _accomp(m, st, root, start, bars, beat, vel=.85)
    _drums(m, st["drums"], start, bars, beat, vel=.7)
    quiet_until = start + (_theme(m, root, start + .15, beat) if theme else 0)
    pool = sorted(root + 12 + o * 12 + p for o in (0, 1) for p in PENTA)
    idx = len(pool) // 2
    for bar in range(0, bars, 2):
        b0 = start + bar * 4 * beat
        if b0 < quiet_until or rng.random() > st["dens"]:
            continue
        at = 0.0
        for ln in RHYTHMS[int(rng.integers(len(RHYTHMS)))]:
            idx = int(np.clip(idx + rng.choice([-1, -1, 1, 1, 2, -2]), 0, len(pool) - 1))
            m.note(st["lead"], pool[idx], b0 + at * beat, b0 + (at + ln * .92) * beat, 66)
            at += ln


def _song(m: _Midi, song: Song, kind: str, start: float, end: float) -> list[tuple[float, float]]:
    beat = 60.0 / song.bpm
    bars = max(1, int((end - start) / (4 * beat)))
    st = dict(STYLES["party"], bpm=song.bpm)
    sung: list[tuple[float, float]] = []
    t = start
    for sec in _song_sections(bars, kind):
        n_bars = 4 if sec in "VC" else 1
        _accomp(m, st, song.root, t, n_bars, beat, vel=.9 if sec != "end" else .6)
        _drums(m, "full" if sec == "C" else "light", t, n_bars, beat, vel=.8 if sec != "end" else .5)
        if sec in "VC":
            for b, ln, p in (song.chorus if sec == "C" else song.verse):
                a, e = t + b * beat, t + (b + ln * .95) * beat
                m.note(VOICE_OOHS, p, a, e, 92)           # «الغناء»: أصوات بشرية بلا كلمات
                m.note(GLOCK, p + 12, a, a + .4, 58)       # جرس خفيف يحدد النوتة
                sung.append((round(a, 3), round(e, 3)))
        elif sec == "end":
            for p in _triad(MAJOR, 0, song.root):
                m.note(STRINGS, p, t, t + 4 * beat, 50, human=False)
        t += n_bars * 4 * beat
    return sung


# ---------- التحويل إلى صوت

def _fluid(mid: Path, wav: Path, sf2: str) -> np.ndarray:
    subprocess.run(["fluidsynth", "-ni", "-q", "-g", "0.6", "-r", str(SR), "-F", str(wav), "-T", "wav", sf2, str(mid)],
                   check=True, capture_output=True)
    return read_wav(wav)


def _render_midi(m: _Midi, out: Path, sf2: str) -> np.ndarray:
    """آلات الأوركسترا الحقيقية (orchestra: sfizz + عيّنات CC0) إن ثُبّتت، وإلا SoundFont كله."""
    from . import orchestra
    if orchestra.available()[0]:
        return orchestra.render(m.pm, sf2)
    with tempfile.TemporaryDirectory() as tmp:
        mid = Path(tmp) / "m.mid"
        m.pm.write(str(mid))
        return _fluid(mid, Path(tmp) / "m.wav", sf2)


def read_wav(path: Path) -> np.ndarray:
    """WAV ← مصفوفة (n، 2) قيمها بين -1 و1، مع إعادة عيّنة إلى SR إن لزم."""
    with wave.open(str(path), "rb") as w:
        ch, sw, sr, n = w.getnchannels(), w.getsampwidth(), w.getframerate(), w.getnframes()
        raw = w.readframes(n)
    a = np.frombuffer(raw, dtype={2: "<i2", 4: "<i4"}[sw]).astype(np.float64) / (2 ** (8 * sw - 1))
    a = a.reshape(-1, ch)
    if ch == 1:
        a = np.repeat(a, 2, axis=1)
    if sr != SR:
        x = np.arange(len(a)) / sr
        xi = np.arange(int(len(a) * SR / sr)) / SR
        a = np.stack([np.interp(xi, x, a[:, k]) for k in range(2)], 1)
    return a


def write_wav(path: Path, a: np.ndarray) -> None:
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(a, -1, 1) * 32767).astype("<i2").tobytes())


def build(ep: dict, out: Path, log=print) -> MusicTrack:
    """يؤلف ويعزف موسيقى الحلقة كلها في ملف WAV بطول الحلقة."""
    ok, why = available()
    if not ok:
        raise RuntimeError(why)
    sf2 = soundfont()
    song = compose_song(ep)
    runs = plan_runs(ep)
    total = runs[-1].end
    mix = np.zeros((int((total + 1) * SR), 2))
    sung: list[tuple[float, float]] = []
    for k, run in enumerate(runs):
        rng = np.random.default_rng(1000 + k)
        st = dict(STYLES.get(run.music, STYLES["happy"]))
        st["bpm"] = st["bpm"] or song.bpm
        m = _Midi(song.bpm if run.song else st["bpm"], rng)
        length = run.end - run.start
        if run.song:
            sung += [(a + run.start, e + run.start) for a, e in _song(m, song, run.kind, 0.0, length)]
        else:
            _background(m, st, song.root, 0.0, length, run.theme, rng)
        audio = _render_midi(m, out, sf2)
        # نهاية ناعمة عند حدود المقطع، مع ذيل قصير يتداخل مع ما بعده
        n_keep = min(len(audio), int((length + .6) * SR))
        audio = audio[:n_keep].copy()
        fi = min(int(.08 * SR), len(audio))
        audio[:fi] *= np.linspace(0, 1, fi)[:, None]
        fo_start = int(max(0, length - .5) * SR)
        if fo_start < len(audio):
            audio[fo_start:] *= np.linspace(1, 0, len(audio) - fo_start)[:, None]
        a0 = int(run.start * SR)
        n = min(len(audio), len(mix) - a0)
        mix[a0:a0 + n] += audio[:n]
        log(f"  موسيقى {run.kind} ({run.music}) {run.start:.1f}–{run.end:.1f}ث")
    from . import orchestra
    mix = orchestra.hall(mix, SR)  # صدى قاعة Dragonfly إن بُني
    mix = mix[: int(total * SR)]
    pk = np.abs(mix).max() or 1.0
    mix *= .89 / pk
    write_wav(out, mix)
    return MusicTrack(out, song.bpm, song.root, sung, runs)
