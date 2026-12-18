#!/usr/bin/env python3
"""استوديو الكرتون: ملف قصة JSON (mode: 2d|3d) -> فيديو MP4 بدقة 1080p مع موسيقى ومؤثرات.
   python3 make.py story.json out.mp4          إخراج كامل
   python3 make.py story.json shots/ --preview صورة من منتصف كل مشهد"""
import base64, json, os, subprocess, sys, tempfile, wave
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
FPS, SR = 30, 44100

def load(path):
    s = json.loads(Path(path).read_text(encoding="utf-8"))
    assert s.get("scenes"), "القصة بلا مشاهد"
    for i, sc in enumerate(s["scenes"], 1):
        words = len(sc.get("text", "").split())
        sc["duration"] = round(max(sc.get("duration", 0), words * 0.45 + 2.5, 4) * FPS) / FPS
        for a in sc.get("actors", []):
            assert a["who"] in s["characters"], f"مشهد {i}: شخصية غير معرّفة {a['who']}"
    return s

# المحرك يُقرأ مرة واحدة عند بدء الإخراج، فلا يتغير شكل الحلقة إن عُدّل الملف أثناء الإخراج
ENGINE_JS = Path(os.environ.get("STUDIO_ENGINE", HERE / "engine.js")).read_text(encoding="utf-8")

def font_faces():
    """خطوط vendor/fonts (OFL) مضمّنة في الصفحة: Baloo Bhaijaan 2 للعناوين واللافتات."""
    css = ""
    f = HERE / "vendor" / "fonts" / "BalooBhaijaan2.ttf"
    if f.is_file():
        css += "@font-face{font-family:'Baloo Bhaijaan 2';font-weight:400 800;src:url(data:font/ttf;base64," + base64.b64encode(f.read_bytes()).decode() + ")}"
    return css

def _vendor_js() -> list[str]:
    """مكتبات JS مفتوحة المصدر كما نُشرت على npm، مع غلاف صغير يجعلها متاحة كمتغيرات عامة في الصفحة."""
    v = HERE / "vendor"
    out = []
    if (v / "perfect-freehand.cjs.js").is_file():   # MIT: خطوط خارجية بسماكة متغيرة
        out.append("var PF=(function(){var exports={};" + (v / "perfect-freehand.cjs.js").read_text(encoding="utf-8")
                   .replace("//# sourceMappingURL", "//") + "\nreturn exports})();")
    if (v / "wobble.browser.js").is_file():          # MIT: نوابض فيزيائية للحركة الثانوية (يعرّف Wobble)
        out.append((v / "wobble.browser.js").read_text(encoding="utf-8").replace("//# sourceMappingURL", "//"))
    if (v / "ZzFX.js").is_file():                    # MIT: مؤثرات صوتية مولّدة (يعرّف ZZFX)
        out.append((v / "ZzFX.js").read_text(encoding="utf-8").replace("export function", "function").replace("export const", "const")
                   .replace("export class", "class"))
    for name in ("flubber.min.js",                  # MIT: تحويل شكل إلى شكل (أشكال الفم) — يعرّف flubber
                 "culori.min.js",                   # MIT: ألوان OKLCH (تدرّج السماء وألوان الوقت) — يعرّف culori
                 "poisson-disk-sampling.min.js",    # MIT: توزيع طبيعي للأزهار والحصى — يعرّف PoissonDiskSampling
                 "explainer-fx.min.js"):            # MIT (explainer-video): كاميرا حية وغبار ضوئي — يعرّف EXV
        if (v / name).is_file():
            out.append((v / name).read_text(encoding="utf-8").replace("//# sourceMappingURL", "//"))
    if (v / "bezier-easing.js").is_file():           # MIT (gre/bezier-easing): منحنيات cubic-bezier لدخول الإيماءة بتحضير ثم تجاوز — يعرّف BezierEasing
        out.append("var BezierEasing=(function(){" + (v / "bezier-easing.js").read_text(encoding="utf-8")
                   .replace("export default function bezier", "function bezier") + "\nreturn bezier})();")
    if (v / "cl4.js").is_file():                     # MIT (CL-4): غيوم إجرائية ببذرة ثابتة — يعرّف CL4
        # داخل دالة: أسماؤه العامة (clamp، render...) تتعارض مع أسماء المحرك
        out.append("(function(){" + (v / "cl4.js").read_text(encoding="utf-8") + "\n})();")
    return out

