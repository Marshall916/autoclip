# استوديو نَماء — خطة التنفيذ

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** مستودع `namaa-studio` يضم استوديو رسوم متحركة مجانياً يوحّد محرّكي خيال والكرتون، مع ذاكرة دائمة (`brain/`)، واختبار انحدار، وأدوات نقد ذاتي، ومهارة Claude Code تدير دورة «بحث ← ترقية ← إنتاج ← نقد ← تسجيل» لكل فيديو.

**Architecture:** المحرّكات الحالية تبقى كما هي كـ«أساليب» (`styles/*.js`) خلف مشغّل Python موحّد (`studio/render.py`) يكتشف الأسلوب من ملف القصة. الإضافات الجديدة تُكتب كوحدات مستقلة (`studio/engine/modules/<نوع>/<اسم>.js`) تسجّل نفسها في سجل `window.NAMAA` الذي تستشيره الأساليب أولاً. التعلّم يُحفظ كملفات نصية/JSON في `brain/` ويُدفع إلى git.

**Tech Stack:** Python 3.11+، numpy، Pillow، playwright (Python) 1.66 مع Chromium الموجود، ffmpeg/ffprobe، pytest.

**Spec:** `docs/superpowers/specs/2026-12-16-namaa-learning-studio-design.md` (يُنسخ إلى `docs/specs/` في المستودع الجديد في Task 1).

## Global Constraints

- مجاني بالكامل: لا خدمات مدفوعة ولا رصيد. أدوات vidIQ المدفوعة لا تُستعمل إلا بموافقة المستخدم.
- الرد على المستخدم بالعربية؛ نصوص المهارة والقوالب بالعربية.
- قصص خيال وقصص الكرتون الحالية (`examples/`) يجب أن تُخرج دون تعديل.
- المحاور العشرة بالمفاتيح: `hook, story, characters, animation, staging, color, camera, sound, pacing, packaging`؛ الدرجة عدد صحيح 1–10.
- «المستوى العالمي» = كل المحاور ≥ 8.5 في آخر 3 فيديوهات متتالية ← زيادة `generation`.
- ميزانيات الدورة: ~8 مصادر بحث، ترقية أو اثنتان لكل فيديو، 3 جولات إصلاح كحد أقصى.
- التسليم تحت 30MB: `-crf 28 -maxrate 1100k -bufsize 2200k` كبداية.
- الفيديوهات لا تُحفظ في git (`*.mp4` في `.gitignore`)؛ كل ما عداها من نتائج الدورة يُحفظ ويُدفع.
- Chromium: `NAMAA_CHROMIUM` متغير بيئة لمسار المتصفح إن لم يطابق إصدار playwright المتصفح المثبّت.

## Review Focus

1. `--ratio 9:16` أو `1:1` مع قصة كرتون (المحرّك مثبت على 1920×1080) ← خطأ واضح بالعربية، لا فيديو مشوّه. (Task 2)
2. قصة تستعمل `kind` أو `background` لا يرسمه الأسلوب ولا وحدة إضافية ← خطأ عند التحميل يسمّي الاسم والمشهد، لا شخصية فارغة. (Task 2، Task 3)
3. وحدة JS فيها خطأ برمجي ← الإخراج يتوقف ويذكر اسم الملف، لا إطارات فارغة بصمت. (Task 3)
4. نسخة جديدة من المستودع بلا فيديوهات (`scores.jsonl` فارغ) ← `level` يطبع «لا توجد فيديوهات بعد» و`score` يعمل. (Task 6)
5. فيديو طويل (3 دقائق+ أو 4K) يتجاوز 30MB بالإعدادات الأولى ← `deliver` يخفض المعدل حتى يدخل تحت الحد. (Task 5)

---

### Task 1: إنشاء المستودع ونقل المحرّكين

**Files:**
- Create: `README.md`, `CLAUDE.md`, `requirements.txt`, `pytest.ini`, `.gitignore`, `CHANGELOG.md`
- Create: `studio/__init__.py`, `studio/audio.py` (نسخة `khayal-studio/scripts/audio.py` كما هي)
- Create: `studio/styles/anime.js` (= `khayal-studio/scripts/engine.js`)، `studio/styles/cartoon2d.js` (= `cartoon-studio/scripts/engine.js`)، `studio/styles/cartoon3d.js` (= `cartoon-studio/scripts/engine3d.js`)
- Create: `examples/` (كل أمثلة المهارتين؛ `khayal-studio/examples/demo.json` ← `examples/anime_demo.json`)
- Create: `docs/specs/…-design.md`, `docs/plans/…-namaa-studio.md` (نسخ من فرع autoclip)
- Test: `tests/test_layout.py`

