"""صورة مصغّرة (Thumbnail): لقطة من المحرك نفسه + عنوان عربي كبير وفقاعة كلام.

المواصفات في الحلقة: youtube.thumbnail = {scene: مشهد محرك واحد (actors، background...)، headline، badge، t}.
المقاس من صيغة الحلقة: الشورتس عمودي 1080×1920، والحلقة الكاملة أفقي 1280×720 (مقاس يوتيوب الموصى به)،
وكلاهما JPEG أقل من 2MB. النص يُرسم في المتصفح فيتشكّل الحرف العربي صحيحاً، وأحجامه بوحدة u = الضلع الأقصر/1080.
"""
from __future__ import annotations

import base64
from pathlib import Path

from PIL import Image

from . import bible, director
from . import template as T
from .youtube import tags_length  # noqa: F401  (واجهة قديمة)

SIZE = T.FORMATS["shorts"].size
LANDSCAPE = (1280, 720)


def size(ep: dict) -> tuple[int, int]:
    return SIZE if T.fmt(ep).name == "shorts" else LANDSCAPE


def _vertical(ep: dict) -> bool:
    return T.fmt(ep).name == "shorts"


def _scene(ep: dict, spec: dict) -> dict:
    """مشهد المصغّرة بنفس معالجة المخرج (في الشورتس: تقريب المواضع والمباعدة)."""
    place = spec.get("place", ep.get("place", "garden"))
    bg, tod = bible.place_background(place, spec.get("time", ep.get("time", "day")))
    actors = [dict(a) for a in spec["actors"]]
    if _vertical(ep):
        for a in actors:
            for k in ("x", "from"):
                if k in a:
                    a[k] = director.vx(a[k])
        director.space_out(actors)
    sc = {"background": bg, "duration": 4.0, "actors": actors, "nofg": False}
    if tod:
        sc["tod"] = tod
    for k in ("effects", "props"):
        if spec.get(k):
            sc[k] = [dict(x) if isinstance(x, dict) else x for x in spec[k]]
    if _vertical(ep):
        for p in sc.get("props", []):
            if "x" in p:
                p["x"] = director.vx(p["x"])
    sc["zoom"] = spec.get("zoom", [1, 1])     # صورة ثابتة: بلا حركة كاميرا
    if spec.get("shot"):
        sc["shot"], sc["focus"] = spec["shot"], spec.get("focus")
    return sc


HTML = """<meta charset="utf-8"><style>{fonts}
html,body{{margin:0;width:{w}px;height:{h}px;overflow:hidden;--u:{u}}}
.bg{{position:absolute;inset:0;background:url(data:image/jpeg;base64,{img}) center/cover}}
.shade{{position:absolute;left:0;right:0;top:0;height:46%;background:linear-gradient(rgba(30,20,70,.38),rgba(30,20,70,0))}}
.head{{position:absolute;left:calc(50px*var(--u));right:calc(50px*var(--u));top:{top}px;direction:rtl;text-align:center;
  font:800 {fs}px/1.12 'Baloo Bhaijaan 2',sans-serif;color:#ffe14d;-webkit-text-stroke:calc(22px*var(--u)) #3b1d6e;paint-order:stroke fill;
  text-shadow:0 calc(14px*var(--u)) 0 rgba(40,20,80,.35)}}
.head span{{display:block;color:#fff}}
.badge{{position:absolute;{bx};top:{by}px;direction:rtl;background:#fff;border:calc(12px*var(--u)) solid #ff8a3d;border-radius:calc(70px*var(--u));
  padding:calc(18px*var(--u)) calc(54px*var(--u)) calc(26px*var(--u));font:800 calc(104px*var(--u))/1 'Baloo Bhaijaan 2',sans-serif;color:#e8590c;
  box-shadow:0 calc(16px*var(--u)) 0 rgba(40,20,80,.25);transform:rotate({rot}deg)}}
.badge:after{{content:"";position:absolute;bottom:calc(-46px*var(--u));{tail}:calc(90px*var(--u));border:calc(24px*var(--u)) solid transparent;
  border-top:calc(34px*var(--u)) solid #ff8a3d}}
</style><div class="bg"></div>
<div class="head">{line1}<span>{line2}</span></div>{badge}"""