VENDOR_JS = _vendor_js()

def open_page(p, mode="2d"):
    b = p.chromium.launch()
    pg = b.new_page()
    pg.set_content('<meta charset="utf-8"><style>' + font_faces() + '</style><canvas id="c" width="1920" height="1080"></canvas>')
    noise = HERE / "vendor" / "simplex-noise.js"
    if noise.is_file():
        pg.add_script_tag(content=noise.read_text(encoding="utf-8"))
    for js in VENDOR_JS:
        pg.add_script_tag(content=js)
    pg.add_script_tag(content=ENGINE_JS)
    if os.environ.get("KIDS_STUDIO_LOOK") == "0":
        pg.add_script_tag(content="NOWC=true")   # للمقارنة: بلا ورق الألوان المائية ولا تسرّب الضوء
    pg.evaluate("document.fonts.load('bold 80px \"Baloo Bhaijaan 2\"').then(()=>document.fonts.ready).then(()=>true)")
    if mode == "3d":
        pg.add_script_tag(content=(HERE / "engine3d.js").read_text(encoding="utf-8"))
    return b, pg

def grab(pg, story, i, t):
    return base64.b64decode(pg.evaluate("([s,i,t])=>window.frame(s,i,t)", [story, i, t]))

# ---------- التدريج اللوني: «مظهر» ثابت للسلسلة بملف LUT ثلاثي الأبعاد يطبّقه مرشح lut3d في ffmpeg
# دافئ قليلاً في الإضاءات كضوء الشمس، وظلال بلا سواد كامل (لا «أسود ميت»)، وتباين ناعم، وتشبّع أعلى قليلاً
# للألوان الباهتة مع كبح الألوان الصارخة، فيبقى المشهد هادئاً مريحاً لعين الطفل كصفحات كتاب القصص.
LOOK = "storybook"

def _grade(rgb):
    x = np.clip(rgb, 0, 1)
    sm = x * x * (3 - 2 * x)
    y = x + (sm - x) * .22                                   # منحنى S ناعم
    luma = y @ np.array([.2126, .7152, .0722])
    c = y - luma[..., None]
    sat = np.abs(c).max(-1, keepdims=True)
    y = luma[..., None] + c * (1.10 - .22 * np.clip(sat / .5, 0, 1))   # الباهت يزداد، الصارخ يهدأ
    h = np.clip((luma - .45) / .55, 0, 1)[..., None] ** 1.5
    y = y * (1 + np.array([.035, .01, -.035]) * h)          # دفء في الإضاءات
    sh = ((1 - np.clip(luma, 0, 1)) ** 3)[..., None]
    y = y + np.array([-.004, .002, .014]) * sh               # ظلال تميل إلى الأزرق البنفسجي لا الأسود
    return np.clip(.022 + y * .972, 0, 1)                    # رفع خفيف للأسود وكبح للأبيض

def look_lut(name=LOOK, size=33):
    """يولّد ملف ‎.cube مرة واحدة في الذاكرة المؤقتة ويعيد مساره (أو None إن عُطّل بـKIDS_STUDIO_LOOK=0)."""
    if os.environ.get("KIDS_STUDIO_LOOK") == "0":
        return None
    out = Path(os.environ.get("KIDS_STUDIO_CACHE", Path.home() / ".cache" / "kids_studio")) / f"look_{name}_{size}.cube"
    if not out.is_file():
        out.parent.mkdir(parents=True, exist_ok=True)
        v = np.linspace(0, 1, size)
        b, gg, r = np.meshgrid(v, v, v, indexing="ij")          # ترتيب ‎.cube: الأحمر أسرع تغيّراً
        rgb = _grade(np.stack([r, gg, b], -1).reshape(-1, 3))
        out.write_text(f"TITLE \"{name}\"\nLUT_3D_SIZE {size}\n" + "\n".join(f"{a:.5f} {c:.5f} {d:.5f}" for a, c, d in rgb) + "\n")
    return out