المصدر: `/root/.claude/plugins/synced/*/khayal-studio/skills/khayal-studio/` و`…/cartoon-studio/skills/cartoon-studio/`.

- [ ] **Step 1:** أنشئ المستودع الخاص: `gh api user/repos -f name=namaa-studio -F private=true`، ثم `add_repo` (owner = حساب المستخدم، repo = `namaa-studio`, access = push)، ثم clone إلى `/home/user/namaa-studio`.
- [ ] **Step 2:** اكتب `tests/test_layout.py`:
```python
def test_engines_and_examples_present():
    for p in ["studio/styles/anime.js", "studio/styles/cartoon2d.js", "studio/styles/cartoon3d.js",
              "studio/audio.py", "examples/anime_demo.json", "examples/silent_story.json", "examples/star3d.json"]:
        assert (ROOT / p).is_file(), p

def test_audio_soundtrack_writes_wav(tmp_path):
    from studio import audio
    audio.soundtrack({"scenes": [{"duration": 1.0, "music": "calm", "background": "day"}]}, tmp_path / "a.wav")
    assert (tmp_path / "a.wav").stat().st_size > 44100 * 2 * 2 * 0.9
```
- [ ] **Step 3:** شغّل `pytest tests/test_layout.py -v` ← FAIL (ملفات غير موجودة).
- [ ] **Step 4:** انسخ الملفات. `requirements.txt`: `numpy`, `Pillow`, `playwright==1.66.0`, `pytest`. `.gitignore`: `*.mp4`, `*.wav`, `__pycache__/`, `out/`, `shots/`. `pytest.ini`: `markers = slow: renders real frames`. `CLAUDE.md`: سطران يقولان إن الاستوديو يُدار بمهارة `.claude/skills/namaa/` وإن الإعداد `pip install -r requirements.txt` ومتغير `NAMAA_CHROMIUM`. `CHANGELOG.md`: «0.1 — نقل محرّكي خيال 1.0 والكرتون v2».
- [ ] **Step 5:** `pip install -r requirements.txt` ثم `pytest tests/test_layout.py -v` ← PASS.
- [ ] **Step 6:** commit «نقل محرّكي خيال والكرتون إلى نَماء» و push إلى `main`.

---

### Task 2: تحميل القصة الموحّد والمشغّل (preview / render / extend)

**Files:**
- Create: `studio/story.py`, `studio/render.py`, `studio/namaa.py`, `studio/capabilities_builtin.json`
- Test: `tests/test_story.py`, `tests/test_render.py`

**Interfaces:**
- Produces:
  - `story.load(path, ratio: str|None=None, res: str|None=None) -> dict` — يضيف `style` (`anime`|`cartoon2d`|`cartoon3d`)، `fps` (24 للأنمي، 30 للكرتون)، `ratio`، `res`، ويطبّع المدد ويحل المسارات النسبية. يرفع `StoryError(msg_ar)`.
  - `story.builtin() -> dict` — محتوى `capabilities_builtin.json`: لكل أسلوب `{kinds, backgrounds, fx, moods, actions, music, sfx, ratios}`.
  - `render.open_page(p, story) -> (browser, page)`; `render.grab(page, story, i, t, talk=0.0) -> bytes` (JPEG)
  - `render.preview(story, outdir) -> list[Path]`; `render.render(story, out, workers=2) -> Path`; `render.extend(old, spec_path, out, res=None) -> Path`
  - CLI: `python3 studio/namaa.py preview|render|extend …` بنفس خيارات خيال (`--res`, `--ratio`).

اكتشاف الأسلوب: حقل `style` إن وُجد؛ وإلا `cast` ← `anime`؛ `characters` مع `mode: "3d"` ← `cartoon3d`؛ `characters` ← `cartoon2d`.
قواعد المدة تُنقل كما هي: الأنمي من `khayal.py::load` (تمديد مع الصوت)، الكرتون من `make.py::load` (`max(duration, words*0.45+2.5, 4)`).
محوّل الصفحة: الأنمي يحمّل `anime.js` ويستدعي `setup(cfg)` ثم `frame(sc,i,t,talk)`؛ `cartoon2d` يحمّل `cartoon2d.js` ويستدعي `frame(story,i,t)`؛ `cartoon3d` يحمّل `cartoon2d.js` ثم `cartoon3d.js`.
الصوت: `audio.soundtrack` مع خريطة الخلفيات ومزج صوت المستخدم من `khayal.py::soundtrack` للأنمي، ومباشرة للكرتون (يقرأ `sounds` و`music`).
`extend`: لقطة الجسر (آخر إطار كصورة) للأنمي فقط؛ للكرتون يُخرج الجزء الجديد ويُلصق بعد القديم بنفس منطق الدمج في `khayal.py`.
`launch`: `p.chromium.launch(executable_path=os.environ.get("NAMAA_CHROMIUM") or None)`.