SAFE_BOTTOM = .8     # في رفّ الشورتس يُكتب عنوان الفيديو فوق آخر 20% من الصورة المصغّرة
# جولة الأدوات ٥: تباين نص الصورة المصغّرة مع ما خلفه (WCAG 2.0 عبر wcag-contrast-ratio، MIT).
# العنوان أصفر بحافة بنفسجية: يُقرأ إن تباين لونُه أو حافتُه مع الخلفية ≥ 3 (حد النص الكبير AA)
HEAD_FILL, HEAD_EDGE = (0xff, 0xe1, 0x4d), (0x3b, 0x1d, 0x6e)
MIN_CONTRAST = 3.0


def text_contrast(frame: "Image.Image", box: dict, k: float) -> dict:
    """تباين لون العنوان وحافته مع متوسط لون الخلفية خلف مستطيل النص (الإطار قبل رسم النص، بمقاس المحرك ÷k)."""
    from .vendor import wcag_contrast_ratio as wcag
    W, H = frame.size
    x0, y0 = max(0, int(box["x0"] / k)), max(0, int(box["y0"] / k))
    x1, y1 = min(W, int(box["x1"] / k)), min(H, int(box["y1"] / k))
    if x1 <= x0 or y1 <= y0:
        return {"fill": 21.0, "edge": 21.0}
    px = frame.crop((x0, y0, x1, y1)).convert("RGB").resize((8, 8))
    bg = tuple(sum(c[i] for c in px.getdata()) / 64 / 255 for i in range(3))
    f = lambda rgb: round(wcag.rgb(tuple(v / 255 for v in rgb), bg), 2)
    return {"fill": f(HEAD_FILL), "edge": f(HEAD_EDGE)}
# جولة الأدوات ٨: أين تقع العين أولاً؟ خريطة بروز Itti-Koch (pySaliencyMap، MIT، مضمّن في vendor/) على الصورة النهائية.
# نقيس حصة البروز داخل دوائر الوجوه ومستطيلات العنوان، وموضع الذروة؛ ذروة على الخلفية = الصورة تشدّ العين إلى غير القصة.
ATTENTION_MIN = .25    # معايرة ep010–ep012 (15 صورة): الوجوه + النص يجمعون 0.29–0.38 من البروز (الخريطة منتشرة)؛ أقل من 0.25 = خلفية صاخبة


def attention(path: "str | Path", faces: list[dict], boxes: list[dict], W: int, H: int) -> dict:
    """حصة خريطة البروز داخل الوجوه ومستطيلات النص، وأين ذروتها. يعمل على نصف الدقة (الحسبة ~1ث)."""
    import cv2
    import numpy as np
    from .vendor.pysaliencymap import pySaliencyMap
    img = cv2.imread(str(path))
    kk = max(.5, 640 / W, 360 / H)        # نصف الدقة، ولا أصغر من 640×360: الهرم الغاوسي (9 مستويات) يُفرغ الصور الأصغر
    sw, sh = int(W * kk), int(H * kk)
    sm = pySaliencyMap(sw, sh).SMGetSM(cv2.resize(img, (sw, sh))).astype("float64")
    sm /= sm.sum() + 1e-9
    ys, xs = np.mgrid[0:sh, 0:sw]
    kx, ky = sw / W, sh / H
    on_face = np.zeros((sh, sw), bool)
    for f in faces:
        on_face |= (xs - f["x"] * kx) ** 2 + (ys - f["y"] * ky) ** 2 <= (f["r"] * 1.15 * kx) ** 2
    on_text = np.zeros((sh, sw), bool)
    for b in boxes:
        on_text[max(0, int(b["y0"] * ky)):int(b["y1"] * ky) + 1, max(0, int(b["x0"] * kx)):int(b["x1"] * kx) + 1] = True
    py, px = np.unravel_index(int(np.argmax(sm)), sm.shape)
    peak_on = "face" if on_face[py, px] else "text" if on_text[py, px] else "background"
    return {"faces": round(float(sm[on_face].sum()), 3), "text": round(float(sm[on_text & ~on_face].sum()), 3),
            "bottom": round(float(sm[int(sh * .8):].sum()), 3), "peak": [round(float(px) / sw, 2), round(float(py) / sh, 2)], "peak_on": peak_on}


TIMESTAMP = (.8, .84)  # في الفيديو الأفقي يغطي يوتيوب الزاوية اليمنى السفلى بمدة الفيديو (من 80% عرضاً و84% ارتفاعاً)
EXPRESSIVE = {"surprised", "laugh", "happy", "proud", "angry", "crying", "shy"}


