# Kids Studio — المرحلتان 1 و2، والصوت بأدوات مفتوحة

أداة تحوّل فكرة إلى حلقة أطفال من **5 دقائق** وتتحقق من جودتها آلياً، وفق
`docs/research/KIDS_VIDEO_STUDY.md` (الدراسة) و`docs/research/KIDS_TOOL_DESIGN.md` (المواصفات).

```
فكرة ─▶ كاتب الحلقة ─▶ episode.json ─▶ فحص السيناريو ─┬▶ music.py (FluidSynth) ─┐
         (LLM + إصلاح)                  (القواعد §8)     ├▶ voice.py (Piper+Rhubarb)├▶ المخرج ─▶ engine/ ─▶ إصلاح العلو ─▶ فحص الفيديو
                                                          └──────────────────────────┘  (لقطات،     (رسم+مزج)  (‎-14 LUFS)    (مدة، قطع، وميض، علو)
                                                                                         أدوات، نبض)
```

## الأوامر

```bash
python -m kids_studio ideas                          # بنك الأفكار العشر
python -m kids_studio skeleton ep004 -o ep004.json   # هيكل فارغ بالمقاطع والمدد
python -m kids_studio prompt ep004                   # موجّه الكاتب الكامل (لأي نموذج)
python -m kids_studio write ep004                    # كتابة بـ LLM مع حلقة إصلاح ← episodes/ep004.json
python -m kids_studio check episodes/ep003.json      # فحص السيناريو
python -m kids_studio preview episodes/ep003.json -o shots/   # صورة لكل لقطة + shots/sheet.jpg
python -m kids_studio make episodes/ep003.json -o ep003.mp4   # الإخراج الكامل مع الفحص (موسيقى FluidSynth)
python -m kids_studio fetch-voice                    # مرة واحدة: صوت Piper العربي وRhubarb من GitHub
python -m kids_studio make episodes/ep003.json -o ep003.mp4 --voice   # مع تعليق صوتي ومزامنة شفاه
python -m kids_studio qa video.mp4                   # فحص أي فيديو جاهز
python -m kids_studio fix-audio in.mp4 out.mp4       # ضبط العلو
```

- `write` يستعمل مدير النماذج في AutoClip (`backend/core/llm_manager.py`)، أي المزوّد المضبوط في الإعدادات.
- الفحص يقارن الحلقة الجديدة بالحلقات في `episodes/` ويرفض تكرار القيمة أو المكان أو الشخصية المحورية
  للحلقة السابقة، أو تشابه النص (حماية من سياسة يوتيوب للمحتوى غير الأصيل).
- `make` يتوقف إذا فشل السيناريو (إلا مع `--force`)، ويكتب تقريراً بجانب الفيديو: `ep003.qa.json`.

## المتطلبات

- Python 3.10+، وffmpeg/ffprobe (مع مرشح rubberband للصوت).
- للإخراج: المحرك المضمّن `kids_studio/engine/` (أو `KIDS_STUDIO_ENGINE=/path`) مع `numpy` و`playwright` (Chromium).
- للموسيقى: `apt install fluidsynth fluid-soundfont-gm` و`pip install pretty_midi` (وإلا تُستعمل موسيقى المحرك المولّدة).
- للصوت: `pip install piper-tts pedalboard onnxruntime` ثم `python -m kids_studio fetch-voice` (يُنزّل أيضاً SoundFont GeneralUser GS).
- الاختبارات: `python -m pytest kids_studio/tests -q`

## الملفات

| الملف | الدور |
|---|---|
| `bible.py` | الشخصيات (الطباع والأدوار والألوان)، والأماكن وخلفياتها، والمحظورات |
| `template.py` | قالب الحلقة 9 مقاطع = 300ث، وجداول الإيقاع حسب العمر، وحدود القبول |
| `episode.py` | صيغة الحلقة، وتطبيع النص العربي وعدّ الكلمات مع السوابق واللواحق |
| `script_qa.py` | فحص السيناريو |
| `writer.py` | الهيكل، والموجّه، والكتابة مع الإصلاح |
| `director.py` | التحويل لصيغة المحرك: أحجام اللقطات تلقائياً (عامة/متوسطة/قريبة)، والأدوات، ووقت اليوم، والرقص على النبض، ومزامنة الشفاه |
| `music.py` | لحن الأغنية الخاص بالحلقة وموسيقى المقاطع بآلات حقيقية (pretty_midi + FluidSynth + FluidR3_GM) |
| `voice.py` | تعليق صوتي بـPiper لكل شخصية (مع تشكيل آلي وتنظيف بـpedalboard)، وأشكال الفم بـRhubarb، وأفواه الغناء على نوتات اللحن |
| `tashkeel.py` | تشكيل النص العربي آلياً (نموذج libtashkeel، MIT) |
| `third_party/`، `engine/vendor/` | نماذج وخطوط ومكتبات مستوردة مع رخصها (انظر `docs/research/OPEN_SOURCE_TOOLS.md`) |
| `engine/` | المحرك المضمّن (مطوَّر من cartoon-studio): التعابير والأماكن والأدوات والكاميرا والمزج |
| `media_qa.py` | فحص الفيديو وإصلاح العلو |
| `render.py` | تشغيل المحرك |
| `episodes/ep003.json` | أول حلقة كاملة: «لعبة واحدة وثلاثة أصدقاء» |

## الحدود الحالية

- **الصوت واحد مرفوع الطبقة:** Piper فيه صوت عربي واحد (رجل بالغ أردني). نرفع طبقته لكل شخصية، فالأصوات كرتونية وليست أطفالاً حقيقيين.
  بيانات تدريبه بلا رخصة معلنة: **لا تنشر تجارياً بهذا الصوت قبل التأكد** (انظر `docs/research/OPEN_SOURCE_TOOLS.md`).
- **التشكيل الآلي جيد لا كامل:** libtashkeel يشكّل كل سطر قبل القراءة، لكنه يخطئ أحياناً (مثل «يَحِبُّ» بدل «يُحِبُّ»). شكّل الكلمات المهمة بنفسك فيحترمها.
- **الغناء بلا كلمات:** اللحن تعزفه أصوات بشرية «أوو» وتتحرك الأفواه على النوتات. الغناء بالكلمات يحتاج مغنياً أو نموذج غناء.
- **أقصر لقطة 4 ثوانٍ** لأن المحرك يفرض ذلك (المواصفات تسمح بـ 2ث).
- **كاشف القطع تقريبي:** يعتمد على اندفاعات الفرق بين الإطارات. المقياس الدقيق هو فحص السيناريو.
