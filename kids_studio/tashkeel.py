"""تشكيل النص العربي آلياً قبل قراءته بصوت Piper.

نقل إلى Python لمنطق libtashkeel (MIT، github.com/mush42/libtashkeel، commit 9b91c2d):
النموذج model.onnx وجداول الرموز منسوخة كما هي في third_party/libtashkeel مع رخصتها.
التشكيل الذي كتبه المؤلف يُمرَّر للنموذج «تلميحاً» فيبقى كما هو، ويكمل النموذج الباقي.

لماذا: Piper يقرأ العربية عبر espeak، والنص غير المشكول يُنطق بتخمين (الحركات والتنوين وأواخر الكلمات).

المحرّك الأول (جولة الأدوات ١): text2tashkeel (Apache-2.0، github.com/TigreGotico/text2tashkeel، حزمة PyPI)
بنموذج rawi-ensemble المضمَّن في الحزمة (يعمل دون شبكة): خطؤه ~2% مقابل ~7% لـlibtashkeel، وأدقّ في أواخر الكلمات.
لكنه يمسح تشكيل المؤلف وقد يغيّر الهمزات، فنحميه بثلاث قواعد (merge):
  ١. حركة كتبها المؤلف على حرف تبقى كما هي؛ والنموذج يكمل ما سواها.
  ٢. كلمة غيّر النموذج حروفها (همزة مثلاً) تؤخذ من libtashkeel.
  ٣. أسماء الشخصيات وكلمات «ماما/بابا» لها نطق ثابت من القاموس، والتعجّب الممدود (واااو) يبقى بلا تشكيل.
  ٤. (درس ep006) كلمات أخطأ فيها المحرّكان معاً على نص جديد (غضِب، عانَق، هتَف...) في قاموس STEMS:
     تُعامل كأنها تشكيل المؤلف لجذع الكلمة، ويُكمل النموذج ما تُرك بلا حركة (آخر الكلمة غالباً).
  ٥. uncertain(): كلمات يختلف فيها المحرّكان على حركات الجذع، أو كلمات ملتبسة (عَلَم/عِلْم)، ليشكّلها المؤلف
     قبل الإخراج. يعرضها الأمر check.
  ٦. (جولة الأدوات ٤) محرّك ثالث CATT (Apache-2.0) يصوّت على حركات الجذع: إن اتفق مع libtashkeel ضد rawi
     أُخذت قراءتهما (vote)، وuncertain() لا يعرض إلا ما اختلف فيه الثلاثة. القياس على ١٩٧ كلمة صعبة من حلقاتنا
     دون القاموس: ٥٦% ← ٦٣% صحيحة، والكلمات المعروضة للمراجعة ٢٠٠ ← ٤٥.
إن لم تُثبَّت الحزمة يعمل libtashkeel وحده كما كان، وإن غاب CATT يعمل المحرّكان كما كانا.
"""
from __future__ import annotations

import json
import re
from functools import lru_cache
from pathlib import Path

import numpy as np

DATA = Path(__file__).resolve().parent / "third_party" / "libtashkeel"
DIACRITICS = {chr(c) for c in (1618, 1617, 1614, 1615, 1616, 1611, 1612, 1613)}
NUMERALS = set("0123456789٠١٢٣٤٥٦٧٨٩")
NORMALIZED = {"َّ": "َّ", "ًّ": "ًّ", "ُّ": "ُّ", "ٌّ": "ٌّ", "ِّ": "ِّ", "ٍّ": "ٍّ"}


@lru_cache(maxsize=1)
def _model():
    import onnxruntime as ort
    load = lambda n: json.loads((DATA / n).read_text(encoding="utf-8"))
    inp, hint, tgt = load("input_id_map.json"), load("hint_id_map.json"), load("target_id_map.json")
    opts = ort.SessionOptions()
    opts.log_severity_level = 3
    sess = ort.InferenceSession(str(DATA / "model.onnx"), opts, providers=["CPUExecutionProvider"])
    return sess, inp, hint, {v: k for k, v in tgt.items()}