def render(ep: dict, out: str | Path, spec: dict | None = None) -> tuple[Path, dict]:
    """يرسم الصورة المصغّرة ويعيد قياساتها: الوجوه على الشاشة (من المحرك) ومستطيلات النص (من المتصفح)."""
    from playwright.sync_api import sync_playwright
    from .engine import make

    spec = spec or (ep.get("youtube") or {}).get("thumbnail")
    if not spec:
        raise ValueError("الحلقة بلا youtube.thumbnail")
    vertical = _vertical(ep)
    story = {"format": "shorts" if vertical else "episode", "characters": director.characters(), "scenes": [_scene(ep, spec)]}
    lines = spec["headline"] if isinstance(spec["headline"], list) else [spec["headline"], ""]
    w, h = size(ep)
    u = min(w, h) / 1080
    b = spec.get("badge") or {}
    side = b.get("side", "right")
    badge = f'<div class="badge">{b["text"]}</div>' if b.get("text") else ""
    out = Path(out)
    t = float(spec.get("t", 2.2))
    with sync_playwright() as p:
        br, pg = make.open_page(p)
        img = base64.b64encode(make.grab(pg, story, 0, t)).decode()
        lay = pg.evaluate("([s,i,t])=>window.layout(s,i,t)", [story, 0, t])
        br.close()
        br = p.chromium.launch()
        pg = br.new_page(viewport={"width": w, "height": h})
        pg.set_content(HTML.format(
            fonts=make.font_faces(), w=w, h=h, u=round(u, 4), img=img, top=int(spec.get("top", 150 * u if vertical else 36)),
            fs=int(spec.get("size", 150 * u if vertical else 104)),
            line1=f"<b>{lines[0]}</b>", line2=f"<b>{lines[1]}</b>" if len(lines) > 1 and lines[1] else "",
            bx=f"{side}:{int(b.get('x', 70 * u))}px", by=int(b.get("y", 760 * u if vertical else 330)), rot=-4 if side == "right" else 4,
            tail="right" if side == "right" else "left", badge=badge))
        pg.evaluate("document.fonts.ready.then(()=>true)")
        boxes = pg.evaluate("""()=>[...document.querySelectorAll('.head b,.badge')].map(e=>{const r=e.getBoundingClientRect();
            return {kind:e.className||'head',x0:r.left,y0:r.top,x1:r.right,y1:r.bottom,fs:parseFloat(getComputedStyle(e).fontSize)}})""")
        pg.screenshot(path=str(out), type="jpeg", quality=90)
        br.close()
    k = w / lay["W"]                      # المحرك يرسم بمقاس الصيغة (1920×1080 للأفقي) والصورة تُصغَّر إلى w×h
    import io
    frame = Image.open(io.BytesIO(base64.b64decode(img)))
    contrast = [text_contrast(frame, bx, k) for bx in boxes if bx["kind"] == "head"]
    faces = [{**f, "x": f["x"] * k, "y": f["y"] * k, "r": f["r"] * k} for f in lay["faces"]]
    props = [{**p, "x": p["x"] * k, "y": p["y"] * k, "r": p["r"] * k} for p in lay.get("props", [])]
    return out, {"lay": lay, "t": t, "cast": [a["who"] for a in spec["actors"]], "faces": faces, "props": props, "boxes": boxes,
                 "W": w, "H": h, "vertical": vertical, "bytes": out.stat().st_size, "contrast": contrast,
                 "attention": attention(out, faces, boxes, w, h),
                 "moods": [a.get("mood", "happy") for a in spec["actors"]], "words": len(" ".join(lines).split())}


