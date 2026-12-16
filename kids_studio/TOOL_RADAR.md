# رادار الأدوات مفتوحة المصدر

مع كل فيديو جديد نجري **جولة بحث** في GitHub عن أدوات تطوّر المحتوى في خمسة مجالات: الشخصيات، والخلفيات، والأصوات، وحركات الشخصيات، وديناميكية الحركة.
القاعدة الدائمة في `CLAUDE.md`. التفاصيل الطويلة (المقارنات والتراخيص) في `docs/research/OPEN_SOURCE_TOOLS.md`.

**الحالات:**
- **معتمد:** يعمل في خط الإنتاج الآن.
- **تجربة:** المرشح للجولة القادمة.
- **مراقبة:** جيد لكن ينقصه شيء (الترخيص، أو الشبكة، أو التوافق).
- **مرفوض:** لا نعيد تقييمه إلا إذا تغيّر سببه.

**شروط القبول:**
- ترخيص واضح (MIT / Apache / BSD / OFL / CC0).
- يعمل دون شبكة على جهازنا.
- يتوافق مع المحرك (Canvas 2D في Chromium + Python).
- له أثر يمكن قياسه قبل الاعتماد وبعده.

## الشخصيات
| الأداة | الترخيص | الحالة | ملاحظة |
|---|---|---|---|
| [perfect-freehand](https://github.com/steveruizok/perfect-freehand) | MIT | معتمد | خطوط محيط مرسومة باليد |
| [flubber](https://github.com/veltman/flubber) | MIT | معتمد | تحويل أشكال الفم والتعابير |
| [culori](https://github.com/danburzo/culori) | MIT | معتمد | ألوان الشخصيات والظلال في فضاء OKLCH |
| [doodle-anim](https://github.com/feitangyuan/doodle-anim) | MIT | مراقبة | شخصيات إجرائية بـCanvas 2D (رعشة قلم، فحم، ألوان مائية)؛ أسلوبها «شخبطة» يختلف عن أسلوبنا النظيف. نأخذ منها تقنيات لا شخصيات |
| [rigby2d](https://github.com/jaisurya-dev-art/rigby2d) / [DragonBonesJS](https://github.com/DragonBones/DragonBonesJS) | Apache / MIT | مراقبة | هياكل عظمية لرسوم مرسومة مسبقاً؛ شخصياتنا إجرائية |
| [AnimatedDrawings](https://github.com/facebookresearch/AnimatedDrawings) | MIT | مرفوض | يحتاج GPU ونماذج ثقيلة، ويحرّك رسومات أطفال لا شخصيات سلسلة ثابتة |

## الخلفيات
| الأداة | الترخيص | الحالة | ملاحظة |
|---|---|---|---|
| [explainer-video](https://github.com/doorlessai/explainer-video) | MIT | معتمد | ورق الألوان المائية، وغبار بوكيه، وكاميرا حيّة، وانتقالات |
| [poisson-disk-sampling](https://github.com/kchapelier/poisson-disk-sampling) | MIT | معتمد | توزيع طبيعي للعشب والزهور والنجوم |
| [simplex-noise.js](https://github.com/jwagner/simplex-noise.js) | MIT | معتمد | حركة الغيوم والماء |
| [CL-4](https://github.com/tunnabri-ops/CL-4) | MIT | **معتمد (الجولة ٢)** | نأخذ منه ضجيج fbm ببذرة ثابتة فقط، ونبني عليه غيوماً منفوخة مضغوطة أفقياً بثلاث درجات (مضاءة من فوق، ظل من تحت) في نسيج يُبنى مرة واحدة (67 مللي ثانية). يُحمَّل داخل IIFE لأن أسماءه العامة (clamp وrender) تتعارض مع المحرك. الغيوم الظاهرة في أعلى سماء الإطار العمودي: 1.1% ← 7.5% من البكسلات، بكلفة 3–8 مللي ثانية لكل إطار |
| [Rough.js](https://github.com/rough-stuff/rough) | MIT | مراقبة | أسلوب مخطط يدوي، أقسى من أسلوب كتب القصص |
| [tsunami-wave](https://github.com/guptashreshtha011/tsunami-wave) | MIT | مراقبة | خلفية أمواج Canvas إجرائية؛ مشروع جديد بلا مستخدمين. موجتنا الحالية (مؤثر wave) تكفي |
| [natural-disasters](https://github.com/Token-Gremlin/natural-disasters) / [Windward](https://github.com/jordanz00/Windward) | MIT | مرفوض | محيط وغيوم ثلاثية الأبعاد بـWebGL/WebGPU؛ لا تتوافق مع محرك Canvas 2D ولا مع أسلوبنا المسطح |

## الأصوات
| الأداة | الترخيص | الحالة | ملاحظة |
|---|---|---|---|
| [Piper TTS](https://github.com/OHF-Voice/piper1-gpl) (kareem) | GPL-3.0 (أداة منفصلة) | معتمد | صوت الراوي |
| [text2tashkeel](https://github.com/TigreGotico/text2tashkeel) (rawi) | Apache-2.0 | **معتمد (الجولة ١)** | تشكيل أدق قبل Piper. نماذجه داخل حزمة PyPI ولا يحتاج شبكة. أخطاء التشكيل على جمل الأطفال نزلت من 17.5% إلى 4.0% |
| [libtashkeel](https://github.com/mush42/libtashkeel) | MIT | معتمد (بديل) | يملأ الكلمة التي يغيّر rawi حروفها، ويعيد الشدة التي يُسقطها |
| [pedalboard](https://github.com/spotify/pedalboard) | GPL-3.0 | معتمد | تنظيف الصوت |
| [sfizz](https://github.com/sfztools/sfizz) + [VSCO-2-CE](https://github.com/sgossner/VSCO-2-CE) + [VCSL](https://github.com/sgossner/VCSL) | BSD / CC0 | معتمد | أوركسترا الأغاني |
| [ZzFX](https://github.com/KilledByAPixel/ZzFX) | MIT | معتمد | مؤثرات كرتونية متزامنة مع الحركة |
| [tts_arabic](https://github.com/nipponjo/tts_arabic) | MIT | مراقبة (الشبكة) | FastPitch/Mixer عربي بأربعة أصوات، مع تحكم في السرعة والطبقة. نماذجه على Google Drive وهو محجوب هنا |
| [SILMA TTS](https://github.com/SILMA-AI/silma-tts) / [Habibi-TTS](https://github.com/SWivid/Habibi-TTS) | MIT / CC-BY-NC | مراقبة (الشبكة) | نماذجها على huggingface.co، وهو محجوب هنا |
| [hadith-tts](https://github.com/famashines/hadith-tts) | Apache | مراقبة | عربية كلاسيكية مع توقيت الكلمات؛ لكنتها لا تناسب الأطفال |
| [VoiceTuT-TTS](https://github.com/MohammedAly22/VoiceTuT-TTS) | — | مرفوض | لهجة مصرية، والسلسلة بالفصحى |
| egyptian-tts-tiny-voca / nabra-tts | MIT / — | مراقبة (الشبكة) | نماذج عربية صغيرة؛ أوزانها على huggingface.co المحجوب هنا. الأولى مصرية اللهجة |
| [HeadTTS](https://github.com/met4citizen/HeadTTS) | MIT | مرفوض | Kokoro مع فيزيمات؛ لا يدعم العربية |

## حركات الشخصيات
| الأداة | الترخيص | الحالة | ملاحظة |
|---|---|---|---|
| [wobble](https://github.com/skevy/wobble) | MIT | معتمد | نوابض للحركة الثانوية (الأذنان، والذيل، والوشاح) |
| [walk-cycle-character-motion](https://github.com/iqbalatvideogen-png/walk-cycle-character-motion) | MIT | **معتمد (الجولة ١، تقنية)** | جداول المشيات. منها أخذنا: طور الخطوة من المسافة، وقدماً ثابتة على الأرض، وحوضاً أعلى عند العبور، ومشية لكل مزاج |
| [inverse-kinematics](https://github.com/tmf-code/inverse-kinematics) | MIT | مراقبة | IK بعظمتين لو احتجنا ركبة ومرفقاً |
| [lipsync-engine](https://github.com/Amoner/lipsync-engine) / [OpenFaceFX](https://github.com/OpenFaceFX/OpenFaceFX) | MIT | مراقبة | مزامنة شفاه من الصوت والنص إلى فيزيمات. السلسلة الآن بالراوي فقط، والأفواه لا تتكلم؛ نعود إليها إن رجعت أصوات الشخصيات (بديل لـRhubarb) |
| [canvas-sprite-skeletal-animation-js](https://github.com/blackmoon87/canvas-sprite-skeletal-animation-js) | MIT | مرفوض | لصور sprite مرسومة مسبقاً |

## ديناميكية الحركة والكاميرا
| الأداة | الترخيص | الحالة | ملاحظة |
|---|---|---|---|
| explainer-video `computeBeatCamera` | MIT | معتمد | كاميرا تتنفس مع الإيقاع |
| [motion](https://github.com/motiondivision/motion) | MIT | مراقبة | نوابض وتوقيتات جاهزة؛ wobble الموجود يغطي حاجتنا، وmotion مبني لـDOM/React لا لـCanvas |
| [GSAP](https://github.com/greensock/GSAP) | ترخيص خاص | مرفوض | ليس ترخيصاً مفتوحاً معيارياً |
| [motion-canvas](https://github.com/motion-canvas/motion-canvas) / [remotion](https://github.com/remotion-dev/remotion) | MIT / خاص | مرفوض | محركات كاملة تحلّ محل محركنا ولا تكمّله |

## سجل الجولات
### الجولة ١ (16 ديسمبر 2026)
- **البحث:** في `gh search/repositories`.
  - الشخصيات: procedural character animation canvas.
  - الحركة: walk cycle و inverse kinematics.
  - الأصوات: arabic tts و arabic diacritization.
  - الخلفيات: procedural sky clouds.
- **ما اعتمدناه:**
  1. **text2tashkeel:** نموذج تشكيل أحدث تحميه قواعد دمج:
     - تشكيل المؤلف يبقى كما هو؛
     - الكلمة التي تتغير حروفها تؤخذ من libtashkeel؛
     - الشدة الساقطة تُستعاد؛
     - لا يُكرَّر التنوين؛
     - أسماء الشخصيات من قاموس؛
     - التعجّب الممدود يبقى بلا تشكيل.
     
     أخطاء التشكيل على 12 جملة مرجعية (`tests/data/tashkeel_gold.txt`) نزلت من 17.5% إلى 4.0%.
  2. **مشية علمية من walk-cycle-character-motion:**
     - طور الخطوة يُحسب من المسافة المقطوعة فعلاً؛
     - القدم المرتكزة تتراجع بخط مستقيم بسرعة الجسد، والمتأرجحة تتقدم بقوس ناعم؛
     - الحوض أعلى عند العبور وأخفض عند الملامسة؛
     - لكل مزاج مشيته: الضاحك يقفز، والحزين يجرّ قدميه، والخجول يرفع ركبتيه بحذر، والفخور يتبختر.
     
     انزلاق القدم المرتكزة نزل من نحو 4 بكسل إلى 0.2–0.9 بكسل لكل إطار.
- **للجولة القادمة:**
  - تجربة CL-4 لسماء الصباح والغروب.
  - تقنيات رعشة الخط في doodle-anim لحواف «مرسومة» أكثر.
  - أصوات tts_arabic إن سُمح بـdrive.google.com.

### الجولة ٢ (16 ديسمبر 2026، مع ep006 «القلعة الرملية»)
- **البحث:**
  - الخلفيات: procedural clouds، procedural ocean waves canvas.
  - الأصوات: arabic tts (نماذج صغيرة جديدة).
  - الحركة: squash stretch animation، spring animation javascript.
  - الشخصيات: viseme lip sync، cartoon avatar generator svg.
- **ما اعتمدناه: CL-4** لسماء الشاطئ والحي.
  - **القياس:** الغيوم التي كانت ترسم لا تكاد تظهر في الإطار العمودي (1.1% من أعلى السماء)، وصارت 7.5% (اختبار `test_cl4_sky_shows_clouds_and_beach_props_animate`).
  - **الكلفة:** 3–8 مللي ثانية لكل إطار.
- **وأضفنا لهذه الحلقة:** قلعة رملية تُبنى وتنهار (`level`/`lfrom`/`at`)، ودلواً، ومؤثر الموجة `wave`.
- **للجولة القادمة:**
  - سماء الغروب من CL-4 (لوحة ألوان أخرى للنسيج نفسه).
  - نماذج TTS العربية إن فُتح huggingface.co.
