"""حزمة يوتيوب (للشورتس وللحلقة الكاملة): عنوان مُقيَّم، ووصف يُكتب آلياً، ووسوم تُكمَّل وتُنظَّف.

كل ما هنا يُشتق من الحلقة نفسها (القيمة، والكلمة الجديدة، والأغنية، والشخصيات، وسؤال الطفل)، فلا يحتاج المؤلف
إلا إلى العنوان والصورة المصغّرة. والفحوص تمنع ما يضرّ قناة أطفال: أسماء علامات تجارية لقنوات أخرى في الوسوم
(بيانات وصفية مضلِّلة، تخالف سياسة يوتيوب)، وكلمات الإثارة، ودعوة الطفل للتعليق (التعليقات مغلقة في «مخصص للأطفال»).

الأرقام: العنوان ≤100 حرف، ويُفضَّل ≤70، والكلمة المفتاحية في أول 40 حرفاً (ما يظهر في خلاصة الشورتس على الهاتف).
الوسوم 15–20 ومجموعها ≤500 حرف. الوصف: أول سطر يحمل الكلمة المفتاحية، وثلاثة هاشتاغات (يعرض يوتيوب أول ثلاثة فوق العنوان).
الحلقة الكاملة (5 دقائق) يُضاف إلى وصفها فهرس فصول من أقسامها: يشترط يوتيوب أن يبدأ الأول عند 0:00،
وألا تقل الفصول عن ثلاثة، وألا يقصر فصل عن 10 ثوانٍ، وإلا تجاهل الفهرس كله.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

from . import bible
from . import template as T

TITLE_MAX, TITLE_IDEAL, TITLE_FRONT = 100, 70, 40
TAGS_MIN, TAGS_MAX, TAGS_CHARS, TAG_LEN = 15, 20, 500, 30

# وسوم دائمة للسلسلة: الأعمّ أولاً
TAG_BANK = ["أغاني أطفال", "كرتون أطفال", "رسوم متحركة للأطفال", "تعليم الأطفال", "قصص أطفال", "أناشيد أطفال",
            "أغاني أطفال بالفصحى", "كرتون عربي", "تعلم العربية للأطفال", "أطفال 2-5 سنوات",
            "arabic kids songs", "arabic cartoon for kids", "kids shorts"]
# علامات قنوات أخرى: وضعها في وسوم قناتنا بيانات مضلِّلة
BRANDS = ["cocomelon", "كوكوميلون", "baby shark", "بيبي شارك", "pinkfong", "بينك فونج", "peppa", "بيبا", "masha", "ماشا",
          "طيور الجنة", "طيور بيبي", "toyor", "paw patrol", "باو باترول", "dora", "دورا", "blippi", "بليبي", "سبيستون", "spacetoon"]
CLICKBAIT = ["صدمة", "لن تصدق", "مرعب", "خطير جدا", "شاهد قبل الحذف", "😱", "!!!", "؟؟؟"]
KIDS_CTA = ["اكتب في التعليقات", "علق", "اترك تعليق", "comment"]
COLORS = {"أحمر", "أصفر", "أزرق", "أخضر", "برتقالي", "بنفسجي", "وردي", "أبيض", "أسود", "بني"}
_DIAC = re.compile(r"[ؐ-ًؚ-ٰٟـ]")
_TANWEEN_ALIF = re.compile("(?:\u064b\u0627|\u0627\u064b)")


def plain(s: str) -> str:
    """نص منشور بلا تشكيل، مع إبقاء تنوين النصب على الألف (فوراً، صبراً) لأنه جزء من الإملاء المعتاد."""
    return _DIAC.sub("", _TANWEEN_ALIF.sub("\x00", s)).replace("\x00", "اً")


_EMOJI = re.compile(r"[\U0001F300-\U0001FAFF☀-➿⭐❤\uFE0F\u200D]")   # مع محدِّد العرض FE0F والوصلة ZWJ (درس ep006: 🏖️)


def norm(s: str) -> str:
    """للمقارنة فقط: بلا تشكيل، وتوحيد الألف والتاء المربوطة والياء، وحروف صغيرة."""
    s = _DIAC.sub("", s).lower()
    return re.sub(r"\s+", " ", s.translate(str.maketrans("أإآٱةى", "اااايه"))).strip()


def emojis(s: str) -> list[str]:
    return [e for e in _EMOJI.findall(s) if e not in "\uFE0F\u200D"]   # المحدِّد والوصلة ليسا إيموجي مستقلاً


def arabic_share(s: str) -> float:
    letters = [c for c in s if c.isalpha()]
    return sum("؀" <= c <= "ۿ" for c in letters) / max(len(letters), 1)


@dataclass
class Check:
    score: int = 100
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    def err(self, msg: str, cost: int = 25):
        self.errors.append(msg)
        self.score -= cost

    def warn(self, msg: str, cost: int = 8):
        self.warnings.append(msg)
        self.score -= cost

    def lines(self) -> list[str]:
        return [f"✗ {m}" for m in self.errors] + [f"! {m}" for m in self.warnings]


def keywords(ep: dict) -> list[str]:
    """ما يبحث عنه الأهل: الكلمة المفتاحية المعلنة أو الوسم الأول، والكلمة الجديدة، وموضوع الحلقة، والشخصية الرئيسة."""
    yt = ep.get("youtube") or {}
    out = [yt.get("keyword") or (yt.get("tags") or [""])[0], ep.get("new_word", ""), ep.get("value", "")]
    lead = bible.CHARACTERS.get(ep.get("lead", ""), {}).get("name")
    return [k for k in out + [lead or ""] if k]


def _brand_hits(text: str) -> list[str]:
    """أسماء القنوات الأخرى ككلمات كاملة (مع سوابق الجر والعطف وأل): «الدوران» في ملخص ep009 ليس «دورا»."""
    t = norm(text)
    return [b for b in BRANDS if re.search(r"(?<![\w])(?:[وف]?(?:[بلك]?ال|[بلك])?)" + re.escape(norm(b)) + r"(?![\w])", t)]


def check_title(ep: dict) -> Check:
    c, title = Check(), (ep.get("youtube") or {}).get("title", "")
    if not title:
        c.err("لا عنوان", 100)
        return c
    n = len(title)
    if n > TITLE_MAX:
        c.err(f"العنوان {n} حرفاً والحد {TITLE_MAX}")
    elif n > TITLE_IDEAL:
        c.warn(f"العنوان {n} حرفاً: الأفضل ≤{TITLE_IDEAL} حتى لا يُقصّ في الخلاصة", 5)
    elif n < 25:
        c.warn(f"العنوان قصير ({n} حرفاً): لا يحمل ما يكفي من كلمات البحث")
    front = norm(title[:TITLE_FRONT])
    kw = keywords(ep)
    if kw and not any(norm(k) in front for k in kw[:2] + kw[3:]):
        c.err(f"لا كلمة مفتاحية في أول {TITLE_FRONT} حرفاً (مثل «{kw[0]}»)", 15)
    if ep.get("new_word") and norm(ep["new_word"]) not in norm(title):
        c.warn(f"الكلمة الجديدة «{ep['new_word']}» ليست في العنوان")
    e = len(emojis(title))
    if e != 1:
        c.warn(f"{e} إيموجي في العنوان، والمطلوب واحد", 6)
    if arabic_share(title) < .6:
        c.err("العنوان ليس عربياً في أغلبه")
    for w in CLICKBAIT:
        if norm(w) in norm(title):
            c.err(f"إثارة مضلِّلة لا تناسب الأطفال: «{w}»")
    for b in _brand_hits(title):
        c.err(f"اسم قناة أو علامة أخرى في العنوان: «{b}»")
    if re.search(r"\b[A-Z]{4,}\b", title):
        c.warn("كلمة إنجليزية بحروف كبيرة كلها")
    return c


def episode_tags(ep: dict) -> list[str]:
    """وسوم تُشتق من الحلقة: الكلمة، والقيمة، والأغنية، والمكان، والشخصيات، والسلسلة."""
    out = []
    w = ep.get("new_word")
    if w:
        out += [f"اللون {w}", "تعليم الألوان للأطفال"] if w in COLORS else [w, f"تعلم كلمة {w}"]
    if ep.get("value"):
        out += [ep["value"], f"{ep['value']} للأطفال"]
    song = ep.get("song") or {}
    if isinstance(song, dict) and song.get("title"):
        out.append("أغنية " + _DIAC.sub("", song["title"]))
    place = bible.PLACES.get(ep.get("place", ""), {}).get("name")
    if place:
        out.append(place)
    lead = bible.CHARACTERS.get(ep.get("lead", ""), {}).get("name")
    if lead:
        out.append(lead)
    out.append(_DIAC.sub("", bible.SERIES_NAME))
    return out


def tags_length(tags: list[str]) -> int:
    """طول حقل الوسوم كما يحسبه يوتيوب: الفواصل، وعلامتا تنصيص حول الوسم الذي فيه مسافة."""
    return sum(len(t) + (2 if " " in t else 0) for t in tags) + max(len(tags) - 1, 0)


# أسماء الفصول من أنواع الأقسام (يغيّرها المؤلف بـ youtube.chapters = {نوع القسم: اسم، أو null لدمجه فيما قبله})
CHAPTER_NAMES = {"hook": "البداية", "intro": "حيّ الأصدقاء", "act1": "القصة", "song_a": "الأغنية",
                 "act2": "المشكلة", "act3": "الحل", "song_b": "غنّوا معنا", "calm": "ماذا تعلّمنا؟", "outro": "إلى اللقاء"}
CHAPTER_MIN, CHAPTERS_MIN = 10, 3


def _shorts(ep: dict) -> bool:
    return T.fmt(ep).name == "shorts"


def chapters(ep: dict) -> list[tuple[float, str]]:
    """[(بداية الفصل بالثواني، اسمه)] للحلقة الكاملة؛ قائمة فارغة للشورتس (يوتيوب لا يعرض فصولاً فيها)."""
    if _shorts(ep):
        return []
    names = {**CHAPTER_NAMES, **((ep.get("youtube") or {}).get("chapters") or {})}
    song = ep.get("song") or {}
    if isinstance(song, dict) and song.get("title") and names.get("song_a") == CHAPTER_NAMES["song_a"]:
        names["song_a"] = f"أغنية «{plain(song['title'])}»"
    out: list[tuple[float, str]] = []
    t = 0.0
    for seg in ep.get("segments", []):
        name = names.get(seg.get("kind"))
        if name and (not out or t - out[-1][0] >= CHAPTER_MIN):
            out.append((t, name))
        t += sum(float(sh.get("seconds", 0)) for sh in seg.get("shots", []))
    if out and t - out[-1][0] < CHAPTER_MIN:      # الفصل الأخير القصير يُدمج فيما قبله
        out.pop()
    if out:
        out[0] = (0.0, out[0][1])
    return out if len(out) >= CHAPTERS_MIN else []


def timestamp(sec: float) -> str:
    m, s = divmod(int(round(sec)), 60)
    return f"{m}:{s:02d}"


def build_tags(ep: dict) -> list[str]:
    """وسوم المؤلف أولاً (بعد إزالة المكرر والممنوع)، ثم وسوم الحلقة، ثم وسوم السلسلة، حتى 18 وسماً و≤480 حرفاً."""
    seen, out = set(), []
    author = list((ep.get("youtube") or {}).get("tags") or [])
    bank = TAG_BANK if _shorts(ep) else [t for t in TAG_BANK if "shorts" not in t.lower()]
    for i, t in enumerate(author + episode_tags(ep) + bank):
        t = t.strip()
        k = norm(t)
        if not t or k in seen or _brand_hits(t) or len(t) > TAG_LEN:
            continue
        if i >= len(author) and (len(out) >= 18 or tags_length(out + [t]) > 480):
            continue
        if tags_length(out + [t]) > TAGS_CHARS:
            continue
        seen.add(k)
        out.append(t)
    return out


def check_tags(ep: dict, tags: list[str]) -> Check:
    c = Check()
    author = (ep.get("youtube") or {}).get("tags") or []
    dup = len(author) - len({norm(t) for t in author})
    if dup:
        c.warn(f"{dup} وسم مكرر في الحلقة (حُذف)", 4)
    for t in author:
        for b in _brand_hits(t):
            c.err(f"الوسم «{t}» يحمل اسم قناة أخرى «{b}» (حُذف): بيانات مضلِّلة")
    if not TAGS_MIN <= len(tags) <= TAGS_MAX:
        c.err(f"{len(tags)} وسماً والمطلوب {TAGS_MIN}–{TAGS_MAX}")
    if tags_length(tags) > TAGS_CHARS:
        c.err(f"الوسوم {tags_length(tags)} حرفاً والحد {TAGS_CHARS}")
    ar = sum(arabic_share(t) > .5 for t in tags) / max(len(tags), 1)
    if ar < .7:
        c.warn(f"الوسوم العربية {ar:.0%} فقط، والمطلوب أغلبها عربي")
    have = {norm(t) for t in tags}
    if norm(_DIAC.sub("", bible.SERIES_NAME)) not in have:
        c.warn("لا وسم باسم السلسلة")
    if ep.get("new_word") and not any(norm(ep["new_word"]) in h for h in have):
        c.warn(f"لا وسم فيه الكلمة الجديدة «{ep['new_word']}»")
    return c


def _hashtag(s: str) -> str:
    return "#" + re.sub(r"[^\w]+", "_", _DIAC.sub("", s).strip()).strip("_")


def _ask(ep: dict) -> str | None:
    for seg in ep.get("segments", []):
        for sh in seg.get("shots", []):
            for ln in sh.get("lines", []):
                if ln.get("kind") == "ask":
                    return _parent_question(ln["text"])
    return None


_ASK_LEAD = re.compile(r"^(?:و?أنت[َِ]?|و?أنتم|يا (?:أصدقائي|صديقي|صديقتي))[،,]?\s*")


def _parent_question(text: str) -> str:
    """سؤال الطفل كما يطرحه الأهل: بلا تشكيل، وبلا النداء الموجَّه للمشاهد («وأنتَ،»، «يا أصدقائي،»)
    لأن الأهل هم من يسألون الآن (ep012: «وأنت، ماذا تفعل…» → «ماذا تفعل…»)."""
    q = _DIAC.sub("", text).strip()
    for _ in range(2):
        q = _ASK_LEAD.sub("", q).replace("يا أصدقائي، ", "").strip()
    return q


def build_description(ep: dict) -> str:
    """وصف قصير للأهل: سطر أول بالكلمة المفتاحية، وما يتعلمه الطفل، وسؤال يطرحه الأهل، ثم ثلاثة هاشتاغات.
    إن كتب المؤلف youtube.description يُستعمل كما هو."""
    yt = ep.get("youtube") or {}
    if yt.get("description"):
        return yt["description"].strip()
    series = _DIAC.sub("", bible.SERIES_NAME)
    title = re.sub(r"\s*\|.*$", "", _EMOJI.sub("", yt.get("title", ep.get("title", ""))))
    title = re.sub(r"\s{2,}", " — ", title.strip()).rstrip(".!؟ ") + "."
    summary = re.sub(r"\s*\([^)]*\)", "", plain(ep.get("summary", ""))).strip()   # ملاحظات المؤلف بين قوسين لا تُنشر
    lines = [title, "", f"في هذه الحلقة من «{series}»: {summary}"]
    learn = []
    if ep.get("new_word"):
        learn.append(f"كلمة «{ep['new_word']}»")
    if ep.get("value"):
        learn.append(f"قيمة «{ep['value']}»")
    if learn:
        lines.append("📚 يتعلّم طفلك: " + " و".join(learn))
    song = ep.get("song") or {}
    if isinstance(song, dict) and song.get("hook"):
        lines.append(f"🎵 أغنية الحلقة: «{plain(song['hook'])}»")
    q = _ask(ep)
    if q:
        lines.append(f"👨‍👩‍👧 للأهل: اسألوا طفلكم بعد المشاهدة: {q}")
    names = [bible.CHARACTERS[w]["name"] for w in bible.CHARACTERS if w in _cast(ep)]
    if names:
        lines.append("الشخصيات: " + "، ".join(names))
    lines.append("رسوم متحركة عربية بالفصحى للأطفال من سنتين إلى خمس سنوات.")
    ch = chapters(ep)
    if ch:
        lines += ["", "⏱️ فصول الحلقة:"] + [f"{timestamp(a)} {n}" for a, n in ch]
    tags = [series, (yt.get("tags") or [ep.get("title", "")])[0], "أغاني أطفال"]
    lines += ["", " ".join(dict.fromkeys(_hashtag(t) for t in tags if t))]
    return "\n".join(lines)


def _cast(ep: dict) -> set[str]:
    return {a["who"] for seg in ep.get("segments", []) for sh in seg.get("shots", []) for a in sh.get("actors", [])}


def check_description(ep: dict, desc: str) -> Check:
    c = Check()
    first = norm(desc.split("\n", 1)[0])
    kw = keywords(ep)
    if kw and not any(norm(k) in first for k in kw):
        c.warn("السطر الأول من الوصف بلا كلمة مفتاحية")
    if len(desc) > 5000:
        c.err(f"الوصف {len(desc)} حرفاً والحد 5000")
    tags = re.findall(r"#\w+", desc)
    if not 1 <= len(tags) <= 5:
        c.warn(f"{len(tags)} هاشتاغ: الأفضل 3 (يظهر أول ثلاثة فوق العنوان)", 5)
    if re.search(r"https?://", desc):
        c.warn("رابط في وصف فيديو للأطفال: تأكد أنه آمن ومناسب")
    for w in KIDS_CTA:
        if norm(w) in norm(desc):
            c.err(f"دعوة للتعليق «{w}»: التعليقات مغلقة في المحتوى المخصص للأطفال")
    for b in _brand_hits(desc):
        c.err(f"اسم قناة أخرى في الوصف: «{b}»")
    if not _shorts(ep):
        stamps = [m.group(1) for m in re.finditer(r"^(\d+:\d{2}) ", desc, re.M)]
        if not stamps:
            c.warn("الحلقة الكاملة بلا فصول في الوصف: الفصول تساعد الأهل على الوصول إلى الأغنية", 5)
        elif stamps[0] != "0:00" or len(stamps) < CHAPTERS_MIN:
            c.err("فهرس الفصول لا يبدأ بـ 0:00 أو أقل من ثلاثة فصول: سيتجاهله يوتيوب")
    return c


@dataclass
class Package:
    title: str
    description: str
    tags: list[str]
    checks: dict[str, Check]

    @property
    def ok(self) -> bool:
        return not any(c.errors for c in self.checks.values())

    def report(self) -> str:
        out = []
        for name, c in self.checks.items():
            out.append(f"{'✓' if not c.errors else '✗'} {name}: {max(c.score, 0)}/100")
            out += ["    " + m for m in c.lines()]
        return "\n".join(out)


def package(ep: dict) -> Package:
    yt = ep.get("youtube") or {}
    tags = build_tags(ep)
    desc = build_description(ep)
    return Package(yt.get("title", ""), desc, tags, {
        "العنوان": check_title(ep), "الوسوم": check_tags(ep, tags), "الوصف": check_description(ep, desc)})