def _vf():
    lut = look_lut()
    grade = f"lut3d=file='{lut}':interp=tetrahedral," if lut else ""
    return grade + "scale=in_range=pc:out_range=tv,format=yuv420p"

def render_scene(job):
    story, i, out = job
    n = round(story["scenes"][i]["duration"] * FPS)
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "image2pipe", "-framerate", str(FPS), "-c:v", "mjpeg", "-i", "-",
        "-vf", _vf(), "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-tune", "animation", out], stdin=subprocess.PIPE)
    with sync_playwright() as p:
        b, pg = open_page(p, story.get("mode", "2d"))
        for f in range(n):
            ff.stdin.write(grab(pg, story, i, f / FPS))
        b.close()
    ff.stdin.close()
    assert ff.wait() == 0, "فشل ترميز المشهد"
    return out

# ---------- الصوت: موسيقى ومؤثرات مولّدة بالكامل ----------
def tone(freq, dur, vol, decay=4.0, harm=0.3):
    t = np.arange(int(dur * SR)) / SR
    w = np.sin(2*np.pi*freq*t) + harm*np.sin(4*np.pi*freq*t) + harm/3*np.sin(6*np.pi*freq*t)
    env = np.minimum(t / 0.01, 1) * np.exp(-decay * t) * np.clip((dur - t) / 0.03, 0, 1)
    return w * env * vol

def add(buf, at, sig):
    a = int(at * SR)
    if a < len(buf):
        buf[a:a+len(sig)] += sig[:len(buf)-a]

hz = lambda m: 440 * 2 ** ((m - 69) / 12)
MAJ, MIN = [0, 2, 4, 7, 9], [0, 3, 5, 7, 10]
MOODS = {  # beat, chords, root, scale, drums, melody density, instrument
    "happy":     (0.30, [[60,64,67],[67,71,74],[69,72,76],[65,69,72]], 60, MAJ, 0, .75, "pluck"),
    "calm":      (0.52, [[60,64,67],[65,69,72],[57,60,64],[67,71,74]], 60, MAJ, 0, .55, "bell"),
    "sad":       (0.60, [[57,60,64],[53,57,60],[50,53,57],[52,55,59]], 57, MIN, 0, .45, "bell"),
    "party":     (0.23, [[60,64,67],[65,69,72],[67,71,74],[60,64,67]], 60, MAJ, 1, .85, "pluck"),
    "adventure": (0.25, [[62,66,69],[67,71,74],[64,67,71],[69,73,76]], 62, MAJ, 1, .8, "pluck"),
    "mystery":   (0.50, [[55,58,62],[51,55,58],[53,57,60],[50,53,57]], 55, MIN, 0, .4, "bell"),
    "lullaby":   (0.70, [[65,69,72],[58,62,65],[60,64,67],[65,69,72]], 65, MAJ, 0, .4, "bell"),
    "triumph":   (0.27, [[67,71,74],[72,76,79],[74,78,81],[67,71,74]], 67, MAJ, 1, .85, "pluck"),
}
THEME = [(0, 1), (2, 1), (4, 1.5), (2, .5), (1, 1), (2, 1), (0, 1), (4, 2)]  # (درجة في السلّم، عدد النبضات)

def _t(dur): return np.arange(int(dur * SR)) / SR
def pluck(f, dur, vol):
    t = _t(dur); w = sum(np.sin(2*np.pi*f*h*t) / h * np.exp(-(2 + h*1.6) * t) for h in range(1, 7))
    return w * np.minimum(t / .004, 1) * vol * 1.2