def available() -> bool:
    try:
        import onnxruntime  # noqa: F401
    except ImportError:
        return False
    return (DATA / "model.onnx").is_file()


def _split(text: str, hint_map: dict) -> tuple[str, list[str]]:
    """الحروف بلا حركات، والحركة المكتوبة بعد كل حرف (تلميح)."""
    text = text.lstrip("".join(DIACRITICS))
    chars, diacs, pending = [], [], ""
    for c in text + " ":
        if c in DIACRITICS:
            pending += c
        else:
            chars.append(c)
            diacs.append(pending)
            pending = ""
    chars.pop()
    diacs.pop(0)
    def fit(d: str) -> str:
        if d in hint_map:
            return d
        if d[::-1] in hint_map:   # الشدة قبل الحركة أو بعدها: الترتيب لا يغيّر النطق
            return d[::-1]
        d = NORMALIZED.get(d, "")
        return d if d in hint_map else ""
    diacs = [fit(d) for d in diacs]
    return "".join(chars), diacs


def tashkeel(text: str) -> str:
    """يعيد النص مشكولاً بأفضل محرّك متاح، مع حفظ تشكيل المؤلف."""
    text = _DUP.sub(r"\1", text)          # حركة مكررة من المؤلف (أبنيََ) تُقرأ مرة واحدة
    lib = libtashkeel(text)
    rawi = _rawi()
    if rawi is None or not text.strip():
        return lib
    bare = _strip(text.strip())
    model, catt = rawi(bare), _catt()
    if catt is not None:
        model = vote(model, libtashkeel(bare), catt(bare))
    return merge(text, model, lib)


_PUNCT = "!؟?.,،:؛…\"«»()"
_AR = re.compile("[\u0621-\u064a]")


def vote(model: str, fallback: str, catt: str) -> str:
    """(جولة الأدوات ٤) المحرّك الثالث CATT يحسم الخلاف على حركات الجذع بالأغلبية.
    إن وافق rawi أحدَ المحرّكين يبقى كما هو؛ وإن انفرد بقراءة يؤخذ جذع CATT ويبقى آخر الكلمة (الإعراب) من rawi
    لأنه أدق فيه. لا نغيّر إلا إذا اتفق CATT وlibtashkeel معاً (أغلبية حقيقية). CATT يحذف الترقيم والأرقام واللاتيني، فنطابق كلماته مع كلمات النص العربية بالترتيب."""
    mw, fw, cw = _WORD.findall(model), _WORD.findall(fallback), _WORD.findall(catt)
    ar = [k for k, w in enumerate(mw) if _AR.search(w)]
    if len(mw) != len(fw) or len(ar) != len(cw):
        return model
    out = list(mw)
    for k, c in zip(ar, cw):
        a = mw[k]
        core = a.strip(_PUNCT)
        la, lc = _letters(core), _letters(c)
        if len(la) < 2 or [x for x, _ in la] != [x for x, _ in lc]:
            continue
        sa, sc = _stem_vowels(a), _stem_vowels(c)
        if sa == sc or sc != _stem_vowels(fw[k]):       # أغلبية حقيقية فقط: CATT وlibtashkeel معاً ضد rawi
            continue
        # CATT يحذف الشدة من مدخله أحياناً (لوّحت): الشدة التي وضعها rawi تبقى
        stem = [x + (y if SHADDA in y or SHADDA not in ya else y + SHADDA) for (x, y), (_, ya) in zip(lc[:-1], la[:-1])]
        out[k] = a.replace(core, "".join(stem) + "".join(x + y for x, y in la[-1:]), 1)
    return " ".join(out)


