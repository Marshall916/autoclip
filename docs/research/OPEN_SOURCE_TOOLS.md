# أدوات مفتوحة المصدر لاستوديو حلقات الأطفال

مراجعة GitHub بتاريخ 2026-12-15. أرقام النجوم والتراخيص من بحث GitHub نفسه (search/repositories).
القاعدة: نستورد ما يحل مشكلة رأيناها في ep003. **ما ورد هنا ليس استشارة قانونية**: راجع الرخصة قبل النشر التجاري.

## 1. ما استوردناه الآن (يعمل في kids_studio)

| الأداة | النجوم | الرخصة | كيف نستعملها | المشكلة التي تحلها |
|---|---|---|---|---|
| [FluidSynth](https://github.com/FluidSynth/fluidsynth) | 2.6k | LGPL-2.1 | برنامج خارجي (`fluidsynth -F`) في `music.py` | الموسيقى كانت نغمات جيبية مولّدة؛ الآن آلات حقيقية |
| FluidR3_GM SoundFont (حزمة `fluid-soundfont-gm`) | — | MIT | أصوات 128 آلة General MIDI | جيتار، إكسيليفون، جلوكنشبيل، وتريات، أصوات بشرية «أوو» للغناء |
| [pretty-midi](https://github.com/craffel/pretty-midi) | 1k | MIT | مكتبة Python في `music.py` | كتابة نوتة الأغنية واللحن والطبول |
| [Piper TTS](https://github.com/OHF-Voice/piper1-gpl) (`piper-tts`) | 6.6k | GPL-3.0 | مكتبة منفصلة يستدعيها `voice.py` | لا صوت للشخصيات؛ الآن كل سطر كلام مقروء |
| صوت `ar_JO-kareem-medium` (من [sherpa-onnx tts-models](https://github.com/k2-fsa/sherpa-onnx/releases/tag/tts-models)) | — | البيانات: [arabicttstrain](https://github.com/AliMokhammad/arabicttstrain) **بلا رخصة معلنة** | النموذج الوحيد المتاح لـPiper بالعربية | صوت عربي محلي بلا خدمة مدفوعة |
| [Rhubarb Lip Sync](https://github.com/DanielSWolf/rhubarb-lip-sync) | 2.9k | MIT (والمكونات BSD/MIT) | برنامج خارجي `-r phonetic` | الفم كان يتحرك بموجة عشوائية؛ الآن أشكال A–H مطابقة للصوت |
| ffmpeg `rubberband` | — | (مضمّن في ffmpeg) | رفع طبقة الصوت لكل شخصية | صوت رجل بالغ واحد ← 6 أصوات (نونو، مشمش، دبدوب، لمعة، ماما، الراوي) |

### الجولة الثانية: الجودة والشخصيات والتصميم

| الأداة | النجوم | الرخصة | كيف نستعملها | المشكلة التي تحلها |
|---|---|---|---|---|
| [libtashkeel](https://github.com/mush42/libtashkeel) (نموذج Hareef) | 55 | MIT | النموذج `model.onnx` وجداول الرموز منسوخة في `kids_studio/third_party/libtashkeel`، والمنطق منقول إلى Python في `tashkeel.py` (onnxruntime) | Piper كان يقرأ النص غير المشكول بتخمين. الآن كل سطر يُشكَّل قبل القراءة، مع الحفاظ على تشكيل المؤلف |
| [GeneralUser GS](https://github.com/mrbumpy409/GeneralUser-GS) | 244 | رخصة حرة تسمح بالاستعمال التجاري | SoundFont يُنزَّل بـ`fetch-voice` ويُفضَّل على FluidR3 تلقائياً | آلات أنعم وأدق (الجلوكنشبيل والجيتار والأصوات البشرية) |
| [pedalboard](https://github.com/spotify/pedalboard) (Spotify) | 6.6k | GPL-3.0 | مكتبة في `voice.polish`: مرشح هدير، وتوازن ترددي، وضاغط، وغرفة صغيرة | صوت TTS جاف و«علبي» بعد رفع الطبقة، فصار أوضح وأقرب لعالم الحلقة |
| [Baloo Bhaijaan 2](https://github.com/google/fonts/tree/main/ofl/baloobhaijaan2) (google/fonts) | 20.9k (المستودع) | SIL OFL 1.1 | مضمّن في `engine/vendor/fonts`، ويُحمَّل في صفحة المحرك | بطاقة عنوان السلسلة والحلقة، واللافتات والترجمة، بخط عربي مدوّر طفولي بدل DejaVu |
| [simplex-noise.js](https://github.com/jwagner/simplex-noise.js) 2.4.0 | 1.9k | MIT | `engine/vendor/simplex-noise.js` | ملمس ورق رسم ناعم يعطي الإطار مظهر كتاب قصص بدل الرسم الرقمي المسطح |

وإضافات في المحرك نفسه، بلا مكتبات:
- **عمق الميدان:** الخلفية تُضبَّب في اللقطات المتوسطة والقريبة فتبرز الشخصية. مرشح `blur` في Canvas يأخذ ~10ث للإطار بلا بطاقة رسومات، فنرسم في لوحة جانبية ونصغّرها ونكبّرها (~15ms).
- **الحركة الثانوية:** الأذنان وذيل القطة والوشاح تتأخر عن الجسم في القفز (follow-through)، محسوبة من سرعة القفزة.
- **تظليل الأطراف (vignette)** خفيف يركز النظر في الوسط.
- **الترميز:** x264 بإعداد `-tune animation` وCRF 18 بدل 19/veryfast، فتبقى الحواف والمساحات اللونية نظيفة.

### كيف ترتبط ببعضها

```
episode.json ─► music.py ─(pretty_midi → MIDI → FluidSynth + GeneralUser GS)─► music.wav  + أزمنة نوتات الغناء
            └─► voice.py ─(libtashkeel → Piper → rubberband → pedalboard → Rhubarb)─► voice.wav  + أشكال الفم
            └─► director.py ─(أحجام لقطات، أدوات، نبض، lipsync)─► story.json
story.json + music.wav + voice.wav ─► engine/make.py (رسم + مزج + خفض الموسيقى تحت الكلام) ─► media_qa (‎-14 LUFS)
```

- الأغنية تبدأ مع بداية المقطع الغنائي، والمخرج يعطي المحرك `beat = 60/bpm` و`t0`، فيقفز الرقص على نبض الموسيقى.
- أفواه المغنين تُفتح على نوتات اللحن نفسها (`voice.sung_lipsync`)، لأن Piper لا يغني.
- `kids-studio fetch-voice` ينزّل الصوت وRhubarb من إصدارات GitHub إلى `~/.cache/kids_studio`.

### ملاحظات الرخص

- **Piper (GPL-3.0)**: نستدعيه مكتبةً منفصلة ولا ننسخ شيفرته. الفيديو الناتج ليس عملاً مشتقاً من الشيفرة.
  لكن إن وُزّعت الأداة نفسها مع Piper فشروط GPL تنطبق على التوزيع.
- **صوت kareem**: مستودع بيانات التدريب بلا رخصة معلنة. **لا تنشر تجارياً بهذا الصوت قبل التأكد**، أو استبدله بصوت مسجّل أو مرخّص (الخطوة 2.2 أدناه).
- **FluidSynth (LGPL)**: برنامج خارجي، لا قيود على الصوت الناتج.
- **FluidR3_GM (MIT)** و**Rhubarb (MIT)**: مسموح تجارياً، والناتج ملكنا.
- **libtashkeel (MIT)** و**simplex-noise (MIT)**: منسوخان مع رخصتيهما (`third_party/libtashkeel/LICENSE`، `engine/vendor/LICENSE-simplex-noise`).
- **Baloo Bhaijaan 2 (OFL)**: مسموح تضمينه واستعماله في الفيديو، والرخصة بجانبه. لا يُباع الخط منفرداً.
- **GeneralUser GS**: يسمح بالاستعمال التجاري للموسيقى الناتجة. المؤلف لا يضمن 100% مصدر كل عينة، ولم تُسجَّل شكوى منذ 2000.
- **pedalboard (GPL-3.0)**: مثل Piper، مكتبة تُستدعى أثناء الإنتاج.

## 2. المرشحون للمرحلة التالية (لم تُستورد بعد)

### 2.1 الرسم والتحريك
| الأداة | النجوم | الرخصة | لماذا | لماذا ليس الآن |
|---|---|---|---|---|
| [rigby2d](https://github.com/jaisurya-dev-art/rigby2d) | 558 | Apache-2.0 | تحويل رسم PSD بطبقات إلى شخصية بهيكل عظمي تلقائياً | يحتاج رسماً احترافياً بطبقات أولاً (القفزة 3) |
| [DragonBonesJS](https://github.com/DragonBones/DragonBonesJS) | 866 | MIT | تشغيل شخصيات بهيكل عظمي في المتصفح (محركنا يعمل في Chromium) | نفسه: ينتظر رسوماً بهيكل |
| [lottie-web](https://github.com/airbnb/lottie-web) | 33k | MIT | مؤثرات وانتقالات جاهزة من After Effects | تحسين تجميلي، ليس أولوية |
| [motion-canvas](https://github.com/motion-canvas/motion-canvas) | 21k | MIT | محرك تحريك بالشيفرة مع خط زمني | يعني إعادة كتابة المحرك؛ محركنا يكفي الآن |
| [pixijs](https://github.com/pixijs/pixijs) | 49k | MIT | رسم WebGL أسرع | الإخراج الحالي سريع بما يكفي |
| [AnimatedDrawings](https://github.com/facebookresearch/AnimatedDrawings) | 12.8k | MIT (مؤرشف) | تحريك رسوم الأطفال | مؤرشف، وأسلوبه لا يناسب سلسلة ثابتة |
| [remotion](https://github.com/remotion-dev/remotion) | 79.6k | رخصة خاصة (مدفوعة للشركات) | فيديو بـReact | الرخصة تقيّد الاستعمال التجاري |

### 2.2 الصوت
| الأداة | النجوم | الرخصة | لماذا |
|---|---|---|---|
| [Habibi-TTS](https://github.com/SWivid/Habibi-TTS) | 402 | MIT | أصوات عربية لهجية أطبع من Piper (مبني على F5-TTS) |
| [F5-TTS](https://github.com/SWivid/F5-TTS) | 15.8k | MIT (الأوزان CC-BY-NC) | استنساخ صوت من عينة قصيرة: صوت طفل مسجّل بإذن لكل شخصية |
| [SILMA TTS](https://github.com/SILMA-AI/silma-tts) | 48 | MIT | فصحى عربية |
| [kokoro](https://github.com/hexgrad/kokoro) | 10.8k | Apache-2.0 | جودة عالية وخفيف، لكن العربية غير مدعومة رسمياً |
| [DiffSinger](https://github.com/openvpi/DiffSinger) / [OpenUtau](https://github.com/stakira/OpenUtau) | — | Apache/MIT | **غناء حقيقي** بالكلمات بدل «أوو» |

> عائق عملي: هذه النماذج على huggingface.co، وهو غير مسموح في شبكة هذه البيئة. تجربتها تحتاج إضافته إلى المضيفات المسموحة، وبطاقة رسومات لبعضها.

### 2.3 الفحص والتحليل
| الأداة | النجوم | الرخصة | لماذا |
|---|---|---|---|
| [pyloudnorm](https://github.com/csteinmetz1/pyloudnorm) | 801 | MIT | قياس العلو في Python بدل ffmpeg (أسرع في الاختبارات) |
| [PySceneDetect](https://github.com/Breakthrough/PySceneDetect) | 5.8k | BSD-3 | كاشف قطع ثانٍ للتحقق من كاشفنا |
| [librosa](https://github.com/librosa/librosa) | 10.1k | ISC | قياس النبض في الأغنية النهائية للتحقق من تزامن الرقص |

## 3. ما بقي يحتاج قراراً بشرياً
1. **الصوت**: صوت Piper الحالي واحد (رجل بالغ) نرفع طبقته. الأفضل لسلسلة أطفال: تسجيل ممثلين حقيقيين، أو صوت مرخّص لكل شخصية.
2. **التشكيل**: Piper يقرأ العربية عبر espeak؛ النص غير المشكول قد يُنطق خطأ. الكاتب يجب أن يشكّل أسطر الكلام.
3. **الغناء**: لحن الأغنية تعزفه أصوات بشرية بلا كلمات. أغنية بكلمات تحتاج مغنياً أو DiffSinger.

## 4. مسار ثلاثي الأبعاد (مؤجَّل بقرار، للمستقبل)

القرار الحالي: نبقى على الإنتاج ثنائي الأبعاد ونطوّره. هذا ملخص ما درسناه حتى لا يضيع:

- **الأداة:** Blender (GPL). قادر على مستوى القنوات الكبيرة: فيلم «Flow» صُنع به ورُسم بـEEVEE وفاز بأوسكار 2025.
  يُشغَّل آلياً بـPython دون واجهة، فيمكن إضافة «مُخرِج ثلاثي الأبعاد» يقرأ نفس story.json ويبقي كل ما بنيناه
  (السيناريو، والمخرج، والموسيقى، والصوت، ومزامنة الشفاه، وفحص الجودة).
- **أدوات مساعدة:** Rigify (هيكل تحريك تلقائي، مضمّن في Blender)، وblender-rhubarb-lipsync (لا رخصة معلنة)،
  وأصول CC0 من Quaternius وPoly Haven للنماذج الأولى. TRELLIS وTripoSR (MIT) يحوّلان صورة إلى نموذج جامد بلا هيكل.
- **العائقان الحقيقيان:** (1) شخصياتنا الخمس ثلاثية الأبعاد بهيكل وتعابير وأشكال فم، وتحتاج فناناً (تقدير 4–8 أسابيع)؛
  (2) بطاقة رسومات للإخراج (تقدير 3–5 ساعات للحلقة مع بطاقة، مقابل أيام على المعالج وحده).
- **التقدير:** نموذج أولي بشخصيات مجانية 3–5 أيام لأول حلقة إن توفرت بطاقة رسومات. الأرقام تقديرات لم تُقَس.