def bell(f, dur, vol):
    t = _t(dur); w = sum(a * np.sin(2*np.pi*f*r*t) * np.exp(-d * t) for r, a, d in [(1,1,2.2),(2.76,.5,3),(5.4,.25,4.5),(8.9,.12,6)])
    return w * np.minimum(t / .003, 1) * vol * .8
def padn(f, dur, vol):
    t = _t(dur); w = np.sin(2*np.pi*f*1.003*t) + np.sin(2*np.pi*f*.997*t)
    return w * np.minimum(t / .35, 1) * np.clip((dur - t) / .4, 0, 1) * vol * .5
def bassn(f, dur, vol):
    t = _t(dur); return (np.sin(2*np.pi*f*t) + .3*np.sin(4*np.pi*f*t)) * np.minimum(t / .01, 1) * np.exp(-2.2 * t) * np.clip((dur - t) / .05, 0, 1) * vol

def put(bus, at, sig, pan=0.0):
    a = int(at * SR); L, R = bus
    n = min(len(sig), len(L) - a)
    if n <= 0 or a < 0: return
    L[a:a+n] += sig[:n] * np.cos((pan + 1) * np.pi / 4); R[a:a+n] += sig[:n] * np.sin((pan + 1) * np.pi / 4)

def ambience(bg, d, rng):
    n = int(d * SR); t = np.arange(n) / SR
    def noise(box): return np.convolve(rng.standard_normal(n), np.ones(box)/box, "same") * np.sqrt(box)
    L = np.zeros(n); R = np.zeros(n)
    def chirp(at, f0, vol):
        m = int(.13 * SR); tt = np.arange(m) / SR; f = f0 + 1500 * np.sin(2*np.pi*9*tt)
        sig = np.sin(2*np.pi*np.cumsum(f) / SR) * np.hanning(m) * vol; a = int(at * SR)
        if a + m < n: L[a:a+m] += sig * .7; R[a:a+m] += sig * 1.1
    if bg in ("day", "dawn", "village", "forest", "sunset", "market", "kindergarten"):
        for _ in range(6 if bg != "dawn" else 10):
            at = rng.uniform(.5, max(.6, d - 1)); f0 = rng.uniform(2300, 3300)
            for j in range(rng.integers(2, 4)): chirp(at + j * .16, f0, .018)
    if bg in ("night", "sunset"):
        gate = (np.sin(2*np.pi*13*t) > .55) * (np.sin(2*np.pi*.4*t) > -.3)
        c = np.sin(2*np.pi*4300*t) * gate * .010; L += c; R += c * .8
    if bg in ("beach",):
        for ch_, ph in ((L, 0), (R, 1.5)): ch_ += noise(120) * (.5 + .5*np.sin(2*np.pi*t/7 + ph)) * .020
    if bg in ("forest", "snow", "sunset", "day", "village"):
        w = noise(420) * (.6 + .4*np.sin(2*np.pi*t/9)) * .010; L += w; R += w[::-1]
    if bg == "space":
        for f, ph in ((220, 0), (277, 1), (330, 2)):
            s_ = np.sin(2*np.pi*f*t) * (.5 + .5*np.sin(2*np.pi*.2*t + ph)) * .009; L += s_; R += s_
        for _ in range(4):
            at = rng.uniform(.5, max(.6, d - 1)); m = int(.5*SR); tt = np.arange(m)/SR
            sig = np.sin(2*np.pi*rng.choice([1319, 1568, 1760])*tt) * np.exp(-7*tt) * .018; a = int(at*SR)
            if a + m < n: L[a:a+m] += sig; R[a:a+m] += sig * .7
    edge = np.minimum(np.minimum(t / .5, (d - t) / .5), 1).clip(0, 1)
    return L * edge, R * edge

