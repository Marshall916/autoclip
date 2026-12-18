"""تنظيف صوت الكلام بلا مكتبات GPL: مرشحات biquad (RBJ)، وضاغط بسيط، وغرفة صغيرة اصطناعية.

يحلّ محل سلسلة pedalboard (Spotify، GPL-3.0) التي كانت تُستورد كمكتبة في voice.polish،
وهو ما يخالف قاعدة TOOL_RADAR («GPL كأداة منفصلة تُستدعى من سطر الأوامر فقط»).
السلسلة نفسها بالأرقام نفسها:
  highpass 100 Hz → peak 300 Hz −2 dB (Q 1.0) → peak 3200 Hz +3 dB (Q 0.9) → high shelf 9 kHz −3 dB
  → ضاغط (−20 dB، نسبة 3، هجوم ~5 مللي ثانية بتعريف JUCE، تحرير 90) → غرفة صغيرة (wet 0.05 للراوي و0.10 للشخصيات).
يعتمد على scipy (BSD-3) وnumpy فقط. القياس مقابل pedalboard في TOOL_RADAR.md (2026-12-18).
"""
from __future__ import annotations

import math

import numpy as np
from scipy.signal import fftconvolve, sosfilt


def _rbj(kind: str, f0: float, sr: int, q: float = 0.707, gain_db: float = 0.0) -> np.ndarray:
    """معاملات مرشح biquad من كتاب الطبخ لـRobert Bristow-Johnson، على هيئة قسم sos."""
    a = 10 ** (gain_db / 40)
    w0 = 2 * math.pi * f0 / sr
    cw, sw = math.cos(w0), math.sin(w0)
    alpha = sw / (2 * q)
    if kind == "highpass":
        b0, b1, b2 = (1 + cw) / 2, -(1 + cw), (1 + cw) / 2
        a0, a1, a2 = 1 + alpha, -2 * cw, 1 - alpha
    elif kind == "peak":
        b0, b1, b2 = 1 + alpha * a, -2 * cw, 1 - alpha * a
        a0, a1, a2 = 1 + alpha / a, -2 * cw, 1 - alpha / a
    elif kind == "highshelf":
        s = 2 * math.sqrt(a) * alpha
        b0 = a * ((a + 1) + (a - 1) * cw + s)
        b1 = -2 * a * ((a - 1) + (a + 1) * cw)
        b2 = a * ((a + 1) + (a - 1) * cw - s)
        a0 = (a + 1) - (a - 1) * cw + s
        a1 = 2 * ((a - 1) - (a + 1) * cw)
        a2 = (a + 1) - (a - 1) * cw - s
    else:
        raise ValueError(kind)
    return np.array([[b0 / a0, b1 / a0, b2 / a0, 1.0, a1 / a0, a2 / a0]])


def equalize(sig: np.ndarray, sr: int) -> np.ndarray:
    sos = np.vstack([
        _rbj("highpass", 100, sr),
        _rbj("peak", 300, sr, q=1.0, gain_db=-2.0),      # أقل «علبية»
        _rbj("peak", 3200, sr, q=0.9, gain_db=3.0),      # وضوح الحروف
        _rbj("highshelf", 9000, sr, gain_db=-3.0),       # أقل صفيراً بعد رفع الطبقة
    ])
    return sosfilt(sos, sig)


def compress(sig: np.ndarray, sr: int, threshold_db: float = -20, ratio: float = 3,
             attack_ms: float = 1, release_ms: float = 90) -> np.ndarray:
    """ضاغط ذروة بسيط: متتبّع غلاف بهجوم وتحرير مختلفين، ثم خفض ما فوق العتبة بالنسبة.
    الهجوم 1 مللي ثانية هنا يكافئ «5 مللي ثانية» في تعريف JUCE الذي كانت pedalboard تستعمله
    (قياس 2026-12-18: عامل الذروة 7.00 مقابل 6.98، وارتباط 0.991 على الجملة نفسها)."""
    if not len(sig):
        return sig
    att = math.exp(-1.0 / (sr * attack_ms / 1000))
    rel = math.exp(-1.0 / (sr * release_ms / 1000))
    x = np.abs(sig)
    env = np.empty_like(x)
    e = 0.0
    # حلقة بايثون: نحو 0.1 ثانية لكل 5 ثوانٍ من الكلام؛ كافية لأسطر الحوار القصيرة.
    for i, v in enumerate(x.tolist()):
        e = att * e + (1 - att) * v if v > e else rel * e + (1 - rel) * v
        env[i] = e
    env_db = 20 * np.log10(np.maximum(env, 1e-9))
    over = np.maximum(0.0, env_db - threshold_db)
    gain_db = -over * (1 - 1 / ratio)
    return sig * (10 ** (gain_db / 20))


def _room_ir(sr: int, room_size: float = 0.18, damping: float = 0.6, width: float = 0.6) -> np.ndarray:
    """استجابة نبضية لغرفة صغيرة: انعكاسات مبكرة متفرقة ثم ذيل ضجيج متناقص، بذرة ثابتة فتتكرر النتيجة."""
    rng = np.random.default_rng(7)
    rt60 = 0.15 + 0.9 * room_size                        # نحو 0.31 ثانية لغرفة 0.18
    n = int(rt60 * 1.2 * sr)
    t = np.arange(n) / sr
    tail = rng.standard_normal(n) * np.exp(-6.91 * t / rt60)
    # التخميد: مرشح تمرير منخفض بسيط على الذيل، أقوى كلما زاد damping
    k = int(1 + damping * 6)
    tail = np.convolve(tail, np.ones(k) / k, mode="same")
    ir = np.zeros(n)
    for d_ms, g in ((11, .55), (17, .4 * width), (23, .35), (31, .25 * width), (43, .2)):
        d = int(d_ms * sr / 1000)
        if d < n:
            ir[d] += g
    ir += 0.25 * tail
    ir[0] = 0.0
    return ir / (np.abs(ir).sum() or 1.0) * 3.0


def reverb(sig: np.ndarray, sr: int, wet: float, dry: float = 2.0, **room) -> np.ndarray:
    """dry الافتراضي 2.0 لأن Freeverb (الذي كانت pedalboard تغلّفه) يضرب الجاف في 2 والمبلّل في 3
    (scaledry/scalewet)؛ بهذا تبقى نسبة الغرفة إلى الصوت ومستوى الخرج كما كانا."""
    if not len(sig) or wet <= 0:
        return sig * dry
    ir = _room_ir(sr, **room)                           # معياره يتضمن ×3 (scalewet)
    tail = fftconvolve(sig, ir)[: len(sig)]
    return dry * sig + wet * tail


def polish(sig: np.ndarray, sr: int, who: str) -> np.ndarray:
    """السلسلة الكاملة لسطر كلام واحد (أحادي القناة، float)."""
    wet = 0.10 if who != "narrator" else 0.05
    out = equalize(np.asarray(sig, dtype=np.float64), sr)
    out = compress(out, sr)
    return reverb(out, sr, wet=wet, room_size=0.18, damping=0.6, width=0.6)