- [ ] **Step 1:** اكتب `tests/test_story.py`:
```python
def test_detects_styles():
    assert load(EX/"anime_demo.json")["style"] == "anime"
    assert load(EX/"silent_story.json")["style"] == "cartoon2d"
    assert load(EX/"star3d.json")["style"] == "cartoon3d"

def test_fps_by_style():
    assert load(EX/"anime_demo.json")["fps"] == 24 and load(EX/"silent_story.json")["fps"] == 30

def test_cartoon_min_duration(tmp_path):
    s = write(tmp_path, {"characters": {"a": {"kind": "cat"}}, "scenes": [{"duration": 1, "actors": [{"who": "a", "x": .5}]}]})
    assert load(s)["scenes"][0]["duration"] == 4

def test_unknown_actor_names_scene(tmp_path):        # مشهد 1 + الاسم
    with pytest.raises(StoryError, match="1.*ghost"): load(write(tmp_path, {"cast": {}, "scenes": [{"actors": [{"who": "ghost", "x": .5}]}]}))

def test_unknown_kind_rejected(tmp_path):            # Review Focus 2
    with pytest.raises(StoryError, match="girl"): load(write(tmp_path, {"characters": {"a": {"kind": "girl"}}, "scenes": [{"actors": [{"who": "a", "x": .5}]}]}))

def test_unknown_background_rejected(tmp_path):
    with pytest.raises(StoryError, match="moon_base"): load(write(tmp_path, {"cast": {}, "scenes": [{"background": "moon_base"}]}))

def test_vertical_cartoon_rejected():                 # Review Focus 1
    with pytest.raises(StoryError, match="9:16"): load(EX/"silent_story.json", ratio="9:16")

def test_all_examples_load():
    for p in EX.glob("*.json"): load(p)
```
- [ ] **Step 2:** `pytest tests/test_story.py -v` ← FAIL.
- [ ] **Step 3:** اكتب `capabilities_builtin.json` من وثائق المهارتين (anime: kinds girl/boy/rabbit/cat/bear/star، backgrounds sakura/sunset/night/sea/city/snow، fx petals/snow/rain/fireflies/sparkles/hearts/speedlines/shooting_star، ratios الثلاثة؛ cartoon2d: kinds rabbit/cat/bear/star، backgrounds day/dawn/sunset/night/village/beach/forest/snow/space، effects fireflies/sparkles/hearts/confetti/rainbow/rain، ratios 16:9 فقط؛ cartoon3d: نفس kinds، ratios 16:9). ثم نفّذ `story.py`.
- [ ] **Step 4:** `pytest tests/test_story.py -v` ← PASS.
- [ ] **Step 5:** اكتب `tests/test_render.py` (مُعلَّم `@pytest.mark.slow`):
```python
@pytest.mark.parametrize("ex", ["anime_demo.json", "silent_story.json", "star3d.json"])
def test_preview_one_nonblank_jpg_per_scene(ex, tmp_path):
    s = load(EX/ex); files = preview(s, tmp_path)
    assert len(files) == len(s["scenes"])
    assert ImageStat.Stat(Image.open(files[0]).convert("L")).stddev[0] > 8

@pytest.mark.parametrize("ex", ["anime_demo.json", "silent_story.json"])
def test_render_short(ex, tmp_path):
    s = load(EX/ex); s["scenes"] = s["scenes"][:2]
    out = render(s, tmp_path/"o.mp4"); info = ffprobe(out)
    assert abs(info["duration"] - sum(sc["duration"] for sc in s["scenes"])) < 0.3
    assert (info["width"], info["height"]) == (1920, 1080) and info["has_audio"]

def test_render_vertical_anime(tmp_path):
    s = load(EX/"anime_demo.json", ratio="9:16", res="720p"); s["scenes"] = s["scenes"][:1]
    assert ffprobe(render(s, tmp_path/"v.mp4"))["height"] == 1280

def test_extend_appends(tmp_path):
    s = load(EX/"anime_demo.json"); s["scenes"] = s["scenes"][:1]; base = render(s, tmp_path/"a.mp4")
    more = tmp_path/"more.json"; more.write_text(json.dumps({**json.loads((EX/"anime_demo.json").read_text()), "scenes": json.loads((EX/"anime_demo.json").read_text())["scenes"][:1]}))
    out = extend(base, more, tmp_path/"b.mp4")
    assert ffprobe(out)["duration"] > ffprobe(base)["duration"] + 1
```
(`ffprobe` مساعد اختبار صغير يعيد duration/width/height/has_audio.)
- [ ] **Step 6:** `pytest tests/test_render.py -v` ← FAIL.
- [ ] **Step 7:** نفّذ `render.py` و`namaa.py` (أوامر preview/render/extend). ابحث عن مسار Chromium المطابق إن فشل التشغيل: `ls /opt/pw-browsers/chromium-*/chrome-linux*/chrome` وصدّره في `NAMAA_CHROMIUM`.
- [ ] **Step 8:** `pytest tests -v` ← PASS. تحقق يدوياً: `python3 studio/namaa.py preview examples/silent_story.json out/shots` وانظر إلى صورتين.
- [ ] **Step 9:** commit «مشغّل موحّد لأساليب الأنمي والكرتون 2D/3D» و push.