def smear(Lm, Rm):
    oL, oR = Lm.copy(), Rm.copy()
    for k, (d, gn) in enumerate([(.031,.30),(.047,.24),(.067,.19),(.089,.15),(.113,.11),(.151,.08)]):
        n = int(d * SR)
        (oL if k % 2 == 0 else oR)[n:] += Rm[:-n] * gn; (oR if k % 2 == 0 else oL)[n:] += Lm[:-n] * gn
    for d, gn in [(.27, .28), (.54, .15)]:
        n = int(d * SR); oL[n:] += Rm[:-n] * gn; oR[n:] += Lm[:-n] * gn
    return oL, oR

def read_track(path, n):
    """WAV خارجي ← قناتان بطول n عند SR (إعادة عيّنة خطية إن لزم)."""
    with wave.open(str(path), "rb") as w:
        ch, sw, sr, m = w.getnchannels(), w.getsampwidth(), w.getframerate(), w.getnframes()
        a = np.frombuffer(w.readframes(m), dtype={2: "<i2", 4: "<i4"}[sw]).astype(np.float64) / 2 ** (8 * sw - 1)
    a = a.reshape(-1, ch)
    if ch == 1: a = np.repeat(a, 2, 1)
    if sr != SR:
        x, xi = np.arange(len(a)) / sr, np.arange(int(len(a) * SR / sr)) / SR
        a = np.stack([np.interp(xi, x, a[:, k]) for k in range(2)], 1)
    out = np.zeros((n, 2)); out[:min(n, len(a))] = a[:n]
    return out[:, 0], out[:, 1]

DUCK_TARGET_LU, DUCK_MAX_DB = 12.0, 15.0

def _phrases(env, gap=.5, least=.4):
    """مقاطع الكلام المتصلة (فجوة أقل من نصف ثانية لا تقطع الجملة)."""
    idx = np.flatnonzero(np.diff(np.r_[0, env.astype(np.int8), 0]))
    runs = [[a, b] for a, b in zip(idx[::2], idx[1::2])]
    out = []
    for a, b in runs:
        if out and a - out[-1][1] < gap * SR:
            out[-1][1] = b
        else:
            out.append([a, b])
    return [(a, b) for a, b in out if b - a >= least * SR]

def duck_depths(voice, music, env, base_db=6.0, report=None):
    """جولة الأدوات ٣ (pyloudnorm، MIT، ITU-R BS.1770): عمق تخفيض الموسيقى لكل جملة رواية حتى يعلو الراوي
    فوقها بـ12 LU على الأقل. كان التخفيض ثابتاً 6 dB فبقي الراوي ~10 dB فقط فوق الأغاني الصاخبة (درس ep006).
    بلا pyloudnorm: 6 dB ثابتة كما كان. report: ملف JSON يُكتب فيه الفرق قبل التخفيض وبعده لكل جملة."""
    depth = np.full(len(voice), base_db)
    try:
        import pyloudnorm as pyln
    except ImportError:
        return depth
    meter, rows = pyln.Meter(SR), []
    for a, b in _phrases(env):
        lv = meter.integrated_loudness(voice[a:b])
        lm = meter.integrated_loudness(music[a:b]) if np.abs(music[a:b]).max() > 1e-4 else -np.inf
        if not np.isfinite(lv):
            continue
        gap = lv - lm if np.isfinite(lm) else 99.0
        d = float(np.clip(DUCK_TARGET_LU - gap, base_db, DUCK_MAX_DB))
        lo, hi = max(0, a - int(.1 * SR)), min(len(depth), b + int(.6 * SR))   # يغطي الهجوم والتحرير
        depth[lo:hi] = np.maximum(depth[lo:hi], d)
        rows.append({"t": round(a / SR, 2), "before": round(min(gap, 99.0), 1), "duck_db": round(d, 1), "after": round(min(gap + d, 99.0), 1)})
    k = int(.15 * SR)                                   # لا قفزات في العمق: تنعيم 150ms
    depth = np.convolve(np.r_[np.full(k, depth[0]), depth, np.full(k, depth[-1])], np.ones(k) / k, "same")[k:-k]
    if report:
        Path(report).write_text(json.dumps({"target_lu": DUCK_TARGET_LU, "phrases": rows}, ensure_ascii=False), encoding="utf-8")
    return depth

