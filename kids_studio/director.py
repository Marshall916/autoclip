"""المخرج: يحوّل episode.json إلى قصة بصيغة المحرك المضمّن (kids_studio/engine).

ما يضيفه فوق نقل الحقول:
- أحجام اللقطات تلقائياً (wide/medium/close) مع focus على المتحدث، وقاعدة تنويع.
- الأدوات (props) كما كتبها الكاتب، ووقت اليوم (tod) للخلفيات التي ترسمه.
- رقص على النبض: في المقاطع الغنائية beat = 60/bpm وt0 = موضع اللقطة داخل الأغنية.
- مقاطع الرقص: كل ممثل بلا حركة يأخذ حركة رقص متناوبة.
- لحن القناة في الخطّاف والشارة والخاتمة.
- مزامنة الشفاه إن وُجد تعليق صوتي (voice.VoiceTrack).
"""
from __future__ import annotations

from . import bible
from . import template as T
from .episode import iter_shots

ACTOR_KEYS = ("who", "x", "y", "from", "yfrom", "mood", "action", "bubble", "bubbleAt", "look", "face", "side")
MAX_SAME_SHOT = 3      # أطول سلسلة متتالية بنفس الحجم
MAX_CLOSE_RUN = 2      # لا أكثر من لقطتين قريبتين متتاليتين


def characters() -> dict:
    out = {}
    for key, c in bible.CHARACTERS.items():
        d = {"kind": c["kind"]}
        if c.get("scarf"):
            d["scarf"] = c["scarf"]
        if c.get("scale", 1.0) != 1.0:
            d["scale"] = c["scale"]
        if c.get("acc"):
            d["acc"] = c["acc"]
        out[key] = d
    return out


def _speakers(shot: dict) -> list[str]:
    out: list[str] = []
    for l in shot.get("lines", []):
        w = l.get("who")
        if l.get("kind") != "narrate" and w and w not in out:
            out.append(w)
    return out


def _loose_prop(shot: dict) -> bool:
    """أداة طائرة أو موضوعة على الأرض هي غالباً محور اللقطة: تبقى ظاهرة في لقطة عامة."""
    return any(p.get("fly") or not p.get("held_by") for p in shot.get("props", []))


TALL_HELD = {"umbrella"}   # أغراض محمولة تعلو الرأس: لا تتسع لها اللقطة القريبة


def _others_acting(shot: dict, who: str) -> bool:
    """في اللقطة شخصية غير المتكلم أعطاها المؤلف حركة: اللقطة المتوسطة أو القريبة على المتكلم ستخرجها."""
    return any(a.get("action") not in (None, "idle") for a in shot.get("actors", []) if a.get("who") != who)


def choose_shot(shot: dict, kind: str, first_in_segment: bool) -> tuple[str, str | None]:
    """حجم اللقطة المقترح وعلى من تتركز، بقواعد الدراسة:
    عام للحركة والمجموعة والغناء والافتتاح، قريب للمشاعر والسؤال الموجه للطفل، متوسط للحوار الفردي."""
    cam = shot.get("camera", {})
    if cam.get("shot"):
        return cam["shot"], cam.get("focus")
    spec = T.SEGMENTS[kind]
    actors = shot.get("actors", [])
    speakers = _speakers(shot)
    moving = any("from" in a and a.get("from") != a.get("x") for a in actors) or any(a.get("action") == "walk" for a in actors)
    if first_in_segment or spec.dance or moving or _loose_prop(shot) or cam.get("pan") or not speakers or len(speakers) > 1:
        return "wide", None
    who = speakers[0]
    me = next((a for a in actors if a.get("who") == who), None)
    if me is None:
        return "wide", None
    asks = any(l.get("kind") == "ask" and l.get("who") == who for l in shot.get("lines", []))
    # درس ep007: لقطة متوسطة على ماما نجمة (المتكلمة) أخرجت مشمش من الإطار وهي تعانق نونو. من أعطاه المؤلف
    # حركة (عناق، تلويح...) جزء من القصة: نُبقي الجميع في الإطار
    if not asks and _others_acting(shot, who):
        return "wide", None
    if asks or me.get("mood") in bible.EMOTIONAL_MOODS or len(actors) == 1:
        # درس ep007: لقطة قريبة على من يحمل مظلة تقطع قبتها فوق الإطار وتضع فقاعة التفكير على عصاها
        if any(p.get("held_by") == who and p.get("kind") in TALL_HELD for p in shot.get("props", [])):
            return "medium", who
        return "close", who
    if spec.song:
        return "wide", None
    return "medium", who


