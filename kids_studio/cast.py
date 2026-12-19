"""مراجعة تصميم الشخصيات وديناميكية الحركة بعد كل حلقة (طلب المستخدم الدائم، 2026-12).

`python -m kids_studio cast -o <dir> [--episode ep.json]` يرسم كل شخصية وحدها في كل حركة ويقيس حركة رأسها إطاراً
بإطار من window.layout (موضع الوجه ونصف قطره وعرضه إلى طوله، ونسخ ضبابية الحركة)، ثم يكتب:
- `cast.md`: جدول المقاييس وما تجاوز الحدود (مع عدد مرات استعمال الحركة في الحلقة إن أُعطيت)؛
- `cast.faces.jpg`: كل شخصية بكل تعبير في لقطة قريبة (تصميم الوجوه: هل يُقرأ كل تعبير؟ هل يختلف عن غيره؟)؛
- `cast.motion.jpg`: شريط عشرة إطارات لكل حركة (القوس والتوقيت والمط والضغط والصورة الظلية).

المقاييس (وحدتها نصف قطر الوجه، لكل إطار بـ30 إطاراً في الثانية):
- pop: أكبر تغيّر مفاجئ في سرعة الرأس بين إطارين. قفزة في إطار واحد = «طقطقة» تراها العين (كان 0.69 في hop).
- thin: نسبة الوقت الذي يكون فيه عرض الشخصية أقل من نصف طولها (الدوران كان 36٪ خطاً رفيعاً).
- ghost: أكبر مسافة بين نسختين متتاليتين من ضبابية الحركة: إن كبرت ظهرت عينان مزدوجتان (شبح) عند الهبوط.
- life: حركة الرأس في الإيماءة ÷ حركته واقفاً. 1.0 = الذراع وحدها تتحرك والجسد تمثال.
- slide: انزلاق القدم المرتكزة أثناء المشي الفعلي (متوسط حركتها الأفقية في الإطار بنصف قطر الوجه). القدم على الأرض لا تنزلق.
الصور لعين المراجِع: المقاييس لا تحكم على الجمال، وما تراه العين يُسجَّل في CAST_REVIEW.md.
"""
from __future__ import annotations

import io
import json
import math
from collections import Counter
from pathlib import Path

FPS = 30
SECS = 3.0
START = 1.0          # بعد دخول الإيماءة (easeOutBack ينتهي عند 0.5ث)
MOODS = ("happy", "laugh", "surprised", "sad", "crying", "worried", "shy", "angry", "proud", "thinking", "sleepy")
ACTIONS = ("idle", "walk", "hop", "jump", "cheer", "spin", "wave", "clap", "arms_up", "point", "hug", "scrub")
GESTURES = ("wave", "clap", "arms_up", "point", "hug", "scrub")
LIMITS = {"pop": .35, "thin": .10, "ghost": .06, "life": 1.8, "slide": .03}
NAMES = {"nono": "نونو", "mishmish": "مشمش", "dabdoub": "دبدوب", "lamaa": "لمعة", "mama": "ماما نجمة"}

_RAW = "([s,t,w])=>{window.layout(s,0,t);return LAYOUT.faces.filter(f=>f.who===w).map(f=>[f.x,f.y,f.r,f.w??1])}"
_FEET = "([s,t,w])=>{const L=window.layout(s,0,t);return {feet:L.feet.filter(f=>f.who===w).map(f=>[f.k,f.x,f.lift]),r:(L.faces.filter(f=>f.who===w).slice(-1)[0]||{r:1}).r}}"


def scene(cast: dict, who: str, action: str = "idle", mood: str = "happy", shot: str = "wide") -> dict:
    sc = {"background": "day", "duration": START + SECS + 1, "shot": shot, "focus": who, "still": True, "nofg": True,
          "actors": [{"who": who, "x": .5, "mood": mood, "action": action}], "props": []}
    return {"format": "episode", "characters": cast, "scenes": [sc]}


