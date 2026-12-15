# دراسة: ما الذي يصنع فيديو أطفال بجودة عالمية؟

> مرجع قبل تصميم أداة توليد فيديوهات الأطفال · ديسمبر 2026
> الهدف: نحوّل ما نعرفه عن الطفل المشاهد وعن أنجح القنوات إلى **متطلبات قابلة للقياس** تبني عليها الأداة.

---

## 0. الخلاصة في عشر قواعد

1. **صمّم لعمر محدد.** الطفل في عمر سنتين يحتاج غير ما يحتاجه طفل في السادسة. كل فيديو يبدأ بتحديد الفئة: 0–2، أو 2–5، أو 5–8.
2. **عائلة ثابتة من 3 إلى 5 شخصيات** يعرفها الطفل ويعود إليها. الشخصية هي العلامة التجارية للقناة، والقصة الواحدة ليست كذلك. (Peppa، Bluey، Cocomelon/JJ، Vlad & Niki، طيور الجنة.)
3. **شكل الشخصية يتبع «مخطط الطفولة»:** رأس كبير، عيون كبيرة، أشكال دائرية، ظل خارجي (silhouette) واضح، ولون مميز لكل شخصية.
4. **سلوك الشخصية يشبه سلوك طفل حقيقي.** ما نجح به Peppa وBluey هو الصدق العاطفي وليس الحبكة المعقدة. المخاطر في القصة صغيرة، لكن المشاعر حقيقية.
5. **عالم مألوف وبسيط:** البيت والحديقة والمدرسة والشاطئ، مع خلفيات أهدأ من الشخصيات حتى تبقى العين على الشخصية.
6. **الإيقاع المتوسط أفضل من السريع.** أظهرت الأبحاث أن 9 دقائق من كرتون سريع جداً أضعفت الوظائف التنفيذية عند أطفال الرابعة فوراً. نجاح Cocomelon قام على الأغنية والتكرار، وليس على سرعة القطع وحدها، والانتقادات عليه تتزايد.
7. **الأغنية هي محرّك الانتشار.** أكبر الأرقام على يوتيوب للأطفال تأتي من أغانٍ قصيرة مكررة البنية، فيها «خطّاف» لحني وحركات يد يقلدها الطفل (Baby Shark تجاوزت 16 مليار مشاهدة).
8. **الصوت يعيد انتباه الطفل قبل الصورة.** المؤثرات وأصوات الشخصيات وبداية الموسيقى هي ما يعيد نظر الطفل إلى الشاشة. لذلك نصمم الصوت بعناية تساوي عنايتنا بالرسم.
9. **التفاعل الزائف ينجح:** سؤال مباشر للطفل ثم صمت قصير ينتظر فيه الإجابة (أسلوب Ms Rachel وDora).
10. **احذر «المحتوى المكرر بالقوالب».** سياسة يوتيوب (يوليو 2025، ثم توضيح يوليو 2026) تمنع تحقيق الدخل من الفيديوهات المتطابقة تقريباً والمصنوعة بالذكاء الاصطناعي أو بالقوالب. إذن يجب أن تولّد الأداة **تنوعاً حقيقياً وقيمة واضحة**، وأن تتجنب الإنتاج الكمي المكرر.

---

## 1. المنهجية ومستوى الأدلة

جمعنا ثلاثة أنواع من المصادر، ونذكر عند كل نقطة مدى قوتها:

| النوع | أمثلة | الثقة |
|---|---|---|
| أبحاث محكّمة | Lillard & Peterson 2011 (Pediatrics)، أبحاث مخطط الطفولة (Glocker 2009)، أبحاث انتباه الأطفال للتلفاز (Anderson، Huston & Wright) | عالية |
| سياسات رسمية | صفحات دعم YouTube، ومبادئ جودة محتوى الأطفال | عالية |
| مقابلات وصحافة متخصصة | Joe Brumm (Bluey)، Pinkfong، Kidscreen، TIME | متوسطة |
| مدونات وأدلة آباء | أرقام «القطع كل 1–3 ثوانٍ» في Cocomelon | **ضعيفة**، ولا نبني عليها أرقاماً ثابتة |

**تنبيه مهم:** لم نجد دراسة موثوقة تقيس طول اللقطة في Cocomelon وBluey وPeppa على مستوى الإطار. لذلك نقترح في القسم 9 أن نقيس ذلك بأنفسنا على فيديوهات مرجعية قبل أن نثبّت أرقام الإيقاع في الأداة.

---

## 2. من هو المشاهد؟ الفئات العمرية

| الفئة | ماذا يفهم | ما ينجح معه | أمثلة |
|---|---|---|---|
| **0–2 سنة** | ألوان وأصوات ووجوه وإيقاع، ولا يتابع حبكة | أغانٍ هادئة متكررة، ووجه يخاطبه مباشرة، وحركة بطيئة واضحة | Ms Rachel، Super Simple Songs، طيور بيبي |
| **2–5 سنوات** (الشريحة الأكبر) | قصة بسيطة فيها سبب ونتيجة، ويقلّد ويحب التكرار | أغنية بقصة صغيرة، وشخصيات ثابتة، وروتين يومي (النوم، الأكل، الاستحمام)، وحركات يد | Cocomelon، Pinkfong، Peppa Pig |
| **5–8 سنوات** | حبكة كاملة ونكتة وتعاطف ومشاعر معقدة | قصص 5–8 دقائق، ومواقف اجتماعية، وكوميديا، ولعب تخيلي | Bluey، Vlad & Niki، Like Nastya |

> **قرار للأداة:** حقل `age_band` إلزامي في كل مشروع، ومنه تُشتق إعدادات الإيقاع والمفردات وطول الفيديو والموسيقى تلقائياً.