# نطق ثابت لأسماء الشخصيات وكلمات العائلة (بلا حركة إعراب في آخر الاسم: وقف طبيعي في حكايات الصغار)
LEXICON = {"نونو": "نُونُو", "مشمش": "مِشْمِش", "دبدوب": "دَبْدُوب", "لمعة": "لَمْعَة", "نجمة": "نَجْمَة",
           "ماما": "مَامَا", "بابا": "بَابَا"}
# جذوع بنطق ثابت في حكاياتنا (درس ep006). حرف بلا حركة هنا يأخذ حركته من النموذج (حركة الإعراب في الآخر).
# الفعل الماضي مبني فيُكتب كاملاً. لا تضف كلمة لها قراءتان شائعتان: تلك مكانها HOMOGRAPHS.
STEMS = {"غضب": "غَضِبَ", "عانق": "عَانَقَ", "هتف": "هَتَفَ", "وضعت": "وَضَعَتْ", "فكرت": "فَكَّرَتْ",
         "فكر": "فَكَّرَ", "نحزن": "نَحْزَن", "تحزن": "تَحْزَن", "أبني": "أَبْنِي", "الموج": "الْمَوْج",
         "موجة": "مَوْجَة", "عانقت": "عَانَقَتْ", "غضبت": "غَضِبَتْ", "هتفت": "هَتَفَتْ", "ضحك": "ضَحِكَ",
         "ضحكت": "ضَحِكَتْ", "فرح": "فَرِحَ", "فرحت": "فَرِحَتْ", "حزن": "حَزِنَ", "حزنت": "حَزِنَتْ",
         # من ep007: أفعال الصبر والنمو والحركة التي أخطأ فيها النموذج (تَكَبَّرَ، رَكِضَتْ، سَأَصْبَرُ، إِذِنْ)
         "تكبر": "تَكْبُر", "يكبر": "يَكْبُر", "تكبرين": "تَكْبُرِينَ", "يحدث": "يَحْدُث", "ركض": "رَكَضَ",
         "ركضت": "رَكَضَتْ", "أصبر": "أَصْبِر", "سأصبر": "سَأَصْبِر", "نصبر": "نَصْبِر", "اصبروا": "اصْبِرُوا",
         "اصبري": "اصْبِرِي", "بذرة": "بَذْرَة", "بذرتي": "بَذْرَتِي", "مطر": "مَطَر", "المطر": "الْمَطَر",
         "يفسد": "يُفْسِد", "برعم": "بُرْعُم", "البرعم": "الْبُرْعُم", "وردية": "وَرْدِيَّة", "تفتحت": "تَفَتَّحَتْ",
          "إذن": "إِذَنْ", "أرى": "أَرَى", "جلست": "جَلَسَتْ", "انتظرت": "انْتَظَرَتْ",
         # من ep008: الليل والفانوس والشجاعة (لَعْبَ، تُخَفْ، فَانُوسِيٌّ، قَلَّقْتُ، صَدِّيق، شَجَاع، تُصْبِّحُونَ)
         "لعب": "لَعِبَ", "تخف": "تَخَفْ", "نور": "نُور", "فانوس": "فَانُوس", "فانوسي": "فَانُوسِيْ", "زفير": "زَفِير", "شهيق": "شَهِيق",
         "يضيء": "يُضِيء", "نجوم": "نُجُوم", "فوقنا": "فَوْقَنَا", "انطفأ": "انْطَفَأَ", "قلقت": "قَلِقَتْ",
         "سألت": "سَأَلَتْ", "صديق": "صَدِيق", "تنفس": "تَنَفَّسَ", "نتنفس": "نَتَنَفَّس", "نمسك": "نُمْسِك",
         "شجاع": "شُجَاع", "اتبعوني": "اتْبَعُونِي", "تصبحون": "تُصْبِحُونَ", "ودع": "وَدَّعَ", "خائف": "خَائِف",
         "زهرة": "زَهْرَة",   # CATT وlibtashkeel معاً يقرآنها زُهْرَة
         # أدوات بنطق واحد يخطئ فيها النموذج أحياناً (لَنَّ، مَأْذَا)
         "لن": "لَنْ", "لم": "لَمْ", "هيا": "هَيَّا", "ماذا": "مَاذَا", "قال": "قَالَ", "قالت": "قَالَتْ"}