def measure(pg, cast: dict, who: str, action: str, secs: float = SECS) -> dict:
    """مقاييس حركة رأس شخصية واحدة في حركة واحدة."""
    st = scene(cast, who, action)
    frames = [pg.evaluate(_RAW, [st, START + k / FPS, who]) for k in range(int(secs * FPS))]
    last = [f[-1] for f in frames]
    r = sum(f[2] for f in last) / len(last) or 1
    v = [math.hypot(b[0] - a[0], b[1] - a[1]) / r for a, b in zip(last, last[1:])]
    pop = max((abs(b - a) for a, b in zip(v, v[1:])), default=0)
    ghost = max((math.hypot(q[0] - p[0], q[1] - p[1]) / r for f in frames for p, q in zip(f, f[1:])), default=0)
    return {"who": who, "action": action, "motion": round(sum(v) / len(v), 4), "pop": round(pop, 3),
            "thin": round(sum(f[3] < .5 for f in last) / len(last), 3), "min_w": round(min(f[3] for f in last), 2),
            "ghost": round(ghost, 3)}


def slide(pg, cast: dict, who: str, secs: float = 2.5) -> float | None:
    """انزلاق القدم المرتكزة (lift < 2) في مشية حقيقية من x=.15 إلى x=.85، بنصف قطر الوجه لكل إطار. None للنجوم."""
    if cast.get(who, {}).get("kind") == "star":
        return None
    st = scene(cast, who, "idle")
    st["scenes"][0]["actors"][0].update({"from": .15, "x": .85})
    prev, moves = None, []
    for k in range(int(.5 * FPS), int((.5 + secs) * FPS)):
        L = pg.evaluate(_FEET, [st, k / FPS, who])
        cur = {f[0]: (f[1], f[2]) for f in L["feet"]}
        if prev:
            moves += [abs(cur[j][0] - prev[j][0]) / L["r"] for j in cur if j in prev and cur[j][1] < 2 and prev[j][1] < 2]
        prev = cur
    return round(sum(moves) / len(moves), 4) if moves else 0.0


def add_life(rows: list[dict]) -> list[dict]:
    idle = {r["who"]: r["motion"] for r in rows if r["action"] == "idle"}
    for r in rows:
        if r["action"] in GESTURES and r["who"] in idle:
            r["life"] = round(r["motion"] / (idle[r["who"]] or 1e-6), 2)
    return rows


def issues(rows: list[dict], cast: dict | None = None) -> list[str]:
    """ما تجاوز الحدود، بالعربية. النجوم أيضاً تُحاسب على life منذ المراجعة ٢: لا أذرع لها فالجسد كله يومئ (starGesture)."""
    out = []
    for r in rows:
        name, a = NAMES.get(r["who"], r["who"]), r["action"]
        if r["pop"] > LIMITS["pop"]:
            out.append(f"{name}/{a}: قفزة مفاجئة في حركة الرأس ({r['pop']:.2f} > {LIMITS['pop']}) — اجعل المط والضغط والسرعة متصلة")
        if r["thin"] > LIMITS["thin"]:
            out.append(f"{name}/{a}: الشخصية خط رفيع {r['thin']:.0%} من الوقت (أقل عرض {r['min_w']}) — لا تُقرأ صورتها الظلية")
        if r["ghost"] > LIMITS["ghost"]:
            out.append(f"{name}/{a}: نسخ ضبابية الحركة متباعدة ({r['ghost']:.2f} > {LIMITS['ghost']}) — يظهر وجه مزدوج")
        if "life" in r and r["life"] < LIMITS["life"]:
            out.append(f"{name}/{a}: الجسد لا يشارك في الإيماءة (حركة الرأس {r['life']}× الوقوف) — يبدو تمثالاً تتحرك ذراعه")
        if a == "walk" and (r.get("slide") or 0) > LIMITS["slide"]:
            out.append(f"{name}/walk: القدم المرتكزة تنزلق على الأرض ({r['slide']} > {LIMITS['slide']}) — المشية «تتزحلق»")
    return out