def check(m: dict):
    """قواعد الصورة المصغّرة (CLAUDE.md): الشخصيات كبيرة واضحة، وتعبير قوي، وعنوان 2–4 كلمات بخط كبير،
    ولا نص ولا فقاعة فوق وجه، والملف أقل من 2MB."""
    from .youtube import Check
    c = Check()
    CHARACTERS = bible.CHARACTERS
    for f in m["faces"]:
        for bx in m["boxes"]:
            dx = max(bx["x0"] - f["x"], 0, f["x"] - bx["x1"])
            dy = max(bx["y0"] - f["y"], 0, f["y"] - bx["y1"])
            if (dx * dx + dy * dy) ** .5 < f["r"] * .8:
                what = "الفقاعة" if bx["kind"] == "badge" else "العنوان"
                c.err(f"{what} فوق وجه {CHARACTERS.get(f['who'], {}).get('name', f['who'])}")
    # درس ep010: الفقاعة فوق كلمات العنوان (عنوان عريض + فقاعة في الزاوية نفسها) والمقيّم أعطى 100
    heads = [b for b in m["boxes"] if b["kind"] != "badge"]
    for bd in (b for b in m["boxes"] if b["kind"] == "badge"):
        if any(min(bd["x1"], h["x1"]) - max(bd["x0"], h["x0"]) > 4 and min(bd["y1"], h["y1"]) - max(bd["y0"], h["y0"]) > 4 for h in heads):
            c.err("الفقاعة تغطي كلمات العنوان: انقلها (badge.y / side) أو قصّر العنوان", 20)
    from . import review
    for i in review.frame_issues(m["lay"], 0, m["t"]):            # وجه مقطوع عند الحافة أو مغطّى بغرض
        c.err(i.detail)
    W, H = m["W"], m["H"]
    # ظاهرة = لا يخرج من وجهها عن الإطار أكثر مما تقبله مراجعة التكوين (درس ep006: وجه تجاوز الحافة 11 بكسل
    # من نصف قطر 192 عُدّ «خارج الصورة» بخطأ 30 نقطة، والصحيح تحذير «ملاصق للحافة»)
    over = lambda f: max(-(f["x"] - f["r"]), f["x"] + f["r"] - W, -(f["y"] - f["r"]), f["y"] + f["r"] - H, 0)
    shown = {f["who"] for f in m["faces"] if over(f) <= f["r"] * review.EDGE}
    for who in m["cast"]:
        if who not in shown and not any(i.who == who for i in review.frame_issues(m["lay"], 0, m["t"])):
            c.err(f"{CHARACTERS.get(who, {}).get('name', who)} خارج الصورة: ضاع جزء من القصة", 30)
    for f in m["faces"]:                  # في الصورة المصغّرة هامش أوسع: الخدود والشوارب والأذنان أعرض من دائرة الوجه
        if f["who"] in shown and (f["x"] - 1.4 * f["r"] < 0 or f["x"] + 1.4 * f["r"] > W):
            c.warn(f"وجه {CHARACTERS.get(f['who'], {}).get('name', f['who'])} ملاصق لحافة الصورة")
    for pr in m.get("props", m["lay"].get("props", [])):
        if pr["x"] - pr["r"] * .6 < 0 or pr["x"] + pr["r"] * .6 > W:
            c.warn(f"الغرض «{pr['kind']}» مقطوع عند حافة الصورة")
    short_side = min(m["W"], m["H"])
    big = max((f["r"] for f in m["faces"] if 0 <= f["x"] <= m["W"]), default=0) / short_side
    if big < .13:
        c.warn(f"الوجوه صغيرة ({big:.0%} من الضلع الأقصر): الأفضل ≥13% حتى تُقرأ في الخلاصة", 15)
    if len(m["cast"]) > 1 and len(set(m["moods"])) == 1:
        c.warn("التعبير نفسه على كل الوجوه: التباين (دهشة وضحك مثلاً) يحكي القصة", 5)
    if m.get("vertical", True):
        for f in m["faces"]:              # أسفل الصورة في خلاصة الشورتس يغطيه عنوان الفيديو
            if f["who"] in shown and f["y"] + f["r"] * .5 > SAFE_BOTTOM * H:
                c.warn(f"وجه {CHARACTERS.get(f['who'], {}).get('name', f['who'])} في أسفل الصورة حيث يكتب يوتيوب العنوان")
        for bx in m["boxes"]:
            if bx["y1"] > SAFE_BOTTOM * H:
                c.warn("نص الصورة في أسفلها حيث يكتب يوتيوب العنوان")
    else:                                 # الأفقي: شارة المدة في الزاوية اليمنى السفلى
        tx, ty = TIMESTAMP[0] * W, TIMESTAMP[1] * H
        for f in m["faces"]:
            if f["who"] in shown and f["x"] + f["r"] * .5 > tx and f["y"] + f["r"] * .5 > ty:
                c.warn(f"وجه {CHARACTERS.get(f['who'], {}).get('name', f['who'])} تحت شارة مدة الفيديو")
        for bx in m["boxes"]:
            if bx["x1"] > tx and bx["y1"] > ty:
                c.warn("نص الصورة تحت شارة مدة الفيديو في الزاوية اليمنى السفلى")
    if not set(m["moods"]) & EXPRESSIVE:
        c.warn("لا تعبير قوي على أي وجه")
    if not 2 <= m["words"] <= 4:
        c.warn(f"العنوان على الصورة {m['words']} كلمات، والمطلوب 2–4")
    fs = min((b["fs"] for b in m["boxes"] if b["kind"] == "head"), default=0)
    if fs and fs < (.11 if m.get("vertical", True) else .14) * short_side:
        c.warn(f"خط العنوان {fs:.0f}px صغير على شاشة الهاتف")
    for ct in m.get("contrast", []):     # جولة الأدوات ٥: نص لا يتباين مع ما خلفه لا يُقرأ في الخلاصة
        if max(ct["fill"], ct["edge"]) < MIN_CONTRAST:
            c.warn(f"تباين العنوان مع الخلفية ضعيف ({max(ct['fill'], ct['edge']):.1f} < {MIN_CONTRAST:g})", 10)
    at = m.get("attention")              # جولة الأدوات ٨: خريطة البروز (أين تقع العين أولاً)
    if at:
        if at["peak_on"] == "background":
            c.warn(f"أبرز نقطة في الصورة على الخلفية لا على وجه أو عنوان (x={at['peak'][0]:.0%}, y={at['peak'][1]:.0%})", 10)
        if at["faces"] + at["text"] < ATTENTION_MIN:
            c.warn(f"الوجوه والعنوان يجذبون {at['faces'] + at['text']:.0%} فقط من البروز البصري: الخلفية تشتّت", 5)
    if m["bytes"] > 2_000_000:
        c.err("الملف أكبر من 2MB")
    return c                              # عند التعادل يُقدَّم بديل المؤلف (A)