def plan_shots(ep: dict) -> list[tuple[str, str | None]]:
    """أحجام كل اللقطات بالترتيب، بعد قاعدة التنويع."""
    plan, prev = [], None
    for kind, i, shot in iter_shots(ep):
        plan.append((*choose_shot(shot, kind, kind != prev), shot, kind))
        prev = kind
    out: list[tuple[str, str | None]] = []
    run_size, run = None, 0
    for size, focus, shot, kind in plan:
        forced = bool(shot.get("camera", {}).get("shot"))
        sp = _speakers(shot)
        if not forced and size == run_size:
            if size == "close" and run >= MAX_CLOSE_RUN:
                size = "medium"
            elif size == "wide" and run >= MAX_SAME_SHOT and len(sp) == 1 and not T.SEGMENTS[kind].dance and not _loose_prop(shot) \
                    and not shot.get("camera", {}).get("pan") and any(a.get("who") == sp[0] for a in shot.get("actors", [])) \
                    and not _others_acting(shot, sp[0]):
                size, focus = "medium", sp[0]
            elif size == "medium" and run >= MAX_SAME_SHOT:
                size, focus = ("close", focus) if focus else ("wide", None)
        run = run + 1 if size == run_size else 1
        run_size = size
        out.append((size, focus))
    return out


def choreography(ep: dict) -> list[str]:
    """حركات الأغنية المكتوبة (song.gestures) بالترتيب ← حركات المحرك. بلا حركات مفهومة: رقص افتراضي."""
    out = []
    for text in (ep.get("song") or {}).get("gestures", []):
        hits = []
        for word, act in bible.GESTURE_WORDS:
            i = text.find(word)
            if i >= 0 and act not in [a for _, a in hits]:
                hits.append((i, act))
        out += [a for _, a in sorted(hits)]
    # «الإشارة إلى النفس ثم إلى الصديق» تُطابق point مرتين بكلمتين؛ نحذف التكرار المتتالي
    out = [a for k, a in enumerate(out) if k == 0 or a != out[k - 1]]
    return out or list(bible.DANCE_ACTIONS)


def song_beat(ep: dict) -> float:
    bpm = float(ep.get("song", {}).get("bpm", 108) or 108)
    return round(60.0 / max(60.0, min(180.0, bpm)), 4)


SHORTS_SPREAD = 0.55   # نافذة الشورتس العمودية ترى نحو نصف عرض العالم: نقرّب المواضع من المركز
SHORTS_GAP = 0.15      # أقل مسافة بين شخصيتين متجاورتين على الأرض (عرض الشخصية تقريباً)


def vx(x: float) -> float:
    """موضع أفقي في الحلقة الأفقية ← موضعه في نافذة الشورتس (ما كان خارج الإطار يبقى خارجه)."""
    return round(0.5 + (float(x) - 0.5) * SHORTS_SPREAD, 4)


def space_out(actors: list[dict]) -> None:
    """يباعد الشخصيات الواقفة على الأرض داخل الإطار حتى لا تتراكب بعد تقريبها من المركز."""
    ground = sorted((a for a in actors if 0 <= a.get("x", 0.5) <= 1 and a.get("y", 0.84) > 0.6), key=lambda a: a.get("x", 0.5))
    want = SHORTS_GAP if len(ground) <= 3 else SHORTS_GAP * .82   # المجموعة الكبيرة تتقارب أكثر (رقص جماعي)
    for _ in range(20):
        moved = False
        for l, r in zip(ground, ground[1:]):
            gap = r.get("x", .5) - l.get("x", .5)
            if gap < want - 1e-6:
                d = (want - gap) / 2
                l["x"] = round(l.get("x", .5) - d, 4); r["x"] = round(r.get("x", .5) + d, 4); moved = True
        if not moved:
            break