def usage(ep: dict | None) -> Counter:
    """كم مرة استُعملت كل حركة وكل مزاج في الحلقة: نبدأ المراجعة بالأكثر ظهوراً على الشاشة."""
    c: Counter = Counter()
    for g in (ep or {}).get("segments", []):
        for sh in g.get("shots", []):
            for a in sh.get("actors", []):
                c["action:" + a.get("action", "idle")] += 1
                c["mood:" + a.get("mood", "happy")] += 1
    return c


def review(pg, cast: dict, who: list[str] | None = None, actions=ACTIONS, secs: float = SECS) -> list[dict]:
    rows = [measure(pg, cast, w, a, secs) for w in (who or list(cast)) for a in actions]
    for r in rows:
        if r["action"] == "walk":
            r["slide"] = slide(pg, cast, r["who"])
    return add_life(rows)


def _grab(pg, st, t):
    from PIL import Image
    from .engine import make
    return Image.open(io.BytesIO(make.grab(pg, st, 0, t))).convert("RGB")


FACE_DIST_MIN = 30   # أقل مسافة هامنغ (dHash 16×16 = 256 بت) بين بصمتَي تعبيرين لكي يُعدّا مختلفين من بعيد (الجولة ٧: ImageHash).
                     # معايرة ep011: أزواج تُقرأ مختلفة بالعين 31–43 (دبدوب سعيد/قلق 31)، وأزواج تُقرأ متطابقة 12–22 (ماما نجمة باكية/قلقة 12)
FACE_PX = 64         # حجم الوجه في قائمة الهاتف: نصغّر لبّ الوجه إلى 64 بكسل قبل البصمة


def face_distances(faces: dict[str, "Image.Image"], size: int = FACE_PX) -> list[tuple[str, str, int]]:
    """مسافة البصمة الإدراكية (dHash من ImageHash، BSD-2) بين كل زوجين من تعابير شخصية واحدة، على لبّ الوجه
    (العينان والفم) بعد تصغيره إلى حجم صورة مصغّرة في قائمة الهاتف. المسافة الصغيرة = تعبيران لا يفرّقهما الطفل من بعيد.
    لماذا dHash 16 لا pHash 8؟ قياس 2026-12-19: pHash على الوجه كله يرى شكل الرأس والخلفية (نجمة سعيدة/حزينة = 0)،
    وتدرّجات dHash الدقيقة ترى الحاجبين والفم (نونو سعيد/قلق 43، لمعة سعيدة/حزينة 26)."""
    import imagehash
    hs = {m: imagehash.dhash(im.resize((size, size)), 16) for m, im in faces.items()}
    ms = list(hs)
    return [(a, b, int(hs[a] - hs[b])) for i, a in enumerate(ms) for b in ms[i + 1:]]


def similar_faces(dist: dict[str, list[tuple[str, str, int]]], limit: int = FACE_DIST_MIN) -> list[str]:
    return [f"{NAMES.get(w, w)}: «{a}» و«{b}» متشابهان من بعيد (مسافة {d} < {limit})"
            for w, rows in dist.items() for a, b, d in rows if d < limit]


def faces_sheet(pg, cast: dict, out: Path) -> tuple[Path, dict[str, list[tuple[str, str, int]]]]:
    from PIL import Image, ImageDraw
    W_, H_ = 240, 276
    S = Image.new("RGB", (W_ * len(MOODS), (H_ + 22) * len(cast) + 22), "white")
    d = ImageDraw.Draw(S)
    for c, m in enumerate(MOODS):
        d.text((c * W_ + 8, 4), m, fill="black")
    dist = {}
    for r, w in enumerate(cast):
        crops = {}
        for c, m in enumerate(MOODS):
            st = scene(cast, w, mood=m, shot="close")
            f = pg.evaluate(_RAW, [st, 1.3, w])[-1]
            R = f[2] * 1.9
            im = _grab(pg, st, 1.3).crop((int(f[0] - R), int(f[1] - R), int(f[0] + R), int(f[1] + R * 1.3)))
            c0 = int(R - f[2])                              # لبّ الوجه (±نصف القطر حول المركز) للبصمة
            crops[m] = im.crop((c0, c0, int(R + f[2]), int(R + f[2])))
            S.paste(im.resize((W_, H_)), (c * W_, 22 + r * (H_ + 22)))
        d.text((6, 22 + r * (H_ + 22) + H_ + 4), w, fill="black")
        dist[w] = face_distances(crops)
    S.save(out, quality=88)
    return out, dist