def variants(ep: dict) -> list[tuple[str, dict]]:
    """بدائل تلقائية للمفاضلة (يوتيوب لا يتيح اختبار A/B للشورتس): كما كتبها المؤلف، وتعبير آخر للبطل
    (أو لقطة قريبة إن كان وحده)، وتقريب أشد قليلاً. أو بدائل المؤلف في youtube.thumbnail_variants."""
    base = (ep.get("youtube") or {}).get("thumbnail")
    if not base:
        return []
    out = [("A", base)]
    extra = (ep.get("youtube") or {}).get("thumbnail_variants") or []
    out += [(chr(ord("B") + i), {**base, **v}) for i, v in enumerate(extra)]
    if not extra:
        lead = ep.get("lead") if any(a["who"] == ep.get("lead") for a in base["actors"]) else base["actors"][0]["who"]
        z = base.get("zoom", [1, 1])
        if len(base["actors"]) == 1:
            out.append(("B", {**base, "shot": "close", "focus": lead}))
        else:
            swap = {"surprised": "laugh", "laugh": "surprised", "happy": "surprised"}
            acts = [{**a, "mood": swap.get(a.get("mood", "happy"), "surprised")} if a["who"] == lead else a for a in base["actors"]]
            out.append(("B", {**base, "actors": acts}))
        out.append(("C", {**base, "zoom": [z[0] * 1.1, z[1] * 1.1]}))
    return out


def preview_sheet(items: list[tuple[str, Path, int]], out: Path, vertical: bool = True) -> Path:
    """البدائل بحجم الخلاصة على الهاتف (كما يراها الأهل وهم يمررون)، وتحت كل واحدة حرفها ودرجتها.
    الشورتس: بطاقة عمودية مع شريط العنوان في الأسفل؛ الأفقي: بطاقة 16:9 مع شارة المدة في الزاوية."""
    from PIL import Image, ImageDraw
    w, h, pad = (300, 533, 24) if vertical else (400, 225, 24)
    sheet = Image.new("RGB", (pad + len(items) * (w + pad), h + 2 * pad + 50), "#f4f1ea")
    d = ImageDraw.Draw(sheet)
    for i, (name, path, score) in enumerate(items):
        x = pad + i * (w + pad)
        card = Image.open(path).convert("RGBA").resize((w, h), Image.LANCZOS)
        band = Image.new("RGBA", (w, h), (0, 0, 0, 0))           # محاكاة رفّ الشورتس: تدرّج داكن وعنوان أبيض في الأسفل
        bd = ImageDraw.Draw(band)
        if vertical:
            y0 = int(h * SAFE_BOTTOM)
            for k in range(h - y0):
                bd.line([(0, y0 + k), (w, y0 + k)], fill=(0, 0, 0, int(150 * k / (h - y0))))
            bd.rounded_rectangle([w - 26, h - 62, w - 14, h - 52], 3, fill=(255, 255, 255, 230))
            bd.rounded_rectangle([60, h - 62, w - 40, h - 52], 3, fill=(255, 255, 255, 230))
        else:
            bd.rounded_rectangle([w - 58, h - 30, w - 8, h - 8], 4, fill=(0, 0, 0, 200))
            bd.text((w - 52, h - 28), "5:00", fill=(255, 255, 255, 255), font_size=16)
        card = Image.alpha_composite(card, band).convert("RGB")
        sheet.paste(card, (x, pad))
        d.text((x + 6, h + pad + 10), f"{name}  {score}/100" + ("  BEST" if i == 0 else ""), fill="#222", font_size=30)
    sheet.save(out, quality=88)
    return out