# الانتقالات بين اللقطات (مأخوذة من drawCutTransition في explainer-video، MIT، ومعدّلة للأطفال):
# - cut: قطع مباشر داخل المكان نفسه، كما تفعل مسلسلات الأطفال الكبيرة (بلا إظلام عند كل لقطة)
# - iris: دائرة تنغلق على الشخصية ثم تنفتح على المشهد التالي؛ في أول الحلقة وآخرها وعند تغيّر المكان أو الوقت
# - wipe: أشرطة ملونة مائلة تعبر من اليمين إلى اليسار (اتجاه القراءة العربية)؛ عند دخول الأغنية
# - page: صفحة ورق كريمية تمر صاعدة كقلب صفحة في كتاب قصص؛ عند الخروج من الأغنية وبين فصول القصة
# كلها بلا ومضات، والإضاءة تتغير تدريجياً خلال نصف ثانية تقريباً (آمنة في فحص IRIS)
TRANSITIONS = ("iris", "wipe", "page", "cut")


def _transition(a, b) -> str:
    """a وb: (نوع المقطع، المكان، الوقت، انتقال صريح) للّقطة قبل القطع وبعده."""
    if a[3] in TRANSITIONS:
        return a[3]
    if (a[1], a[2]) != (b[1], b[2]):
        return "iris"
    sa, sb = T.SEGMENTS[a[0]].song, T.SEGMENTS[b[0]].song
    if sb and not sa:
        return "wipe"
    if sa and not sb:
        return "page"
    if a[0] != b[0] and a[0].startswith("act") and b[0].startswith("act"):
        return "page"
    return "cut"


def plan_transitions(scenes: list[dict], marks: list[tuple], shorts: bool = False) -> None:
    """يضع tin/tout في كل مشهد؛ الانتقال الواحد نصفه في آخر اللقطة ونصفه في أول التالية فيتصلان عند القطع.
    الشورتس بلا دائرة في أولها وآخرها (درس ep005): الثانية الأولى حركة لا شاشة داكنة، والنهاية تتصل بالبداية في التكرار."""
    edge = "cut" if shorts else "iris"
    for n, sc in enumerate(scenes):
        sc["tin"] = edge if n == 0 else scenes[n - 1]["tout"]
        sc["tout"] = edge if n == len(scenes) - 1 else _transition(marks[n], marks[n + 1])