---

### Task 3: سجل الوحدات الإضافية

**Files:**
- Create: `studio/engine/registry.js`, `studio/engine/modules/{backgrounds,characters,fx}/.gitkeep`
- Modify: `studio/styles/anime.js` (`drawBG`، `actor`، `fx`)، `studio/styles/cartoon2d.js` (`background`، `character`، `effects`)
- Modify: `studio/render.py` (تحميل السجل والوحدات، التقاط أخطاء الصفحة)، `studio/story.py` (قبول أسماء الوحدات في التحقق)
- Test: `tests/test_modules.py`، `tests/fixtures/modules/backgrounds/testred.js`، `tests/fixtures/modules/backgrounds/broken.js`

**Interfaces:**
- Consumes: `render.open_page`, `story.load` (Task 2)
- Produces:
  - `registry.js`: `window.NAMAA = {backgrounds:{}, characters:{}, fx:{}}`
  - عقد الوحدات: `NAMAA.backgrounds[name] = (g, t, ctx)`، `NAMAA.characters[kind] = (g, c, st, t, seed)`، `NAMAA.fx[name] = (g, t, ctx)`؛ `ctx = {W, H, cam?, pan?, dur?}`. الوحدة تُرسم في نفس إحداثيات الأسلوب (الأسلوب يضبط التحويل قبل الاستدعاء).
  - `render.module_files(dirs: list[Path] | None = None) -> dict[str, list[Path]]` (مفتاح = نوع الوحدة؛ الاسم = اسم الملف بلا `.js`). المتغير `NAMAA_MODULE_DIRS` (مسارات مفصولة بـ `:`) يضيف مجلدات (للاختبارات).
  - `render.PageError` يُرفع عند أي `pageerror` أو فشل تحميل سكربت، ويذكر اسم الملف.
  - الوحدات الثنائية الأبعاد لا تعمل في `cartoon3d` (يُذكر ذلك في القدرات).

الخطاف في كل دالة: سطر أول يستشير السجل، مثلاً في `drawBG`: `if(window.NAMAA&&NAMAA.backgrounds[name]){NAMAA.backgrounds[name](g,t,{W,H,cam});return}`.

- [ ] **Step 1:** اكتب `testred.js` (`NAMAA.backgrounds.testred=(g,t,c)=>{g.fillStyle='#ff0000';g.fillRect(-c.W,-c.H,c.W*3,c.H*3)}`)، و`broken.js` (خطأ صياغة متعمد)، و`tests/test_modules.py`:
```python
@pytest.mark.slow
@pytest.mark.parametrize("style_story", [ANIME_RED, CARTOON_RED])   # قصة بخلفية testred وبلا ممثلين
def test_module_background_drawn(style_story, monkeypatch):
    monkeypatch.setenv("NAMAA_MODULE_DIRS", str(FIX/"modules"))
    px = center_pixel(frame_at(load(style_story), 0, 0.5))
    assert px[0] > 180 and px[1] < 90 and px[2] < 90

def test_story_accepts_module_background(monkeypatch):
    monkeypatch.setenv("NAMAA_MODULE_DIRS", str(FIX/"modules"))
    load(ANIME_RED)                                         # لا StoryError

@pytest.mark.slow
def test_broken_module_fails_loudly(monkeypatch):          # Review Focus 3
    monkeypatch.setenv("NAMAA_MODULE_DIRS", str(FIX/"modules"))
    with pytest.raises(PageError, match="broken.js"): frame_at(load(ANIME_RED), 0, 0.5)
```
(`frame_at(story, i, t) -> bytes` مساعد في `render.py` يفتح الصفحة ويلتقط إطاراً واحداً.)
- [ ] **Step 2:** `pytest tests/test_modules.py -v` ← FAIL.
- [ ] **Step 3:** نفّذ السجل والخطافات وتحميل الوحدات (السجل أولاً، ثم الأسلوب، ثم الوحدات مرتبة بالاسم) والتقاط الأخطاء. في الاختبار يُستبعد `broken.js` من اختبار الرسم بوضعه في مجلد فرعي منفصل أو بتمرير مجلدين مختلفين.
- [ ] **Step 4:** `pytest tests -v` ← PASS (بما فيها اختبارات Task 2: لم ينكسر شيء).
- [ ] **Step 5:** commit «سجل وحدات: خلفيات وشخصيات ومؤثرات تُضاف دون لمس المحرّك» و push.

