"""المخرج: يحوّل episode.json إلى قصة بصيغة محرك cartoon-studio.

يطبق قواعد التصميم التي لا يدعمها المحرك مباشرة:
- تعابير جديدة (غاضب، فخور، مفكر) تُقرّب إلى أقرب تعبير متاح، و«مفكر» يأخذ فقاعة «؟».
- مقاطع الرقص: كل ممثل بلا حركة يأخذ حركة رقص متناوبة.
- لحن القناة في الخطّاف والشارة والخاتمة.
- الأماكن التي ليس لها خلفية خاصة بعد تُقرّب وتُسجَّل في الملاحظات.
"""
from __future__ import annotations

from . import bible
from . import template as T
from .episode import iter_shots


def characters() -> dict:
    out = {}
    for key, c in bible.CHARACTERS.items():
        d = {"kind": c["kind"]}
        if c.get("scarf"):
            d["scarf"] = c["scarf"]
        if c.get("scale", 1.0) != 1.0:
            d["scale"] = c["scale"]
        out[key] = d
    return out


def direct(ep: dict, captions: bool = False) -> tuple[dict, list[str]]:
    """يعيد (قصة المحرك، ملاحظات التقريب)."""
    notes: list[str] = []
    approx_places: set[str] = set()
    approx_moods: set[str] = set()
    scenes = []
    prev_kind = None
    dance_i = 0
    for kind, i, shot in iter_shots(ep):
        spec = T.SEGMENTS[kind]
        place = shot.get("place", ep.get("place", "garden"))
        time = shot.get("time", ep.get("time", "day"))
        p = bible.PLACES[place]
        if p["approx"]:
            approx_places.add(p["name"])
        sc: dict = {
            "background": p["bg"][time],
            "duration": float(shot["seconds"]),
            "music": shot.get("music", spec.music),
        }
        if spec.theme and kind != prev_kind:
            sc["theme"] = True
        cam = shot.get("camera", {})
        if cam.get("zoom"):
            sc["zoom"] = list(cam["zoom"])
        if cam.get("pan"):
            sc["pan"] = list(cam["pan"])
        if cam.get("nofg"):
            sc["nofg"] = True

        actors = []
        for a in shot.get("actors", []):
            act = {k: v for k, v in a.items() if k in ("who", "x", "y", "from", "yfrom", "mood", "action", "bubble", "bubbleAt", "look", "face", "side")}
            mood = act.get("mood")
            if mood in bible.MOOD_FALLBACK:
                approx_moods.add(mood)
                act["mood"] = bible.MOOD_FALLBACK[mood]
                if mood == "thinking" and not act.get("bubble"):
                    act["bubble"] = "?"
            if spec.dance and act.get("action", "idle") == "idle":
                act["action"] = bible.DANCE_ACTIONS[dance_i % len(bible.DANCE_ACTIONS)]
                dance_i += 1
            actors.append(act)
        sc["actors"] = actors

        speakers = [l.get("who") for l in shot.get("lines", []) if l.get("kind") != "narrate" and l.get("who")]
        if speakers:
            sc["speaker"] = speakers[0]
        if shot.get("effects"):
            sc["effects"] = list(shot["effects"])
        sc["sounds"] = sorted({bible.SFX_MAP[s] for s in shot.get("sfx", [])})
        if captions and shot.get("lines"):
            sc["text"] = " ".join(l.get("text", "") for l in shot["lines"])
        scenes.append(sc)
        prev_kind = kind

    if approx_places:
        notes.append("أماكن بلا خلفية خاصة بعد (المرحلة 2)، استُعملت خلفية قريبة: " + "، ".join(sorted(approx_places)))
    if approx_moods:
        notes.append("تعابير قُرّبت حتى تُرسم في المرحلة 2: " + "، ".join(f"{m}←{bible.MOOD_FALLBACK[m]}" for m in sorted(approx_moods)))
    if captions:
        notes.append("الترجمة النصية مفعّلة للمراجعة فقط: المحرك يطيل المشهد ليتسع للنص، فقد تتغير المدة")
    notes.append("لا تعليق صوتي ولا غناء بعد (المرحلة 3): الأسطر محفوظة في الحلقة وتُستعمل لاحقاً")
    story = {"characters": characters(), "scenes": scenes,
             "meta": {"episode": ep.get("id"), "title": ep.get("title"), "series": bible.SERIES}}
    return story, notes