def mix_external(L, R, ext):
    """يمزج موسيقى وتعليقاً صوتياً من ملفات، ويخفض الموسيقى تحت الكلام (ducking)."""
    n = len(L)
    if ext.get("music"):
        mL, mR = read_track(ext["music"], n); g = float(ext.get("music_gain", 0.9)); L = L + mL * g; R = R + mR * g
    if ext.get("voice"):
        vL, vR = read_track(ext["voice"], n)
        env = np.convolve(np.abs(vL), np.ones(int(.05 * SR)) / int(.05 * SR), "same") > .01
        # تخفيض ناعم: هجوم 80ms وتحرير 400ms
        duck = np.zeros(n); level = 0.0; a_, r_ = 1 / (.08 * SR), 1 / (.4 * SR)
        step = 64
        for i in range(0, n, step):
            target = 1.0 if env[i] else 0.0
            level = min(target, level + a_ * step) if target > level else max(target, level - r_ * step)
            duck[i:i + step] = level
        if ext.get("music"):
            depth = duck_depths(vL, mL * g, env, float(ext.get("duck_db", 6)), ext.get("dialogue_report"))
            red = 10 ** (-duck * depth / 20)
            L = (L - mL * g) + mL * g * red; R = (R - mR * g) + mR * g * red
        L = L + vL * float(ext.get("voice_gain", 1.0)); R = R + vR * float(ext.get("voice_gain", 1.0))
    return L, R

# ---------- مؤثرات الحركة: ZzFX (MIT) يولّد الأصوات، ومحرّك الرسم يحدّد لحظاتها بدقة الإطار ----------
# المعاملات: volume, randomness, frequency, attack, sustain, release, shape, shapeCurve, slide, deltaSlide,
#            pitchJump, pitchJumpTime, repeatTime, noise, modulation, bitCrush, delay, sustainVolume, decay, tremolo, filter
# filter: موجب = تمرير عالٍ، سالب = تمرير منخفض. randomness=0 دائماً حتى يكون الصوت نفسه في كل إخراج.
SFX = {
    "jump":    ([.7, 0, 260, .01, .06, .16, 0, 1.6, 7, 0, 0, 0, 0, 0, 0, 0, 0, .8, .03, 0, 0], .16),
    "hop":     ([.7, 0, 200, 0, .015, .07, 0, 2, -2, 0, 0, 0, 0, .1, 0, 0, 0, .6, .03, 0, -700], .11),  # هبوط القفزة الصغيرة: نقرة خفيفة
    "land":    ([.9, 0, 130, 0, .02, .12, 0, 2, -3, 0, 0, 0, 0, .2, 0, 0, 0, .6, .04, 0, -400], .15),
    "clap":    ([.6, 0, 1200, 0, .005, .05, 4, 0, 0, 0, 0, 0, 0, 4, 0, 0, 0, .5, .02, 0, -3500], .10),
    "whoosh":  ([.5, 0, 300, .12, .08, .25, 4, 0, 2, 0, 0, 0, 0, 2.5, 0, 0, 0, .7, .1, 0, -2200], .07),
    "twinkle": ([.4, 0, 1800, .005, .03, .25, 0, 1, 0, 0, 600, .06, 0, 0, 0, 0, .08, .5, .05], .045),
    "pop":     ([.6, 0, 600, 0, .02, .08, 0, 1.5, 30, 0, 0, 0, 0, 0, 0, 0, 0, .7, .02], .10),
    "party":   ([.6, 0, 520, .01, .1, .35, 0, 1.2, 0, 0, 260, .08, .08, 0, 0, 0, 0, .7, .05], .09),
}