---

### Task 4: اختبار الانحدار الذهبي وقائمة القدرات

**Files:**
- Create: `studio/golden.py`, `studio/capabilities.py`, `tests/golden/{anime,cartoon2d,cartoon3d}.json`, `tests/golden/ref/` (صور مرجعية مصغّرة)
- Modify: `studio/namaa.py` (أوامر `test [--update]`، `capabilities`)
- Test: `tests/test_golden.py`, `tests/test_capabilities.py`

**Interfaces:**
- Consumes: `story.load`, `render.open_page/grab`, `render.module_files`, `story.builtin`
- Produces:
  - `golden.run(update: bool=False) -> list[Failure]` حيث `Failure = (story_name: str, scene: int, reason: str)`. لكل مشهد إطار عند `0.5*duration` يُصغّر إلى 96×54؛ الفشل إن كان الانحراف المعياري الرمادي < 8 («فارغ») أو متوسط الفرق المطلق مع المرجع > 4.0 لكل قناة. `update=True` يعيد كتابة المراجع.
  - `namaa.py test` يطبع النتيجة بالعربية ويخرج بـ 1 عند أي فشل.
  - `capabilities.collect() -> dict`: `{"styles": story.builtin(), "modules": {type: [names]}, "notes": [...]}`؛ `namaa.py capabilities` يكتبه إلى `brain/capabilities.json`.

القصص الذهبية تغطي معاً كل خلفية، وكل نوع شخصية، وكل مؤثر، وكل مزاج، وكل حركة في `capabilities_builtin.json` (مشهد قصير لكل مجموعة؛ المدة ≥ الحد الأدنى للأسلوب).

- [ ] **Step 1:** اكتب `tests/test_golden.py`:
```python
@pytest.mark.slow
def test_golden_passes_after_update():
    golden.run(update=True); assert golden.run() == []

@pytest.mark.slow
def test_tampered_reference_detected(tmp_path, monkeypatch):
    monkeypatch.setattr(golden, "REF", copy_refs(tmp_path)); first = sorted(golden.REF.glob("*.png"))[0]
    Image.new("RGB", (96, 54), "white").save(first)
    assert any(f[0] in first.name for f in golden.run())

def test_golden_covers_all_builtins():
    used = golden.coverage()               # يجمع ما تستعمله القصص الذهبية لكل أسلوب
    for style, caps in story.builtin().items():
        for k in ("kinds", "backgrounds", "fx", "moods", "actions"):
            assert set(caps[k]) <= used[style][k], (style, k)
```
و`tests/test_capabilities.py`: `collect()["modules"]["backgrounds"]` يحتوي `testred` عند ضبط `NAMAA_MODULE_DIRS`، و`collect()["styles"]["anime"]["kinds"]` يحتوي `girl`.
- [ ] **Step 2:** `pytest tests/test_golden.py tests/test_capabilities.py -v` ← FAIL.
- [ ] **Step 3:** اكتب القصص الذهبية ونفّذ `golden.py` (بما فيها `coverage()`) و`capabilities.py` والأمرين.
- [ ] **Step 4:** `python3 studio/namaa.py test --update` ثم `python3 studio/namaa.py test` ← «نجحت كل الاختبارات الذهبية»؛ `pytest tests -v` ← PASS.
- [ ] **Step 5:** commit «اختبار انحدار ذهبي وقائمة قدرات» و push.

---

### Task 5: أدوات النقد الذاتي والتسليم

**Files:**
- Create: `studio/review.py`
- Modify: `studio/namaa.py` (أوامر `frames`، `probe`، `deliver`)
- Test: `tests/test_review.py`

**Interfaces:**
- Produces:
  - `review.probe(path) -> dict` بالمفاتيح `duration, width, height, fps, has_audio, mean_volume_db, size_mb` (ffprobe + `volumedetect`).
  - `review.frames(video, outdir, n=24) -> dict` بالمفاتيح `frames` (n إطار موزّع)، `hook` (أول 5 ثوانٍ بمعدل 4 إطارات/ث)، `sheet` (contact sheet JPEG بشبكة 6 أعمدة، عرض الخلية 320).
  - `review.deliver(src, dst, limit_mb=30.0) -> Path`: يبدأ بـ `-crf 28 -maxrate 1100k -bufsize 2200k`؛ إن تجاوز الحد يعيد الترميز بـ `maxrate = int(maxrate * limit_mb / size_mb * 0.92)` حتى 3 محاولات، ثم يخفض الدقة إلى 720p. يرفع خطأ إن بقي فوق الحد.
  - `review.thumbnail(frame_jpg, title, out) -> Path`: 1280×720، عنوان بخط DejaVu Sans Bold بحد سميك (من روتين الكرتون).