def problems(ep: dict) -> list[str]:
    """ما يمنع النشر: لا عنوان، أو لا مواصفات للصورة المصغّرة، أو خطأ في العنوان والوسوم والوصف."""
    from . import youtube
    yt = ep.get("youtube") or {}
    if not yt.get("title"):
        return ["لا عنوان"]
    if not yt.get("thumbnail"):
        return ["لا مواصفات للصورة المصغّرة"]
    pk = youtube.package(ep)
    return [e for c in pk.checks.values() for e in c.errors]


def publish(ep: dict, out_dir: str | Path) -> tuple[Path, Path]:
    """يكتب في out_dir:
    <id>.thumbnail.jpg (أفضل بديل)، و<id>.thumbnail.<حرف>.jpg للبدائل، و<id>.thumbnails.jpg (مقارنة بحجم الهاتف)،
    و<id>.youtube.md (العنوان والوصف والوسوم والدرجات وتذكير «مخصص للأطفال»)."""
    import shutil
    from . import youtube
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    pk = youtube.package(ep)
    scored = []
    for name, spec in variants(ep):
        path, m = render(ep, out_dir / f"{ep['id']}.thumbnail.{name}.jpg", spec)
        scored.append((name, path, check(m)))
    scored.sort(key=lambda x: (-max(x[2].score, 0), x[0]))
    img = out_dir / f"{ep['id']}.thumbnail.jpg"
    shutil.copyfile(scored[0][1], img)
    vertical = _vertical(ep)
    sheet = preview_sheet([(n, p, max(c.score, 0)) for n, p, c in scored], out_dir / f"{ep['id']}.thumbnails.jpg", vertical)
    w, h = size(ep)
    head = "يوتيوب شورتس" if vertical else "يوتيوب — الحلقة الكاملة"
    note = ("- الصورة المصغّرة المخصّصة للشورتس تُرفع من YouTube Studio (للحسابات الموثّقة)؛ إن لم يظهر الخيار فاختر أوضح إطار من الفيديو.\n"
            if vertical else
            "- ارفع الصورة المصغّرة من YouTube Studio (تحتاج حساباً موثّقاً).\n"
            "- الفصول تُفعَّل تلقائياً من الطوابع الزمنية في الوصف؛ أبقِ «الفصول التلقائية» مفعّلة أو عطّلها كما تفضّل.\n")
    thumb_lines = [f"- {n}: {max(c.score, 0)}/100" + ("  ← المختارة" if i == 0 else "") +
                   "".join(f"\n    - {x}" for x in c.lines()) for i, (n, _, c) in enumerate(scored)]
    md = out_dir / f"{ep['id']}.youtube.md"
    md.write_text(
        f"# {ep['id']} — {head}\n\n## العنوان\n{pk.title}\n\n## الوصف\n{pk.description}\n\n"
        f"## الوسوم (Tags) — {len(pk.tags)} وسماً، {youtube.tags_length(pk.tags)} حرفاً\n{', '.join(pk.tags)}\n\n"
        f"## الصورة المصغّرة\n{img.name} ({w}×{h}، البديل {scored[0][0]})، والمقارنة بحجم الهاتف في {sheet.name}\n"
        + "\n".join(thumb_lines) + "\n\n## التقييم\n" + pk.report() +
        "\n\n## عند الرفع\n- الجمهور: «نعم، هذا المحتوى مخصّص للأطفال» (Made for Kids).\n" + note,
        encoding="utf-8")
    return img, md