# كلمات لها قراءتان شائعتان لا يفصل بينهما إلا المعنى: يشكّلها المؤلف دائماً
HOMOGRAPHS = {"علم": "عَلَم (راية) أم عِلْم (معرفة)", "العلم": "الْعَلَم (الراية) أم الْعِلْم",
              "ملك": "مَلِك أم مَلَك أم مُلْك", "حب": "حَبّ (بذور) أم حُبّ"}
SHADDA, SUKUN, TANWEEN = "\u0651", "\u0652", {"\u064b", "\u064c", "\u064d"}
PREFIXES = ("و", "ف", "ب", "ل", "وب", "ول", "فل")
_WORD = re.compile(r"\S+")
_DUP = re.compile("([\u064b-\u0652])\\1+")


def _strip(t: str) -> str:
    return "".join(c for c in t if c not in DIACRITICS)


def _letters(word: str) -> list[tuple[str, str]]:
    """[(الحرف، حركاته)] بالترتيب."""
    out: list[list[str]] = []
    for c in word:
        if c in DIACRITICS and out:
            out[-1][1] += c
        elif c not in DIACRITICS:
            out.append([c, ""])
    return [(a, b) for a, b in out]


_HEAD = {"و": "وَ", "ف": "فَ", "ب": "بِ", "ل": "لِ", "وب": "وَبِ", "ول": "وَلِ", "فل": "فَلِ"}


def _lexicon(base: str, table: dict = LEXICON) -> str | None:
    for pre in ("",) + PREFIXES:
        if base.startswith(pre) and base[len(pre):] in table:
            return _HEAD.get(pre, "") + table[base[len(pre):]]
    return None


def merge(src: str, model: str, fallback: str) -> str:
    """يدمج تشكيل النموذج في نص المؤلف كلمةً كلمة (انظر قواعد أعلى الملف)."""
    sw, mw, fw = _WORD.findall(src), _WORD.findall(model), _WORD.findall(fallback)
    if not (len(sw) == len(mw) == len(fw)):
        return fallback
    out = []
    nxt = lambda k, ws: _strip(ws[k + 1]) if k + 1 < len(ws) else ""
    for w_src, w_mod, w_fb in zip(sw, mw, fw):
        base = _strip(w_src)
        core = base.strip("!؟?.,،:؛…\"«»()")
        lex = _lexicon(core)
        if lex is not None:
            out.append(base.replace(core, lex, 1))
            continue
        if any(core.count(c * 3) for c in set(core)):     # تعجّب ممدود: واااو، هييي
            out.append(base)
            continue
        stem = _lexicon(core, STEMS)
        if stem is not None:          # حرفاً حرفاً: حركة المؤلف، ثم القاموس، ثم النموذج
            sl = _letters(base.replace(core, stem, 1))
            w_src = "".join(a + (d or e) for (a, d), (_, e) in zip(_letters(w_src), sl))
        ls, lm, lf = _letters(w_src), _letters(w_mod), _letters(w_fb)
        if [a for a, _ in ls] != [a for a, _ in lm]:      # غيّر النموذج الحروف نفسها (همزة): خذ البديل
            if stem is None or [a for a, _ in lf] != [a for a, _ in ls]:
                out.append(w_src if stem is not None else w_fb)
                continue
            lm = lf                                       # جذع القاموس يُكمَّل من البديل
        pre = core[:1] if core[:1] in "وف" and core[1:] in ("عن", "من") else ""
        if core[len(pre):] in ("عن", "من") and nxt(len(out), sw).startswith("ال"):   # التقاء الساكنين: عَنِ الموج
            out.append(base.replace(core, _HEAD.get(pre, "") + ("عَنِ" if core.endswith("عن") else "مِنَ"), 1))
            continue
        same_fb = [a for a, _ in lf] == [a for a, _ in ls]
        marks = []
        for k, ((_, d_src), (_, d_mod)) in enumerate(zip(ls, lm)):
            d = d_src or d_mod
            # rawi يُسقط الشدة أحياناً (تفّاحة، عاليًّا): نأخذها من libtashkeel ما لم يكن الحرف ساكناً عند rawi (تدحْرج)
            if not d_src and same_fb and SHADDA in lf[k][1] and SHADDA not in d and SUKUN not in d and d:
                d = SHADDA + d
            marks.append(d)
        # تنوين الفتح يُكتب على الحرف أو على الألف بعده، لا الاثنين (معًاً): نُبقي موضع المؤلف
        tan = [k for k, d in enumerate(marks) if TANWEEN & set(d)]
        if len(tan) > 1:
            keep = [k for k in tan if TANWEEN & set(ls[k][1])] or tan[-1:]
            for k in tan:
                if k not in keep:
                    marks[k] = "".join(c for c in marks[k] if c not in TANWEEN)
        out.append("".join(a + d for (a, _), d in zip(ls, marks)))
    i = 0
    def put(m):
        nonlocal i
        i += 1
        return out[i - 1]
    return _WORD.sub(put, src.strip())


