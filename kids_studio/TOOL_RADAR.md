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
| [ImageHash](https://github.com/JohannesBuchner/imagehash) | BSD-2-Clause | **معتمد (الجولة ٧)** | بصمة إدراكية dHash 16×16 (256 بت) للبّ كل تعبير بعد تصغيره إلى 64 بكسل (حجم الوجه في قائمة الهاتف)؛ مسافة هامنغ بين كل زوجين في `cast`، والحد 30 بتاً (pHash 8 قاس شكل الرأس لا التعبير). يقيس «هل يفرّق الطفل التعبيرين من بعيد؟» بدل العين وحدها |

## الخلفيات
| الأداة | الترخيص | الحالة | ملاحظة |
|---|---|---|---|
| [brileta-sprites](https://github.com/mayz/brileta-sprites) | MIT | مراقبة | أشجار وصخور إجرائية بـTypeScript؛ صغير وجديد، وغاباتنا مرسومة الآن بوقت اليوم |
| [Landscape-Generator-Parallax](https://github.com/raulcamaracarreon/Landscape-Generator-Parallax) | MIT | مراقبة | مولّد مناظر بطبقات؛ بلا نجوم، ونسخة أولى |
| warpspeed / javascript-starfield | بلا ترخيص | مرفوض | حقول نجوم «فضائية» بلا ترخيص؛ نجومنا ترسمها الغابة بنفسها |
| [explainer-video](https://github.com/doorlessai/explainer-video) | MIT | معتمد | ورق الألوان المائية، وغبار بوكيه، وكاميرا حيّة، وانتقالات |
| [poisson-disk-sampling](https://github.com/kchapelier/poisson-disk-sampling) | MIT | معتمد | توزيع طبيعي للعشب والزهور والنجوم |
| [simplex-noise.js](https://github.com/jwagner/simplex-noise.js) | MIT | معتمد | حركة الغيوم والماء |
| [CL-4](https://github.com/tunnabri-ops/CL-4) | MIT | **معتمد (الجولة ٢)** | نأخذ منه ضجيج fbm ببذرة ثابتة فقط، ونبني عليه غيوماً منفوخة مضغوطة أفقياً بثلاث درجات (مضاءة من فوق، ظل من تحت) في نسيج يُبنى مرة واحدة (67 مللي ثانية). يُحمَّل داخل IIFE لأن أسماءه العامة (clamp وrender) تتعارض مع المحرك. الغيوم الظاهرة في أعلى سماء الإطار العمودي: 1.1% ← 7.5% من البكسلات، بكلفة 3–8 مللي ثانية لكل إطار |
| [Rough.js](https://github.com/rough-stuff/rough) | MIT | مراقبة | أسلوب مخطط يدوي، أقسى من أسلوب كتب القصص |
| [tsunami-wave](https://github.com/guptashreshtha011/tsunami-wave) | MIT | مراقبة | خلفية أمواج Canvas إجرائية؛ مشروع جديد بلا مستخدمين. موجتنا الحالية (مؤثر wave) تكفي |
| [natural-disasters](https://github.com/Token-Gremlin/natural-disasters) / [Windward](https://github.com/jordanz00/Windward) | MIT | مرفوض | محيط وغيوم ثلاثية الأبعاد بـWebGL/WebGPU؛ لا تتوافق مع محرك Canvas 2D ولا مع أسلوبنا المسطح |
| [2D-Canvas-Image-Particles](https://github.com/Arkounay/2D-Canvas-Image-Particles) | MIT | مراقبة | جسيمات من صورة بـCanvas 2D؛ مؤثراتنا (قصاصات، بتلات، ثلج) إجرائية وتكفي |
| [pySaliencyMap](https://github.com/akisatok/pySaliencyMap) | MIT (ملف LICENSE 2020؛ ترويسة الملفات القديمة تقول «جميع الحقوق محفوظة» والرخصة المرفقة هي الحاكمة) | **معتمد (الجولة ٨)** | خريطة بروز Itti-Koch-Niebur على OpenCV، مضمّنة في `vendor/pysaliencymap`. في `thumbnail`: حصة البروز على الوجوه والعنوان وموضع الذروة؛ ذروة على الخلفية = تحذير (ep010: السقف الأحمر يسبق وجه دبدوب) |

## الأصوات
| الأداة | الترخيص | الحالة | ملاحظة |
|---|---|---|---|
| [Piper TTS](https://github.com/OHF-Voice/piper1-gpl) (kareem) | GPL-3.0 (أداة منفصلة) | معتمد | صوت الراوي. منذ 2026-12-18 يُستدعى فعلاً من سطر الأوامر (`piper`) لا كمكتبة؛ `KIDS_STUDIO_PIPER_LIB=1` يعيد الاستيراد للمقارنة |
| [text2tashkeel](https://github.com/TigreGotico/text2tashkeel) (rawi) | Apache-2.0 | **معتمد (الجولة ١)** | تشكيل أدق قبل Piper. نماذجه داخل حزمة PyPI ولا يحتاج شبكة. أخطاء التشكيل على جمل الأطفال نزلت من 17.5% إلى 4.0% |
| [libtashkeel](https://github.com/mush42/libtashkeel) | MIT | معتمد (بديل) | يملأ الكلمة التي يغيّر rawi حروفها، ويعيد الشدة التي يُسقطها |
| [CATT](https://github.com/abjadai/catt) (`catt-tashkeel`) | Apache-2.0 | معتمد (جولة ٤) | محرّك تشكيل ثالث يصوّت على حركات الجذع؛ النموذج من إصدارات GitHub (يعمل دون شبكة بعد التنزيل) |
| [shakkelha](https://github.com/AliOsm/shakkelha) | MIT | مراقبة | نماذج Keras قديمة (2023)؛ CATT أحدث وأدق |
| [farasapy](https://github.com/MagedSaeed/farasapy) | MIT | مرفوض | غلاف لخدمة Farasa (Java/شبكة)، ليس محلياً بالكامل |
| [pedalboard](https://github.com/spotify/pedalboard) | GPL-3.0 | **أُزيل (2026-12-18)** | كانت تُستورد كمكتبة خلافاً لقاعدة GPL. حلّت محلها `polish.py` (numpy + scipy، BSD) بالسلسلة نفسها. الاستعادة: `pip install pedalboard` و`KIDS_STUDIO_POLISH=pedalboard` |
| [pyloudnorm](https://github.com/csteinmetz1/pyloudnorm) | MIT | **معتمد (الجولة ٣)** | علو BS.1770 لكل جملة رواية مقابل الموسيقى: تخفيض الموسيقى صار تكيّفياً (6–15 dB) بهدف 12 LU. على مسارات ep006: أدنى فرق 9.9 ← 12.0 LU، والوسيط بقي 15.8. ومقياس «الراوي فوق الموسيقى» في QA صار يعمل |
| [shortform-audio-kit](https://github.com/Korzgun/shortform-audio-kit) | MIT | مراقبة | مازج ffmpeg بثلاث طبقات وتخفيض جانبي؛ جديد جداً، وتخفيضنا التكيّفي يغطي الحاجة |
| [sfizz](https://github.com/sfztools/sfizz) + [VSCO-2-CE](https://github.com/sgossner/VSCO-2-CE) + [VCSL](https://github.com/sgossner/VCSL) | BSD / CC0 | معتمد | أوركسترا الأغاني |
| [ZzFX](https://github.com/KilledByAPixel/ZzFX) | MIT | معتمد | مؤثرات كرتونية متزامنة مع الحركة |
| [tts_arabic](https://github.com/nipponjo/tts_arabic) | MIT | مراقبة (الشبكة) | FastPitch/Mixer عربي بأربعة أصوات، مع تحكم في السرعة والطبقة. نماذجه على Google Drive وهو محجوب هنا |
| [SILMA TTS](https://github.com/SILMA-AI/silma-tts) / [Habibi-TTS](https://github.com/SWivid/Habibi-TTS) | MIT / CC-BY-NC | مراقبة (الشبكة) | نماذجها على huggingface.co، وهو محجوب هنا |
| [hadith-tts](https://github.com/famashines/hadith-tts) | Apache | مراقبة | عربية كلاسيكية مع توقيت الكلمات؛ لكنتها لا تناسب الأطفال |
| [VoiceTuT-TTS](https://github.com/MohammedAly22/VoiceTuT-TTS) | — | مرفوض | لهجة مصرية، والسلسلة بالفصحى |
| egyptian-tts-tiny-voca / nabra-tts | MIT / — | مراقبة (الشبكة) | نماذج عربية صغيرة؛ أوزانها على huggingface.co المحجوب هنا. الأولى مصرية اللهجة |
| [HeadTTS](https://github.com/met4citizen/HeadTTS) | MIT | مرفوض | Kokoro مع فيزيمات؛ لا يدعم العربية |
| [qaf](https://github.com/M-Alkassem/qaf) | Apache-2.0 | مراقبة (الشبكة) | فصحى وشامي على OmniVoice؛ نماذجه على huggingface.co المحجوب هنا |
| [HeadTTS](https://github.com/met4citizen/HeadTTS) / HeadAudio | MIT | مراقبة | TTS محلي بطوابع زمنية وفيزيمات (Kokoro)، لكن بلا عربية؛ مرجع لربط الفيزيمات حين يتوفر توقيت عربي |

## حركات الشخصيات
| الأداة | الترخيص | الحالة | ملاحظة |
|---|---|---|---|
| [wobble](https://github.com/skevy/wobble) | MIT | معتمد | نوابض للحركة الثانوية (الأذنان، والذيل، والوشاح) |
| [walk-cycle-character-motion](https://github.com/iqbalatvideogen-png/walk-cycle-character-motion) | MIT | **معتمد (الجولة ١، تقنية)** | جداول المشيات. منها أخذنا: طور الخطوة من المسافة، وقدماً ثابتة على الأرض، وحوضاً أعلى عند العبور، ومشية لكل مزاج |
| [inverse-kinematics](https://github.com/tmf-code/inverse-kinematics) | MIT | مراقبة | IK بعظمتين لو احتجنا ركبة ومرفقاً |
| [stick-figure-studio](https://github.com/mariobilly/stick-figure-studio) | MIT | مراقبة | استوديو تحريك ثنائي الأبعاد في المتصفح مع IK وخط زمني؛ نأخذ منه أفكار IK إن احتجنا ركباً ومرافق |
| [lipsync-engine](https://github.com/Amoner/lipsync-engine) / [OpenFaceFX](https://github.com/OpenFaceFX/OpenFaceFX) | MIT | مراقبة | مزامنة شفاه من الصوت والنص إلى فيزيمات. السلسلة الآن بالراوي فقط، والأفواه لا تتكلم؛ نعود إليها إن رجعت أصوات الشخصيات (بديل لـRhubarb) |
| [canvas-sprite-skeletal-animation-js](https://github.com/blackmoon87/canvas-sprite-skeletal-animation-js) | MIT | مرفوض | لصور sprite مرسومة مسبقاً |
| [mantoq](https://github.com/mush42/mantoq) | MIT | مراقبة (مرشّح للتجربة) | تحويل العربية المشكولة إلى فونيمات (من مؤلف libtashkeel)؛ الطريق إلى أشكال فم حسب الحرف (فيزيمات) بدل الفتح والإغلاق الإيقاعي. يحتاج توقيت الكلمات من Piper أولاً |
| [ft-motion](https://github.com/imserhatdemir/ft-motion) / bebou-motion / turbo-render | MIT | مراقبة | محركات «Canvas 2D → MP4» بضبابية حركة؛ لدينا الشيء نفسه داخلياً (motionBlur + ffmpeg) |

## ديناميكية الحركة والكاميرا
| الأداة | الترخيص | الحالة | ملاحظة |
|---|---|---|---|
| explainer-video `computeBeatCamera` | MIT | معتمد | كاميرا تتنفس مع الإيقاع |
| [PySceneDetect](https://github.com/Breakthrough/PySceneDetect) | BSD-3 | **معتمد (الجولة ٣)** | كاشف القطعات في QA (ContentDetector، عتبة 15). على شورتس ep006: 25 من 28 قطعاً بلا قطع زائف، مقابل 15 لكاشف ffmpeg القديم. القطعات الثلاث الباقية انتقالات تدريجية |
| [motion](https://github.com/motiondivision/motion) | MIT | مراقبة | نوابض وتوقيتات جاهزة؛ wobble الموجود يغطي حاجتنا، وmotion مبني لـDOM/React لا لـCanvas |
| [GSAP](https://github.com/greensock/GSAP) | ترخيص خاص | مرفوض | ليس ترخيصاً مفتوحاً معيارياً |
| [motion-canvas](https://github.com/motion-canvas/motion-canvas) / [remotion](https://github.com/remotion-dev/remotion) | MIT / خاص | مرفوض | محركات كاملة تحلّ محل محركنا ولا تكمّله |
| [joox-animation-engine](https://github.com/Jooxtin/joox-animation-engine) | Apache-2.0 | مراقبة | محرك تحريك شخصيات إجرائي 2D/2.5D جديد جداً (ديسمبر 2026، نجمتان)؛ نعود إليه حين ينضج |
| [vazirmatn-soft](https://github.com/truthofmatthew/vazirmatn-soft) | OFL-1.1 | مراقبة | خط عربي مدوّر ناعم؛ Baloo Bhaijaan 2 (OFL) يفي بالغرض في الصور المصغّرة والعناوين |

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

### الجولة ٣ (16 ديسمبر 2026، مع ep007، وبطلب المستخدم: «ثبّت الأدوات هنا»)
- **البحث:**
  - الأصوات: pyloudnorm، audio ducking sidechain، arabic text to speech offline.
  - ديناميكية الحركة والمونتاج: PySceneDetect، easing functions.
  - الحركة: 2d character rig canvas.
  - الخلفيات: procedural tree generator.
- **ما ثبّتناه** (`kids_studio/requirements.txt`):
  1. **pyloudnorm (MIT):** تخفيض تكيّفي للموسيقى تحت الراوي.
     - أدنى فرق بين الراوي والموسيقى على مسارات ep006: 9.9 ← 12.0 LU.
     - ومقياس الحوار في QA صار يعمل.
  2. **PySceneDetect (BSD-3) + OpenCV:** كاشف القطعات في QA.
     - 15 ← 25 من 28 قطعاً على ep006، بلا قطع زائف.
- **لم يُعتمد:** الأدوات الأخرى جديدة جداً، أو بلا ترخيص، أو لا تضيف شيئاً.
- **الجولة القادمة:** تلقائياً بمهمة أسبوعية، ومع كل فيديو جديد.

### الجولة ٤ (17 ديسمبر 2026، مع ep008 «فانوس نونو»)
- **البحث:**
  - الخلفيات: starfield canvas، night sky generator، procedural trees canvas، parallax background generator.
  - الأصوات: arabic diacritization، arabic tts offline onnx، audio beat tracking.
  - الحركة وديناميكيتها: easing functions، spring physics animation، 2d lighting canvas، firefly particles.
  - الشخصيات: cartoon character svg generator، lip sync viseme.
- **لماذا التشكيل:** في كل حلقة نضيف عشرات الكلمات يدوياً إلى قاموس STEMS لأن المحرّكين أخطآ فيها (ep008 وحدها: 22 كلمة).
- **ما ثبّتناه: CATT (Apache-2.0)**، حزمة `catt-tashkeel` + نموذج encoder-decoder من إصدارات GitHub (`tashkeel.install_catt()`).
  - **القياس** على 197 «كلمة صعبة» (كلمات القاموس في جملها الأصلية من ep005–ep008):
    - كل محرّك وحده: rawi 108، libtashkeel 117، CATT-EO 136، **CATT-ED 150** (76%).
    - خط الإنتاج كاملاً دون القاموس (كأنها حلقة جديدة بكلمات لم نرها): **56% ← 63%** صحيحة.
    - الكلمات التي يعرضها `check` للمراجعة اليدوية: **200 ← 45** (−78%).
  - **كيف:** تصويت بالأغلبية على حركات الجذع (`vote`): نغيّر قراءة rawi فقط إن اتفق CATT وlibtashkeel ضدها، ويبقى الإعراب من rawi.
    جرّبنا أن نأخذ CATT كلما انفرد rawi (71%) لكنه أفسد كلمات صحيحة (سَقَتْ، لَوَّحَتْ)، فاخترنا الأغلبية الحقيقية.
  - **الكلفة:** ~0.4 ث لكل جملة (دقيقة تقريباً للحلقة)، ونموذج 86MB خارج المستودع.
  - **اختبار:** `test_catt_majority_vote_on_stem_vowels`.
- **وأضفنا لهذه الحلقة:** الغابة ترسم وقت اليوم بنفسها (صباح/نهار/غروب/ليل بنجوم وقمر)، والفانوس ينطفئ ويضيء (`level`).
- **للجولة القادمة:** أشجار brileta-sprites إن نضجت؛ وقياس دقة الإعراب (أواخر الكلمات) لـCATT مقابل rawi.

### الجولة ٥ (18 ديسمبر 2026، مع ep009 «كوب دبدوب الدافئ»)
- **البحث (`gh api search/repositories`):**
  - الشخصيات/الصورة المصغّرة: wcag contrast ratio python، thumbnail text contrast.
  - الحركة وديناميكيتها: bezier-easing، easing-utils، spring animation canvas 2d، joox animation engine.
  - الأصوات/الموسيقى: pytheory، musicpy، children song generator.
  - الخلفيات: canvas snowfall، react-snowfall، procedural winter scene.
  - السلامة: photosensitive epilepsy checker (EPI-LENS، media-qa).
- **ما ثبّتناه: `wcag-contrast-ratio` 0.9 (MIT، gsnedders)** مضمّنة في `kids_studio/vendor/wcag_contrast_ratio/` مع رخصتها (عجلة PyPI لا تُبنى على بايثون 3.13، والحزمة 30 سطراً).
  - **لماذا:** عنوان الصورة المصغّرة أصفر بحدّ بنفسجي؛ لم يكن عندنا رقم يقول إنه يُقرأ على ثلج فاتح أو ليل داكن.
  - **كيف:** `thumbnail.text_contrast` يقيس نسبة WCAG 2.0 للتعبئة وللحدّ مقابل متوسط لون الخلفية تحت صندوق العنوان (من إطار المحرك قبل الطبقة)؛ `check` يحذّر إن كان الأعلى منهما < 3.0 (الحد الأدنى للنص الكبير).
  - **القياس** (الأعلى من التعبئة/الحدّ، أفقي / عمودي): ep005 5.6/7.1، ep006 6.9/6.9، ep007 8.4/7.6، ep007s 9.8/8.6، ep008 11.4/10.6 (في الليل تحمل التعبئة الصفراء)، ep008s 13.0/11.5، ep009 8.2/9.2، ep009s 5.2/5.6 (على الثلج يحمل الحدّ البنفسجي). أدنى قيمة ممكنة مع هذه اللوحة ≈ 3.4، فالفحص يحرس أي تغيير قادم للألوان.
  - **اختبار:** `test_thumbnail_text_contrast_measured_with_wcag`.
- **تجربة:** `gre/bezier-easing` (MIT، 1.8k★، ملف واحد بلا تبعيات): منحنيات cubic-bezier لتحضير/تجاوز الإيماءات بدل `easeOutBack` الواحد؛ نجرّبه عندما نضبط توقيت إيماءات النجمة الجديدة.
- **مراقبة:** `kennethreitz/pytheory` (MIT، نظرية موسيقى: سلالم وأوتار لتوليد ألحان أغانٍ أغنى)، `Rainbow-Dreamer/musicpy` (LGPL-2.1، أشمل لكن الرخصة أثقل)، `Pi-0r-Tau/EPI-LENS` (MIT، فحص حساسية ضوئية في المتصفح؛ نقارن نتائجه بـIRIS عندنا)، `mateopinto56-go/media-qa` (MIT، فحوص ومضات بـffmpeg)، `joox-animation-engine` (Apache-2.0، صغير جداً).
- **مرفوض:** `cahilfoley/react-snowfall` (MIT، React فقط؛ ثلجنا موجود في `engine.js` وناجح في IRIS)، `AndrewRayCode/easing-utils` (بلا رخصة)، `MarkMelGen` (رخصة غير محددة).
- **وأضفنا لهذه الحلقة من دون أداة خارجية:** إيماءات النجمتين (`starGesture`، انظر CAST_REVIEW ٢)، تحذير `prop_gesture` في `check`، مرشّح أسماء القنوات بكلمات كاملة.
- **للجولة القادمة:** تجربة bezier-easing فعلاً؛ pytheory لألحان الأغاني؛ ومقارنة EPI-LENS بـIRIS على حلقة.

### الجولة ٦ (18 ديسمبر 2026، مع ep010 «لمعة تقول شكراً»)
- **البحث (`gh api search/repositories`):**
  - الشخصيات: cartoon face generator svg، cartoon eye blink، lipsync / viseme.
  - الخلفيات: procedural trees javascript، procedural building generator canvas، watercolor procedural texture.
  - الأصوات: melody generation children، arabic text to speech offline، arabic diacritics restoration، audio ducking sidechain.
  - حركة الشخصيات وديناميكيتها: spring animation javascript، anticipation overshoot easing، squash and stretch tween، follow through.
- **ما ثبّتناه: `gre/bezier-easing` (MIT، 1.8k★)** في `engine/vendor/bezier-easing.js` مع رخصته (74 سطراً، بلا تبعيات؛ كان «تجربة» في الجولة ٥).
  - **لماذا:** دخول كل إيماءة كان بمنحنى `easeOutBack` الذي ينطلق بأقصى سرعة من الإطار الأول: طقطقة صغيرة في الرأس عند بدء كل تلويح/إشارة.
  - **كيف:** `gestureEnter` = cubic-bezier(.45, −.22, .35, 1.18): سرعة صفر في البداية، تحضير صغير عكس الاتجاه، ثم تجاوز خفيف (مبدأ Anticipation + Overshoot).
  - **القياس** (قفزة سرعة الرأس في نافذة الدخول 0–0.8ث، بنصف قطر الوجه): نونو تلويح 0.044 ← 0.007، إشارة 0.075 ← 0.017، رفع الذراعين 0.052 ← 0.013؛ لمعة إشارة 0.11 ← 0.029، رفع 0.089 ← 0.022 (تلويح لمعة 0.063 ← 0.065: أرجحتها جيبية ولا يؤثر فيها الدخول).
  - **اختبار:** `test_gesture_entry_has_no_pop` (< 0.03).
- **مراقبة:** `catdad/canvas-confetti` (ISC، 12.9k★؛ قصاصاتنا موجودة، نقارن الشكل لاحقاً)، `christophschuhmann/cartoon-face-generator` (MIT، جديد جداً، 100 وصفة تعبير بمعالم ثابتة: قد يفيد في تنويع «فخور/سعيد»)، `mush42/hareef` (MIT، نماذج تشكيل حديثة: نقارنه بـCATT عندما تتوفر أوزانه على مضيف مسموح)، `Korzgun/shortform-audio-kit` (MIT، خلط ثلاثي الطبقات بـffmpeg؛ لدينا تخفيض تكيفي)، `Hamza5/Pipeline-diacritizer` (MIT، قديم 2021).
- **مرفوض:** `dgreenheck/ez-tree` (MIT لكن Three.js ثلاثي الأبعاد)، `motiondivision/motion` و`GSAP` (DOM/React وليس Canvas؛ GSAP رخصته خاصة)، `hecomi/uLipSync` (Unity)، `bytedance/LatentSync`/`facefusion` (تزامن شفاه بالتعلم العميق على وجوه حقيقية: خارج أسلوبنا وثقيل)، `Robert-GitHubUserName/LipSync` (بلا رخصة).
- **وأضفنا لهذه الحلقة من دون أداة خارجية:** الحيّ يرسم وقت اليوم بنفسه (صباح/نهار/غروب/ليل بقمر ونوافذ مضاءة) بدل أن يتحوّل إلى حديقة الغروب.
- **للجولة القادمة:** cartoon-face-generator لتنويع التعابير؛ مقارنة hareef بـCATT؛ pytheory للألحان.

### الجولة ٧ (19 ديسمبر 2026، مع ep011 «أين طائرة نونو؟»)
بحث `gh api search/repositories` في المحاور الخمسة (20 استعلاماً). الملاحظ: الاستعلامات متعددة الكلمات مع الفرز بالنجوم تعيد نتائج قليلة؛ الاستعلامات القصيرة أنفع.

| الأداة | المحور | الترخيص | القرار | السبب |
|---|---|---|---|---|
| ImageHash (JohannesBuchner) | الشخصيات | BSD-2-Clause | **معتمد ومثبّت** (`pip install ImageHash`) | يجيب عن بند مفتوح منذ المراجعة ٢: «فخور» و«سعيد» متشابهان من بعيد. الآن `cast` يحسب dHash 16×16 للبّ كل تعبير بعد تصغيره إلى 64 بكسل ويبلّغ عن كل زوجين مسافتهما < 30 بتاً (جُرّب pHash 8 أولاً فقاس شكل الرأس لا التعبير: لمعة سعيدة/حزينة = 0)؛ القياس في CAST_REVIEW.md «المراجعة ٤» |
| dhash (benhoyt) / blockhash-python | الشخصيات | MIT | مرفوض (مكرر) | يفعلان الشيء نفسه؛ ImageHash يجمع pHash وdHash وwHash في حزمة واحدة ومثبّت |
| mantoq (mush42) | حركات الشخصيات | MIT | مراقبة (مرشّح) | فونيمات عربية محلية؛ مفيد حين نملك توقيت الكلمات |
| quranic-phonemizer (QUD) / quran-g2p | حركات الشخصيات | MIT / بلا | مرفوض | مخصّص للتلاوة بأحكام التجويد لا للكلام العادي |
| Arabic-Phonetiser (nawarhalabi) / ara-pronunciation-tool | حركات الشخصيات | بلا / GPL-3.0 | مرفوض | بلا ترخيص، أو GPL مكتبةً |
| qaf (M-Alkassem) | الأصوات | Apache-2.0 | مراقبة (الشبكة) | TTS فصحى حديث؛ نماذجه على huggingface.co المحجوب |
| Momken-Arabic-TTS / animdsl / CineForge | الأصوات / الحركة | بلا ترخيص | مرفوض | بلا ترخيص صريح |
| 2D-Canvas-Image-Particles (Arkounay) | الخلفيات | MIT | مراقبة | جسيمات Canvas خفيفة؛ لا حاجة الآن |
| joox-animation-engine (Jooxtin) | ديناميكية الحركة | Apache-2.0 | مراقبة | جديد جداً |
| canvas-sprite-skeletal-animation-js | حركات الشخصيات | MIT | مرفوض سابقاً | لم يتغير |

**القياس (قبل ← بعد):** قبل الجولة لم يكن للمراجعة أي رقم لتمايز التعابير (حكم بالعين فقط). بعدها: مصفوفة مسافات لكل شخصية في `cast.json` وقسم «تمايز التعابير من بعيد» في `cast.md`؛ الأرقام الفعلية في CAST_REVIEW.md «المراجعة ٤». اختبار: `test_face_distinctness_uses_perceptual_hash_at_phone_size`.

### الجولة ٨ (19 ديسمبر 2026، مع ep012 «دبدوب الصادق»)
بحث `gh api search/repositories` في المحاور الخمسة (38 استعلاماً: 18 طويلاً أعادت القليل، و20 قصيراً أعادت الأغلب). الحاجة التي بدأنا منها: الصورة المصغّرة تُقيَّم بقواعد هندسية (وجه مقطوع، نص فوق وجه، تباين) ولا نعرف **أين تقع عين المشاهد أولاً**.

| الأداة | المحور | الترخيص | القرار | السبب |
|---|---|---|---|---|
| pySaliencyMap (akisatok) | الخلفيات / التغليف | MIT | **معتمد ومضمّن** (`kids_studio/vendor/pysaliencymap`، 2 ملفان + LICENSE، يستخدم OpenCV المثبّت أصلاً) | نموذج Itti-Koch-Niebur الكلاسيكي بلا شبكة ولا نماذج؛ الحسبة ~1ث على نصف الدقة. أعطى على ep011 ذروة على عينَي نونو المندهش (صحيح بالعين)، وعلى ep010 ذروة على سقف بيت أحمر في الخلفية لا على الوجوه (ملاحظة لم تلتقطها أي قاعدة سابقة) |
| numpy-saliency / PertMap | التغليف | MIT | مرفوض | بروز لتفسير الشبكات العصبية لا للانتباه البصري |
| HeadTTS / HeadAudio (met4citizen) | الأصوات / حركات الشخصيات | MIT | مراقبة | فيزيمات بطوابع زمنية لكن للإنجليزية |
| klaam (ARBML) / arabic-tacotron-tts | الأصوات | MIT | مرفوض | نماذج Tacotron قديمة تحتاج GPU وتنزيلاً من مضيفين محجوبين |
| AccoMontage2 | الأصوات (موسيقى) | MIT | مرفوض | توليد مصاحبة بنماذج ثقيلة (PyTorch)؛ موسيقانا الإجرائية تكفي للسن 2–5 |
| ft-motion / bebou-motion / turbo-render | ديناميكية الحركة | MIT | مراقبة | مكرر لما لدينا |
| vazirmatn-soft | الخلفيات (خط) | OFL-1.1 | مراقبة | بديل لخط العناوين إن احتجنا طابعاً أنعم |
| 2d-self-puppet (intellightkz) | حركات الشخصيات | MIT | مراقبة | دمية Remotion بإطارات مسح (smear) وغليان خط؛ فكرة «smear frames» للقفزات السريعة تستحق تجربة مستقلة |
| squash/stretch repos (Unity/Godot/iOS) | ديناميكية الحركة | متنوعة | مرفوض | ليست Canvas 2D |

**القياس (قبل ← بعد):** قبل الجولة لم يكن للصورة المصغّرة أي مقياس انتباه. بعدها: `attention` في بيانات كل صورة (`faces`, `text`, `bottom`, `peak`, `peak_on`) وتحذيران في `thumbnail.check` (ذروة على الخلفية −10، الوجوه+النص < 25٪ −5). على 15 صورة (ep010–ep012): الوجوه+النص 0.29–0.38، الذروة على وجه في 12 صورة وعلى الخلفية في 3 (ep010 الثلاث). اختبار `test_thumbnail_attention_finds_the_face_and_flags_a_background_peak`.

### الجولة اليومية (18 ديسمبر 2026، «مراجع الأدوات اليومي»، الفرع `claude/daily-tools-20261218`)
- **سبب الجولة:** `pip-licenses` أظهر أن `piper-tts` و`pedalboard` (GPL-3.0) يُستوردان كمكتبات في `voice.py`، خلافاً لقاعدة «GPL أداة منفصلة فقط».
- **ما تغيّر:**
  1. **Piper عبر سطر الأوامر** (`voice._CliVoice`): الأمر `piper` الذي تثبته الحزمة نفسها، بالمعاملات نفسها (length/noise/noise-w). القياس على جملة رواية:
     المدة 8.94 ← 8.96 ث (الفرق من عشوائية VITS لا من الطريقة)، وRMS 0.164 مقابل 0.153. **الكلفة:** 1.38 ث للسطر بدل 0.27 (تحميل النموذج في كل استدعاء)؛
     `KIDS_STUDIO_PIPER_LIB=1` يعيد السرعة القديمة عند الحاجة.
  2. **polish.py بدل pedalboard** (مرشحات RBJ + ضاغط + غرفة اصطناعية). على ثلاث جمل (راوٍ، نونو، ماما) مقابل pedalboard:
     LUFS ‎−16.71/‎−16.78/‎−17.16 مقابل ‎−16.89/‎−17.15/‎−17.59؛ ميل الطيف (3 kHz/300 Hz) ضمن 1 dB؛ عامل الذروة 7.00 مقابل 6.98 بعد معايرة الهجوم؛
     الارتباط 0.94–0.96. أسرع (0.08 ث مقابل 0.03 ث لـpedalboard على 9 ث من الصوت، لكن بلا مكتبة مترجمة).
  3. **playwright==1.63.0**: التثبيت الحر جلب 1.66 الذي يطلب متصفحاً غير موجود (`chromium_headless_shell-1259`) فسقط 21 اختباراً؛ بالتثبيت تمر كلها دون أي ربط يدوي.
  4. وصف `kids-episode` يصرّح بأسبقيته داخل المستودع على `cartoon-studio` و`cartoon-video-routine`.
- **الاختبارات:** 95 ← 97 ناجحاً (`test_piper_is_a_separate_program_not_an_import`، `test_polish_chain_is_gpl_free_and_keeps_the_shape`).
- **ما لم يُعتمد:** rtk (ضغط مخرجات الأوامر): مقيس في scratch ‎−25.8% إجمالاً، لكن hook يُسقط `python3 -m` من pytest ويخفي traceback؛ مراقبة.

### مهارات المستخدم المضافة (2026-12-17) — دمجها في الأداة
| المهارة | ما أخذناه | الحالة |
|---|---|---|
| khayal-studio (أداة المستخدم نفسه) | مؤثرات `petals` و`snow` و`shooting_star` في `engine.js`، مهدّأة لعمر 2–5؛ IRIS ناجح في الست حالات (أفقي وعمودي) | معتمد |
| khayal-studio | `speedlines` (خطوط سرعة تتبدل 12 مرة في الثانية) | مرفوض: نمط وامض لا يناسب الصغار ولا IRIS |
| letmewatch | طريقة المشاهدة (إطارات مختومة بالوقت تُقرأ دفعات من 8) ← الأمر `watch` مربوطاً بالقصة وبتحذيرات QA وعلوّ كل جزء | معتمد (الفكرة؛ بلا كود منسوخ) |
| letmewatch: تفريغ الصوت بـwhisper | كان سيتحقق من أن الراوي نطق الجمل كاملة | مراقبة: نماذج whisper على openaipublic.azureedge.net غير مسموح بها في هذه البيئة |
| cartoon-studio / cartoon-video-routine | أصل المحرك؛ أخذنا انضباط الروتين (كل الخطوات دون سؤال، إخراج في الخلفية، تحقق ثم تسليم) في مهارة `kids-episode` | معتمد |
| vidiq-packaging-studio | قواعد التغليف موجودة في `youtube.py`؛ استدعاء vidIQ مدفوع (رصيد) فلا يُستعمل دون موافقة | مراقبة |
| video-merger / image-enhancer / image-upscaler / background-remover (MegaScenes) | خدمات على الإنترنت برصيد، وخوادمها محجوبة هنا | مرفوض لهذه الأداة: ليست محلية |

المهارات المركّبة الجديدة في `.claude/skills/`: `kids-episode` (الحلقة من الفكرة إلى التقرير)، `kids-watch` (مشاهدة الفيديو بعد الإخراج)،
`kids-evolve` (مراجعة الشخصيات والحركة + الدروس + جولة الأدوات).


## أدوات Claude Code والتوكينز
الأدوات هنا لا تدخل في الفيديو نفسه، بل في بيئة Claude Code التي تنتجه: هدفها وقت أقل وتوكينز أقل في كل جلسة دون أي تغيير في المخرجات.

| الأداة | الترخيص | الحالة | ملاحظة |
|---|---|---|---|
| [AITMPL / claude-code-templates](https://github.com/davila7/claude-code-templates) (aitmpl.com) | MIT | **معتمد جزئياً (2026-12-18، بطلب المستخدم)** | كتالوج من آلاف المكوّنات لـClaude Code (وكلاء، أوامر، مهارات، hooks، إعدادات). أخذنا منه **الإعدادات فقط**: ستة متغيرات بيئة في `.claude/settings.json` توقف الطلبات الخلفية (اقتراح السؤال التالي، ملخص الغياب، عنوان الجلسة، ملخصات الوكلاء، تذكيرات الهدف) وتبكّر ضغط الجلسة الخاملة إلى 100 ألف توكن. مصدر الأرقام في الكتالوج: محادثة من 3 أوامر نزلت من 7 طلبات (~85 ألف توكن) إلى 4 (~40 ألف) بالإجابات نفسها. تحققنا من وجود الأسماء الستة في Claude Code 2.1.352. التفاصيل في `.claude/README.md` |
| AITMPL: سطر الأوامر `npx claude-code-templates` | MIT | مراقبة | يحمّل المكوّنات من GitHub وقت التشغيل ويرسل إحصاءات استخدام مجهولة إلى aitmpl.com (يُعطَّل بـ`CCT_NO_TRACKING=true`). ليس محلياً فلا نثبّته في خط الإنتاج؛ ننسخ الملفات التي نحتاجها يدوياً بعد قراءتها |
| AITMPL: وكلاء `ffmpeg-clip-team` (video-editor، audio-mixer، audio-quality-controller) | MIT | مراقبة | توجيهات عامة لـffmpeg بلا كود؛ خط إنتاجنا (`render.py`، `media_qa.py`، `music.py`) أدق منها، وكل وكيل يضيف وصفه إلى سياق كل جلسة |
| AITMPL: مهارات `skills/video` (remotion، motion-canvas، manim، sora، hyperframes) | MIT | مرفوض | محركات أو خدمات بديلة سبق رفضها (انظر «ديناميكية الحركة») أو تحتاج شبكة وحسابات |
| AITMPL: `settings/environment/performance-optimization.json` | MIT | مرفوض | `CLAUDE_CODE_MAX_OUTPUT_TOKENS=8000` يقطع مخرجاتنا الطويلة، و`DISABLE_NON_ESSENTIAL_MODEL_CALLS` لم يعد موجوداً في نسخة Claude Code الحالية |
| AITMPL: `hooks/monitoring/context-timeline` و`settings/statusline/context-monitor` | MIT | مراقبة | مراقبة السياق في الطرفية والمتصفح؛ تحتاج جهازاً محلياً، وجلساتنا سحابية |
