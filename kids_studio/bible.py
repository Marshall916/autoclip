"""كتاب السلسلة: الشخصيات والعالم والمحظورات (KIDS_TOOL_DESIGN.md §2، §3، §6)."""
from __future__ import annotations

SERIES = "hay-al-asdiqaa"
SERIES_NAME = "حيّ الأصدقاء"

# الشخصيات: الشكل للمحرك + الطبع والدور لكاتب القصة
CHARACTERS: dict[str, dict] = {
    "nono": {
        "name": "نونو", "kind": "rabbit", "scarf": "#ff4d6d", "scale": 1.0, "age": 4, "acc": "tuft",
        "traits": "فضولي، متحمس، متسرع",
        "role": "البطل. خطؤه أو سؤاله يبدأ المشكلة",
    },
    "mishmish": {
        "name": "مشمش", "kind": "cat", "scarf": "#8338ec", "scale": 0.9, "age": 5, "acc": "flower",
        "traits": "ذكية، مرتبة، خجولة أحياناً",
        "role": "صاحبة الفكرة. تتعلم الشجاعة الاجتماعية",
    },
    "dabdoub": {
        "name": "دبدوب", "kind": "bear", "scarf": "#3a86ff", "scale": 1.0, "age": 4, "acc": "belly",
        "traits": "طيب، بطيء، يحب الأكل والعناق، يخاف أحياناً",
        "role": "القلب العاطفي. قصص الخوف والشجاعة",
    },
    "lamaa": {
        "name": "لمعة", "kind": "star", "scale": 0.85, "age": 2.5, "acc": "sparkle",
        "traits": "تقلد الكبار، كلماتها قليلة",
        "role": "مرآة الطفل المشاهد. تكرر الكلمة الجديدة",
    },
    "mama": {
        "name": "ماما نجمة", "kind": "star", "scale": 1.15, "age": "بالغة", "acc": "lashes",
        "traits": "حنونة، صبورة",
        "role": "تسأل ولا تحل. تطرح السؤال الذي يقود الأطفال للحل",
    },
}

# الأماكن ← خلفيات المحرك. bg إما قاموس حسب وقت اليوم، أو اسم خلفية واحدة يرسمها المحرك بأوقات اليوم (tod)
TIMES = ("morning", "day", "evening", "night")
PLACES: dict[str, dict] = {
    "home":         {"name": "بيت نونو", "bg": "room"},
    "garden":       {"name": "الحديقة", "bg": {"morning": "dawn", "day": "day", "evening": "sunset", "night": "night"}},
    "market":       {"name": "السوق", "bg": "market"},
    "kindergarten": {"name": "الروضة", "bg": "kindergarten"},
    "grandma":      {"name": "بيت الجدة", "bg": "majlis"},
    "village":      {"name": "الحيّ", "bg": {"morning": "village", "day": "village", "evening": "sunset", "night": "night"}},
    "beach":        {"name": "الشاطئ", "bg": {"morning": "beach", "day": "beach", "evening": "sunset", "night": "night"}},
    "forest":       {"name": "الغابة", "bg": "forest"},   # يرسم وقت اليوم بنفسه (ep008)
    "night_sky":    {"name": "السماء ليلاً", "bg": {"morning": "night", "day": "night", "evening": "night", "night": "night"}},
    "snow":         {"name": "الثلج", "bg": {"morning": "snow", "day": "snow", "evening": "snow", "night": "night"}},
}


def place_background(place: str, time: str) -> tuple[str, str | None]:
    """(خلفية المحرك، وقت اليوم للخلفيات التي ترسم الوقت بنفسها أو None)."""
    bg = PLACES[place]["bg"]
    return (bg, time) if isinstance(bg, str) else (bg[time], None)


# التعابير: كلها مرسومة في المحرك المضمّن (kids_studio/engine)
MOODS = {"happy", "sad", "surprised", "sleepy", "laugh", "worried", "shy", "angry", "proud", "thinking", "crying"}
EMOTIONAL_MOODS = {"sad", "surprised", "worried", "shy", "angry", "proud", "thinking", "crying"}

# الأدوات: ترسم بعد الشخصيات. held_by يضعها في يد شخصية، fly للطائرة الورقية
PROPS = {"kite", "ball", "lantern", "cup", "umbrella", "toothbrush", "balloon", "apple", "sandcastle", "bucket", "plant"}
PROP_KEYS = {"kind", "x", "y", "from", "yfrom", "scale", "bounce", "held_by", "fly", "brush", "color", "level", "lfrom", "at"}

# أحجام اللقطات: wide عام، medium متوسط، close قريب (يحتاج focus)
SHOTS = {"wide", "medium", "close"}

ACTIONS = {"idle", "hop", "walk", "wave", "jump",
           # إيماءات (الإصدار 2): أذرع مطاطية بأيدٍ
           "point", "point_self", "clap", "arms_up", "spin", "hug", "think", "cheer", "shy", "fists", "wipe"}
DANCE_ACTIONS = ("hop", "wave", "jump", "clap", "arms_up", "spin", "cheer")
# كلمات حركات الأغنية (song.gestures) ← حركات المحرك. الترتيب مهم: الأدق أولاً
GESTURE_WORDS = (
    ("إلى النفس", "point_self"), ("إلى الصديق", "point"), ("إشارة", "point"), ("الإشارة", "point"),
    ("تصفيق", "clap"), ("صفق", "clap"), ("رفع اليدين", "arms_up"), ("يدين عالياً", "arms_up"),
    ("دوران", "spin"), ("الدوران", "spin"), ("ندور", "spin"), ("قفز", "jump"), ("نقفز", "jump"),
    ("تلويح", "wave"), ("لوّح", "wave"), ("عناق", "hug"), ("حضن", "hug"), ("هتاف", "cheer"),
)
BUBBLES = {"heart", "house", "sun", "moon", "note", "flower", "zzz", "gift", "cake", "rain", "star", "?", "!"}
EFFECTS = {"fireflies", "sparkles", "hearts", "confetti", "rain", "rainbow", "wave",
           "petals", "snow", "shooting_star"}   # الثلاثة الأخيرة من khayal-studio (أداة المستخدم)
ENGINE_MUSIC = {"happy", "calm", "sad", "party", "adventure", "mystery", "lullaby", "triumph"}

# المؤثرات الصوتية: أسماء دلالية يكتبها الكاتب ← أصوات المحرك
SFX_MAP = {
    "chime": "chime", "idea": "chime", "magic": "chime", "sparkle": "chime",
    "boing": "boing", "jump": "boing", "funny": "boing", "bounce": "boing",
    "whoosh": "whoosh", "move": "whoosh", "transition": "whoosh",
    "rain": "rain", "wave": "whoosh", "splash": "whoosh",
}

# محظورات المحتوى (§6.6). القائمة تُوسَّع؛ المطابقة على الكلمة بعد التطبيع
BANNED_WORDS = {
    "اقتل", "يقتل", "قتل", "دم", "سلاح", "مسدس", "سكين", "يموت", "مات", "موت",
    "غبي", "غبية", "اسكت", "اكرهك", "أكرهك", "شيطان",
    "اشتر", "اشتري", "اشترِ", "اطلب", "الآن فقط", "عرض",
}
BANNED_PHRASES = {"افتح العلبة", "فتح العلبة", "اشترك الآن واشتر"}
