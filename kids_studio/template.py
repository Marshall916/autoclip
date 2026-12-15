"""قالب الحلقة وجداول الإيقاع (KIDS_TOOL_DESIGN.md §4، §5، §8)."""
from __future__ import annotations

from dataclasses import dataclass

TARGET_SECONDS = 300
TOTAL_TOLERANCE = 1.0      # ±ث على المدة الكلية
SEGMENT_TOLERANCE = 3.0    # ±ث على كل مقطع

# أقصر وأطول لقطة يقبلها محرك cartoon-studio (يفرض 4ث حداً أدنى لكل مشهد)
ENGINE_MIN_SHOT = 4.0
ENGINE_MAX_SHOT = 9.0


@dataclass(frozen=True)
class Segment:
    kind: str
    seconds: float
    purpose: str
    music: str          # موسيقى المحرك الافتراضية للمقطع
    theme: bool = False  # يعزف لحن القناة
    song: bool = False   # مقطع غنائي
    dance: bool = False  # حركات رقص إلزامية


EPISODE_5MIN: tuple[Segment, ...] = (
    Segment("hook", 10, "لحظة مضحكة أو مفاجئة من الحلقة نفسها، تعد الطفل بما سيأتي", "happy", theme=True),
    Segment("intro", 10, "شارة القناة: الأصدقاء يلوحون واسم الحلقة", "party", theme=True),
    Segment("act1", 50, "مكان مألوف وروتين، ثم تظهر المشكلة الصغيرة (غالباً بسبب تسرع نونو)", "calm"),
    Segment("song_a", 40, "الأصدقاء يغنون عن الموضوع: مقطع + لازمة. أول ظهور للخطّاف", "happy", song=True),
    Segment("act2", 60, "محاولة لا تنجح، ثم ماما نجمة تسأل الطفل مباشرة مع وقفة، ثم مشمش تفكر", "mystery"),
    Segment("act3", 40, "التعاون والحل: دبدوب يتغلب على خوفه أو نونو يعتذر", "triumph"),
    Segment("song_b", 60, "الأغنية كاملة: مقطعان + اللازمة 3 مرات، وحركات يد، ولمعة تكرر الكلمة الجديدة", "party", song=True, dance=True),
    Segment("calm", 15, "عناق، وماما نجمة تلخص القيمة بجملة واحدة", "lullaby"),
    Segment("outro", 15, "تلويح وإلى اللقاء، ومساحة لشاشة النهاية", "happy", theme=True),
)
SEGMENTS = {s.kind: s for s in EPISODE_5MIN}
assert sum(s.seconds for s in EPISODE_5MIN) == TARGET_SECONDS


@dataclass(frozen=True)
class Pacing:
    mean_shot: tuple[float, float]  # متوسط طول اللقطة المقبول
    min_shot: float                 # أقصر لقطة مسموحة (قبل قيد المحرك)
    max_words_per_line: int
    speak_wps: float                # كلمات/ث للكلام البطيء الدافئ
    sing_wps: float
    pause_min: float                # أقل وقفة بعد سؤال للطفل


PACING = {
    "0-2": Pacing((6, 12), 3.0, 5, 1.6, 1.8, 2.5),
    "2-5": Pacing((5, 7), 2.0, 8, 2.0, 2.2, 2.0),
    "5-8": Pacing((3, 8), 1.5, 10, 2.4, 2.6, 1.5),
}

# حدود قبول السيناريو (§8)
MIN_HOOK_REPEATS = 6
MIN_NEW_WORD = 3
MIN_ASKS = 2
SIMILARITY_FAIL = 0.35
SIMILARITY_WARN = 0.20
HISTORY_WINDOW = 10

# حدود قبول الفيديو (§8)
LOUDNESS_TARGET = -14.0
LOUDNESS_TOL = 1.0
TRUE_PEAK_MAX = -1.0
MAX_FLASHES_PER_SEC = 3
