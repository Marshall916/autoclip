"""فحص سيناريو الحلقة قبل الإخراج (KIDS_TOOL_DESIGN.md §6، §8).

كل نتيجة Finding بمستوى fail (يمنع الإخراج) أو warn (تنبيه).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from statistics import mean

from . import bible, narration
from . import template as T
from .episode import all_text, count_phrase, count_word, iter_lines, iter_shots, normalize, shot_seconds, words

# حركات تشغل اليدين: غرض محمول فيها يرتفع مع اليد أمام الوجه (درس ep009: الكوب غطّى وجه دبدوب وهو يصفّق)
HANDS_BUSY = ("clap", "arms_up", "cheer", "wave", "spin", "hug")


@dataclass
class Finding:
    level: str   # fail | warn
    code: str
    message: str
    where: str = ""

    def __str__(self) -> str:
        mark = "✗" if self.level == "fail" else "!"
        loc = f" [{self.where}]" if self.where else ""
        return f"{mark} {self.code}{loc}: {self.message}"


@dataclass
class Report:
    findings: list[Finding] = field(default_factory=list)
    metrics: dict = field(default_factory=dict)

    def fail(self, code, msg, where=""):
        self.findings.append(Finding("fail", code, msg, where))

    def warn(self, code, msg, where=""):
        self.findings.append(Finding("warn", code, msg, where))

    @property
    def ok(self) -> bool:
        return not any(f.level == "fail" for f in self.findings)

    def to_dict(self) -> dict:
        return {"ok": self.ok, "metrics": self.metrics,
                "findings": [f.__dict__ for f in self.findings]}

    def text(self, label: str = "السيناريو") -> str:
        head = f"✓ {label} مقبول" if self.ok else f"✗ {label} مرفوض"
        lines = [head] + [f"  {k}: {v}" for k, v in self.metrics.items()] + [f"  {f}" for f in self.findings]
        return "\n".join(lines)


def _shingles(text: str, n: int = 3) -> set[tuple[str, ...]]:
    w = words(text)
    return {tuple(w[i:i + n]) for i in range(max(0, len(w) - n + 1))}


def similarity(a: dict, b: dict) -> float:
    """تشابه جاكارد بين نصي حلقتين على ثلاثيات الكلمات."""
    sa, sb = _shingles(all_text(a)), _shingles(all_text(b))
    return len(sa & sb) / len(sa | sb) if sa and sb else 0.0


def check(ep: dict, history: list[dict] | None = None) -> Report:
    r = Report()
    age = ep.get("age_band", "2-5")
    if age not in T.PACING:
        r.fail("age_band", f"فئة عمرية غير معروفة: {age}")
        return r
    pace = T.PACING[age]

    # ---- الحقول الأساسية
    for key in ("id", "title", "value", "new_word", "place", "lead", "song", "segments"):
        if not ep.get(key):
            r.fail("missing", f"الحقل «{key}» مفقود")
    if not r.ok:
        return r
    if ep["place"] not in bible.PLACES:
        r.fail("place", f"مكان غير معروف: {ep['place']}")
    if ep["lead"] not in bible.CHARACTERS:
        r.fail("lead", f"شخصية محورية غير معروفة: {ep['lead']}")
    song = ep["song"]
    if not song.get("hook"):
        r.fail("song", "الأغنية بلا خطّاف (hook)")

    # ---- البنية والمدة
    kinds = [s.get("kind") for s in ep["segments"]]
    F = T.fmt(ep)
    expected = [s.kind for s in F.segments]
    if kinds != expected:
        r.fail("structure", f"ترتيب المقاطع يجب أن يكون {expected}، وجدنا {kinds}")
    for seg in ep["segments"]:
        spec = {s.kind: s for s in F.segments}.get(seg.get("kind"))
        if not spec:
            continue
        got = sum(float(s.get("seconds", 0)) for s in seg.get("shots", []))
        if abs(got - spec.seconds) > T.SEGMENT_TOLERANCE:
            r.fail("segment_time", f"المدة {got:g}ث والمطلوب {spec.seconds:g}ث ±{T.SEGMENT_TOLERANCE:g}", seg["kind"])
        if not seg.get("shots"):
            r.fail("empty_segment", "مقطع بلا لقطات", seg["kind"])
    target = float(ep.get("target_seconds", F.target_seconds))
    total = sum(shot_seconds(ep))
    if abs(total - target) > T.TOTAL_TOLERANCE:
        r.fail("duration", f"المدة الكلية {total:g}ث والمطلوب {target:g}ث ±{T.TOTAL_TOLERANCE:g}")
    elif total - target > T.TOTAL_TOLERANCE - T.RENDER_PAD:      # على الحافة: الإخراج يزيد قليلاً فيرفضه فحص الفيديو
        r.fail("duration", f"المدة الكلية {total:g}ث على حافة الحد ({target:g}+{T.TOTAL_TOLERANCE:g}): الإخراج يضيف نحو "
                           f"{T.RENDER_PAD:g}ث فيُرفض الفيديو؛ قصّر لقطة")
    if F.max_seconds and total > F.max_seconds:
        r.fail("platform", f"المدة {total:g}ث تتجاوز حد يوتيوب شورتس {F.max_seconds:g}ث")

    # ---- الإيقاع
    secs = shot_seconds(ep)
    if secs:
        avg = mean(secs)
        lo, hi = pace.mean_shot
        r.metrics.update(total_seconds=round(total, 2), shots=len(secs), mean_shot=round(avg, 2),
                         min_shot=min(secs), max_shot=max(secs))
        if not lo <= avg <= hi:
            r.warn("pacing", f"متوسط اللقطة {avg:.1f}ث خارج {lo:g}–{hi:g}ث")
    for kind, i, shot in iter_shots(ep):
        where = f"{kind}#{i + 1}"
        s = float(shot.get("seconds", 0))
        floor = max(pace.min_shot, T.ENGINE_MIN_SHOT)
        if s < floor:
            r.fail("short_shot", f"لقطة {s:g}ث أقصر من {floor:g}ث", where)
        elif s > T.ENGINE_MAX_SHOT:
            r.warn("long_shot", f"لقطة {s:g}ث أطول من {T.ENGINE_MAX_SHOT:g}ث", where)
        _check_shot(r, ep, shot, kind, where, pace)

    # ---- الأغنية: الخطّاف والرقص
    sung = all_text(ep, ("sing",))
    hook_n = count_phrase(sung, song["hook"])
    r.metrics["hook_repeats"] = hook_n
    if hook_n < F.hook_repeats:
        r.fail("hook", f"الخطّاف «{song['hook']}» يُغنى {hook_n} مرات والمطلوب {F.hook_repeats} على الأقل")
    for seg in ep["segments"]:
        spec = T.SEGMENTS.get(seg.get("kind"))
        if spec and spec.song and not any(l.get("kind") == "sing" for s in seg["shots"] for l in s.get("lines", [])):
            r.fail("song_missing", "مقطع غنائي بلا أسطر غناء", seg["kind"])
        if spec and spec.dance:
            idle = [f"{seg['kind']}#{i + 1}" for i, s in enumerate(seg["shots"])
                    if s.get("actors") and all(a.get("action", "idle") == "idle" for a in s["actors"])]
            if idle:
                r.warn("dance", f"لقطات رقص بلا حركة (سيضيفها المخرج تلقائياً): {', '.join(idle)}")
    if song.get("gestures") is None or len(song.get("gestures", [])) < 2:
        r.warn("gestures", "حدد حركتي يد على الأقل للّازمة في song.gestures")

    # ---- الكلمة الجديدة والأسئلة والقيمة
    text = all_text(ep)
    nw = count_word(text, ep["new_word"])
    r.metrics["new_word_count"] = nw
    if nw < F.new_word:
        r.fail("new_word", f"الكلمة الجديدة «{ep['new_word']}» وردت {nw} مرات والمطلوب {F.new_word}")
    lamaa_says = sum(count_word(l.get("text", ""), ep["new_word"]) for _, _, l in iter_lines(ep) if l.get("who") == "lamaa")
    if lamaa_says < 1:
        r.warn("lamaa_word", "لمعة لا تقول الكلمة الجديدة. هي مرآة الطفل وتكررها")
    asks = [(k, i, l) for k, i, l in iter_lines(ep) if l.get("kind") == "ask"]
    good_asks = [a for a in asks if a[2].get("text", "").strip().endswith(("؟", "?"))
                 and float(a[2].get("pause_after", 0)) >= pace.pause_min]
    r.metrics["asks_with_pause"] = len(good_asks)
    if len(good_asks) < F.asks:
        r.fail("asks", f"{len(good_asks)} سؤال مباشر للطفل مع وقفة ≥{pace.pause_min:g}ث، والمطلوب {F.asks}")
    calm_text = " ".join(l.get("text", "") for k, _, l in iter_lines(ep) if k in ("calm", "outro"))
    if count_word(calm_text, ep["value"].split()[-1]) == 0 and not ep.get("value_line"):
        r.warn("value", "القيمة لا تُذكر في الختام. أضف جملة تلخصها في مقطع calm")

    # ---- المحظورات
    for phrase in bible.BANNED_PHRASES:
        if count_phrase(text, phrase):
            r.fail("banned", f"عبارة محظورة: {phrase}")
    banned = {normalize(w) for w in bible.BANNED_WORDS}
    hits = sorted({w for w in words(text) if w in banned})
    if hits:
        r.fail("banned", f"كلمات محظورة: {', '.join(hits)}")

    # ---- التنوع مقابل الحلقات السابقة (حماية من «المحتوى غير الأصيل»)
    if history:
        prev = history[-1]
        for key, label in (("value", "القيمة"), ("place", "المكان"), ("lead", "الشخصية المحورية")):
            if prev.get(key) and prev.get(key) == ep.get(key):
                r.fail("repeat", f"{label} «{ep[key]}» نفس الحلقة السابقة ({prev.get('id')})")
        sims = [(similarity(ep, h), h.get("id", "?")) for h in history[-T.HISTORY_WINDOW:]]
        top, who = max(sims)
        r.metrics["max_similarity"] = round(top, 3)
        if top >= T.SIMILARITY_FAIL:
            r.fail("similar", f"النص يشبه الحلقة {who} بنسبة {top:.0%}")
        elif top >= T.SIMILARITY_WARN:
            r.warn("similar", f"النص قريب من الحلقة {who} ({top:.0%})")
    return r


def _check_shot(r: Report, ep: dict, shot: dict, kind: str, where: str, pace) -> None:
    misplaced = [k for k in ("shot", "focus", "zoom", "pan") if k in shot]
    if misplaced:
        r.warn("camera_keys", f"{'، '.join(misplaced)} خارج camera فلن يقرأها المخرج: ضعها داخل camera", where)
    for a in shot.get("actors", []):
        if a.get("who") not in bible.CHARACTERS:
            r.fail("actor", f"شخصية غير معروفة: {a.get('who')}", where)
        if a.get("mood", "happy") not in bible.MOODS:
            r.fail("mood", f"تعبير غير معروف: {a.get('mood')}", where)
        if a.get("action", "idle") not in bible.ACTIONS:
            r.fail("action", f"حركة غير معروفة: {a.get('action')}", where)
        if a.get("bubble") and a["bubble"] not in bible.BUBBLES:
            r.fail("bubble", f"فقاعة غير معروفة: {a['bubble']}", where)
        x = a.get("x", 0.5)
        if not 0.08 <= float(x) <= 0.92:
            r.warn("framing", f"{a.get('who')} على حافة الإطار (x={x})", where)
    if shot.get("place") and shot["place"] not in bible.PLACES:
        r.fail("place", f"مكان غير معروف: {shot['place']}", where)
    if shot.get("time") and shot["time"] not in bible.TIMES:
        r.fail("time", f"وقت غير معروف: {shot['time']}", where)
    for e in shot.get("effects", []):
        if e not in bible.EFFECTS:
            r.fail("effect", f"مؤثر بصري غير معروف: {e}", where)
    for s in shot.get("sfx", []):
        if s not in bible.SFX_MAP:
            r.fail("sfx", f"مؤثر صوتي غير معروف: {s}", where)
    if shot.get("music") and shot["music"] not in bible.ENGINE_MUSIC:
        r.fail("music", f"موسيقى غير معروفة: {shot['music']}", where)
    present = {a.get("who") for a in shot.get("actors", [])}
    for p in shot.get("props", []):
        if p.get("kind") not in bible.PROPS:
            r.fail("prop", f"أداة غير معروفة: {p.get('kind')}", where)
        extra = set(p) - bible.PROP_KEYS
        if extra:
            r.warn("prop_keys", f"حقول أداة غير مدعومة: {sorted(extra)}", where)
        if p.get("held_by") and p["held_by"] not in present:
            r.fail("prop_holder", f"{p['held_by']} يمسك {p.get('kind')} وهو ليس في اللقطة", where)
        elif p.get("held_by"):
            # درس ep009: من يصفّق أو يرفع ذراعيه وفي يده كوب يرفع الكوب أمام وجهه (المراجعة رأته يغطي الوجه)
            act = next((a.get("action", "idle") for a in shot.get("actors", []) if a.get("who") == p["held_by"]), "idle")
            if act in HANDS_BUSY:
                r.warn("prop_gesture", f"{p['held_by']} يمسك {p.get('kind')} وهو يؤدي {act}: الغرض يرتفع أمام الوجه — احذفه من هذه اللقطة أو غيّر الحركة", where)
        if not p.get("held_by") and "x" not in p:
            r.warn("prop_place", f"أداة {p.get('kind')} بلا x ولا held_by", where)
    cam = shot.get("camera", {})
    if cam.get("shot") and cam["shot"] not in bible.SHOTS:
        r.fail("shot", f"حجم لقطة غير معروف: {cam['shot']}", where)
    if cam.get("shot") == "close" and not cam.get("focus"):
        r.fail("shot_focus", "لقطة قريبة بلا focus", where)
    if cam.get("focus") and cam["focus"] not in present:
        r.fail("shot_focus", f"focus على {cam['focus']} وهو ليس في اللقطة", where)

    # الأسطر: طول الجملة وهل تتسع لها اللقطة بكلام بطيء
    need = 0.0
    on_screen = {a.get("who") for a in shot.get("actors", [])}
    for line in shot.get("lines", []):
        n = len(words(line.get("text", "")))
        lk = line.get("kind", "say")
        if lk not in ("say", "sing", "ask", "narrate"):
            r.fail("line_kind", f"نوع سطر غير معروف: {lk}", where)
        if lk != "narrate" and line.get("who") not in bible.CHARACTERS:
            r.fail("speaker", f"متحدث غير معروف: {line.get('who')}", where)
        elif lk != "narrate" and line.get("who") not in on_screen:
            r.warn("offscreen", f"{line.get('who')} يتكلم وهو ليس في اللقطة", where)
        if n > pace.max_words_per_line:
            r.warn("long_line", f"سطر من {n} كلمات (الحد {pace.max_words_per_line}): {line.get('text')}", where)
        need += n / (pace.sing_wps if lk == "sing" else pace.speak_wps) + float(line.get("pause_after", 0)) + 0.25
    secs = float(shot.get("seconds", 0))
    if need > secs + 0.5:
        r.fail("overfull", f"الأسطر تحتاج ~{need:.1f}ث واللقطة {secs:g}ث", where)
    # وضع الراوي: كل لقطة فيها كلام تُروى، والرواية تتسع للقطة
    if ep.get("voice_mode") == "narrator" and not T.SEGMENTS[kind].song:
        text = shot.get("narration", "").strip()
        spoken = [l for l in shot.get("lines", []) if l.get("kind") in ("say", "ask", "narrate")]
        if spoken and not text:
            r.warn("narration", "لقطة فيها كلام بلا narration (لن يُسمع شيء)", where)
        if text:
            room = max(secs, 4) - narration.START - narration.TAIL
            est = narration.estimate(text)
            if est > room * narration.MAX_SPEEDUP:
                r.fail("narration_long", f"الرواية ~{est:.1f}ث واللقطة تتسع لـ{room:.1f}ث: اختصر «{text}»", where)
            elif est > room:
                r.warn("narration_long", f"الرواية ~{est:.1f}ث ستُسرَّع قليلاً لتتسع لـ{room:.1f}ث", where)
