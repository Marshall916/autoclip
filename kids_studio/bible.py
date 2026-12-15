"""كتاب السلسلة: الشخصيات والعالم والمحظورات (KIDS_TOOL_DESIGN.md §2، §3، §6)."""
from __future__ import annotations

SERIES = "hay-al-asdiqaa"
SERIES_NAME = "حيّ الأصدقاء"

# الشخصيات: الشكل للمحرك + الطبع والدور لكاتب القصة
CHARACTERS: dict[str, dict] = {
    "nono": {
        "name": "نونو", "kind": "rabbit", "scarf": "#ff4d6d", "scale": 1.0, "age": 4,
        "traits": "فضولي، متحمس، متسرع",
        "role": "البطل. خطؤه أو سؤاله يبدأ المشكلة",
    },
    "mishmish": {
        "name": "مشمش", "kind": "cat", "scarf": "#8338ec", "scale": 0.9, "age": 5,
        "traits": "ذكية، مرتبة، خجولة أحياناً",
        "role": "صاحبة الفكرة. تتعلم الشجاعة الاجتماعية",
    },
    "dabdoub": {
        "name": "دبدوب", "kind": "bear", "scarf": "#3a86ff", "scale": 1.0, "age": 4,
        "traits": "طيب، بطيء، يحب الأكل والعناق، يخاف أحياناً",
        "role": "القلب العاطفي. قصص الخوف والشجاعة",
    },
    "lamaa": {
        "name": "لمعة", "kind": "star", "scale": 0.85, "age": 2.5,
        "traits": "تقلد الكبار، كلماتها قليلة",
        "role": "مرآة الطفل المشاهد. تكرر الكلمة الجديدة",
    },
    "mama": {
        "name": "ماما نجمة", "kind": "star", "scale": 1.15, "age": "بالغة",
        "traits": "حنونة، صبورة",
        "role": "تسأل ولا تحل. تطرح السؤال الذي يقود الأطفال للحل",
    },
}

# الأماكن ← خلفيات المحرك حسب وقت اليوم. approx=True يعني أن المكان بلا خلفية خاصة بعد (المرحلة 2)
TIMES = ("morning", "day", "evening", "night")
PLACES: dict[str, dict] = {
    "home":         {"name": "بيت نونو", "bg": {"morning": "dawn", "day": "village", "evening": "sunset", "night": "night"}, "approx": False},
    "garden":       {"name": "الحديقة", "bg": {"morning": "dawn", "day": "day", "evening": "sunset", "night": "night"}, "approx": False},
    "market":       {"name": "السوق", "bg": {"morning": "village", "day": "village", "evening": "sunset", "night": "night"}, "approx": True},
    "kindergarten": {"name": "الروضة", "bg": {"morning": "dawn", "day": "day", "evening": "sunset", "night": "night"}, "approx": True},
    "grandma":      {"name": "بيت الجدة", "bg": {"morning": "village", "day": "village", "evening": "sunset", "night": "night"}, "approx": True},
    "beach":        {"name": "الشاطئ", "bg": {"morning": "beach", "day": "beach", "evening": "sunset", "night": "night"}, "approx": False},
    "forest":       {"name": "الغابة", "bg": {"morning": "forest", "day": "forest", "evening": "sunset", "night": "night"}, "approx": False},
    "night_sky":    {"name": "السماء ليلاً", "bg": {"morning": "night", "day": "night", "evening": "night", "night": "night"}, "approx": False},
    "snow":         {"name": "الثلج", "bg": {"morning": "snow", "day": "snow", "evening": "snow", "night": "night"}, "approx": False},
}

# التعابير: ما يدعمه المحرك الآن، وما نقربه حتى المرحلة 2
ENGINE_MOODS = {"happy", "sad", "surprised", "sleepy", "laugh", "worried", "shy"}
MOOD_FALLBACK = {"angry": "worried", "proud": "happy", "thinking": "surprised"}
MOODS = ENGINE_MOODS | set(MOOD_FALLBACK)

ACTIONS = {"idle", "hop", "walk", "wave", "jump"}
DANCE_ACTIONS = ("hop", "wave", "jump")
BUBBLES = {"heart", "house", "sun", "moon", "note", "flower", "zzz", "gift", "cake", "rain", "star", "?", "!"}
EFFECTS = {"fireflies", "sparkles", "hearts", "confetti", "rain", "rainbow"}
ENGINE_MUSIC = {"happy", "calm", "sad", "party", "adventure", "mystery", "lullaby", "triumph"}

# المؤثرات الصوتية: أسماء دلالية يكتبها الكاتب ← أصوات المحرك
SFX_MAP = {
    "chime": "chime", "idea": "chime", "magic": "chime", "sparkle": "chime",
    "boing": "boing", "jump": "boing", "funny": "boing", "bounce": "boing",
    "whoosh": "whoosh", "move": "whoosh", "transition": "whoosh",
    "rain": "rain",
}

# محظورات المحتوى (§6.6). القائمة تُوسَّع؛ المطابقة على الكلمة بعد التطبيع
BANNED_WORDS = {
    "اقتل", "يقتل", "قتل", "دم", "سلاح", "مسدس", "سكين", "يموت", "مات", "موت",
    "غبي", "غبية", "اسكت", "اكرهك", "أكرهك", "شيطان",
    "اشتر", "اشتري", "اشترِ", "اطلب", "الآن فقط", "عرض",
}
BANNED_PHRASES = {"افتح العلبة", "فتح العلبة", "اشترك الآن واشتر"}
