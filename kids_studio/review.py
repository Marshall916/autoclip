"""مراجعة التكوين قبل الإخراج: هل تظهر وجوه الشخصيات كاملة وواضحة في كل لقطة؟

تعلّمنا هذا من الحلقة ep005: في المعاينة كانت شخصية نصف خارج الإطار، وغطّت التفاحة وجه نونو في الصورة
المصغّرة، ولم ينتبه لذلك إلا من نظر إلى الصور. المحرك الآن يسجّل موضع كل وجه وكل غرض على الشاشة
(window.layout)، وهذه الوحدة تقيسها في ثلاث لحظات من كل لقطة وتبلّغ عن:
- cut: وجه يخرج جزء كبير منه عن حافة الإطار.
- covered: غرض فوق وجه (الأغراض المحمولة في اليد مسموحة ما دامت لا تغطي العينين والفم).
- crowded: وجهان متراكبان حتى يختفي أحدهما خلف الآخر.
- blocked: غرض كبير على الأرض (قلعة رملية...) أمام جسد شخصية فيحجبه (من ep006: القلعة غطّت بطن دبدوب ونونو
  في الختام ولم يلتقطها الفحص لأنه كان ينظر إلى الوجوه فقط).
- bubble_cut: فقاعة فكرة/كلام نصفها خارج الإطار (درس ep011s: «؟» دبدوب عند x=.7 في الشورتس).
- prop_cut: غرض على الأرض نصفه خارج الإطار (كومة البذرة في ep007s)، أو غرض في اليد مقطوع عند الحافة (فانوس ep008).
- edge: الوجه كامل لكن الجسد (أذن، ذراع، كتف) مقطوع عند الحافة: الجار «نصفه خارج» في لقطات الشخصين المتوسطة (ep008).
- missing: شخصية أعطاها المؤلف حركة في اللقطة لكنها خارج الإطار طوال اللقطة (من ep007: لقطة متوسطة على المتكلمة
  أخرجت مشمش وهي تعانق؛ كان الفحص يعدّ «خارج الإطار كلياً» مقبولاً دائماً).
لا تُوقف الإخراج: تطبع تحذيرات في preview وmake، والأمر review يعرضها وحدها.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

SAMPLES = (.25, .5, .75)   # أجزاء مدة اللقطة التي نفحصها
EDGE = .45                 # يُقبل خروج 45٪ من نصف قطر الوجه عن الحافة (أذن أو خد)، لا أكثر
CORE = .7                  # منطقة العينين والفم: 70٪ من نصف قطر الوجه
BODY = 2.6                 # الجسد يمتد من أسفل الوجه حتى نحو 2.6 نصف قطر تحته
BIG = .6                   # الغرض «كبير» إذا كان نصف قطره ≥ 60٪ من نصف قطر الوجه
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


OUT = 1.9                  # خروج 1.9 نصف قطر عن الحافة = الوجه خارج الإطار كلياً
SIL = 1.3                  # الصورة الظلية (أذنان، خصلتا القطة، الذراعان) تمتد نحو 1.3 نصف قطر عن مركز الوجه
SIL_OVERLAP = .2           # درس ep010s: تداخل الصور الظلية لشخصين متجاورين بأكثر من 20٪ (قيس: لقطات الأربعة في ep010s 0.21–0.24، الثلاثة ≤ 0.12) = «overlap» (ازدحام الأربعة في الإطار العمودي)
SIL_CLIP = .1              # درس ep008: جسد مقطوع عند الحافة بأكثر من 10٪ من نصف القطر والوجه كامل = «edge» (الجار نصفه خارج)


def off_frame(f: dict, W: float, H: float) -> float:
    """كم يخرج الوجه عن حافة الإطار (0 = داخله كله)."""
    return max(-(f["x"] - f["r"]), f["x"] + f["r"] - W, -(f["y"] - f["r"]), f["y"] + f["r"] - H, 0)


def frame_issues(lay: dict, shot: int, t: float) -> list[Issue]:
    """يفحص تخطيط إطار واحد (ما تعيده window.layout)."""
    W, H, out = lay["W"], lay["H"], []
    faces = lay["faces"]
    for f in faces:
        name = NAMES.get(f["who"], f["who"])
        over = off_frame(f, W, H)
        if over >= f["r"] * OUT:
            continue                       # خارج اللقطة كلياً: مقبول (ليست في هذه اللقطة)
        if over > f["r"] * EDGE:
            out.append(Issue(shot, t, "cut", f["who"], f"وجه {name} مقطوع عند حافة الإطار"))
        elif max(f["r"] * SIL - f["x"], f["x"] + f["r"] * SIL - W, 0) > f["r"] * SIL_CLIP:
            out.append(Issue(shot, t, "edge", f["who"], f"جسد {name} مقطوع عند حافة الإطار (الوجه كامل)"))
        for p in lay["props"]:
            d = math.hypot(p["x"] - f["x"], p["y"] - f["y"])
            if d < f["r"] * CORE + p["r"] * .5:
                out.append(Issue(shot, t, "covered", f["who"], f"الغرض «{p['kind']}» يغطي وجه {name}"))
            elif body_blocked(f, p):
                out.append(Issue(shot, t, "blocked", f["who"], f"الغرض «{p['kind']}» يحجب جسد {name}"))
    for p in lay["props"]:                 # درس ep007: كومة البذرة نصفها خارج الإطار العمودي (x=.75 في الشورتس)
        tall = p.get("held_by") and p["kind"] == "umbrella" and 0 <= p["x"] <= W and p["y"] - p["r"] * .6 < 0   # قبة المظلة فوق الإطار
        held_cut = p.get("held_by") and p["kind"] != "umbrella" and (p["x"] - p["r"] * .4 < 0 or p["x"] + p["r"] * .4 > W)   # ep008: الفانوس في اليد عند الحافة
        if tall or held_cut or not p.get("held_by") and 0 <= p["x"] <= W and (p["x"] - p["r"] * .6 < 0 or p["x"] + p["r"] * .6 > W):
            out.append(Issue(shot, t, "prop_cut", p["kind"], f"الغرض «{p['kind']}» مقطوع عند حافة الإطار"))
    for bub in lay.get("bubbles", []):     # درس ep011s: فقاعة «؟» دبدوب مقصوصة عند حافة الإطار العمودي
        if bub["x"] - bub["r"] * .5 < 0 or bub["x"] + bub["r"] * .5 > W or bub["y"] - bub["r"] * .5 < 0:
            out.append(Issue(shot, t, "bubble_cut", bub["who"], f"فقاعة {NAMES.get(bub['who'], bub['who'])} مقطوعة عند حافة الإطار"))
    for i, a in enumerate(faces):
        for b in faces[i + 1:]:
            if math.hypot(a["x"] - b["x"], a["y"] - b["y"]) < CROWD * min(a["r"], b["r"]):
                out.append(Issue(shot, t, "crowded", a["who"],
                                 f"وجها {NAMES.get(a['who'], a['who'])} و{NAMES.get(b['who'], b['who'])} متراكبان"))
            elif (ov := body_overlap(a, b)) > SIL_OVERLAP:   # درس ep010s: لقطات الأربعة في الإطار العمودي
                out.append(Issue(shot, t, "overlap", a["who"],
                                 f"جسدا {NAMES.get(a['who'], a['who'])} و{NAMES.get(b['who'], b['who'])} متداخلان ({ov:.0%} من الصورة الظلية)"))
    return out


def body_overlap(a: dict, b: dict) -> float:
    """كم من عرض الصورة الظلية الأصغر (أذنان وذراعان: SIL نصف قطر عن المركز) يغطيه جار يقف بجانبه على الارتفاع نفسه.
    0 = لا تلامس، 1 = أحدهما أمام الآخر تماماً. يُحسب أفقياً فقط حين يتقاطع الجسدان رأسياً (الوجه إلى القدمين)."""
    wa, wb = a["r"] * SIL, b["r"] * SIL
    dx = min(a["x"] + wa, b["x"] + wb) - max(a["x"] - wa, b["x"] - wb)
    if dx <= 0:
        return 0.0
    ya, yb = (a["y"] - a["r"], a["y"] + a["r"] * BODY), (b["y"] - b["r"], b["y"] + b["r"] * BODY)
    if min(ya[1], yb[1]) - max(ya[0], yb[0]) <= 0:
        return 0.0
    return dx / (2 * min(wa, wb))


def body_blocked(f: dict, p: dict) -> bool:
    """غرض أرضي كبير (لا تحمله شخصية) يقف أمام جسدها: يتقاطع أفقياً مع الجسد، وقمّته فوق قدميه."""
    if p.get("held_by") or p["r"] < BIG * f["r"]:
        return False
    top, feet = p["y"] - p["r"] * .9, f["y"] + f["r"] * BODY
    return abs(p["x"] - f["x"]) < f["r"] * .8 + p["r"] * .45 and f["y"] + f["r"] < p["y"] and top < feet


def story_issues(story: dict, pg) -> list[Issue]:
    """يفحص كل لقطات القصة في صفحة المحرك المفتوحة؛ ويُبقي مشكلة واحدة لكل (لقطة، نوع، شخصية)."""
    seen, out = set(), []
    for i, sc in enumerate(story["scenes"]):
        # من يمشي أو يطير إلى موضعه يصل عند 55٪ من مدة اللقطة: لا نحاسبه على الحافة قبل وصوله
        entering = {a["who"] for a in sc.get("actors", []) if a.get("from") is not None and a["from"] != a.get("x")}
        acting = {a["who"] for a in sc.get("actors", []) if a.get("action") not in (None, "idle")}
        seen_on = set()
        for k in SAMPLES:
            t = round(sc["duration"] * k, 2)
            lay = pg.evaluate("([s,i,t])=>window.layout(s,i,t)", [story, i, t])
            seen_on |= {f["who"] for f in lay["faces"] if off_frame(f, lay["W"], lay["H"]) < f["r"] * OUT}
            for iss in frame_issues(lay, i, t):
                if iss.kind in ("cut", "edge", "overlap") and iss.who in entering and k < .6:
                    continue   # التداخل أثناء الدخول (نجمة تمرّ أمام صديقها وهي تطير إلى مكانها) مقصود ولحظي
                key = (iss.shot, iss.kind, iss.who)
                if key not in seen:
                    seen.add(key)
                    out.append(iss)
        for who in sorted(acting - seen_on):
            out.append(Issue(i, round(sc["duration"] * .5, 2), "missing", who,
                             f"{NAMES.get(who, who)} في اللقطة بحركة «{next(a['action'] for a in sc['actors'] if a['who'] == who)}» لكنها خارج الإطار"))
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
    story = {"format": "shorts" if thumbnail._vertical(ep) else "episode", "characters": director.characters(),
             "scenes": [thumbnail._scene(ep, spec)]}
    t = float(spec.get("t", 2.2))
    with sync_playwright() as p:
        b, pg = make.open_page(p)
        try:
            return frame_issues(pg.evaluate("([s,i,t])=>window.layout(s,i,t)", [story, 0, t]), 0, t)
        finally:
            b.close()


# ---------- درس ep005 الثاني: القطع القافز (jump cut)
# لقطتان متتاليتان فيهما الشخصيات نفسها في المواضع والأحجام نفسها تقريباً: يبدو القطع خطأً لا انتقالاً.
# كشف الإعلام لم يجد إلا 10 قطعات من 28 لهذا السبب. القاعدة المهنية: كل قطع يغيّر حجم اللقطة أو التكوين.
JUMP_SIZE = 1.25   # الشخصيات نفسها بالترتيب نفسه وحجم وجوهها تغيّر أقل من 25٪ = قطع قافز، مهما انزاحت
                   # (القياس على ep005: انزياح بنصف قطر وجه أو أكثر بالحجم نفسه يبدو للعين اهتزازاً لا لقطة جديدة)


def is_jump(a: dict, b: dict) -> bool:
    """a: تخطيط آخر إطار في اللقطة، b: أول إطار في التالية."""
    fa, fb = {f["who"]: f for f in a["faces"] if _inside(f, a)}, {f["who"]: f for f in b["faces"] if _inside(f, b)}
    if not fa or set(fa) != set(fb):
        return False
    if sorted(fa, key=lambda w: fa[w]["x"]) != sorted(fb, key=lambda w: fb[w]["x"]):
        return False                      # تبدّل الترتيب: تكوين جديد
    return all(1 / JUMP_SIZE < fb[w]["r"] / f["r"] < JUMP_SIZE for w, f in fa.items())


def _inside(f: dict, lay: dict) -> bool:
    return -f["r"] < f["x"] < lay["W"] + f["r"] and -f["r"] < f["y"] < lay["H"] + f["r"]


def _pair(story: dict, pg, n: int) -> bool:
    if n < 0 or n + 1 >= len(story["scenes"]) or story["scenes"][n].get("tout", "cut") != "cut":
        return False
    d = story["scenes"][n]["duration"]
    lay = lambda i, t: pg.evaluate("([s,i,t])=>window.layout(s,i,t)", [story, i, t])
    return is_jump(lay(n, d - .04), lay(n + 1, .04))


def jump_cuts(story: dict, pg) -> list[int]:
    return [n for n in range(len(story["scenes"]) - 1) if _pair(story, pg, n)]


def fix_jump_cuts(story: dict, pg) -> list[str]:
    """يغيّر حجم اللقطة الثانية في كل قطع قافز (قريبة على المتكلم، أو واسعة، أو متوسطة) ويقيس من جديد،
    ولا يقبل تغييراً يصنع قطعاً قافزاً مع اللقطة التالية. اللقطات التي حدّد الكاتب حجمها لا تُمس."""
    notes = []
    for n in jump_cuts(story, pg):
        sc = story["scenes"][n + 1]
        if sc.get("shot_forced") or not _pair(story, pg, n):   # ربما أصلحه تغيير اللقطة السابقة
            continue
        who = sc.get("focus") or sc.get("speaker") or next((a["who"] for a in sc.get("actors", [])), None)
        old = (sc.get("shot"), sc.get("focus"))
        prev = story["scenes"][n].get("shot", "wide")
        tries = [("close", who), ("wide", None), ("medium", who)] if prev != "close" else [("wide", None), ("medium", who)]
        acting = any(a.get("action") not in (None, "idle") for a in sc.get("actors", []) if a["who"] != who)
        for size, focus in tries:
            if size != "wide" and (not who or acting):     # درس ep007: لا نُخرج من الإطار شخصية لها حركة
                continue
            sc.pop("shot", None); sc.pop("focus", None)
            if size != "wide":
                sc["shot"], sc["focus"] = size, focus
            if not _pair(story, pg, n) and not _pair(story, pg, n + 1):
                notes.append(f"اللقطة {n + 2}: {old[0] or 'wide'} ← {size}" + (f" على {NAMES.get(focus, focus)}" if focus else ""))
                break
        else:
            sc.pop("shot", None); sc.pop("focus", None)
            if old[0]:
                sc["shot"] = old[0]
            if old[1]:
                sc["focus"] = old[1]
    return notes


def direct_fixes(story: dict) -> list[str]:
    """تصحيحات المخرج بعد القياس على الشاشة (تُطبَّق على القصة قبل الإخراج)."""
    from playwright.sync_api import sync_playwright
    from .engine import make
    with sync_playwright() as p:
        b, pg = make.open_page(p)
        try:
            notes = fix_jump_cuts(story, pg)
            left = jump_cuts(story, pg)
        finally:
            b.close()
    out = []
    if notes:
        out.append("قطع قافز أُصلح بتغيير حجم اللقطة: " + "، ".join(notes))
    if left:
        out.append("! قطع قافز باقٍ عند اللقطات: " + "، ".join(str(n + 2) for n in left))
    return out