def motion_sheet(pg, cast: dict, out: Path, who=("nono", "dabdoub"), actions=ACTIONS, n=10) -> Path:
    from PIL import Image, ImageDraw
    T = 180
    rows = [(w, a) for w in who if w in cast for a in actions]
    S = Image.new("RGB", (T * n + 90, T * len(rows)), "white")
    d = ImageDraw.Draw(S)
    for r, (w, a) in enumerate(rows):
        st = scene(cast, w, a)
        d.text((T * n + 6, r * T + T // 2), f"{w}\n{a}", fill="black")
        for k in range(n):
            im = _grab(pg, st, START + k * .1).crop((560, 200, 1360, 1000)).resize((T, T))
            S.paste(im, (k * T, r * T))
    S.save(out, quality=85)
    return out


def table(rows: list[dict], use: Counter | None = None) -> str:
    head = "| الشخصية | الحركة | مرات في الحلقة | motion | pop | thin | ghost | life | slide |\n|---|---|---|---|---|---|---|---|---|\n"
    line = lambda r: (f"| {NAMES.get(r['who'], r['who'])} | {r['action']} | {(use or {}).get('action:' + r['action'], '')} | "
                      f"{r['motion']} | {r['pop']} | {r['thin']} | {r['ghost']} | {r.get('life', '')} | {r.get('slide', '') if r.get('slide') is not None else ''} |")
    return head + "\n".join(line(r) for r in rows)


def run(out_dir: str | Path, ep: dict | None = None) -> tuple[Path, list[str]]:
    from playwright.sync_api import sync_playwright
    from .director import characters
    from .engine import make
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    cast = (ep or {}).get("characters") or characters()
    with sync_playwright() as p:
        b, pg = make.open_page(p)
        rows = review(pg, cast)
        _, dist = faces_sheet(pg, cast, out / "cast.faces.jpg")
        motion_sheet(pg, cast, out / "cast.motion.jpg")
        b.close()
    found, use = issues(rows, cast) + similar_faces(dist), usage(ep)
    md = ["# مراجعة الشخصيات والحركة", "",
          f"الحدود: pop ≤ {LIMITS['pop']}، thin ≤ {LIMITS['thin']:.0%}، ghost ≤ {LIMITS['ghost']}، life ≥ {LIMITS['life']} (الإيماءات)، slide ≤ {LIMITS['slide']} (المشي)", ""]
    if use:
        top = ", ".join(f"{k.split(':')[1]} ×{v}" for k, v in use.most_common() if k.startswith("mood:"))
        md += [f"الأمزجة في الحلقة: {top}", ""]
    md += ["## ما تجاوز الحدود", ""] + ([f"- {x}" for x in found] or ["- لا شيء ✓"]) + ["", "## المقاييس", "", table(rows, use), "",
           f"## تمايز التعابير من بعيد (dHash 256 بت على لبّ الوجه بـ{FACE_PX} بكسل، الحد {FACE_DIST_MIN})", ""] + [
              f"- {NAMES.get(w, w)}: أقرب زوجين " + ", ".join(f"{a}/{b}={d}" for a, b, d in sorted(rows_, key=lambda x: x[2])[:3])
              for w, rows_ in dist.items()] + ["",
           "## انظر بعينك", "", "- cast.faces.jpg: هل يُقرأ كل تعبير من بعيد؟ هل يختلف عن جاره؟ هل يناسب طفلاً (لا سخرية ولا تهديد)؟",
           "- cast.motion.jpg: أقواس الحركة، التحضير والمتابعة، المط والضغط، صورة ظلية واضحة في كل إطار.", ""]
    (out / "cast.md").write_text("\n".join(md), encoding="utf-8")
    (out / "cast.json").write_text(json.dumps({"rows": rows, "faces": dist}, ensure_ascii=False, indent=1), encoding="utf-8")
    return out / "cast.md", found
