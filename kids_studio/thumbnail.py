"""صورة مصغّرة (Thumbnail) للشورتس: لقطة من المحرك نفسه + عنوان عربي كبير وفقاعة كلام.

المواصفات في الحلقة: youtube.thumbnail = {scene: مشهد محرك واحد (actors، background...)، headline، badge، t}.
المقاس عمودي 1080×1920 (JPEG أقل من 2MB كما يشترط يوتيوب). النص يُرسم في المتصفح فيتشكّل الحرف العربي صحيحاً.
"""
from __future__ import annotations

import base64
from pathlib import Path

from . import bible, director
from . import template as T

SIZE = T.FORMATS["shorts"].size


def _scene(ep: dict, spec: dict) -> dict:
    """مشهد المصغّرة بنفس معالجة المخرج للشورتس (تقريب المواضع والمباعدة)."""
    place = spec.get("place", ep.get("place", "garden"))
    bg, tod = bible.place_background(place, spec.get("time", ep.get("time", "day")))
    actors = [dict(a) for a in spec["actors"]]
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
            sc[k] = spec[k]
    sc["zoom"] = spec.get("zoom", [1, 1])     # صورة ثابتة: بلا حركة كاميرا
    if spec.get("shot"):
        sc["shot"], sc["focus"] = spec["shot"], spec.get("focus")
    return sc


HTML = """<meta charset="utf-8"><style>{fonts}
html,body{{margin:0;width:{w}px;height:{h}px;overflow:hidden}}
.bg{{position:absolute;inset:0;background:url(data:image/jpeg;base64,{img}) center/cover}}
.shade{{position:absolute;left:0;right:0;top:0;height:46%;background:linear-gradient(rgba(30,20,70,.38),rgba(30,20,70,0))}}
.head{{position:absolute;left:50px;right:50px;top:{top}px;direction:rtl;text-align:center;font:800 {fs}px/1.12 'Baloo Bhaijaan 2',sans-serif;
  color:#ffe14d;-webkit-text-stroke:22px #3b1d6e;paint-order:stroke fill;text-shadow:0 14px 0 rgba(40,20,80,.35)}}
.head span{{display:block;color:#fff}}
.badge{{position:absolute;{bx};top:{by}px;direction:rtl;background:#fff;border:12px solid #ff8a3d;border-radius:70px;padding:18px 54px 26px;
  font:800 104px/1 'Baloo Bhaijaan 2',sans-serif;color:#e8590c;box-shadow:0 16px 0 rgba(40,20,80,.25);transform:rotate({rot}deg)}}
.badge:after{{content:"";position:absolute;bottom:-46px;{tail}:90px;border:24px solid transparent;border-top:34px solid #ff8a3d}}
</style><div class="bg"></div>
<div class="head">{line1}<span>{line2}</span></div>{badge}"""


def render(ep: dict, out: str | Path) -> Path:
    from playwright.sync_api import sync_playwright
    from .engine import make

    spec = (ep.get("youtube") or {}).get("thumbnail")
    if not spec:
        raise ValueError("الحلقة بلا youtube.thumbnail")
    story = {"format": "shorts", "characters": director.characters(), "scenes": [_scene(ep, spec)]}
    lines = spec["headline"] if isinstance(spec["headline"], list) else [spec["headline"], ""]
    w, h = SIZE
    b = spec.get("badge") or {}
    side = b.get("side", "right")
    badge = f'<div class="badge">{b["text"]}</div>' if b.get("text") else ""
    out = Path(out)
    with sync_playwright() as p:
        br, pg = make.open_page(p)
        img = base64.b64encode(make.grab(pg, story, 0, float(spec.get("t", 2.2)))).decode()
        br.close()
        br = p.chromium.launch()
        pg = br.new_page(viewport={"width": w, "height": h})
        pg.set_content(HTML.format(
            fonts=make.font_faces(), w=w, h=h, img=img, top=int(spec.get("top", 150)), fs=int(spec.get("size", 150)),
            line1=lines[0], line2=lines[1] if len(lines) > 1 else "",
            bx=f"{side}:{int(b.get('x', 70))}px", by=int(b.get("y", 760)), rot=-4 if side == "right" else 4,
            tail="right" if side == "right" else "left", badge=badge))
        pg.evaluate("document.fonts.ready.then(()=>true)")
        pg.screenshot(path=str(out), type="jpeg", quality=90)
        br.close()
    return out


def tags_length(tags: list[str]) -> int:
    """طول حقل الوسوم كما يحسبه يوتيوب: الفواصل، وعلامتا تنصيص حول الوسم الذي فيه مسافة."""
    return sum(len(t) + (2 if " " in t else 0) for t in tags) + max(len(tags) - 1, 0)


def problems(ep: dict) -> list[str]:
    yt = ep.get("youtube") or {}
    out = []
    if not yt.get("title"):
        out.append("لا عنوان")
    elif len(yt["title"]) > 100:
        out.append(f"العنوان {len(yt['title'])} حرفاً والحد 100")
    tags = yt.get("tags") or []
    if len(tags) < 8:
        out.append(f"{len(tags)} وسوم فقط (8 على الأقل)")
    if tags_length(tags) > 500:
        out.append(f"الوسوم {tags_length(tags)} حرفاً والحد 500")
    if not yt.get("thumbnail"):
        out.append("لا مواصفات للصورة المصغّرة")
    return out


def publish(ep: dict, out_dir: str | Path) -> tuple[Path, Path]:
    """يكتب <id>.thumbnail.jpg و<id>.youtube.md (العنوان والوسوم) في out_dir."""
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    yt = ep["youtube"]
    img = render(ep, out_dir / f"{ep['id']}.thumbnail.jpg")
    md = out_dir / f"{ep['id']}.youtube.md"
    md.write_text(f"# {ep['id']} — يوتيوب شورتس\n\n## العنوان\n{yt['title']}\n\n## الوسوم (Tags)\n{', '.join(yt['tags'])}\n\n"
                  f"## الصورة المصغّرة\n{img.name} (1080×1920)\n\n## عند الرفع\n- الجمهور: «نعم، هذا المحتوى مخصّص للأطفال» (Made for Kids).\n",
                  encoding="utf-8")
    return img, md