- [ ] **Step 1:** اكتب `tests/test_review.py` (فيديو اختبار يُولّد بـ ffmpeg `testsrc2` + `sine`):
```python
def test_probe_fields(clip):
    p = probe(clip); assert p["has_audio"] and p["width"] == 1280 and 9.5 < p["duration"] < 10.5

def test_frames_and_sheet(clip, tmp_path):
    r = frames(clip, tmp_path, n=12)
    assert len(r["frames"]) == 12 and len(r["hook"]) == 20 and Image.open(r["sheet"]).width == 6 * 320

def test_deliver_fits_limit(big_clip, tmp_path):     # Review Focus 5: مقطع 60 ث بضجيج عالي الدقة، حد 2MB
    out = deliver(big_clip, tmp_path/"d.mp4", limit_mb=2.0)
    assert out.stat().st_size <= 2.0 * 1024 * 1024 and probe(out)["has_audio"]

def test_thumbnail_size(clip, tmp_path):
    f = frames(clip, tmp_path, n=1)["frames"][0]
    assert Image.open(thumbnail(f, "Nono's Big Day", tmp_path/"t.jpg")).size == (1280, 720)
```
- [ ] **Step 2:** `pytest tests/test_review.py -v` ← FAIL.
- [ ] **Step 3:** نفّذ `review.py` والأوامر.
- [ ] **Step 4:** `pytest tests/test_review.py -v` ← PASS.
- [ ] **Step 5:** commit «أدوات النقد الذاتي والتسليم» و push.

---

### Task 6: الدماغ — الدرجات والمستوى والدروس

**Files:**
- Create: `studio/brain.py`, `brain/` (يُنشأ بـ `init`)
- Modify: `studio/namaa.py` (أوامر `brain-init`، `score <entry.json>`، `level`)
- Test: `tests/test_brain.py`

**Interfaces:**
- Produces:
  - `brain.AXES = ("hook","story","characters","animation","staging","color","camera","sound","pacing","packaging")`
  - `brain.init(root: Path) -> None` — ينشئ ما ليس موجوداً فقط: `level.json` (`{"generation":1,"target":8.5,"axes":{},"overall":null,"videos":0}`)، `scores.jsonl` فارغ، `knowledge.md` (عنوان لكل محور)، `references.json` (`{"pinned":[],"by_style":{}}`)، `backlog.md`، `calibration/README.md`.
  - `brain.record(root, entry: dict) -> dict` — `entry = {"date","slug","style","scores":{axis:int},"rounds":int,"upgrades":[str],"notes":str,"audience"?:{"retention_pct":float,"ctr_pct":float}}`؛ `audience` اختياري ويُحفظ كما هو؛ يتحقق (كل المحاور موجودة، أعداد صحيحة 1–10) ويرفع `ValueError` بالعربية؛ يضيف سطراً إلى `scores.jsonl`؛ يعيد حساب `level.json`: كل محور = متوسط آخر 3 فيديوهات، `overall` = متوسط المحاور. إن كانت كل محاور آخر 3 فيديوهات ≥ `target` ولم تُحتسب هذه النافذة من قبل: `generation += 1`، `raise_bar = true`، `last_promotion = slug`. يعيد `level.json` الجديد.
  - `brain.report(root) -> str` — نص عربي: الجيل، المستوى العام، وسطر لكل محور فيه القيمة الحالية والمنحنى (sparkline بالرموز `▁▂▃▄▅▆▇█`)، وأضعف محورين. بلا فيديوهات: «لا توجد فيديوهات بعد».