def _stem_vowels(word: str) -> list[frozenset]:
    """الحركات القصيرة على حروف الجذع: بلا الحرف الأخير (الإعراب)، وبلا حروف المد والسكون والتنوين،
    فهذه يختلف فيها libtashkeel كثيراً دون أن يتغير النطق."""
    L = _letters(word.strip("!؟?.,،:؛…\"«»()"))[:-1]
    return [frozenset(d) - {SUKUN} - TANWEEN for a, d in L if a not in "اىآوي" or (set(d) - {SUKUN})]


def disagreements(src: str, model: str, fallback: str) -> list[str]:
    """كلمات النص التي لم يشكّلها المؤلف ولا القاموس، واختلف المحرّكان على حركات جذعها، أو كانت ملتبسة."""
    sw, mw, fw = _WORD.findall(src), _WORD.findall(model), _WORD.findall(fallback)
    if not (len(sw) == len(mw) == len(fw)):
        return []
    out = []
    for w_src, w_mod, w_fb in zip(sw, mw, fw):
        core = _strip(w_src).strip("!؟?.,،:؛…\"«»()")
        if not core or core in out or any(d for _, d in _letters(w_src)):
            continue
        if _lexicon(core) is not None or _lexicon(core, STEMS) is not None:
            continue
        bare = next((core[len(p):] for p in ("",) + PREFIXES if core.startswith(p) and core[len(p):] in HOMOGRAPHS), None)
        same = [a for a, _ in _letters(w_mod)] == [a for a, _ in _letters(w_fb)]
        if bare is not None or (same and _stem_vowels(w_mod) != _stem_vowels(w_fb)):
            out.append(core)
    return out


def uncertain(text: str) -> list[str]:
    """كلمات يُستحسن أن يشكّلها المؤلف بنفسه قبل الإخراج (فارغة إن لم يتوفر المحرّكان)."""
    rawi = _rawi()
    if rawi is None or not available() or not text.strip():
        return []
    bare = _strip(text.strip())
    model, lib = rawi(bare), libtashkeel(text)
    words = disagreements(text, model, lib)
    catt = _catt()
    if catt is None or not words:
        return words
    # بثلاثة محرّكات: كلمة وافق فيها CATT أحدَهما حسمتها الأغلبية (vote)؛ تبقى التي اختلف فيها الثلاثة
    cw = {w.strip(_PUNCT): w for w in _WORD.findall(catt(bare))}
    mw = {_strip(w).strip(_PUNCT): w for w in _WORD.findall(model)}
    fw = {_strip(w).strip(_PUNCT): w for w in _WORD.findall(lib)}
    keep = []
    for w in words:
        c, m, f = next((v for k, v in cw.items() if _strip(k) == w), None), mw.get(w), fw.get(w)
        if c is None or m is None or f is None or _stem_vowels(c) not in (_stem_vowels(m), _stem_vowels(f)) or w in HOMOGRAPHS:
            keep.append(w)
    return keep


