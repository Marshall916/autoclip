"""كاتب الحلقة: يبني موجّهاً يحمل كل قواعد السلسلة، ويستدعي LLM، ثم يصلح حتى ينجح الفحص.

يعمل بثلاث طرق:
- skeleton(): هيكل فارغ بالمقاطع والمدد ليكتبه إنسان أو وكيل.
- build_prompt(): الموجّه الكامل (يمكن نسخه إلى أي نموذج).
- write(): يستدعي LLM (مدير النماذج في AutoClip افتراضياً) ويعيد المحاولة مع أخطاء الفحص.
"""
from __future__ import annotations

import json
import re
from typing import Callable

from . import bible
from . import template as T
from .script_qa import check

LLMCall = Callable[[str], str]


def skeleton(idea: dict) -> dict:
    """هيكل حلقة: المقاطع بمددها، ولقطات مقترحة متساوية (5–7ث) للتعبئة."""
    F = T.fmt(idea.get("format", T.DEFAULT_FORMAT))
    segs = []
    for s in F.segments:
        n = max(1, round(s.seconds / 6))
        base = s.seconds / n
        shots = [{"seconds": round(base, 2), "note": s.purpose if j == 0 else "", "actors": [], "lines": []} for j in range(n)]
        diff = round(s.seconds - sum(x["seconds"] for x in shots), 2)
        shots[-1]["seconds"] = round(shots[-1]["seconds"] + diff, 2)
        segs.append({"kind": s.kind, "shots": shots})
    return {
        "id": idea.get("id", "ep000"), "title": idea.get("title", ""), "series": bible.SERIES, "format": F.name,
        "age_band": idea.get("age_band", "2-5"), "language": "ar-msa", "target_seconds": F.target_seconds,
        "value": idea.get("value", ""), "new_word": idea.get("new_word", ""),
        "place": idea.get("place", "garden"), "time": idea.get("time", "day"), "lead": idea.get("lead", "nono"),
        "summary": idea.get("summary", ""),
        "song": {"title": "", "hook": "", "bpm": 108, "key": "major", "gestures": []},
        "segments": segs,
    }


