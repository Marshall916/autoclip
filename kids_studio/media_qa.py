"""فحص الفيديو النهائي وإصلاح العلو (KIDS_TOOL_DESIGN.md §8). يعتمد على ffmpeg/ffprobe فقط.

- المدة:    ffprobe
- القطع:    فرق السطوع في معظم خلايا الصورة بين الإطارات المتتالية ← دفقات قصيرة (قطع حاد أو انتقال ناعم) ← طول اللقطات
- الوميض:   متوسط سطوع كل إطار (signalstats) ← تغيّرات متعاكسة كبيرة في نافذة ثانية واحدة
            (تقريب لمعيار WCAG 2.3.1: لا أكثر من 3 ومضات في الثانية)
- العلو:    loudnorm (EBU R128) ← LUFS والذروة الحقيقية، والإصلاح بمرورين نحو ‎-14 LUFS
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
from pathlib import Path
from statistics import mean

from . import template as T
from .script_qa import Report

CUT_LEVEL = 8.0      # فرق سطوع (0–255) بين إطارين متتاليين يُعد تغيراً كبيراً
CUT_MAX_LEN = 1.2    # أطول انتقال ناعم يُعد قطعاً (ث)
FLASH_DELTA = 25.0   # تغير في متوسط السطوع (0–255) يُعد نصف ومضة


def _run(args: list[str]) -> subprocess.CompletedProcess:
    return subprocess.run(args, capture_output=True, text=True, check=False)


def duration(path: str | Path) -> float:
    p = _run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nk=1:nw=1", str(path)])
    return float(p.stdout.strip())


def has_audio(path: str | Path) -> bool:
    p = _run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index", "-of", "csv=p=0", str(path)])
    return bool(p.stdout.strip())


def frame_diffs(path: str | Path, cells: tuple[int, int] = (32, 18), share: float = 0.6) -> tuple[list[float], float]:
    """تغيّر الصورة بين كل إطارين متتاليين (0–255): الفرق الذي تتجاوزه نسبة share من خلايا شبكة صغيرة.
    القطع والتلاشي يغيّران الصورة كلها، أما حركة الشخصيات (قفز جماعي مثلاً) فتغيّر جزءاً منها فقط،
    فلا تُحسب قطعاً كما كان يحدث مع متوسط الفرق على الإطار كله."""
    import numpy as np
    w, h = cells
    p = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(path), "-an", "-vf", f"scale={w}:{h}:flags=area,format=gray",
                        "-f", "rawvideo", "-"], capture_output=True, check=False)
    fr = np.frombuffer(p.stdout, dtype=np.uint8)
    fr = fr[: len(fr) // (w * h) * (w * h)].reshape(-1, w * h).astype(np.int16)
    d = np.abs(np.diff(fr, axis=0))
    ds = np.quantile(d, 1 - share, axis=1).tolist() if len(d) else []
    fps_m = re.search(r"([0-9.]+) fps", p.stderr.decode("utf-8", "replace"))
    return [float(v) for v in ds], float(fps_m.group(1)) if fps_m else 30.0


def cuts_from_diffs(ds: list[float], fps: float, level: float = CUT_LEVEL, max_len: float = CUT_MAX_LEN) -> list[float]:
    """القطع = دفقة قصيرة من التغير الكبير: إطار واحد (قطع حاد) أو أقل من max_len ث (انتقال ناعم).
    الحركة المستمرة (مشي، تحريك كاميرا) تطول أكثر فلا تُعد قطعاً."""
    cuts, i, n = [], 0, len(ds)
    while i < n:
        if ds[i] < level:
            i += 1
            continue
        j = i
        while j < n and (ds[j] >= level or (j + 2 < n and ds[j + 1] >= level)):
            j += 1
        if (j - i) <= max_len * fps:
            cuts.append(round((i + 1) / fps, 3))  # tblend يبدأ من الإطار الثاني
        i = j
    return cuts


DIALOGUE_MIN_LU = 10.0
SCENEDETECT_THRESHOLD = 15.0   # قيس على ep006: 25 من 28 قطعاً بلا قطع زائف (الافتراضي 27 يرى 14 فقط)


def scene_cuts(path: str | Path) -> list[float]:
    """القطعات بـPySceneDetect (BSD-3، جولة الأدوات ٣) إن كان مثبتاً، وإلا بفروق الإطارات في ffmpeg.
    لماذا: في الشورتس العمودي تبقى الخلفية نفسها بين اللقطات، فيفوت كاشف ffmpeg نصف القطعات (15 من 28 في ep006)،
    وContentDetector يقيس تغيّر اللون والحواف في الإطار كله."""
    try:
        from scenedetect import ContentDetector, detect
    except ImportError:
        return _ffmpeg_cuts(path)
    scenes = detect(str(path), ContentDetector(threshold=SCENEDETECT_THRESHOLD))
    return [round(s[0].seconds, 3) for s in scenes[1:]]


def _ffmpeg_cuts(path: str | Path) -> list[float]:
    ds, fps = frame_diffs(path)
    return cuts_from_diffs(ds, fps)


def luma_series(path: str | Path) -> tuple[list[float], float]:
    """متوسط السطوع لكل إطار، ومعدل الإطارات."""
    p = _run(["ffmpeg", "-hide_banner", "-i", str(path), "-an", "-vf",
              "scale=160:-2,signalstats,metadata=print:key=lavfi.signalstats.YAVG:file=-", "-f", "null", "-"])
    ys = [float(v) for v in re.findall(r"lavfi\.signalstats\.YAVG=([0-9.]+)", p.stdout)]
    fps_m = re.search(r"([0-9.]+) fps", p.stderr)
    return ys, float(fps_m.group(1)) if fps_m else 30.0


def max_flashes_per_second(ys: list[float], fps: float, delta: float = FLASH_DELTA) -> int:
    """أقصى عدد ومضات في أي نافذة ثانية. الومضة = تغيّران متعاكسان كبيران."""
    events = []  # (index, sign)
    for i in range(1, len(ys)):
        d = ys[i] - ys[i - 1]
        if abs(d) >= delta:
            events.append((i, 1 if d > 0 else -1))
    flashes = []
    for (i1, s1), (i2, s2) in zip(events, events[1:]):
        if s1 != s2 and (i2 - i1) <= fps:
            flashes.append(i2)
    win, best, j = int(round(fps)), 0, 0
    for k in range(len(flashes)):
        while flashes[k] - flashes[j] >= win:
            j += 1
        best = max(best, k - j + 1)
    return best


def loudness(path: str | Path) -> dict:
    p = _run(["ffmpeg", "-hide_banner", "-i", str(path), "-vn", "-af",
              f"loudnorm=I={T.LOUDNESS_TARGET}:TP={T.TRUE_PEAK_MAX - 0.5}:LRA=11:print_format=json", "-f", "null", "-"])
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", p.stderr, re.S)
    if not m:
        raise RuntimeError("تعذر قياس العلو: " + p.stderr[-400:])
    return json.loads(m.group(0))


# مقطع أقصر من هذا انتقالٌ لا لقطة. درس ep008: انتقال «الصفحة» (TWIN.page 0.5ث قبل القطع وبعده) يغطي الإطار
# بلون فاتح؛ في مشهد ليلي يراه الكاشف قطعين بينهما «لقطة» 0.53ث. أقصر لقطة حقيقية عندنا 4ث، فالحد 2×0.5 آمن.
TRANSITION = 1.0
EDIT_SLACK = 0.75
LIMITER = "alimiter=limit=0.71:level=false:asc=1"   # ‎-3 dBFS


def fix_loudness(src: str | Path, dst: str | Path) -> dict:
    """إصلاح بمرورين: يضبط العلو على ‎-14 LUFS والذروة ≤ ‎-1.5 dBTP، والفيديو ينسخ كما هو."""
    m = loudness(src)
    tp = T.TRUE_PEAK_MAX - 0.5
    af = (f"loudnorm=I={T.LOUDNESS_TARGET}:TP={tp}:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}"
          f":measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    p = _run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-c:v", "copy", "-af", af,
              "-ar", "48000", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(dst)])
    if p.returncode != 0:
        raise RuntimeError("فشل إصلاح العلو: " + p.stderr[-400:])
    out = loudness(dst)
    if float(out["input_tp"]) > T.TRUE_PEAK_MAX:
        # الوضع الخطي لا يحدّ الذروات (ضربات الموسيقى): نعيد بالوضع الديناميكي بمحدِّد الذروة الحقيقية
        p = _run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-c:v", "copy", "-af",
                  f"loudnorm=I={T.LOUDNESS_TARGET}:TP={tp - 0.5}:LRA=11", "-ar", "48000",
                  "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(dst)])
        if p.returncode != 0:
            raise RuntimeError("فشل إصلاح العلو: " + p.stderr[-400:])
        out = loudness(dst)
    if float(out["input_tp"]) > T.TRUE_PEAK_MAX:
        # درس ep006: ترميز AAC يرفع الذروات بين العينات فوق ما ضبطه loudnorm (0.05+ dBTP).
        # محدِّد بعده عند ‎-3 dBFS يترك هامشاً لذلك (‎-2.5 dBTP) ولا يغيّر العلو إلا ‎0.25 LU
        p = _run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-c:v", "copy", "-af",
                  f"loudnorm=I={T.LOUDNESS_TARGET}:TP={tp - 0.5}:LRA=11,{LIMITER},aresample=48000",
                  "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(dst)])
        if p.returncode != 0:
            raise RuntimeError("فشل إصلاح العلو: " + p.stderr[-400:])
        out = loudness(dst)
    return out


def frame_size(path: str | Path) -> tuple[int, int]:
    p = _run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", str(path)])
    w, h = (int(v) for v in p.stdout.strip().split(",")[:2])
    return w, h


def check(path: str | Path, target_seconds: float = T.TARGET_SECONDS, age_band: str = "2-5",
          photosensitivity: bool = True, fmt: str | None = None, dialogue: dict | None = None,
          edits: list[float] | None = None) -> Report:
    if not shutil.which("ffmpeg"):
        raise RuntimeError("ffmpeg غير مثبت")
    r = Report()
    pace = T.PACING[age_band]
    dur = duration(path)
    r.metrics["duration"] = round(dur, 2)
    if abs(dur - target_seconds) > T.TOTAL_TOLERANCE:
        r.fail("duration", f"مدة الفيديو {dur:.1f}ث والمطلوب {target_seconds:g}ث ±{T.TOTAL_TOLERANCE:g}")
    if fmt:
        F = T.fmt(fmt)
        size = frame_size(path)
        r.metrics["size"] = f"{size[0]}x{size[1]}"
        if size != F.size:
            r.fail("size", f"مقاس الفيديو {size[0]}×{size[1]} والمطلوب {F.size[0]}×{F.size[1]} ({F.name})")
        if F.max_seconds and dur > F.max_seconds:
            r.fail("platform", f"مدة {dur:.1f}ث تتجاوز حد يوتيوب شورتس {F.max_seconds:g}ث")

    # نتجاهل ظهور الصورة في البداية واختفاءها في النهاية
    cuts = [c for c in scene_cuts(path) if 0.5 < c < dur - 1.0]
    if edits:
        # درس ep008: قفزة «هتاف» كبيرة في لقطة قريبة يراها الكاشف قطعاً (لقطة 1.2ث وهمية). نعرف مواضع القطع
        # الحقيقية من القصة، فالقطع البعيد عنها حركةٌ داخل اللقطة لا قطع (الانتقال يمتد 0.5ث حول القطع)
        moves = [c for c in cuts if min(abs(c - e) for e in edits) > EDIT_SLACK]
        if moves:
            r.warn("motion_cut", f"{len(moves)} حركة كبيرة داخل لقطة رآها الكاشف قطعاً (عند {', '.join(f'{c:.1f}' for c in moves[:4])}ث)")
        cuts = [c for c in cuts if c not in moves]
    bounds = [0.0] + cuts + [dur]
    # مقطع أقصر من الانتقال (تلاشٍ، أو صفحة/ستارة) ليس لقطة: الكاشف يلتقط بداية الانتقال ونهايته قطعين
    trans = [b - a for a, b in zip(bounds, bounds[1:]) if 0.05 < b - a < TRANSITION]
    if trans:
        r.warn("transition", f"{len(trans)} مقطع انتقال قصير (<{TRANSITION:g}ث) عُدّ انتقالاً لا لقطة")
    shots = [b - a for a, b in zip(bounds, bounds[1:]) if b - a >= TRANSITION]
    r.metrics.update(cuts=len(cuts), mean_shot=round(mean(shots), 2), min_shot=round(min(shots), 2))
    if min(shots) < pace.min_shot:
        at = bounds[[b - a for a, b in zip(bounds, bounds[1:])].index(min(shots))]
        r.fail("short_shot", f"لقطة مرئية {min(shots):.2f}ث أقصر من {pace.min_shot:g}ث (عند {at:.1f}ث)")
    lo, hi = pace.mean_shot
    if not lo <= mean(shots) <= hi:
        r.warn("pacing", f"متوسط اللقطة المرئية {mean(shots):.1f}ث خارج {lo:g}–{hi:g}ث "
                         "(قد يفوت الكاشف قطعاً بين لقطتين متطابقتين تقريباً)")

    ys, fps = luma_series(path)
    fl = max_flashes_per_second(ys, fps)
    r.metrics["max_flashes_per_sec"] = fl
    if fl > T.MAX_FLASHES_PER_SEC:
        r.fail("flash", f"{fl} ومضات في ثانية واحدة (الحد {T.MAX_FLASHES_PER_SEC})")

    # الفحص الاحترافي للصرع الضوئي (IRIS من EA): سطوع، أحمر مشبع، أنماط متكررة
    if photosensitivity:
        from . import iris
        ir = iris.analyse(path)
        if ir is None:
            r.warn("iris", "IRIS غير مبني: شغّل `kids_studio install-iris` لفحص الصرع الضوئي الاحترافي")
        else:
            r.metrics["iris"] = ir.summary
            if not ir.ok:
                r.fail("iris", "IRIS: خطر صرع ضوئي — " + "، ".join(ir.problems or [str(ir.summary.get("overall"))]))
            elif ir.summary.get("warnings"):
                r.warn("iris", f"IRIS: {ir.summary['warnings']} إطاراً قريباً من حد الومضات")

    if not has_audio(path):
        r.fail("audio", "الفيديو بلا صوت")
    else:
        m = loudness(path)
        li, tp = float(m["input_i"]), float(m["input_tp"])
        r.metrics.update(lufs=li, true_peak=tp)
        if abs(li - T.LOUDNESS_TARGET) > T.LOUDNESS_TOL:
            r.fail("loudness", f"العلو {li:.1f} LUFS والمطلوب {T.LOUDNESS_TARGET:g}±{T.LOUDNESS_TOL:g} (يصلحه fix-audio)")
        if tp > T.TRUE_PEAK_MAX:
            r.fail("true_peak", f"الذروة {tp:.1f} dBTP أعلى من {T.TRUE_PEAK_MAX:g} (يصلحه fix-audio)")
    if dialogue and dialogue.get("phrases"):
        # الراوي فوق الموسيقى لكل جملة (pyloudnorm من مسارات الصوت قبل المزج). الهدف 12 LU، والحد الأدنى المقبول 10
        after = [p["after"] for p in dialogue["phrases"]]
        r.metrics.update(dialogue_min_lu=min(after), dialogue_median_lu=round(sorted(after)[len(after) // 2], 1))
        low = [p for p in dialogue["phrases"] if p["after"] < DIALOGUE_MIN_LU]
        if low:
            r.warn("dialogue", f"الراوي أقل من {DIALOGUE_MIN_LU:g} LU فوق الموسيقى في {len(low)} جملة (أولها عند {low[0]['t']}ث)")
    return r