- [ ] **Step 1:** اكتب `tests/test_brain.py`:
```python
def test_init_idempotent(tmp_path):
    init(tmp_path); (tmp_path/"knowledge.md").write_text("x"); init(tmp_path)
    assert (tmp_path/"knowledge.md").read_text() == "x"

def test_empty_report(tmp_path):                      # Review Focus 4
    init(tmp_path); assert "لا توجد فيديوهات بعد" in report(tmp_path)

def test_rejects_missing_or_bad_axis(tmp_path):
    init(tmp_path)
    with pytest.raises(ValueError): record(tmp_path, entry({**ALL7, "hook": 11}))
    with pytest.raises(ValueError): record(tmp_path, entry({k: 7 for k in AXES[:-1]}))

def test_axis_is_mean_of_last_three(tmp_path):
    init(tmp_path)
    for v in (4, 6, 8, 9): lvl = record(tmp_path, entry({k: v for k in AXES}))
    assert lvl["axes"]["hook"] == pytest.approx((6 + 8 + 9) / 3) and lvl["videos"] == 4

def test_promotion_once_per_window(tmp_path):
    init(tmp_path)
    for _ in range(3): lvl = record(tmp_path, entry({k: 9 for k in AXES}))
    assert lvl["generation"] == 2 and lvl["raise_bar"]
    assert record(tmp_path, entry({k: 9 for k in AXES}))["generation"] == 2   # نفس السلسلة لا تُحتسب مرتين حتى تكتمل 3 جديدة

def test_audience_optional_and_stored(tmp_path):
    init(tmp_path); record(tmp_path, {**entry(ALL7), "audience": {"retention_pct": 41.5, "ctr_pct": 6.2}})
    assert json.loads((tmp_path/"scores.jsonl").read_text().splitlines()[-1])["audience"]["ctr_pct"] == 6.2

def test_report_names_weakest(tmp_path):
    init(tmp_path); record(tmp_path, entry({**{k: 8 for k in AXES}, "sound": 3}))
    assert "sound" in report(tmp_path).split("أضعف")[1]
```
(قاعدة «مرة لكل نافذة»: بعد الترقية تحتاج 3 فيديوهات جديدة بعد `last_promotion` لترقية أخرى.)
- [ ] **Step 2:** `pytest tests/test_brain.py -v` ← FAIL.
- [ ] **Step 3:** نفّذ `brain.py` والأوامر، ثم `python3 studio/namaa.py brain-init` و`python3 studio/namaa.py capabilities` لإنشاء `brain/` الحقيقي.
- [ ] **Step 4:** `pytest tests -v` ← PASS؛ `python3 studio/namaa.py level` يطبع «لا توجد فيديوهات بعد».
- [ ] **Step 5:** commit «الدماغ: الدرجات والمستوى والدروس» و push.

---

### Task 7: المهارة والقوالب والتغليف

**Files:**
- Create: `.claude/skills/namaa/SKILL.md`, `studio/package.py`, `studio/templates/{research.md,review.md,metadata.md,evolution_prompt.md}`
- Modify: `studio/namaa.py` (أوامر `new <slug>`، `export-skill <out.skill>`)، `README.md`
- Test: `tests/test_package.py`

**Interfaces:**
- Consumes: كل أوامر `namaa.py` السابقة.
- Produces:
  - `package.new_production(root, slug, date: str|None=None) -> Path` — ينشئ `productions/<YYYY-MM-DD>-<slug>/` وفيه نسخ القوالب الثلاثة؛ يرفض slug موجوداً.
  - `package.export_skill(root, out) -> Path` — zip بجذر `namaa/` يحوي `SKILL.md` و`studio/**` و`examples/**` و`requirements.txt` (بلا `__pycache__` ولا `tests/golden/ref`).
  - `SKILL.md` (عربي، بواجهة `name: namaa` ووصف يبدأ بـ «Use when the user wants an animated video…») ينص على:
    1. **الإعداد**: `pip install -r requirements.txt`، `NAMAA_CHROMIUM` عند الحاجة، `python3 studio/namaa.py test`.
    2. **الدورة الإلزامية** بالمراحل الخمس كما في القسم 7.4 من المواصفة، بالأوامر الدقيقة في كل مرحلة، والميزانيات (8 مصادر، ترقيتان، 3 جولات)، ومصادر البحث (بحث الويب، أدوات vidIQ المجانية: بحث يوتيوب/الرائج/outliers/النص؛ المدفوعة بإذن فقط)، وقاعدة «تقنية وأسلوب، لا نسخ شخصيات أو رسومات».
    3. **الترقية**: وحدة جديدة في `studio/engine/modules/…` أولاً؛ تعديل `styles/*.js` فقط لما لا تستطيعه وحدة؛ ثم `namaa.py test`؛ تغيير بصري مقصود ← `test --update` مع سطر في `CHANGELOG.md`؛ فشل ← تراجع والإكمال بالقدرات الحالية؛ تحديث `capabilities` و`backlog.md`.
    4. **النقد**: `frames` ثم النظر إلى الـ sheet وإطارات الخطّاف، تقييم المحاور العشرة بدليل لكل درجة في `review.md`، مقارنة بـ `brain/calibration/` والمرجع، إصلاح ما دون 7 (أو دون `target` بعد أول جيل).
    5. **التسجيل**: `score`، تحديث `knowledge.md` (درس = قاعدة + مصدر + تاريخ + دليل + أين طُبّق)، `git commit` و`git push` **إلزامي**.
    6. **التسليم**: `deliver`، `thumbnail`، عنوان ووصف ووسوم من `metadata.md`، وتقرير عربي قصير (ما تعلّمه، ما ترقّى، الدرجات مقارنة بالسابق من `level`).
    7. **بيانات الجمهور**: إن كانت قناة يوتيوب مربوطة في vidIQ، تُسجَّل نسبة الاحتفاظ والنقر لكل فيديو سابق في حقل `audience` (بإدخال جديد عبر `score` بنفس `slug`)، وحين تخالف الدرجةُ الذاتية الأداءَ يُكتب درس وتُضبط المعايرة.
    8. **عند `raise_bar`**: اختيار مرجع أعلى في `references.json` وتشديد المعايرة.
    9. **التطور الدائم**: جلسة دورية بنص `templates/evolution_prompt.md` (بحث، أعلى بند في backlog، اختبارات، تشذيب الدروس، commit، ملخص).
    10. **روتين الكرتون**: قواعد `cartoon-video-routine` (الشخصيات الخمس، 180 ث، بلا نص على الشاشة) تبقى صالحة عند طلب فيديو أطفال بالشخصيات المعتادة.