def build_prompt(idea: dict, history: list[dict] | None = None) -> str:
    pace = T.PACING[idea.get("age_band", "2-5")]
    chars = "\n".join(f"- {k} ({c['name']}، {c['kind']}، عمره النفسي {c['age']}): {c['traits']}. الدور: {c['role']}"
                      for k, c in bible.CHARACTERS.items())
    places = "، ".join(f"{k} ({p['name']})" for k, p in bible.PLACES.items())
    F = T.fmt(idea.get("format", T.DEFAULT_FORMAT))
    segs = "\n".join(f"{i + 1}. {s.kind} — {s.seconds:g}ث: {s.purpose}" for i, s in enumerate(F.segments))
    vertical = ("\nالصيغة: يوتيوب شورتس عمودي 9:16 (أقل من 3 دقائق). الشاشة ضيقة: ثلاث شخصيات على الأكثر في اللقطة غالباً، "
                "وأول ثانية حركة ومفاجأة بلا مقدمات، والنهاية تشبه صورة البداية ليتكرر المقطع بسلاسة.\n") if F.name == "shorts" else ""
    past = ""
    if history:
        rows = [f"- {h.get('id')}: {h.get('title')} | القيمة: {h.get('value')} | المكان: {h.get('place')} | المحور: {h.get('lead')}"
                for h in history[-T.HISTORY_WINDOW:]]
        past = "الحلقات السابقة (لا تكرر قصتها، ولا تستعمل قيمة أو مكان أو شخصية محورية الحلقة الأخيرة):\n" + "\n".join(rows)
    example = json.dumps(skeleton(idea)["segments"][0], ensure_ascii=False)
    return f"""أنت كاتب ومخرج حلقات أطفال عالمي المستوى لسلسلة «{bible.SERIES_NAME}». اكتب حلقة واحدة كاملة بصيغة JSON فقط.

الجمهور: أطفال {idea.get('age_band', '2-5')} سنوات. اللغة: فصحى مبسطة جداً، كلمات يعرفها الطفل، والجملة {pace.max_words_per_line} كلمات أو أقل.

الفكرة: {idea.get('title', '')}
{idea.get('summary', '')}
القيمة الواحدة: {idea.get('value', '')} | الكلمة الجديدة: {idea.get('new_word', '')} | المكان الرئيسي: {idea.get('place', '')} | الشخصية المحورية: {idea.get('lead', '')}

الشخصيات (استعمل المفاتيح الإنجليزية في who):
{chars}

الأماكن (place): {places}. الأوقات (time): {', '.join(bible.TIMES)}.

{vertical}بنية الحلقة الإلزامية: {len(F.segments)} مقاطع بهذا الترتيب، مجموعها {F.target_seconds:g} ثانية بالضبط:
{segs}

قواعد اللقطات:
- كل لقطة بين {T.ENGINE_MIN_SHOT:g} و{T.ENGINE_MAX_SHOT:g} ثوانٍ، ومتوسط اللقطات {pace.mean_shot[0]:g}–{pace.mean_shot[1]:g}ث. مجموع لقطات كل مقطع يساوي مدته.
- الأسطر يجب أن تتسع لها اللقطة: الكلام {pace.speak_wps:g} كلمة/ث، والغناء {pace.sing_wps:g} كلمة/ث، زائد الوقفات.
- actors: who، x بين 0.1 و0.9، from (اختياري، نقطة الدخول)، mood من {sorted(bible.MOODS)}، action من {sorted(bible.ACTIONS)}، bubble (اختياري) من {sorted(bible.BUBBLES)}.
- lines: who، kind من say|sing|ask|narrate، text، pause_after (ثوانٍ). المتحدث يجب أن يكون في اللقطة.
- effects من {sorted(bible.EFFECTS)}، sfx من {sorted(bible.SFX_MAP)}، music (اختياري) من {sorted(bible.ENGINE_MUSIC)}.
- camera: zoom [من، إلى] بين 1 و1.25، pan [من، إلى] بالبكسل للمشي. shot (اختياري) من {sorted(bible.SHOTS)} مع focus (who) للقريبة؛ إن تُرك يختار المخرج الحجم تلقائياً. note: وصف قصير لما يحدث.
- props (اختياري): أدوات القصة مرئية على الشاشة: kind من {sorted(bible.PROPS)}، إما held_by (شخصية في اللقطة) أو x وy، وbounce للكرة، fly للطائرة الورقية. كل شيء تدور حوله القصة يجب أن يُرى.

قواعد القصة:
- قيمة واحدة تُعرض بالفعل، وتقولها ماما نجمة مرة واحدة في مقطع calm.
- الكلمة الجديدة تُقال {F.new_word} مرات على الأقل، ومنها مرة على لسان lamaa.
- {"سؤال واحد" if F.asks == 1 else "سؤالان"} على الأقل من kind "ask" موجهان للطفل المشاهد، ينتهيان بـ«؟»، ومع pause_after ≥ {pace.pause_min:g}.
- مشكلة صغيرة حقيقية من عالم طفل في الرابعة. الشخصيات تخطئ وتشعر. لا أشرار ولا عنف ولا تخويف ولا منتجات أو علامات تجارية.
- الأغنية: song = {{title، hook (4–8 كلمات فيها الكلمة الجديدة)، bpm بين 100 و115، key "major"، gestures (حركة يد لكل سطر من اللازمة، بكلمات واضحة مثل: الإشارة إلى النفس، الإشارة إلى الصديق، تصفيق، رفع اليدين عالياً، الدوران، القفز، التلويح، العناق — يحوّلها المخرج إلى رقص متزامن)}}. الخطّاف يُغنى (kind "sing") {F.hook_repeats} مرات على الأقل في song_a وsong_b مجتمعين، بنفس اللحن مع تغيير كلمة واحدة بين الأسطر.
- في song_b كل الشخصيات ترقص (action غير idle).
- الإيماءات تجعل الشخصيات حيّة: point عند «أنت/هذه»، point_self عند «أنا»، think عند التفكير، shy وwipe (مسح الدموع) وfists للمشاعر، scrub لمسح الأرض أو التنظيف (لا wipe: تبدو بكاءً)، hug للمصالحة، cheer للفرح بالنجاح. اترك action فارغة إن لم تكن هناك حاجة: المحرك يضيف حركة الكلام والاستماع تلقائياً.
- طبقة فكاهة خفيفة يستمتع بها الأهل أيضاً.
- راوٍ واحد (voice_mode "narrator"): الشخصيات لا تُسمع أصواتها. لكل لقطة غير غنائية فيها lines حقل narration: جملة يرويها الراوي بضمير الغائب بالفصحى المشكولة جزئياً، تقتبس كلام الشخصية («قال نونو: هذه لي!»)، وطولها لا يتجاوز 11 حرفاً لكل ثانية من مدة اللقطة. lines تبقى لوصف من يتكلم ومن يمثّل.

{past}

أعد كائن JSON واحداً بالحقول: id، title، format "{F.name}"، age_band، language "ar-msa"، target_seconds {F.target_seconds:g}، voice_mode "narrator"، value، new_word، place، time، lead، summary، song، segments.
شكل المقطع: {example}
"""


def _extract_json(text: str) -> dict:
    m = re.search(r"```(?:json)?\s*(\{.*\})\s*```", text, re.S)
    raw = m.group(1) if m else text[text.find("{"): text.rfind("}") + 1]
    return json.loads(raw)


def default_llm() -> LLMCall:
    from backend.core.llm_manager import get_llm_manager
    mgr = get_llm_manager()
    return lambda prompt: mgr.call_with_retry(prompt)


def write(idea: dict, history: list[dict] | None = None, llm: LLMCall | None = None,
          max_rounds: int = 3, log: Callable[[str], None] = print) -> tuple[dict, object]:
    """يكتب الحلقة ويصلحها حتى تنجح في الفحص أو تنفد المحاولات. يعيد (الحلقة، تقرير الفحص)."""
    llm = llm or default_llm()
    prompt = build_prompt(idea, history)
    ep, report = None, None
    for rnd in range(1, max_rounds + 1):
        try:
            ep = _extract_json(llm(prompt))
        except (ValueError, json.JSONDecodeError) as e:
            log(f"المحاولة {rnd}: الرد ليس JSON صالحاً ({e})")
            prompt = build_prompt(idea, history) + "\n\nردك السابق لم يكن JSON صالحاً. أعد JSON فقط."
            continue
        ep.setdefault("id", idea.get("id", "ep000"))
        report = check(ep, history)
        log(f"المحاولة {rnd}: {'ناجحة' if report.ok else 'مرفوضة'} ({sum(f.level == 'fail' for f in report.findings)} خطأ)")
        if report.ok:
            return ep, report
        errors = "\n".join(str(f) for f in report.findings if f.level == "fail")
        prompt = (build_prompt(idea, history) + "\n\nهذه نسختك السابقة:\n" + json.dumps(ep, ensure_ascii=False)
                  + "\n\nوفشلت في الفحص بهذه الأخطاء. أصلحها كلها وأعد الحلقة كاملة JSON فقط:\n" + errors)
    if ep is None:
        raise RuntimeError("لم يُرجع النموذج حلقة صالحة")
    return ep, report
