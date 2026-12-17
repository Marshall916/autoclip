"""مشاهدة الحلقة بعد إخراجها بعين المراجِع: يدمج فكرة مهارة letmewatch (إطارات مختومة بالوقت تُقرأ دفعات من 8)
مع ما تعرفه الأداة عن القصة: كل إطار مربوط برقم اللقطة والجزء وجملة الراوي، فيُرى في دقيقة هل تطابق الصورة الكلام.

`python -m kids_studio watch <video.mp4> --episode <ep.json> -o <dir>` يكتب:
- `watch_01.jpg`… دفعات من 8 إطارات (منتصف كل لقطة + لحظات حذّر منها فحص الفيديو في `.qa.json`)، على كل إطار رقمه ووقته؛
- `watch.md`: الخط الزمني (الوقت، الجزء، ما يجب أن نراه، جملة الراوي) + اللحظات المحذَّر منها + علوّ الصوت لكل جزء
  (الأغنية أعلى بكثير من القصة؟ الختام خافت؟) لأن العين لا تسمع.
اقرأ الدفعات بالترتيب وقارن كل إطار بسطره في watch.md.
"""
from __future__ import annotations

import io
import json
import re
import subprocess
from pathlib import Path

BATCH = 8
LOUD_GAP = 4.0      # جزء يختلف علوّه عن الوسيط بأكثر من 4 LU يستحق الاستماع إليه
SR = 48000


def timeline(ep: dict) -> list[dict]:
    out, t, n = [], 0.0, 0
    for g in ep.get("segments", []):
        for sh in g.get("shots", []):
            d = float(sh["seconds"])
            lines = " / ".join(x.get("text", "") for x in sh.get("lines", []))
            out.append({"n": n, "t0": t, "t1": t + d, "segment": g.get("kind", ""), "note": sh.get("note", ""),
                        "narration": sh.get("narration", ""), "lines": lines})
            t += d
            n += 1
    return out


def flagged_times(qa: dict | None) -> list[float]:
    """اللحظات التي ذكرها فحص الفيديو في رسائله: «(عند 206.0, 207.2ث)»."""
    times = []
    for f in ((qa or {}).get("video") or {}).get("findings", []):
        m = re.search(r"عند ([\d., ]+)ث", f.get("message", ""))
        if m:
            times += [float(x) for x in re.findall(r"\d+(?:\.\d+)?", m.group(1))]
    return times


def stamp(t: float) -> str:
    return f"{int(t // 60):02d}:{t % 60:04.1f}"


def _frame(video: str, t: float, w: int):
    from PIL import Image
    p = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", str(video), "-frames:v", "1", "-vf", f"scale={w}:-2",
                        "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True, check=True)
    return Image.open(io.BytesIO(p.stdout)).convert("RGB")


def sheets(video: str, picks: list[tuple[float, str]], out: Path, vertical: bool) -> list[Path]:
    from PIL import Image, ImageDraw
    w = 270 if vertical else 480
    files = []
    for b in range(0, len(picks), BATCH):
        ims = [(_frame(video, t, w), label) for t, label in picks[b:b + BATCH]]
        fw, fh = ims[0][0].size
        S = Image.new("RGB", (fw * 4, (fh + 20) * 2), "white")
        d = ImageDraw.Draw(S)
        for k, (im, label) in enumerate(ims):
            x, y = (k % 4) * fw, (k // 4) * (fh + 20)
            S.paste(im, (x, y + 20))
            d.text((x + 4, y + 4), label, fill="red" if label.startswith("!") else "black")
        f = out / f"watch_{b // BATCH + 1:02d}.jpg"
        S.save(f, quality=86)
        files.append(f)
    return files


def loudness(video: str, tl: list[dict]) -> dict[str, float]:
    """علوّ كل جزء (LUFS) من صوت الفيديو نفسه."""
    import numpy as np
    import pyloudnorm as pyln
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(video), "-vn", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    a = np.frombuffer(raw, dtype=np.float32).reshape(-1, 2)
    meter, out = pyln.Meter(SR), {}
    segs: dict[str, list[float]] = {}
    for s in tl:
        lo, hi = segs.get(s["segment"], [s["t0"], s["t1"]])
        segs[s["segment"]] = [min(lo, s["t0"]), max(hi, s["t1"])]
    for k, (lo, hi) in segs.items():
        part = a[int(lo * SR):int(hi * SR)]
        if len(part) > SR * .5:
            v = meter.integrated_loudness(part)
            if np.isfinite(v):
                out[k] = round(float(v), 1)
    return out


def run(video: str, ep: dict, out_dir: str | Path, qa: dict | None = None) -> Path:
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    tl = timeline(ep)
    picks = [(s["t0"] + .55 * (s["t1"] - s["t0"]), f"#{s['n'] + 1} {stamp(s['t0'])} {s['segment']}") for s in tl]
    flags = flagged_times(qa)
    picks += [(t, f"! QA {stamp(t)}") for t in flags]
    picks.sort(key=lambda p: p[0])
    files = sheets(video, picks, out, ep.get("format") == "shorts")
    loud = loudness(video, tl)
    med = sorted(loud.values())[len(loud) // 2] if loud else 0
    md = [f"# مشاهدة {ep.get('id', '')} — {len(tl)} لقطة، {len(files)} دفعات من {BATCH}", "",
          "اقرأ `watch_NN.jpg` بالترتيب، وقارن كل إطار بسطره هنا: هل نرى ما تقوله الجملة؟ هل الوجوه ظاهرة؟ هل الحركة مفهومة دون صوت؟", "",
          "| # | الوقت | الجزء | ما يجب أن نراه | الراوي | كلام الشخصيات |", "|---|---|---|---|---|---|"]
    md += [f"| {s['n'] + 1} | {stamp(s['t0'])} | {s['segment']} | {s['note']} | {s['narration']} | {s['lines']} |" for s in tl]
    md += ["", "## لحظات حذّر منها فحص الفيديو", ""]
    md += [f"- {stamp(t)} (إطار «! QA» في الدفعات)" for t in flags] or ["- لا شيء"]
    md += ["", "## علوّ الصوت لكل جزء (LUFS)", ""]
    for k, v in loud.items():
        warn = f" ← يختلف {v - med:+.1f} LU عن الوسيط: استمع إليه" if abs(v - med) > LOUD_GAP else ""
        md.append(f"- {k}: {v}{warn}")
    f = out / "watch.md"
    f.write_text("\n".join(md) + "\n", encoding="utf-8")
    (out / "watch.json").write_text(json.dumps({"timeline": tl, "flags": flags, "loudness": loud,
                                                "sheets": [p.name for p in files]}, ensure_ascii=False, indent=1), encoding="utf-8")
    return f