---

## 3. تصميم الشخصيات

### 3.1 ما تقوله الأبحاث
- **مخطط الطفولة (Kindchenschema):** الرأس الكبير والوجه المستدير والعيون الكبيرة تُدرك على أنها «لطيفة» وتجذب الانتباه والرغبة في الرعاية. وقد ثبت أن **تكبير العيون وحده** يرفع درجة اللطافة عبر كل التعابير والأعمار. ([Glocker 2009](https://pmc.ncbi.nlm.nih.gov/articles/PMC3260535)، [Frontiers 2021](https://www.frontiersin.org/articles/10.3389/fpsyg.2021.674456/full))
- **حدود الدليل:** الأبحاث تقيس إدراك البالغين للوجوه أكثر من تفضيلات الأطفال للشخصيات الكرتونية. لكن الصناعة كلها تتبع هذا المبدأ، وهذا دليل عملي قوي.

### 3.2 ما تقوله القنوات
- **Peppa Pig:** خطوط قليلة، بلا ظلال تقريباً، وألوان أساسية أو باستيل. الرسم يشبه رسم الطفل نفسه، والعبء البصري منخفض. ونجاحها قائم على أن **سلوكها سلوك طفلة في الرابعة**. ([Northeastern](https://news.northeastern.edu/2024/03/07/is-peppa-pig-a-good-show)، [Romper](https://www.romper.com/p/why-do-toddlers-love-peppa-pig-its-more-than-the-british-accents-bright-colors-16812928))
- **Bluey:** عائلة واحدة (أب وأم وطفلتان)، ومواقف من بيت حقيقي، و«مخاطر جسدية منخفضة مع أثر عاطفي كامل». صُمّم لعمر 4–6 سنوات، وهو العمر الذي يتعلم فيه الطفل الخروج من التمركز حول ذاته. ([Joe Brumm](https://worldscreen.com/tvkids/?p=22314)، [Skwigly](https://skwigly.co.uk/bluey-australian-tv-series-review))
- **Pinkfong:** انتقلت من شخصيات مسطحة بخطوط خارجية إلى تصاميم بلا خطوط أكثر حيوية، وبألوان زاهية جداً. ([Adobe](https://blog.adobe.com/en/publish/2021/08/17/behind-the-success-of-the-pinkfong-baby-shark-phenomenon))

### 3.3 قواعد التصميم المستخلصة («كتاب الشخصية»)

| القاعدة | التفصيل | كيف نقيسها في الأداة |
|---|---|---|
| النسب | الرأس من ⅓ إلى ½ طول الجسم، والعيون في النصف السفلي من الوجه وكبيرة | قالب هيكلي ثابت لكل نوع |
| الظل الخارجي | تُعرف كل شخصية من ظلها الأسود وحده | اختبار تلقائي: نصيّر الإطار أسود وأبيض ونقارن تمايز الأشكال |
| لون هوية | لون أساسي واحد مميز لكل شخصية (مثل أوشحة نونو ومشمش ودبدوب) | لوحة ألوان للشخصيات لا تتكرر |
| تعابير مبالغ فيها | حواجب وفم وعيون تحمل المشاعر، وشكل الجسم يتغير معها | 8–10 تعابير أساسية على الأقل لكل شخصية |
| ثبات | الشخصية تبدو متطابقة في كل فيديو | «بطاقة شخصية» ثابتة يُرجع إليها في كل توليد |
| سلوك طفولي صادق | الشخصية تخطئ وتغضب وتغار وتتعلم | قيود في كاتب القصة (انظر 7) |
| تنوع وشمول | من مبادئ الجودة عند يوتيوب | تنويع العائلات والأدوار وعدم التنميط |

> **عن أدواتنا الحالية:** شخصيات `cartoon-studio` (أرنب وقطة ودب ونجمة، بأوشحة ملونة) تطابق مبدأ «لون الهوية» و«العائلة الثابتة». ما ينقصها: تعابير أغنى، وحجم عيون أكبر، و«شخصية نفسية» مكتوبة لكل منها (من الخجول؟ من المتسرّع؟)، لأن الصراع اللطيف بين الطباع هو مصدر القصص.

---

## 4. تصميم العالم

1. **أماكن مألوفة تتكرر:** بيت العائلة، وغرفة الطفل، والحديقة، والمدرسة، والسوق، والشاطئ. التكرار يبني الألفة، وBluey تقريباً كلها في بيت واحد.
2. **تسلسل بصري واضح:** خلفية أقل تشبعاً وتفصيلاً، وشخصيات أعلى تشبعاً وتبايناً. هذا يحمي انتباه الطفل من التشتت.
3. **ضوء دافئ ووقت واضح من اليوم:** الصباح والظهر والغروب والليل وسيلة سرد. النوم مثلاً يأتي في مشهد ليلي هادئ.
4. **لوحة الألوان:** طيف بين باستيل Peppa الهادئ وتشبع Cocomelon العالي. ننصح بـ**تشبع متوسط إلى عالٍ، دون ألوان نيون ودون وميض**. (لم نجد بحثاً محكّماً يحدد مستوى التشبع الأمثل، فهذا قرار تصميم يُختبر بالأرقام.)
5. **عمق بسيط:** طبقات parallax بسرعات مختلفة تعطي إحساس الحجم دون تعقيد (موجودة في `cartoon-studio` عبر `pan`).
6. **هوية ثقافية محلية:** دراسات المنطقة تقول إن أطفال العالم العربي نشؤوا على رسوم مستوردة، وإن هناك **فجوة واضحة في المحتوى المحلي واللهجات**. مثال ذلك Lila TV بالعامية اللبنانية (400 ألف مشترك)، و«آدم ومشمش» الأردني، و«جاد وليلى» من دبي (80 مليون مشاهدة). عناصر مثل البيت العربي والسوق والعيد ورمضان والجدة والجد مصدر تميّز حقيقي، وليست زينة. ([Kidscreen](https://kidscreen.com/2023/09/13/inside-the-growth-of-arab-kids-content-in-the-middle-east)، [Euronews](https://www.euronews.com/2020/11/20/children-in-the-middle-east-north-africa-want-funnier-relatable-arabic-cartoons)، [Khaleej Times](https://www.khaleejtimes.com/dubai-parents-arabic-cartoon-jad-w-laila-80-million-views))

---

## 5. ديناميكية الحركة والإيقاع

### 5.1 ما تقوله الأبحاث
- **Lillard & Peterson (2011، Pediatrics):** شاهد 60 طفلاً في الرابعة 9 دقائق من كرتون سريع خيالي (SpongeBob)، أو كرتون تعليمي بطيء (Caillou)، أو رسموا. فكانت نتائج مجموعة الكرتون السريع **أسوأ بشكل واضح** في اختبارات الوظائف التنفيذية فور المشاهدة. لم تقس الدراسة مدة استمرار الأثر، وتبعتها دراسات أكدت أن **الخيال غير الواقعي** عامل مهم وليس السرعة وحدها. ([NPR](https://www.npr.org/sections/health-shots/2011/09/12/140401099/spongebob-may-be-too-speedy-for-preschool-brains)، [UVA PDF](https://uva.theopenscholar.com/files/early-development-lab/files/the_immediate_impact_8.pdf))
- **الخصائص الشكلية (Formal features):** القطع السريع وتبدل الشخصيات والمؤثرات الصوتية وأصوات الشخصيات والموسيقى البارزة كلها «تشد الانتباه». و**الصوت تحديداً** هو ما يعيد نظر الطفل حين يكون غير منتبه. والطفل الأصغر يعتمد على هذه الإشارات ليحكم: «هل هذا شيء أفهمه؟». ([Encyclopedia.com](https://encyclopedia.com/media/encyclopedias-almanacs-transcripts-and-maps/childrens-attention-television)، [JAMA Pediatrics](https://jamanetwork.com/journals/jamapediatrics/article-abstract/382537))
- **الخلاف العلمي:** نظرية «رد الفعل» تقول إن الشكل هو ما يقود الانتباه. أما Anderson وزملاؤه فيقولون إن **الفهم هو المحرك الأساسي**، أي أن الطفل يتابع ما يفهمه. الاستنتاج العملي أن نستخدم الإشارات الشكلية لجذب الانتباه، ونعتمد على وضوح القصة لإبقائه.

### 5.2 ما تفعله القنوات
| القناة | الإيقاع (تقريبي، من مصادر غير محكّمة) |
|---|---|
| Cocomelon | سريع، بتغيّر مشاهد متكرر وتشبع لوني عالٍ. وتتعرض لانتقادات متزايدة، وأعلنت Moonbug في يونيو 2026 شراكة مع UCLA لإدخال أبحاث النمو في الإنتاج |
| Bluey | هادئ: كاميرا شبه ثابتة ولقطات أطول بكثير. وهو مع ذلك **الأعلى مشاهدة في البث** |
| Super Simple Songs | نشأت لأن أغاني الأطفال كانت «أسرع وأعقد من أن يتابعها طفل الروضة»، فاختارت إيقاعاً محادثياً مع إيماءات |
| Ms Rachel | كلام بطيء، ولغة الأهل (parentese)، و**وقفات مقصودة** بعد كل سؤال |

### 5.3 قواعد الحركة المستخلصة
1. **فعل واحد واضح في كل لحظة.** شخصية واحدة تتحرك والبقية تتفاعل بهدوء.
2. **مبادئ التحريك الكلاسيكية مضخمة:** تمهيد (anticipation) قبل كل قفزة، وضغط ومط (squash & stretch)، وارتداد بعد الهبوط. هذه هي «الحياة» في الحركة.
3. **الكاميرا هادئة:** زوم بطيء ودفع خفيف للكاميرا بدلاً من القطع الكثير. القطع يكون عند تغيّر المعنى لا للتنشيط فقط.
4. **منحنى طاقة للفيديو:** بداية جاذبة في أول 5–10 ثوانٍ، ثم موجات تصعد وتهبط (أغنية ثم هدوء ثم مفاجأة)، ثم نهاية هادئة. نتجنب الطاقة القصوى المستمرة.
5. **وقفات للتفاعل:** بعد سؤال موجّه للطفل نترك 1.5–3 ثوانٍ من الصمت النسبي.
6. **أرقام افتراضية مقترحة** (قرار تصميم، ونتحقق منه بالقياس في القسم 9):

| الفئة | متوسط طول اللقطة | أقصر لقطة مسموحة | ملاحظات |
|---|---|---|---|
| 0–2 | 6–12 ث | 3 ث | حركة بطيئة جداً، وبلا مفاجآت صوتية حادة |
| 2–5 | 4–8 ث | 2 ث | الأغاني يمكن أن تكون أسرع قليلاً من القصص |
| 5–8 | 3–8 ث | 1.5 ث | يُسمح بالكوميديا الحركية |

7. **السلامة:** لا وميض أكثر من 3 مرات في الثانية، ولا تبدّل حاد في الإضاءة على مساحات كبيرة.

---

## 6. الموسيقى والصوت

### 6.1 ما تقوله الأبحاث
- أغاني الأطفال **أكثر انتظاماً إيقاعياً** من أغاني الكبار، ويُقيّمها المستمعون أعلى في الألفة والتفضيل. ([Frontiers 2026](https://www.frontiersin.org/journals/psychology/articles/10.3389/fpsyg.2026.1699832/full))
- **التكرار يزيد تفضيل الطفل للأغنية.** والطفل يتعلم الكلمات أولاً، ثم الإيقاع، ثم اللحن. ([Music and the Child](https://milnepublishing.geneseo.edu/music-and-the-child/chapter/chapter-8/))
- أطفال 4–6 سنوات يفضلون **الأغاني المألوفة ذات الإيقاع السريع والنبض القوي**. ([دراسة بولندا/أمريكا](https://www.ebsco.com/articles/music/1f5cd580-4a1b-5721-baa8-f238d6574b38/polish-and-american-preschool-children-s-preferences-for-and-perceptions-of-popular-music))
- الأغاني الموجهة للصغار جداً تشبه «كلام الأهل»: أبطأ، وطبقة أعلى، ومكررة. ([Cambridge](https://www.cambridge.org/core/product/C70C79DE915B639AE84D2BC6D710D95B/core-reader))
- **لغة الأهل (Parentese):** في دراسة 2018، حين تدرّب الأهل عليها زادت مناغاة أطفالهم وزادت حصيلتهم من الكلمات عند 14 شهراً. (الدليل هنا عن الأهل وليس عن الفيديو.) ([Mother.ly](https://mother.ly/news/viral-trending/ms-rachel-explains-parentese)، [Northeastern](https://news.northeastern.edu/?p=252356))

### 6.2 تشريح Baby Shark (16+ مليار مشاهدة)
- مقطع قصير **يتكرر بنفس اللحن مع تغيير الاسم فقط** (بيبي، ماما، بابا، جدة، جد). هذا يجمع بين التكرار والتجديد.
- **حركات يد بسيطة** يقلدها الطفل. وانتشرت «تحديات» Baby Shark من إندونيسيا عام 2017 قبل أن تصل للعالم.
- إيقاع يدفع للحركة والرقص.
- مصادر: [Big Think](https://bigthink.com/surprising-science/why-the-diabolical-earworm-baby-shark-is-so-popular/)، [YouTube Blog](https://blog.youtube/culture-and-trends/baby-shark/)، [KSL](https://www.ksl.com/article/46469159/whats-behind-the-insane-popularity-of-baby-shark)

### 6.3 قواعد الصوت المستخلصة
| العنصر | القاعدة |
|---|---|
| **الأغنية** | مقطع خطّاف (hook) من 4–8 كلمات يتكرر 3 مرات على الأقل، وبنية «لحن ثابت + كلمة تتغير»، ونطاق صوتي ضيق يستطيع الطفل غناءه |
| **الإيقاع (BPM)** | نطاقات افتراضية مقترحة (قرار تصميم وليست نتيجة بحث): تهويدة 60–80، وأغنية تعليمية هادئة 85–105، وأغنية حركة ورقص 110–130 |
| **لحن مميز (Leitmotif)** | لحن قصير للقناة يظهر في البداية والنهاية، ولحن صغير لكل شخصية (موجود جزئياً في `cartoon-studio`) |
| **المؤثرات** | مؤثر صوتي يرافق كل فعل مهم (قفزة، سقوط، فكرة، مفاجأة)، لأن الصوت يعيد الانتباه. دون إزعاج أو صخب مستمر |
| **التعليق الصوتي** | صوت دافئ واضح، وسرعة أبطأ من الكلام العادي، وطبقة مرتفعة قليلاً، وجمل قصيرة، وأسئلة مباشرة مع وقفات |
| **اللغة** | قرار مطلوب من الفريق: **فصحى مبسطة** (انتشار عربي أوسع، كطيور الجنة) أو **لهجة** (قرب عاطفي، كـLila TV). الأفضل أن تدعم الأداة الاثنين |
| **المزج** | الحوار فوق الموسيقى دائماً (ducking)، وعلو نهائي قرب **‎-14 LUFS** (معيار يوتيوب)، ودون قمم حادة مفاجئة للأطفال الصغار |

---

## 7. القصة والبنية

- **بنية واحدة مجربة:** بداية مألوفة، ثم مشكلة صغيرة، ثم محاولة فاشلة، ثم تعاون أو فكرة، ثم حل، ثم احتفال وقيمة واحدة. (هذا ما تفعله `cartoon-studio` اليوم، وهو صحيح.)
- **قيمة واحدة لا أكثر** في الفيديو، تُعرض بالفعل لا بالوعظ.
- **مواضيع «الروتين اليومي»** هي الأكثر بحثاً من الأهل في فئة 2–5: النوم، والأسنان، والاستحمام، والأكل، والمشاركة، والخوف من الطبيب، واليوم الأول في المدرسة. وهي أيضاً ما يشغّله الأهل لأطفالهم عن قصد.
- **مبادئ الجودة عند يوتيوب** تكافئ: الإبداع واللعب، وأن تكون شخصاً جيداً، والتعلم والفضول، وقضايا العالم الحقيقي، والتنوع. وتعاقب: الترويج للمنتجات و«الفتح» (unboxing)، والسلوك السلبي، والإثارة المبالغ فيها. ([YouTube Help](https://support.google.com/youtube/answer/10774223)، [YouTube Blog](https://blog.youtube/inside-youtube/enabling-high-quality-youtube-kids-experience/))
- **المشاهدة المشتركة:** Bluey تنجح لأن الأهل يستمتعون أيضاً. طبقة خفيفة من الفكاهة للكبار تجعل الأهل يختارون القناة بأنفسهم.

---

## 8. تحليل أنجح القنوات

> الأرقام تقريبية، ومصدرها متتبعات طرف ثالث (vidIQ وSocial Blade) أو تقارير صحفية، وتختلف حسب التاريخ.

### 8.1 جدول المقارنة

| القناة | الحجم التقريبي | الشكل | ما يجعلها تنتشر | الدرس لنا |
|---|---|---|---|---|
| **Cocomelon** (Moonbug) | ~200 مليون مشترك ([vidIQ](https://vidiq.com/youtube-stats/top/country/us)) | أغانٍ ثلاثية الأبعاد، وعائلة JJ | أغانٍ كلاسيكية معاد إنتاجها، وتكرار، وعائلة ثابتة، وتجميعات طويلة، وقرارات مبنية على البيانات، وتوسع إلى Netflix ثم Disney+ ([TIME](https://time.com/6157797/cocomelon-success-children-entertainment)، [Parrot](https://www.parrotanalytics.com/insights/how-cocomelon-became-a-mass-media-juggernaut-for-preschoolers/)) | قوة الأغاني المعروفة والشخصيات الثابتة. **لكن** الإيقاع السريع والتشبع العالي يجلبان انتقادات، فلا ننسخهما |
| **Vlad & Niki** | ~151 مليون، و21 قناة بـ18 لغة، و113+ مليار مشاهدة ([Toy World](https://toyworldmag.co.uk/?p=195869)) | واقعي (أطفال حقيقيون) مع رسوم | **الدبلجة إلى لغات كثيرة** ومواقف أطفال عالمية الفهم | التوطين متعدد اللغات يضاعف الوصول |
| **Kids Diana Show** | ~137 مليون، ودبلجة إلى عشرات القنوات ([AIR](https://air.io/en/creators-spotlight/how-lady-diana-reached-76b-views-with-52-dubbed-channels)) | واقعي، لعب تمثيلي | قصص بسيطة يفهمها الطفل بلا لغة تقريباً، ودبلجة واسعة | القصة «المرئية» التي تُفهم دون كلام سهلة الترجمة |
| **Like Nastya** | ~124 مليون، و9 قنوات مدبلجة منها العربية ([Rest of World](https://restofworld.org/2023/youtube-foreign-language-dub/)) | واقعي | الدبلجة، والقيم اليومية | السوق العربية مستهدفة من القنوات العالمية، فلنا ميزة المحلية |
| **Pinkfong / Baby Shark** | فيديو واحد تجاوز 16 مليار مشاهدة | أغانٍ ورقص بألوان زاهية | خطّاف لحني، وحركات يد، وتحديات، واستراتيجية 360° (عروض حية ومنتجات وترخيص) ([GMA](https://www.goodmorningamerica.com/news/story/pinkfong-pop-generation-57444229)) | **أغنية واحدة ممتازة أهم من مئة فيديو متوسط**. وندعم إنتاج نسخة «رقص» من كل أغنية |
| **Super Simple Songs** | ~40+ مليون، و20 عاماً ([YouTube Blog](https://blog.youtube/creator-and-artist-stories/super-simple-songs-20th-anniversary-youtube/)) | أغانٍ هادئة ودمى ورسوم | أسسها معلمان لأن الأغاني كانت أسرع من قدرة الأطفال. لغة بسيطة مع إيماءات | الإيقاع المناسب للعمر يبني ثقة الأهل لسنوات |
| **Ms Rachel** | من أكبر قنوات الصغار نمواً | معلمة حقيقية | لغة الأهل، والوقفات، والسؤال المباشر، والتكرار ([Northeastern](https://news.northeastern.edu/?p=252356)) | «التفاعل الزائف» قابل للتطبيق في الكرتون |
| **Bluey** (BBC/Disney) | الأعلى مشاهدة في البث | 2D دافئ، و7 دقائق | صدق عاطفي، ولعب تخيلي، ومتعة للأهل، وتجريب (حلقة «Rain» بلا حوار) ([The Week](https://theweek.com/culture-life/bluey-tv-show-parents-disney-plus-phenomenon)) | الهدوء لا يعني الملل. القصص الصامتة ممكنة ومحبوبة |
| **Peppa Pig** | علامة عالمية | 2D مسطح جداً، و5 دقائق، وراوٍ | بساطة بصرية، وبطلة تشبه طفلاً حقيقياً، وبنية متوقعة مريحة ([CBS](https://www.cbsnews.com/news/peppa-pig-cartoon-show-phenomenon-happy)) | لا نحتاج رسماً معقداً لنصل إلى العالمية |
| **طيور الجنة** | ~34 مليون، و~32 مليار مشاهدة ([Social Blade](https://socialblade.com/youtube/handle/toyoraljanahtv/achievements)) | أغانٍ عربية، ومزيج تمثيل ورسوم | أغانٍ بالعربية للعائلة، وقيم مألوفة، وتاريخ طويل منذ 2008 | الأغنية العربية للأطفال سوق ضخمة قائمة |
| **طيور بيبي** | ~28–30 مليون ([vidIQ](https://vidiq.com/youtube-stats/channel/UCHAbNxkU837UAkZ-OPtdUUw)) | رسوم للصغار | تخصص في الفئة الأصغر | **قناة منفصلة لكل فئة عمرية** استراتيجية ناجحة |
| **آدم ومشمش** | ~1 مليون، و~92 مليون مشاهدة ([vidIQ](https://vidiq.com/youtube-stats/channel/UC2mcPN2YDX31oaLnfZScx_g)) | رسوم تعليمية بالفصحى | تعليم الحروف والأرقام بأغانٍ، وتمويل جماعي، وكتب وعروض ([The National](https://www.thenationalnews.com/world/how-a-jordanian-family-is-trying-to-save-the-arabic-language-one-cartoon-at-a-time-1.57671)) | المحتوى التعليمي العربي له جمهور، لكن نموه أبطأ من الترفيهي |

### 8.2 الأنماط المشتركة بين الناجحين
1. **عائلة شخصيات ثابتة**: كل القنوات الكبرى بلا استثناء.
2. **الأغنية هي الوحدة الأساسية**: أكبر الأرقام موسيقية (Cocomelon وPinkfong وطيور الجنة وSuper Simple).
3. **التكرار المحبب**: نفس البنية ونفس اللحن مع تجديد صغير.
4. **التوطين واللغات**: Vlad & Niki وDiana وNastya ضاعفت جمهورها بالدبلجة.
5. **التوسع خارج يوتيوب**: منصات بث ومنتجات وعروض حية. القناة علامة وليست مجرد فيديوهات.
6. **مكتبة دائمة الصلاحية (evergreen)**: أغاني الحروف والألوان والنوم تُشاهد لسنوات.
7. **التجميعات الطويلة**: الأهل يشغلون قوائم طويلة، فالتجميع (compilation) يرفع وقت المشاهدة.
8. **الثقة عند الأهل**: الأهل هم من يختار. القنوات الهادئة التعليمية (Ms Rachel وSuper Simple وBluey) تكسب ولاءً طويلاً.

### 8.3 ما يجب **ألا** ننسخه
- الإيقاع المفرط والتشبع الصارخ: ينتقده الخبراء، وMoonbug نفسها تتراجع عنه.
- المحتوى التجاري والفتح والتحديات الخطرة: يعاقب عليها يوتيوب في التوصيات والأرباح.
- الإنتاج الكمي بالقوالب: سبب مباشر لإيقاف تحقيق الدخل (القسم التالي).

---

## 9. السياسات والاقتصاد: قيود يجب أن تُبنى في الأداة

| البند | التفاصيل | أثره على الأداة |
|---|---|---|
| **«مصمم للأطفال» (COPPA)** | إلزامي قانونياً. يعطّل الإعلانات المخصصة والتعليقات والإشعارات والعضويات. وعدم وسم المحتوى بشكل صحيح له تبعات قانونية ([YouTube Help](https://support.google.com/youtube/answer/9684541)) | الأداة تذكّر بالوسم في كل تصدير، وتُخرج وصفاً وكلمات مفتاحية مناسبة |
| **العائد لكل ألف مشاهدة (RPM)** | منخفض جداً: الوسيط ~0.33$ في عيّنة AIR، وتقديرات أخرى 1–3$ ([AIR](https://air.io/en/youtube-glossary/what-does-made-for-kids-mean-on-youtube)، [TechTimes](https://www.techtimes.com/articles/320340/20260713/ai-kids-cartoon-gold-rush-has-hidden-tax-coppa-cuts-revenue-80.htm)) | الربح يأتي من **الحجم والمدة** (تجميعات طويلة) ومن خارج يوتيوب (ترخيص ومنتجات وبث)، وليس من فيديو واحد |
| **مبادئ الجودة** | المحتوى منخفض الجودة يُوصى به أقل، وقد يُحرم من الأرباح أو يُستبعد من برنامج الشركاء ([TechCrunch](https://techcrunch.com/2021/10/25/youtube-warns-creators-it-will-start-to-demonetize-low-quality-kids-videos-next-month)) | قائمة فحص الجودة جزء من خط الإنتاج |
| **«المحتوى غير الأصيل»** | منذ 15 يوليو 2025، ثم توضيح يوليو 2026: **المحتوى العام أو المكرر أو المبني على قوالب، بما فيه القنوات المعتمدة بكثافة على الذكاء الاصطناعي لإنتاج محتوى شبه متطابق، غير قابل لتحقيق الدخل**. الذكاء الاصطناعي نفسه غير ممنوع ([TechCrunch 2026](https://techcrunch.com/2026/07/20/youtube-clarifies-policies-around-ai-slop-and-upsetting-videos/)، [Tubefilter](https://www.tubefilter.com/2026/07/13/youtube-inauthentic-content-monetization-policy-update/)) | **أخطر قيد على أداة آلية.** يجب أن تفرض الأداة تنوعاً حقيقياً بين الفيديوهات (قصة وأماكن ولقطات وموسيقى)، ولمسة إبداعية بشرية في كل فيديو، وأن تقيس التشابه بين الفيديوهات قبل النشر |

> **ملاحظة على الروتين الحالي (`cartoon-video-routine`):** ينتج فيديو صامتاً بطول 180 ثانية بنفس الخلفيات والشخصيات والبنية في كل مرة. هذا قريب من تعريف «القوالب شبه المتطابقة». التطوير المطلوب: أغانٍ وتعليق صوتي، وأماكن جديدة، وتنوع في البنية والطول، ومراجعة بشرية.

---

## 10. من الدراسة إلى متطلبات الأداة

### 10.1 الوحدات المقترحة

```
فكرة + فئة عمرية + لغة/لهجة
        │
        ▼
1. كاتب القصة/الأغنية ── يطبق: قيمة واحدة، بنية مجربة، خطّاف، أسئلة تفاعلية، مفردات حسب العمر
        │
        ▼
2. كتاب الشخصيات والعالم ── بطاقات ثابتة (نسب، ألوان، طباع، تعابير) + مكتبة أماكن
        │
        ▼
3. المخرج (لوحة القصة) ── لقطات، كاميرا، منحنى طاقة، وقفات ── مقيّد بجدول الإيقاع حسب العمر
        │
        ▼
4. التحريك ── مبادئ الحركة (تمهيد، ضغط ومط، ارتداد)، مزامنة الشفاه، تعابير
        │
        ▼
5. الصوت ── أغنية/موسيقى بلحن مميز، تعليق بأسلوب لغة الأهل، مؤثرات، مزج عند ‎-14 LUFS
        │
        ▼
6. مراقب الجودة الآلي (Kids QA) ── يقيس ويرفض/ينبه
        │
        ▼
7. التغليف ── صورة مصغرة، عنوان، وصف، تجميعات، نسخ لغات (مسارات صوت متعددة)، وسم «للأطفال»
```

### 10.2 مراقب الجودة الآلي: مقاييس قابلة للبرمجة

| المقياس | الطريقة | الحد الافتراضي (2–5 سنوات) |
|---|---|---|
| متوسط طول اللقطة وأقصر لقطة | كشف تغيّر المشهد (`ffmpeg select='gt(scene,0.3)'` أو PySceneDetect) | 4–8 ث، ولا لقطة أقل من 2 ث |
| معدل الوميض | تغيّر سطوع الإطارات المتتالية | ≤ 3 ومضات في الثانية |
| علو الصوت | `ffmpeg loudnorm`/`ebur128` | ‎-14 LUFS ±1، وذروة ≤ ‎-1 dBTP |
| وضوح الحوار | فرق مستوى الحوار عن الموسيقى | الحوار أعلى بـ 6 dB أو أكثر |
| تباين الشخصية والخلفية | تشبع وإضاءة منطقة الشخصية مقارنة بالخلفية | الشخصية أعلى |
| تنوع المحتوى | تشابه الإطارات والنص مع آخر N فيديو | أقل من حد يُضبط بالتجربة |
| الكلمات والجمل | طول الجملة ومفردات الفئة | ≤ 6–8 كلمات للجملة في فئة 2–5 |
| السلامة | قائمة محظورات (عنف، خطر، تقليد سلوك خاطئ، منتجات) | صفر |

> AutoClip يحتوي أصلاً على ffmpeg وWhisper ومحرك LLM. معظم هذه المقاييس يمكن بناؤها عليها مباشرة.

### 10.3 فجوات `cartoon-studio` الحالية مقارنة بالمعيار العالمي

| المجال | الوضع الحالي | المطلوب |
|---|---|---|
| الصوت البشري | لا يوجد تعليق صوتي | تعليق عربي بأسلوب لغة الأهل، ومزامنة شفاه |
| الأغاني | موسيقى مزاجية فقط | محرك أغانٍ: كلمات، ولحن خطّاف، وإيقاع حسب الفئة |
| الشخصيات | 4 أنواع، وتعابير محدودة | عيون أكبر، و8–10 تعابير، وطباع مكتوبة، وأنواع جديدة (أطفال بشر وجد وجدة) |
| العالم | خلفيات عامة | بيت العائلة ثابت، وأماكن عربية (سوق، مسجد، بيت الجد، العيد) |
| الإيقاع | مدة ثابتة لكل مشهد | جدول إيقاع حسب العمر، ومنحنى طاقة، ووقفات تفاعل |
| الجودة | معاينة يدوية | مراقب جودة آلي (10.2) |
| التنوع | بنية ثابتة وصمت كامل | قوالب متعددة (أغنية، قصة، تعليمي، روتين) وتنوع إلزامي |
| التوطين | — | فصحى ولهجات، ومسارات صوت متعددة |

---

## 11. الخطوات التالية المقترحة

1. **قياس مرجعي بأنفسنا** بدل الاعتماد على أرقام المدونات: نختار 3–5 فيديوهات من كل قناة مرجعية (Cocomelon وBluey وPeppa وSuper Simple وطيور الجنة)، ونقيس طول اللقطة والعلو وBPM والتشبع، ثم نثبّت جداول الإيقاع في القسم 5 على هذه الأرقام.
2. **بيانات حية من يوتيوب** (اختياري، يستهلك رصيد vidIQ بمعدل 5 أرصدة لكل طلب): أرقام دقيقة وأكثر الفيديوهات أداءً في كل قناة مرجعية، والفيديوهات العربية «المتفوقة» في فئة الأطفال.
3. **قرارات مطلوبة من الفريق:**
   - الفئة العمرية الأولى التي نستهدفها (نقترح **2–5**، فهي الأكبر جمهوراً والأنسب للأغاني).
   - اللغة: فصحى مبسطة، أم لهجة، أم الاثنتان.
   - الشكل الأول: أغانٍ (انتشار أسرع) أم قصص (ولاء أعمق)؟ نقترح أن نبدأ بـ**الأغاني ذات القصة الصغيرة**.
   - 2D (أسرع وأرخص، ونجح عالمياً مع Peppa وBluey) أم 3D (Cocomelon وPinkfong).
4. بعد القرارات نكتب **كتاب الشخصيات والعالم** ونبني النموذج الأولي للأداة على الوحدات في 10.1.

> **تحديث:** اتُّخذت القرارات (2–5 سنوات، فصحى مبسطة، قصة تحملها أغنية، 2D، 5 دقائق). التفاصيل والمواصفات في `KIDS_TOOL_DESIGN.md`.

---

## المصادر الرئيسية

**أبحاث:**
- Lillard & Peterson (2011), *The Immediate Impact of Different Types of Television on Young Children's Executive Function*, Pediatrics — [UVA](https://uva.theopenscholar.com/files/early-development-lab/files/the_immediate_impact_8.pdf) · [NPR](https://www.npr.org/sections/health-shots/2011/09/12/140401099/spongebob-may-be-too-speedy-for-preschool-brains)
- Glocker et al. (2009), Baby schema — [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC3260535) · [Frontiers 2021](https://www.frontiersin.org/articles/10.3389/fpsyg.2021.674456/full) · [Kawaguchi review](https://irep.ntu.ac.uk/id/eprint/51599/1/1905604_Kawaguchi.pdf)
- انتباه الأطفال للتلفاز والخصائص الشكلية — [Encyclopedia.com](https://encyclopedia.com/media/encyclopedias-almanacs-transcripts-and-maps/childrens-attention-television) · [JAMA Pediatrics](https://jamanetwork.com/journals/jamapediatrics/article-abstract/382537) · [Kentucky](https://scholars.uky.edu/es/publications/preschool-childrens-visual-attention-to-attributes-of-television/)
- موسيقى الأطفال — [Frontiers 2026](https://www.frontiersin.org/journals/psychology/articles/10.3389/fpsyg.2026.1699832/full) · [Music and the Child](https://milnepublishing.geneseo.edu/music-and-the-child/chapter/chapter-8/) · [Cambridge](https://www.cambridge.org/core/product/C70C79DE915B639AE84D2BC6D710D95B/core-reader)

**سياسات يوتيوب:**
- [Best practices for kids & family content](https://support.google.com/youtube/answer/10774223) · [Made for kids FAQ](https://support.google.com/youtube/answer/9684541) · [High-quality kids experience](https://blog.youtube/inside-youtube/enabling-high-quality-youtube-kids-experience/)
- [TechCrunch: AI slop clarification (2026)](https://techcrunch.com/2026/07/20/youtube-clarifies-policies-around-ai-slop-and-upsetting-videos/) · [Tubefilter (2026)](https://www.tubefilter.com/2026/07/13/youtube-inauthentic-content-monetization-policy-update/) · [gHacks (2025)](https://www.ghacks.net/2025/07/15/youtube-wont-allow-inauthentic-videos-to-be-monetized-no-more-ai-trash/)

**القنوات:**
- Cocomelon — [TIME](https://time.com/6157797/cocomelon-success-children-entertainment) · [Parrot Analytics](https://www.parrotanalytics.com/insights/how-cocomelon-became-a-mass-media-juggernaut-for-preschoolers/) · [AAP](https://www.aap.org/en/patient-care/media-and-children/center-of-excellence-on-social-media-and-youth-mental-health/qa-portal/qa-portal-library/qa-portal-library-questions/watching-cocomelon-and-guidance-on-early-childhood-development/) · [Tribune (UCLA initiative)](https://tribune.com.pk/story/2612271/cocomelon-creators-push-back-against-addictive-claims-with-new-child-development-initiative)
- Bluey — [World Screen](https://worldscreen.com/tvkids/?p=22314) · [The Week](https://theweek.com/culture-life/bluey-tv-show-parents-disney-plus-phenomenon) · [TBI](https://tbivision.com/?p=882897)
- Ms Rachel — [Northeastern](https://news.northeastern.edu/?p=252356) · [University of South Wales](https://www.southwales.ac.uk/news/2025/september/songs-for-littles-the-research-that-explains-youtube-sensation-ms-rachel/)
- Pinkfong — [YouTube Blog](https://blog.youtube/culture-and-trends/baby-shark/) · [Big Think](https://bigthink.com/surprising-science/why-the-diabolical-earworm-baby-shark-is-so-popular/) · [Adobe](https://blog.adobe.com/en/publish/2021/08/17/behind-the-success-of-the-pinkfong-baby-shark-phenomenon)
- Peppa Pig — [Northeastern](https://news.northeastern.edu/2024/03/07/is-peppa-pig-a-good-show) · [CBS](https://www.cbsnews.com/news/peppa-pig-cartoon-show-phenomenon-happy)
- Super Simple — [About](https://shop.supersimple.com/pages/about-us) · [YouTube Blog](https://blog.youtube/creator-and-artist-stories/super-simple-songs-20th-anniversary-youtube/)
- الدبلجة والتوطين — [Rest of World](https://restofworld.org/2023/youtube-foreign-language-dub/) · [AIR (Diana)](https://air.io/en/creators-spotlight/how-lady-diana-reached-76b-views-with-52-dubbed-channels) · [Toy World (Vlad & Niki)](https://toyworldmag.co.uk/?p=195869)
- الأرقام — [vidIQ Top US](https://vidiq.com/youtube-stats/top/country/us) · [AIR Kids channels](https://air.io/en/youtube-hacks/most-subscribed-youtube-kids-channels)
- السوق العربية — [Kidscreen](https://kidscreen.com/2023/09/13/inside-the-growth-of-arab-kids-content-in-the-middle-east) · [Euronews](https://www.euronews.com/2020/11/20/children-in-the-middle-east-north-africa-want-funnier-relatable-arabic-cartoons) · [Social Blade طيور الجنة](https://socialblade.com/youtube/handle/toyoraljanahtv/achievements) · [The National (آدم ومشمش)](https://www.thenationalnews.com/world/how-a-jordanian-family-is-trying-to-save-the-arabic-language-one-cartoon-at-a-time-1.57671) · [Khaleej Times (جاد وليلى)](https://www.khaleejtimes.com/dubai-parents-arabic-cartoon-jad-w-laila-80-million-views)
- الأرباح — [AIR (Made for kids)](https://air.io/en/youtube-glossary/what-does-made-for-kids-mean-on-youtube) · [TechTimes](https://www.techtimes.com/articles/320340/20260713/ai-kids-cartoon-gold-rush-has-hidden-tax-coppa-cuts-revenue-80.htm)