CATT_RELEASE = "https://github.com/abjadai/catt/releases/download/v2/ed_model_onnx.zip"


def install_catt() -> Path:
    """يجلب نموذج CATT (encoder-decoder، ~86MB) من إصدارات GitHub إلى مجلد الحزمة مرة واحدة.
    الحزمة نفسها: pip install --no-deps catt-tashkeel (تطلب onnxruntime-gpu؛ يكفينا onnxruntime المثبت)."""
    import io
    import urllib.request
    import zipfile
    import catt_tashkeel
    d = Path(catt_tashkeel.__file__).resolve().parent / "onnx_models" / "ed_model"
    if not (d / "encoder.onnx").exists():
        d.mkdir(parents=True, exist_ok=True)
        with urllib.request.urlopen(CATT_RELEASE) as r:
            zipfile.ZipFile(io.BytesIO(r.read())).extractall(d)
    _catt.cache_clear()
    return d


@lru_cache(maxsize=1)
def _catt():
    """CATT (Apache-2.0، github.com/abjadai/catt، حزمة catt-tashkeel) بنموذج encoder-decoder.
    يعمل دون شبكة إن كانت ملفات onnx في مجلد الحزمة (يجلبها install_catt() من إصدارات GitHub)؛ وإلا None."""
    try:
        import contextlib
        import io
        import catt_tashkeel
        d = Path(catt_tashkeel.__file__).resolve().parent / "onnx_models" / "ed_model"
        if not ((d / "encoder.onnx").exists() and (d / "decoder.onnx").exists()):
            return None
        with contextlib.redirect_stdout(io.StringIO()):
            m = catt_tashkeel.CATTEncoderDecoder()
            m.do_tashkeel("سلام", verbose=False)
        return lru_cache(maxsize=4096)(lambda s: m.do_tashkeel(s, verbose=False))
    except Exception:
        return None


@lru_cache(maxsize=1)
def _rawi():
    try:
        from text2tashkeel import Diacritizer
        d = Diacritizer("rawi-ensemble")
        d.diacritize("سلام")
        return d.diacritize
    except Exception:          # الحزمة غير مثبتة أو النموذج لا يعمل: libtashkeel وحده
        return None


def engine() -> str:
    if not _rawi():
        return "libtashkeel"
    return "text2tashkeel+libtashkeel" + ("+catt" if _catt() else "")


def libtashkeel(text: str) -> str:
    """يعيد النص مشكولاً بـlibtashkeel. ما لا يعرفه النموذج (لاتيني، رموز) يبقى كما هو."""
    text = text.strip()
    if not text:
        return text
    sess, inp, hint, tgt = _model()
    valid, removed = [], set()
    for c in text:
        if c in inp or c in DIACRITICS:
            valid.append(c)
        elif c in NUMERALS:
            valid.append("#")
        else:
            removed.add(c)
    chars, diacs = _split("".join(valid), hint)
    if not chars:
        return text
    ids = np.array([[inp[c] for c in chars]], dtype=np.int64)
    hints = np.array([[hint[d] for d in diacs]], dtype=np.int64)
    pred, _ = sess.run(None, {"char_inputs": ids, "diac_inputs": hints,
                              "input_lengths": np.array([ids.shape[1]], dtype=np.int64)})
    out_diacs = iter(tgt[int(i)] for i in pred[0] if int(i) != inp["_"])
    out = []
    for c in text:
        if c in DIACRITICS:
            continue
        out.append(c)
        if c not in removed:
            out.append(next(out_diacs, ""))
    return "".join(out)