- [ ] **Step 1:** اكتب `tests/test_package.py`:
```python
def test_new_production(tmp_path):
    p = new_production(tmp_path, "nono-kite", date="2026-12-20")
    assert p.name == "2026-12-20-nono-kite" and {f.name for f in p.iterdir()} == {"research.md", "review.md", "metadata.md"}
    with pytest.raises(FileExistsError): new_production(tmp_path, "nono-kite", date="2026-12-20")

def test_export_skill_contents(tmp_path):
    names = zipfile.ZipFile(export_skill(ROOT, tmp_path/"n.skill")).namelist()
    assert "namaa/SKILL.md" in names and "namaa/studio/render.py" in names and "namaa/studio/styles/anime.js" in names
    assert not any("__pycache__" in n or "golden/ref" in n for n in names)

def test_skill_mentions_every_command():
    text = (ROOT/".claude/skills/namaa/SKILL.md").read_text()
    for cmd in ("preview", "render", "extend", "test", "frames", "deliver", "score", "level", "capabilities", "new"):
        assert f"namaa.py {cmd}" in text, cmd
```
- [ ] **Step 2:** `pytest tests/test_package.py -v` ← FAIL.
- [ ] **Step 3:** اكتب القوالب و`SKILL.md` و`package.py` والأمرين؛ حدّث `README.md` (ما هو نَماء، الإعداد، الأوامر، رابط المهارة).
- [ ] **Step 4:** `pytest tests -v` ← PASS.
- [ ] **Step 5:** commit «مهارة نَماء: دورة التعلّم الكاملة والقوالب والتغليف» و push.

---

### Task 8: الفيديو التجريبي الأول (قبول نهائي)

تشغيل الدورة كاملة كما تنص المهارة، على فيديو قصير، للتحقق من أن كل شيء يعمل معاً.

**Files:**
- Create: `productions/<date>-<slug>/{research.md,review.md,metadata.md,story.json}`، وحدة واحدة على الأقل في `studio/engine/modules/`
- Modify: `brain/*`، `CHANGELOG.md`

- [ ] **Step 1:** `python3 studio/namaa.py new <slug>`؛ النوع: كرتون أطفال 2D بالشخصيات المعتادة، 60 ثانية، 16:9.
- [ ] **Step 2:** البحث (≤ 8 مصادر) ← `research.md` فيه 5 تقنيات محددة على الأقل بمصادرها، وإدخال المرجع في `references.json`، ودروس في `knowledge.md`.
- [ ] **Step 3:** ترقية واحدة على الأقل كوحدة جديدة تسد فجوة من البحث ← `namaa.py test` ناجح ← `capabilities` محدّث ← الباقي في `backlog.md`.
- [ ] **Step 4:** القصة والمعاينة والإخراج الكامل (في الخلفية مع متابعة).
- [ ] **Step 5:** النقد: `frames`، `review.md` بالمحاور العشرة وأدلتها، جولات الإصلاح (≤ 3).
- [ ] **Step 6:** `score`، `level`، `deliver` (≤ 30MB)، `thumbnail`، `metadata.md`.
- [ ] **Step 7:** commit و push؛ تحقق: `git status` نظيف و`git log origin/main -1` يطابق المحلي.
- [ ] **Step 8:** أرسل الفيديو والصورة المصغّرة والتقرير العربي إلى المستخدم، واسأله إن كان يريد إنشاء جلسة التطوير الأسبوعية المجدولة (لا تُنشأ إلا بموافقته).
