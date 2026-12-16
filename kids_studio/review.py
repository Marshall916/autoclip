"""مراجعة التكوين قبل الإخراج: هل تظهر وجوه الشخصيات كاملة وواضحة في كل لقطة؟

تعلّمنا هذا من الحلقة ep005: في المعاينة كانت شخصية نصف خارج الإطار، وغطّت التفاحة وجه نونو في الصورة
المصغّرة، ولم ينتبه لذلك إلا من نظر إلى الصور. المحرك الآن يسجّل موضع كل وجه وكل غرض على الشاشة
(window.layout)، وهذه الوحدة تقيسها في ثلاث لحظات من كل لقطة وتبلّغ عن:
- cut: وجه يخرج جزء كبير منه عن حافة الإطار.
- covered: غرض فوق وجه (الأغراض المحمولة في اليد مسموحة ما دامت لا تغطي العينين والفم).
- crowded: وجهان متراكبان حتى يختفي أحدهما خلف الآخر.
لا تُوقف الإخراج: تطبع تحذيرات في preview وmake، والأمر review يعرضها وحدها.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

SAMPLES = (.25, .5, .75)   # أجزاء مدة اللقطة التي نفحصها
EDGE = .45                 # يُقبل خروج 45٪ من نصف قطر الوجه عن الحافة (أذن أو خد)، لا أكثر
CORE = .7                  # منطقة العينين والفم: 70٪ من نصف قطر الوجه
CROWD = .55                # مسافة بين مركزي وجهين أقل من 55٪ من نصف القطر الأصغر = أحدهما مختفٍ


@dataclass
class Issue:
    shot: int
    t: float
    kind: str
    who: str
    detail: str

    def text(self) -> str:
        return f"اللقطة {self.shot + 1} ({self.t:.1f}ث): {self.detail}"


NAMES = {"nono": "نونو", "mishmish": "مشمش", "dabdoub": "دبدوب", "lamaa": "لمعة", "mama": "ماما نجمة"}


def frame_issues(lay: dict, shot: int, t: float) -> list[Issue]:
    """يفحص تخطيط إطار واحد (ما تعيده window.layout)."""
    W, H, out = lay["W"], lay["H"], []
    faces = lay["faces"]
    for f in faces:
        name = NAMES.get(f["who"], f["who"])
        over = max(-(f["x"] - f["r"]), f["x"] + f["r"] - W, -(f["y"] - f["r"]), f["y"] + f["r"] - H, 0)
        if over >= f["r"] * 1.9:
            continue                       # خارج اللقطة كلياً: مقبول (ليست في هذه اللقطة)
        if over > f["r"] * EDGE:
            out.append(Issue(shot, t, "cut", f["who"], f"وجه {name} مقطوع عند حافة الإطار"))
        for p in lay["props"]:
            d = math.hypot(p["x"] - f["x"], p["y"] - f["y"])
            if d < f["r"] * CORE + p["r"] * .5:
                out.append(Issue(shot, t, "covered", f["who"], f"الغرض «{p['kind']}» يغطي وجه {name}"))
    for i, a in enumerate(faces):
        for b in faces[i + 1:]:
            if math.hypot(a["x"] - b["x"], a["y"] - b["y"]) < CROWD * min(a["r"], b["r"]):
                out.append(Issue(shot, t, "crowded", a["who"],
                                 f"وجها {NAMES.get(a['who'], a['who'])} و{NAMES.get(b['who'], b['who'])} متراكبان"))
    return out


def story_issues(story: dict, pg) -> list[Issue]:
    """يفحص كل لقطات القصة في صفحة المحرك المفتوحة؛ ويُبقي مشكلة واحدة لكل (لقطة، نوع، شخصية)."""
    seen, out = set(), []
    for i, sc in enumerate(story["scenes"]):
        # من يمشي أو يطير إلى موضعه يصل عند 55٪ من مدة اللقطة: لا نحاسبه على الحافة قبل وصوله
        entering = {a["who"] for a in sc.get("actors", []) if a.get("from") is not None and a["from"] != a.get("x")}
        for k in SAMPLES:
            t = round(sc["duration"] * k, 2)
            for iss in frame_issues(pg.evaluate("([s,i,t])=>window.layout(s,i,t)", [story, i, t]), i, t):
                if iss.kind == "cut" and iss.who in entering and k < .6:
                    continue
                key = (iss.shot, iss.kind, iss.who)
                if key not in seen:
                    seen.add(key)
                    out.append(iss)
    return out


def check_story(story: dict) -> list[Issue]:
    from playwright.sync_api import sync_playwright
    from .engine import make
    with sync_playwright() as p:
        b, pg = make.open_page(p)
        try:
            return story_issues(story, pg)
        finally:
            b.close()


def report(issues: list[Issue], label: str = "التكوين") -> str:
    if not issues:
        return f"✓ {label}: كل الوجوه ظاهرة وواضحة"
    return f"! {label}: {len(issues)} ملاحظة\n" + "\n".join("  - " + i.text() for i in issues)


def check_thumbnail(ep: dict) -> list[Issue]:
    """الصورة المصغّرة: لا شيء يغطي وجه شخصية ولا وجه خارج الإطار (قاعدة CLAUDE.md)."""
    spec = (ep.get("youtube") or {}).get("thumbnail")
    if not spec:
        return []
    from playwright.sync_api import sync_playwright
    from . import director, thumbnail
    from .engine import make
    story = {"format": "shorts", "characters": director.characters(), "scenes": [thumbnail._scene(ep, spec)]}
    t = float(spec.get("t", 2.2))
    with sync_playwright() as p:
        b, pg = make.open_page(p)
        try:
            return frame_issues(pg.evaluate("([s,i,t])=>window.layout(s,i,t)", [story, 0, t]), 0, t)
        finally:
            b.close()
