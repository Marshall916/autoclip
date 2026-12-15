"""آلات أوركسترا حقيقية للموسيقى: عيّنات مسجّلة بدل SoundFont، وصدى قاعة احترافي.

مستورد من المصادر المفتوحة (كلها تُنزَّل وتُبنى مرة واحدة بـ `kids_studio install-orchestra`):
- sfizz (sfztools، BSD-2): مشغّل عيّنات SFZ؛ نستعمل أداته `sfizz_render` لتحويل MIDI إلى WAV دون واجهة.
- VSCO-2-CE (Sam Gossner، CC0): وتريات (كمان، فيولا، تشيلو)، نقر الكمان والكونترباص، والهورن.
- VCSL (Sam Gossner، CC0): جلوكنشبيل، وإكسيليفون، وماريمبا، وفيبرافون، وهارب، وفلوت ريكوردر،
  وتصفيق، وشخشيخة، ودف.
- Dragonfly Reverb (Michael Willis، GPL-3.0): صدى غرفة وقاعة، يُبنى ملحق VST3 بلا واجهة ويحمّله pedalboard.

المستودعان لا يتضمنان ملفات SFZ، فنولّدها من أسماء العيّنات:
- النوتة من الاسم (VSCO وأغلب VCSL تسمّي الدو الأوسط C3، وهذا ما تأكدنا منه بقياس طبقة الصوت، فنضيف أوكتافاً)؛
- طبقات القوة (pp/mf/ff، soft/med/loud، v1/v2…) تُرتَّب بقياس علو كل طبقة لا بتخمين معناها؛
- التكرارات (rr1، _01…) تتناوب عشوائياً فلا تتكرر النغمة نفسها حرفياً؛
- بداية كل عيّنة تُقصّ من الصمت قبلها (offset) حتى لا يتأخر الإيقاع، ودوزانها يُقاس ويُصحَّح (tune)؛
- علو كل آلة يُعايَر مقابل آلة General MIDI التي تحل محلها، فيبقى توازن المزج كما كتبه music.py.

ما لا مقابل له هنا (الجيتار، والأوبوا، والأصوات البشرية، والطبل والسنير) يبقى على FluidSynth، ويُجمع الاثنان.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import tempfile
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

from .voice import CACHE

SRC = CACHE / "src"
SFZ_DIR = CACHE / "sfz"
SFIZZ = ("https://github.com/sfztools/sfizz.git", "abb54b14410a760375cd9c8c2f9d9cced3a67b80")
DRAGONFLY = ("https://github.com/michaelwillis/dragonfly-reverb.git", "faf0322e8d3d44cdf998e19a037aacba25231dcc")
LIBS = {
    "VSCO-2-CE": ("https://github.com/sgossner/VSCO-2-CE.git", "440300901dfe9275fd84e0b7763af1f8443ae62e"),
    "VCSL": ("https://github.com/sgossner/VCSL.git", "c1ea7bcc3c7309650ab0da9d15c9cd1fbc4a4c7e"),
}


@dataclass
class Part:
    lib: str
    dir: str
    lo: int = 0          # مدى النوتات الذي يغطيه هذا الجزء (لتقسيم الوتريات بين تشيلو وفيولا وكمان)
    hi: int = 127
    include: str = ""    # تعبير منتظم يجب أن يطابق اسم الملف
    offset: int = 12     # تصحيح تسمية الأوكتاف (C3 = الدو الأوسط)


@dataclass
class Inst:
    name: str
    parts: list[Part]
    struck: bool = True       # آلة نقر/طرق: ترنّ حتى نهايتها؛ وإلا تُطلق بلطف عند نهاية النوتة
    release: float = .25
    programs: tuple[int, ...] = ()
    shift: int = 0            # نقل النوتات المعزوفة (أوكتافات) لتبقى في مدى الآلة الحقيقي


VCSL_ID = "Idiophones/Struck Idiophones/"
INSTRUMENTS = [
    # الجلوكنشبيل يُسمّى بالنوتة المكتوبة ويصدر أعلى بأوكتافين (تأكدنا بالقياس)، فنعزفه أوكتافاً أعلى ليبقى في مداه
    Inst("glockenspiel", [Part("VCSL", VCSL_ID + "Glockenspiel", offset=36)], programs=(9, 10), shift=12),  # و«صندوق الموسيقى» للتهويدة
    Inst("vibraphone", [Part("VCSL", VCSL_ID + "Vibraphone/Soft Mallets")], struck=False, release=1.2, programs=(8,)),  # سيليستا ← فيبرافون
    Inst("xylophone", [Part("VCSL", VCSL_ID + "Xylophone/Medium Mallets")], programs=(13,)),
    Inst("marimba", [Part("VCSL", VCSL_ID + "Marimba")], programs=(12,)),
    Inst("harp", [Part("VCSL", "Chordophones/Composite Chordophones/Concert Harp", include=r"_(f|mf)1\.wav$", offset=0)],
         programs=(46,)),
    Inst("recorder", [Part("VCSL", "Aerophones/Edge-blown Aerophones/Baroque Alto Recorder/Sustain")],
         struck=False, release=.12, programs=(73,)),                                                        # فلوت ← ريكوردر
    Inst("strings", [Part("VSCO-2-CE", "Strings/Cello Section/susvib", hi=55),
                     Part("VSCO-2-CE", "Strings/Viola Section/susvib", lo=56, hi=64),
                     Part("VSCO-2-CE", "Strings/Violin Section/susVib", lo=65)],
         struck=False, release=.35, programs=(48, 49)),
    Inst("pizzicato", [Part("VSCO-2-CE", "Strings/Violin Section/Pizz")], programs=(45,)),
    Inst("contrabass", [Part("VSCO-2-CE", "Strings/Solo Contrabass/Pizz")], programs=(32,)),                   # باص ← كونترباص بالنقر
    Inst("horn", [Part("VSCO-2-CE", "Brass/F Horn/sus")], struck=False, release=.3, programs=(60,)),
]
# طبول ألطف لأغاني الأطفال: تصفيق وشخشيخة ودف حقيقية؛ الطبل الكبير والسنير يبقيان من General MIDI
DRUMS = {
    39: Part("VCSL", VCSL_ID + "Claps", include=r"^Clap_rr"),
    42: Part("VCSL", VCSL_ID + "Shaker, Small", include=r"ShakerDouble_(Down|Up)"),
    54: Part("VCSL", VCSL_ID + "Tambourine 1", include=r"_Hit_"),
}
BY_PROGRAM = {p: i for i in INSTRUMENTS for p in i.programs}

NOTE = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
NOTE_RE = re.compile(r"(?:^|[_\s-])([A-G])(#|b)?(-?\d)(?=[_.\s-]|$)")
LAYER_RE = re.compile(r"_(ppp|pp|p|mp|mf|ff|f|soft|med|medium|loud|v\d|vl\d)(?=[_.\d]|$)", re.I)
SR_OUT = 44100


# ---------- أماكن الأدوات

def sfizz_render() -> Path | None:
    for p in (os.environ.get("KIDS_STUDIO_SFIZZ"), SRC / "sfizz" / "build" / "library" / "bin" / "sfizz_render",
              shutil.which("sfizz_render")):
        if p and Path(p).is_file():
            return Path(p)
    return None


def reverb_plugin(kind: str = "Hall") -> Path | None:
    p = SRC / "dragonfly-reverb" / "bin" / f"Dragonfly{kind}Reverb.vst3"
    return p if p.is_dir() else None


def manifest() -> dict:
    f = SFZ_DIR / "manifest.json"
    return json.loads(f.read_text()) if f.is_file() else {}


def available() -> tuple[bool, str]:
    if os.environ.get("KIDS_STUDIO_ORCHESTRA") == "0":
        return False, "معطّل (KIDS_STUDIO_ORCHESTRA=0)"
    if not sfizz_render():
        return False, "sfizz_render غير مبني (kids_studio install-orchestra)"
    m = manifest()
    if not m.get("instruments"):
        return False, "ملفات SFZ غير مولّدة (kids_studio install-orchestra)"
    return True, ""


# ---------- التنزيل والبناء

def _git(*a, cwd=None):
    subprocess.run(["git", *a], check=True, capture_output=True, cwd=cwd)


def _clone(url: str, commit: str, dest: Path, sparse: list[str] | None = None) -> None:
    if not (dest / ".git").is_dir():
        args = ["clone", "-q", "--no-checkout"] + (["--filter=blob:none"] if sparse else []) + [url, str(dest)]
        _git(*args)
    if sparse:
        _git("sparse-checkout", "init", "--no-cone", cwd=dest)
        _git("sparse-checkout", "set", "--no-cone", "/LICENSE", "/README.md", *[f"/{d}/" for d in sparse], cwd=dest)
    _git("checkout", "-q", commit, cwd=dest)


def install(log=print) -> None:
    """ينزّل ويبني كل شيء (مرة واحدة، نحو 1GB من العيّنات): sfizz، والعيّنات المطلوبة فقط، وDragonfly، وملفات SFZ."""
    SRC.mkdir(parents=True, exist_ok=True)
    if not sfizz_render():
        log("بناء sfizz…")
        dest = SRC / "sfizz"
        _clone(*SFIZZ, dest)
        _git("submodule", "update", "--init", "--recursive", "--depth", "1", cwd=dest)
        subprocess.run(["cmake", "-S", str(dest), "-B", str(dest / "build"), "-DCMAKE_BUILD_TYPE=Release", "-DSFIZZ_JACK=OFF",
                        "-DSFIZZ_RENDER=ON", "-DSFIZZ_SHARED=OFF", "-DSFIZZ_TESTS=OFF", "-DSFIZZ_DEMOS=OFF",
                        "-DSFIZZ_DEVTOOLS=OFF", "-DSFIZZ_BENCHMARKS=OFF"], check=True, capture_output=True)
        subprocess.run(["cmake", "--build", str(dest / "build"), "-j", str(os.cpu_count() or 2), "--target", "sfizz_render"],
                       check=True, capture_output=True)
    dirs: dict[str, set[str]] = defaultdict(set)
    for part in [p for i in INSTRUMENTS for p in i.parts] + list(DRUMS.values()):
        dirs[part.lib].add(part.dir)
    for lib, (url, commit) in LIBS.items():
        log(f"تنزيل عيّنات {lib} (المجلدات المطلوبة فقط)…")
        _clone(url, commit, SRC / lib, sorted(dirs[lib]))
    if not reverb_plugin():
        log("بناء Dragonfly Reverb (بلا واجهة)…")
        dest = SRC / "dragonfly-reverb"
        _clone(*DRAGONFLY, dest)
        _git("submodule", "update", "--init", "--recursive", "--depth", "1", cwd=dest)
        for kind in ("room", "hall"):
            info = dest / "plugins" / f"dragonfly-{kind}-reverb" / "DistrhoPluginInfo.h"
            info.write_text(re.sub(r"#define DISTRHO_PLUGIN_HAS_UI\s+1", "#define DISTRHO_PLUGIN_HAS_UI 0", info.read_text()))
            subprocess.run(["make", "-j", str(os.cpu_count() or 2), "-C", str(info.parent), "vst3", "FILES_UI="],
                           check=True, capture_output=True)
    build_sfz(log)


# ---------- توليد SFZ

def note_of(name: str) -> int | None:
    m = NOTE_RE.search(name)
    if not m:
        return None
    return 12 * (int(m[3]) + 1) + NOTE[m[1]] + {"#": 1, "b": -1}.get(m[2] or "", 0)


def _decode(path: Path) -> tuple[np.ndarray, int]:
    probe = subprocess.run(["ffprobe", "-v", "quiet", "-select_streams", "a:0", "-show_entries", "stream=sample_rate",
                            "-of", "csv=p=0", str(path)], capture_output=True, text=True).stdout.strip()
    sr = int(probe or 44100)
    raw = subprocess.run(["ffmpeg", "-v", "quiet", "-i", str(path), "-ac", "1", "-f", "f32le", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.float32), sr


def _measure(path: Path, note: int | None = None) -> tuple[int, float, int]:
    """(بداية الصوت بالعيّنات، أعلى قيمة، تصحيح الدوزان بالسنت).

    نقص الصمت قبل الضربة حتى لا يتأخر الإيقاع، ونقيس النغمة الأساسية قرب النوتة المتوقعة:
    بعض الآلات الشعبية (الكاليمبا) ليست مدوزنة على السلم الغربي، فنصحح انحرافها حتى تتناغم مع الباقي.
    """
    x, sr = _decode(path)
    if not len(x):
        return 0, 0.0, 0
    a = np.abs(x)
    pk = float(a.max())
    hit = int(np.argmax(a > pk * .04)) if pk > 0 else 0
    tune = 0
    if note is not None and pk > 0:
        seg = x[hit + int(.02 * sr): hit + int(.02 * sr) + (1 << 15)]
        if len(seg) > 4096:
            S = np.abs(np.fft.rfft(seg * np.hanning(len(seg)), 1 << 17))
            f = np.fft.rfftfreq(1 << 17, 1 / sr)
            f0 = 440 * 2 ** ((note - 69) / 12)
            lo, hi = np.searchsorted(f, [f0 * 2 ** (-.6 / 12), f0 * 2 ** (.6 / 12)])
            if hi > lo and S[lo:hi].max() > .1 * S.max():
                cents = 1200 * np.log2(f[lo + int(np.argmax(S[lo:hi]))] / f0)
                tune = int(np.clip(-round(cents), -50, 50))
    return max(0, hit - int(.002 * sr)), pk, tune


def _regions(part: Part, key: int | None = None) -> list[dict]:
    """مناطق SFZ لجزء من آلة: نوتة، وطبقة قوة، وتكرارات."""
    root = SRC / part.lib / part.dir
    files = sorted(f for f in root.glob("*.wav") if not part.include or re.search(part.include, f.name))
    rows = []
    for f in files:
        n = key if key is not None else note_of(f.stem)
        if n is None:
            continue
        lay = LAYER_RE.search(f.stem)
        sounding = n + (0 if key is not None else part.offset)
        off, pk, tune = _measure(f, None if key is not None else sounding)
        rows.append(dict(file=f, note=sounding, layer=(lay[1].lower() if lay else "-"), offset=off, peak=pk, tune=tune))
    if not rows:
        return []
    # ترتيب الطبقات بعلوها المقاس، ثم تقسيم مدى القوة 1–127 بينها
    loud = defaultdict(list)
    for r in rows:
        loud[r["layer"]].append(r["peak"])
    order = sorted(loud, key=lambda k: np.median(loud[k]))
    edges = np.linspace(0, 127, len(order) + 1).astype(int)
    vel = {k: (int(edges[i]) + 1 if i else 1, int(edges[i + 1])) for i, k in enumerate(order)}
    # مدى كل نوتة: من منتصف المسافة إلى السابقة حتى منتصفها إلى التالية
    notes = sorted({r["note"] for r in rows})
    keyrange = {}
    for i, n in enumerate(notes):
        lo = part.lo if i == 0 else max(part.lo, (notes[i - 1] + n) // 2 + 1)
        hi = part.hi if i == len(notes) - 1 else min(part.hi, (n + notes[i + 1]) // 2)
        keyrange[n] = (lo, hi)
    groups = defaultdict(list)
    for r in rows:
        groups[(r["note"], r["layer"])].append(r)
    # ليست كل الطبقات مسجّلة لكل نوتة: طبقات النوتة الموجودة تغطي مدى القوة كله بلا فجوات صامتة
    have = defaultdict(list)
    for n, lay in groups:
        have[n].append(lay)
    span = {}
    for n, lays in have.items():
        lays.sort(key=order.index)
        for i, lay in enumerate(lays):
            span[(n, lay)] = (1 if i == 0 else vel[lay][0], 127 if i == len(lays) - 1 else vel[lays[i + 1]][0] - 1)
    out = []
    for (n, lay), rr in groups.items():
        lo, hi = keyrange[n] if key is None else (key, key)
        if lo > hi:
            continue
        for j, r in enumerate(rr):
            reg = dict(sample=str(r["file"]), pitch_keycenter=n, lokey=lo, hikey=hi,
                       lovel=span[(n, lay)][0], hivel=span[(n, lay)][1], offset=r["offset"])
            if r["tune"]:
                reg["tune"] = r["tune"]
            if len(rr) > 1:
                reg.update(lorand=round(j / len(rr), 4), hirand=round((j + 1) / len(rr), 4))
            out.append(reg)
    return out


def _write_sfz(path: Path, regions: list[dict], header: dict, volume: float = 0.0) -> None:
    lines = [f"// مولّد آلياً من kids_studio.orchestra — العيّنات CC0", "<control>", "<global>",
             f"volume={volume:.2f}"] + [f"{k}={v}" for k, v in header.items()]
    for r in regions:
        lines.append("<region> " + " ".join(f"{k}={v}" for k, v in r.items() if k != "sample") + f" sample={r['sample']}")
    path.write_text("\n".join(lines) + "\n")


def _header(inst: Inst) -> dict:
    h = {"ampeg_release": inst.release, "amp_veltrack": 50}  # الطبقات المسجّلة تعطي الفرق، فلا نضاعفه
    if inst.struck:
        h["loop_mode"] = "one_shot"
    return h


def build_sfz(log=print) -> dict:
    """يولّد ملف SFZ لكل آلة ولطقم الإيقاع، ويعاير علوها مقابل General MIDI، ويكتب manifest.json."""
    SFZ_DIR.mkdir(parents=True, exist_ok=True)
    man = {"instruments": {}, "drums": None, "drum_keys": sorted(DRUMS)}
    for inst in INSTRUMENTS:
        regs = [r for p in inst.parts for r in _regions(p)]
        if not regs:
            log(f"  تخطٍّ: لا عيّنات لـ{inst.name}")
            continue
        path = SFZ_DIR / f"{inst.name}.sfz"
        _write_sfz(path, regs, _header(inst))
        man["instruments"][inst.name] = {"sfz": str(path), "programs": list(inst.programs), "regions": len(regs),
                                         "shift": inst.shift}
        log(f"  {inst.name}: {len(regs)} منطقة")
    drum_regs = [r for k, p in DRUMS.items() for r in _regions(p, key=k)]
    if drum_regs:
        path = SFZ_DIR / "kit.sfz"
        _write_sfz(path, drum_regs, {"loop_mode": "one_shot", "amp_veltrack": 60})
        man["drums"] = str(path)
    (SFZ_DIR / "manifest.json").write_text(json.dumps(man, ensure_ascii=False, indent=1))
    calibrate(man, log)
    return man


# ---------- المعايرة: نفس العلو الذي كان لآلة General MIDI

def _probe_midi(program: int, notes: list[int], drum: bool = False):
    """ملف MIDI قصير بنوتة كل ثانية (للاختبار)."""
    import pretty_midi
    pm = pretty_midi.PrettyMIDI(initial_tempo=100)
    ins = pretty_midi.Instrument(program=program, is_drum=drum)
    t = .2
    for n in notes:
        ins.notes.append(pretty_midi.Note(velocity=66, pitch=n, start=t, end=t + .8))
        t += 1.0
    pm.instruments.append(ins)
    return pm


def _rms(a: np.ndarray) -> float:
    return float(np.sqrt(np.mean(a ** 2))) if len(a) else 0.0


def _stems() -> dict[str, list]:
    """مقاطع موسيقية نموذجية لكل آلة كما يكتبها music.py فعلاً (كل الأساليب والأغنية)، للمعايرة."""
    import pretty_midi
    from . import music
    song = music.compose_song({"id": "calibrate", "song": {}})
    stems: dict[str, list] = defaultdict(list)
    for name, st in music.STYLES.items():
        st = dict(st, bpm=st["bpm"] or song.bpm)
        rng = np.random.default_rng(7)
        m = music._Midi(st["bpm"], rng)
        if name == "party":
            music._song(m, song, "song_b", 0.0, 24.0)
        else:
            music._background(m, st, song.root, 0.0, 16.0, name == "happy", rng)
        for ins in m.pm.instruments:
            pm = pretty_midi.PrettyMIDI(initial_tempo=st["bpm"])
            pm.instruments.append(ins)
            stems["drum" if ins.is_drum else str(ins.program)].append(pm)
    return stems


def calibrate(man: dict, log=print, rounds: int = 2) -> None:
    """علو كل آلة حقيقية = علو آلة General MIDI التي تحل محلها، مقيساً على مقاطع موسيقية حقيقية من music.py
    (لا نوتة واحدة)، لأن طول النوتات وقوتها وتراكب التآلفات يغيّر العلو المسموع."""
    from . import music
    sf2 = music.soundfont()
    if not sf2 or not shutil.which("fluidsynth"):
        log("  لا FluidSynth: تُترك المعايرة")
        return
    stems = _stems()
    targets = {name: (info["sfz"], [str(p) for p in info["programs"]]) for name, info in man["instruments"].items()}
    if man.get("drums"):
        targets["kit"] = (man["drums"], ["drum"])
    for name, (sfz, keys) in targets.items():
        pms = [pm for k in keys for pm in stems.get(k, [])]
        if not pms:
            continue
        for _ in range(rounds):
            diffs = []
            for pm in pms:
                if name == "kit":  # نقارن نقرات الطقم فقط (الطبل والسنير يبقيان General MIDI)
                    ins = pm.instruments[0]
                    ins.notes = [n for n in ins.notes if n.pitch in man["drum_keys"]]
                    if not ins.notes:
                        continue
                with tempfile.TemporaryDirectory() as tmp:
                    mid = Path(tmp) / "p.mid"
                    pm.write(str(mid))
                    gm = music._fluid(mid, Path(tmp) / "gm.wav", sf2)
                real = render(pm, None)
                if _rms(real) > 0 and _rms(gm) > 0:
                    diffs.append(20 * np.log10(_rms(gm) / _rms(real)))
            if not diffs:
                break
            text = Path(sfz).read_text()
            cur = float(re.search(r"volume=([-\d.]+)", text)[1])
            g = float(np.clip(cur + np.mean(diffs), -30, 30))
            Path(sfz).write_text(re.sub(r"volume=[-\d.]+", f"volume={g:.2f}", text, count=1))
        log(f"  معايرة {name}: {g:+.1f} dB")


# ---------- العزف

def _sfizz(mid: Path, wav: Path, channels: dict[int, str], drums: str | None = None) -> np.ndarray:
    from . import music
    # sfizz_render يطلب --sfz دائماً (للقنوات غير المحددة)، فنعطيه ملفاً صامتاً
    silent = SFZ_DIR / "silent.sfz"
    if not silent.is_file() or "*silence" not in silent.read_text():
        SFZ_DIR.mkdir(parents=True, exist_ok=True)
        silent.write_text("<region> sample=*silence lokey=0 hikey=0 lovel=1 hivel=1\n")
    cmd = [str(sfizz_render()), "--midi", str(mid), "--wav", str(wav), "-s", str(SR_OUT), "--use-eot", "-p", "128",
           "--sfz", str(silent)]
    for ch, sfz in channels.items():
        cmd += ["--channel-sfz", f"{ch + 1}={sfz}"]
    if drums:
        cmd += ["--percussion-sfz", drums]
    if not channels and not drums:
        return np.zeros((0, 2))
    subprocess.run(cmd, check=True, capture_output=True)
    return music.read_wav(wav)


def split(pm) -> tuple[object, object, dict[int, str], str | None]:
    """يقسم ملف pretty_midi إلى قسمين: ما تعزفه العيّنات الحقيقية (مع قناة كل آلة)، وما يبقى لـFluidSynth."""
    import pretty_midi
    man = manifest()
    by_prog = {p: info["sfz"] for info in man.get("instruments", {}).values() for p in info["programs"]}
    shift = {p: info.get("shift", 0) for info in man.get("instruments", {}).values() for p in info["programs"]}
    drum_keys = set(man.get("drum_keys") or []) if man.get("drums") else set()
    tempo = pm.get_tempo_changes()[1]
    bpm = float(tempo[0]) if len(tempo) else 120.0
    real, gm = pretty_midi.PrettyMIDI(initial_tempo=bpm), pretty_midi.PrettyMIDI(initial_tempo=bpm)
    melodic: list[tuple[object, str]] = []
    real_drums = None
    for ins in pm.instruments:
        if ins.is_drum:
            keep = [n for n in ins.notes if n.pitch not in drum_keys]
            moved = [n for n in ins.notes if n.pitch in drum_keys]
            if moved:
                real_drums = pretty_midi.Instrument(program=0, is_drum=True)
                real_drums.notes = moved
            if keep:
                g = pretty_midi.Instrument(program=ins.program, is_drum=True)
                g.notes = keep
                gm.instruments.append(g)
        elif ins.program in by_prog:
            if shift[ins.program]:
                moved = pretty_midi.Instrument(program=ins.program)
                moved.notes = [pretty_midi.Note(n.velocity, min(127, n.pitch + shift[ins.program]), n.start, n.end)
                               for n in ins.notes]
                ins = moved
            melodic.append((ins, by_prog[ins.program]))
        else:
            gm.instruments.append(ins)
    # pretty_midi يعطي الآلة رقم n القناة [0..8، 10..15][n % 15]، والطبول القناة 10 (رقم 9)
    chans = [c for c in range(16) if c != 9]
    channels: dict[int, str] = {}
    for n, (ins, sfz) in enumerate(melodic[:15]):
        real.instruments.append(ins)
        channels[chans[n]] = sfz
    for ins, _ in melodic[15:]:
        gm.instruments.append(ins)
    drums = None
    if real_drums is not None:
        real.instruments.append(real_drums)
        drums = man["drums"]
    return real, gm, channels, drums


def render(pm, sf2: str | None) -> np.ndarray:
    """MIDI ← صوت: العيّنات الحقيقية بـsfizz، والباقي بـFluidSynth، مجموعين."""
    from . import music
    real, gm, channels, drums = split(pm)
    parts = []
    with tempfile.TemporaryDirectory() as tmp:
        if real.instruments:
            mid = Path(tmp) / "real.mid"
            real.write(str(mid))
            parts.append(_sfizz(mid, Path(tmp) / "real.wav", channels, drums))
        if gm.instruments and sf2:
            mid = Path(tmp) / "gm.mid"
            gm.write(str(mid))
            parts.append(music._fluid(mid, Path(tmp) / "gm.wav", sf2))
    n = max((len(p) for p in parts), default=0)
    mix = np.zeros((n, 2))
    for p in parts:
        mix[: len(p)] += p
    return mix


# ---------- الصدى

_HALL = None


def hall(audio: np.ndarray, sr: int, wet: float = .18, decay: float = 1.6) -> np.ndarray:
    """صدى قاعة Dragonfly على الموسيقى (يعطيها عمقاً كأنها في مسرح صغير). يعيد الصوت كما هو إن لم يتوفر."""
    plug = reverb_plugin("Hall")
    if plug is None or not len(audio) or os.environ.get("KIDS_STUDIO_ORCHESTRA") == "0":
        return audio
    try:
        import pedalboard as pb
    except ImportError:
        return audio
    global _HALL
    if _HALL is None:
        _HALL = pb.load_plugin(str(plug))
    p = _HALL
    p.reset()
    p.dry_level, p.early_level, p.late_level = 100.0, wet * 50, wet * 100
    p.decay_s, p.size_m, p.predelay_ms = decay, 22.0, 12.0
    p.low_cut_hz, p.high_cut_hz = 120.0, 9000.0
    out = p(audio.T.astype(np.float32), sr).T
    return out.astype(np.float64)


@dataclass
class Status:
    ok: bool
    why: str = ""
    instruments: list[str] = field(default_factory=list)
    reverb: bool = False


def status() -> Status:
    ok, why = available()
    return Status(ok, why, sorted(manifest().get("instruments", {})), reverb_plugin() is not None)