def direct(ep: dict, captions: bool = False, voice=None) -> tuple[dict, list[str]]:
    """يعيد (قصة المحرك، ملاحظات). voice: VoiceTrack اختياري من voice.py لمزامنة الشفاه."""
    notes: list[str] = []
    scenes = []
    prev_kind = None
    dance_i = 0
    moves = choreography(ep)
    beat = song_beat(ep)
    seg_t = 0.0
    shots = plan_shots(ep)
    shorts = T.fmt(ep).name == "shorts"
    for n, (kind, i, shot) in enumerate(iter_shots(ep)):
        spec = T.SEGMENTS[kind]
        if kind != prev_kind:
            seg_t = 0.0
        place = shot.get("place", ep.get("place", "garden"))
        time = shot.get("time", ep.get("time", "day"))
        bg, tod = bible.place_background(place, time)
        sc: dict = {
            "background": bg,
            "duration": float(shot["seconds"]),
            "music": shot.get("music", spec.music),
        }
        if tod:
            sc["tod"] = tod
        if spec.theme and kind != prev_kind:
            sc["theme"] = True
        # بطاقات العنوان بخط Baloo Bhaijaan 2: اسم السلسلة ثم اسم الحلقة في الشارة
        if kind == "intro" and i == 0:
            sc["title"] = bible.SERIES_NAME
        elif kind == "intro" and i == 1 and ep.get("title"):
            sc["title"] = ep["title"]
        elif shorts and kind == "hook" and i == 0 and ep.get("title"):
            sc["title"] = ep["title"]   # الشورتس بلا شارة: اسم الحلقة فوق أول لقطة
        size, focus = shots[n]
        if size != "wide":
            sc["shot"] = size
            if focus:
                sc["focus"] = focus
        if shot.get("camera", {}).get("shot"):
            sc["shot_forced"] = True   # حدّده الكاتب: لا يغيّره إصلاح القطع القافز
        cam = shot.get("camera", {})
        if cam.get("zoom"):
            sc["zoom"] = list(cam["zoom"])
        if cam.get("pan"):
            sc["pan"] = list(cam["pan"])
        if cam.get("nofg"):
            sc["nofg"] = True
        if spec.song:
            sc["beat"] = beat
            sc["t0"] = round(seg_t, 3)

        actors = []
        for a in shot.get("actors", []):
            act = {k: v for k, v in a.items() if k in ACTOR_KEYS}
            if act.get("mood") == "thinking" and not act.get("bubble"):
                act["bubble"] = "?"
            # رقص متزامن: كل الشخصيات في اللقطة تؤدي حركة الأغنية نفسها (كما يقلّدها الطفل المشاهد)
            if spec.dance and act.get("action", "idle") == "idle":
                act["action"] = moves[dance_i % len(moves)]
            if shorts:
                for k in ("x", "from"):
                    if k in act:
                        act[k] = vx(act[k])
            actors.append(act)
        if shorts:
            space_out(actors)
        if spec.dance:
            dance_i += 1
        sc["actors"] = actors
        if shot.get("props"):
            sc["props"] = [{k: v for k, v in p.items() if k in bible.PROP_KEYS} for p in shot["props"]]
            if shorts:
                for p in sc["props"]:
                    if "x" in p:
                        p["x"] = vx(p["x"])

        speakers = _speakers(shot)
        if speakers:
            sc["speaker"] = speakers[0]
        if voice is not None and voice.lipsync.get(n):
            sc["lipsync"] = voice.lipsync[n]
        if ep.get("voice_mode") == "narrator" and not spec.song:
            sc["narrated"] = True   # لا حركة أفواه: الراوي وحده يتكلم
            if voice is not None and voice.acting.get(n):
                sc["acting"] = voice.acting[n]
        if shot.get("effects"):
            sc["effects"] = list(shot["effects"])
        sc["sounds"] = sorted({bible.SFX_MAP[s] for s in shot.get("sfx", [])})
        if captions and shot.get("lines"):
            sc["text"] = " ".join(l.get("text", "") for l in shot["lines"])
        scenes.append(sc)
        prev_kind = kind
        seg_t += float(shot["seconds"])

    marks = [(kind, sh.get("place", ep.get("place", "garden")), sh.get("time", ep.get("time", "day")), sh.get("transition"))
             for kind, _, sh in iter_shots(ep)]
    plan_transitions(scenes, marks, shorts)
    used = [s["tout"] for s in scenes[:-1] if s["tout"] != "cut"]
    if used:
        notes.append("الانتقالات: " + "، ".join(f"{k} {used.count(k)}" for k in TRANSITIONS if used.count(k)))
    sizes = [s for s, _ in shots]
    notes.append("أحجام اللقطات: " + "، ".join(f"{k} {sizes.count(k)}" for k in ("wide", "medium", "close")))
    if captions:
        notes.append("الترجمة النصية مفعّلة للمراجعة فقط: المحرك يطيل المشهد ليتسع للنص، فقد تتغير المدة")
    if voice is None or voice.path is None:
        notes.append("بلا تعليق صوتي: الأسطر محفوظة في الحلقة، والفم يتحرك بإيقاع عام (استعمل --voice)")
    story = {"characters": characters(), "scenes": scenes, "format": T.fmt(ep).name,
             "meta": {"episode": ep.get("id"), "title": ep.get("title"), "series": bible.SERIES}}
    return story, notes
