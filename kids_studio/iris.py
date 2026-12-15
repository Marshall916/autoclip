"""فحص خطر الصرع الضوئي بأداة IRIS من EA (BSD-3، https://github.com/electronicarts/IRIS).

IRIS يحلل كل إطار: ومضات السطوع، ومضات الأحمر المشبع، والأنماط المتكررة (خطوط متباينة)،
بمعايير WCAG 2.3.1 (أكثر من 3 ومضات في الثانية = فشل، 2–3 ومضات لخمس ثوانٍ = فشل ممتد).
هو أدق من فحص السطوع المتوسط في media_qa، ويُبنى من المصدر مرة واحدة (`kids_studio install-iris`).
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import tempfile
from dataclasses import dataclass, field
from pathlib import Path

from .voice import CACHE

REPO = "https://github.com/electronicarts/IRIS.git"
COMMIT = "6b901dee2a3c9f1f22f2ac3848154e9dc8853f48"
SRC = CACHE / "IRIS"
APT = ["libopencv-dev", "nlohmann-json3-dev", "libspdlog-dev", "libgif-dev", "libavformat-dev", "libavcodec-dev",
       "libswscale-dev", "libavutil-dev", "cmake", "ninja-build"]
HERE = Path(__file__).parent


def binary() -> Path | None:
    for p in (os.environ.get("KIDS_STUDIO_IRIS"), SRC / "build" / "example" / "IrisApp"):
        if p and Path(p).is_file():
            return Path(p)
    return None


def install(log=print) -> Path:
    """ينزّل IRIS عند نسخة مثبّتة ويبنيه (يحتاج حزم APT أعلاه ومترجم C++)."""
    if binary():
        return binary()
    CACHE.mkdir(parents=True, exist_ok=True)
    if not (SRC / "CMakeLists.txt").is_file():
        log("تنزيل IRIS…")
        subprocess.run(["git", "clone", "-q", REPO, str(SRC)], check=True)
    subprocess.run(["git", "-C", str(SRC), "checkout", "-q", COMMIT], check=True)
    log("بناء IRIS (دقيقتان تقريباً)…")
    # vcpkg يوفّر FindFFMPEG عادة؛ نستعمل بديلاً صغيراً يعتمد pkg-config ومكتبات النظام
    subprocess.run(["cmake", "-S", str(SRC), "-B", str(SRC / "build"), "-G", "Ninja", "-DCMAKE_BUILD_TYPE=Release",
                    "-DBUILD_EXAMPLE_APP=ON", f"-DCMAKE_MODULE_PATH={HERE / 'third_party' / 'iris'}"],
                   check=True, capture_output=True)
    subprocess.run(["cmake", "--build", str(SRC / "build"), "-j", str(os.cpu_count() or 2)], check=True, capture_output=True)
    b = binary()
    if not b:
        raise RuntimeError("فشل بناء IRIS")
    log(f"جاهز: {b}")
    return b


@dataclass
class Result:
    ok: bool
    summary: dict = field(default_factory=dict)
    problems: list[str] = field(default_factory=list)


def analyse(video: str | Path) -> Result | None:
    """يشغّل IRIS على الفيديو. يعيد None إن لم يكن مبنياً."""
    b = binary()
    if not b:
        return None
    video = Path(video).resolve()
    with tempfile.TemporaryDirectory() as tmp:
        shutil.copy(b.parent / "appsettings.json", tmp)   # IRIS يقرأ إعداداته من مجلد التشغيل
        p = subprocess.run([str(b), "-v", str(video), "-j", "1"], cwd=tmp, capture_output=True, text=True)
        res = Path(tmp) / "Results" / video.name / "result.json"
        if p.returncode != 0 or not res.is_file():
            raise RuntimeError("فشل تشغيل IRIS: " + (p.stdout + p.stderr)[-400:])
        d = json.loads(res.read_text())
    lum, red = d.get("TotalLuminanceIncidents", {}), d.get("TotalRedIncidents", {})
    summary = {"overall": d.get("OverallResult"), "frames": d.get("TotalFrame"),
               "luminance_failed": lum.get("TotalFailedFrames", 0), "red_failed": red.get("TotalFailedFrames", 0),
               "pattern_failed": d.get("PatternFailFrames", 0),
               "warnings": lum.get("PassWithWarningFrames", 0) + red.get("PassWithWarningFrames", 0)}
    problems = []
    for name, n in (("ومضات سطوع", summary["luminance_failed"]), ("ومضات حمراء", summary["red_failed"]),
                    ("أنماط متكررة", summary["pattern_failed"])):
        if n:
            problems.append(f"{name}: {n} إطاراً فاشلاً")
    return Result(ok=str(summary["overall"]).lower().startswith("pass") and not problems, summary=summary, problems=problems)