def motion_sfx(story) -> list[tuple[float, np.ndarray, float]]:
    """لحظات القفز والهبوط والتصفيق والدوران والتأثيرات كما ترسمها engine.js، مع أصواتها من ZzFX."""
    if not any("ZZFX" in js for js in VENDOR_JS):
        return []
    with sync_playwright() as p:
        b, pg = open_page(p, story.get("mode", "2d"))
        events = pg.evaluate("s=>window.sfxEvents(s)", story)
        samples = pg.evaluate("p=>window.sfxSamples(p)", {k: v[0] for k, v in SFX.items()})
        b.close()
    bank = {}
    for k, sig in samples.items():
        sig = np.asarray(sig, dtype=float)
        sig *= SFX[k][1] / max(np.abs(sig).max(), 1e-9)
        bank[k] = sig
    return [(t, bank[k] * v, pan) for t, k, pan, v in events if k in bank]

def soundtrack(story, path):
    total = sum(s["duration"] for s in story["scenes"]); N = int(total * SR) + 2 * SR
    main = (np.zeros(N), np.zeros(N)); mel = (np.zeros(N), np.zeros(N))
    ext = story.get("audio") or {}; ext_music = bool(ext.get("music"))
    start = 0.0; last = len(story["scenes"]) - 1
    for i, sc in enumerate(story["scenes"]):
        beat, chords, root, scale, drums, dens, inst = MOODS[sc.get("music", "happy")]
        rng = np.random.default_rng(i * 7 + 3); d = sc["duration"]
        play = pluck if inst == "pluck" else bell
        pool = sorted(root + 12 * o + off for o in (1, 2) for off in scale)
        theme_len = 0.0
        if ext_music:
            pass  # الموسيقى من ملف خارجي (kids_studio.music): لا نولّد لحناً ولا تآلفات
        elif i == 0 or i == last or sc.get("theme"):
            at = start + .2
            for deg, nb in THEME:
                f = hz(root + 12 + scale[deg]); put(mel, at, bell(f, nb * beat + .8, .13), -.15); put(mel, at, pluck(f * 2, nb * beat + .3, .05), .15)
                at += nb * beat
            theme_len = sum(nb for _, nb in THEME) * beat + .2
        idx = len(pool) // 2
        k = 10 ** 9 if ext_music else 0
        while k * beat < d - 0.2:
            at, chord = start + k * beat, chords[(k // 4 + i) % len(chords)]
            if rng.random() < dens and k * beat >= theme_len:
                idx = int(np.clip(idx + rng.choice([-2, -1, -1, 0, 1, 1, 2]), 0, len(pool) - 1))
                if k % 4 == 0:
                    idx = min(range(len(pool)), key=lambda j: (pool[j] % 12 not in [m % 12 for m in chord], abs(j - idx)))
                put(mel, at, play(hz(pool[idx]), .9, .10), .3 if k % 2 else -.3)
            if k % 4 == 0:
                ln = min(beat * 4, d - k * beat)
                put(main, at, bassn(hz(chord[0] - 12), ln, .14), 0)
                for j, m in enumerate(chord): put(main, at, padn(hz(m), ln, .05), (-.5, 0, .5)[j])
            if drums:
                if k % 4 == 0:
                    tt = _t(.18); put(main, at, .22 * np.sin(2*np.pi*(50*tt + 70*(1-np.exp(-30*tt))/30*30)) * np.exp(-14*tt))
                elif k % 2 == 1:
                    m = int(.05 * SR); put(main, at, np.diff(rng.standard_normal(m + 1)) * np.exp(-np.arange(m) / (.012 * SR)) * .05, .3)
            k += 1
        # أصوات البيئة
        aL, aR = ambience(sc.get("background", "day"), d, rng); a0 = int(start * SR)
        main[0][a0:a0+len(aL)] += aL; main[1][a0:a0+len(aR)] += aR
        # خطوات تلقائية
        acts = sc.get("actors", [])
        walking = any(a.get("action") == "walk" for a in acts); moving = any("from" in a and a["from"] != a["x"] for a in acts)
        if walking or moving:
            dur_w = d if walking else d * .55; at = start + .3; j = 0
            while at < start + dur_w:
                tt = _t(.12); th = np.sin(2*np.pi*(95 - 35*tt/.12)*tt) * np.exp(-34*tt) * .13
                th += np.diff(rng.standard_normal(len(tt) + 1)) * np.exp(-tt / .012) * .03
                put(main, at, th, -.2 if j % 2 else .2); at += .36; j += 1
        # فقاعات الأفكار: صوت فقاعة صغير
        for a in acts:
            if a.get("bubble"):
                tt = _t(.1); put(main, start + a.get("bubbleAt", .8) + .05, np.sin(2*np.pi*np.cumsum(500 + 1100*tt/.1)/SR) * np.exp(-26*tt) * .12, 0)
        # ضحكة خفيفة
        if any(a.get("mood") == "laugh" for a in acts):
            for j, f in enumerate([880, 988, 1109, 988, 1175]):
                put(mel, start + 1.0 + j * .1, pluck(f, .18, .05), .4)
        for fx in sc.get("sounds", []):
            if fx == "chime":
                for j, m in enumerate([84, 88, 91, 96]): put(mel, start + .3 + j*.09, bell(hz(m), 1.4, .12), (-.4, -.1, .1, .4)[j])
            elif fx == "boing":
                for j in range(3):
                    tt = _t(.3); put(main, start + .5 + j*.67, .15*np.sin(2*np.pi*(220*tt + 700*tt*tt))*np.exp(-7*tt))
            elif fx == "whoosh":
                n = int(.9*SR); noise = np.convolve(np.random.default_rng(1).standard_normal(n), np.ones(30)/30, "same")
                put(main, start + .2, noise * np.sin(np.linspace(0, np.pi, n))**2 * .5 * .8, .0)
            elif fx == "rain":
                n = int(d*SR); ns = np.convolve(rng.standard_normal(n), np.ones(5)/5, "same")
                put(main, start, ns * np.minimum(1, np.minimum(np.arange(n), n - np.arange(n)) / SR) * .05)
        start += d
    for at, sig, pan in motion_sfx(story):
        put(main, at, sig, pan)
    mL, mR = smear(*mel)
    L = (main[0] + mL)[:int(total * SR)]; R = (main[1] + mR)[:int(total * SR)]
    if ext:
        L, R = mix_external(L, R, ext)
    pk = max(np.abs(L).max(), np.abs(R).max(), 1e-9); L *= .85 / pk; R *= .85 / pk
    fade = min(2 * SR, len(L)); ramp = np.linspace(1, 0, fade); L[-fade:] *= ramp; R[-fade:] *= ramp
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.stack([L, R], 1) * 32767).astype("<i2").tobytes())

def main():
    story, out = load(sys.argv[1]), Path(sys.argv[2])
    if "--audio-only" in sys.argv:   # الصوت وحده: لتبديل التعليق الصوتي دون إعادة رسم الإطارات
        soundtrack(story, out)
        return
    if "--preview" in sys.argv:
        out.mkdir(parents=True, exist_ok=True)
        with sync_playwright() as p:
            b, pg = open_page(p, story.get("mode", "2d"))
            for i, sc in enumerate(story["scenes"]):
                (out / f"scene{i+1:02d}.jpg").write_bytes(grab(pg, story, i, sc["duration"] * 0.65))
            b.close()
        return
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        jobs = [(story, i, str(tmp / f"s{i:03d}.mp4")) for i in range(len(story["scenes"]))]
        with ProcessPoolExecutor(2) as ex:
            files = list(ex.map(render_scene, jobs))
        (tmp / "list.txt").write_text("".join(f"file '{f}'\n" for f in files))
        soundtrack(story, tmp / "a.wav")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(tmp / "list.txt"), "-i", str(tmp / "a.wav"),
            "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(out)], check=True)
    print("تم:", out)

if __name__ == "__main__":
    main()
