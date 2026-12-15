"""تشغيل محرك cartoon-studio (make.py) لمعاينة أو إخراج قصة المخرج.

المحرك المطوّر مضمّن في kids_studio/engine (منسوخ من cartoon-studio ومطوّر في المرحلة 2).
يمكن تجاوزه بمتغير البيئة KIDS_STUDIO_ENGINE (مجلد فيه make.py).
يحتاج: python مع numpy وplaywright (Chromium)، وffmpeg.
"""
from __future__ import annotations

import glob
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

_SEARCH = (
    "~/.claude/plugins/synced/*/cartoon-studio/skills/cartoon-studio/scripts",
    "~/.claude/plugins/*/cartoon-studio/skills/cartoon-studio/scripts",
    "~/.claude/skills/cartoon-studio/scripts",
)


def engine_dir() -> Path:
    env = os.environ.get("KIDS_STUDIO_ENGINE")
    if env and (Path(env) / "make.py").exists():
        return Path(env)
    bundled = Path(__file__).parent / "engine"
    if (bundled / "make.py").exists():
        return bundled
    for pat in _SEARCH:
        for d in sorted(glob.glob(os.path.expanduser(pat))):
            if (Path(d) / "make.py").exists():
                return Path(d)
    raise FileNotFoundError("لم أجد محرك cartoon-studio. اضبط KIDS_STUDIO_ENGINE على مجلد scripts فيه make.py")


def _env() -> dict:
    env = dict(os.environ)
    if "PLAYWRIGHT_BROWSERS_PATH" not in env and Path("/opt/pw-browsers").exists():
        env["PLAYWRIGHT_BROWSERS_PATH"] = "/opt/pw-browsers"
    return env


def remix(story: dict, video: str | Path, out: str | Path) -> Path:
    """يعيد بناء الصوت (موسيقى + راوٍ + مؤثرات) ويضعه على صورة فيديو موجود دون إعادة رسمه."""
    out = Path(out)
    with tempfile.TemporaryDirectory() as tmp:
        wav = Path(tmp) / "a.wav"
        _run_make(story, wav, preview=False, extra=["--audio-only"])
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(video), "-i", str(wav), "-map", "0:v", "-map", "1:a",
                        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(out)], check=True)
    return out


def _run_make(story: dict, out: Path, preview: bool, extra: list[str] | None = None) -> None:
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as f:
        json.dump(story, f, ensure_ascii=False)
        story_path = f.name
    try:
        args = [sys.executable, str(engine_dir() / "make.py"), story_path, str(out)] + (["--preview"] if preview else []) + (extra or [])
        subprocess.run(args, check=True, env=_env())
    finally:
        os.unlink(story_path)


def preview(story: dict, out_dir: str | Path, sheet: bool = True) -> Path:
    """صورة من كل مشهد + لوحة مصغرات واحدة (contact sheet)."""
    out_dir = Path(out_dir)
    _run_make(story, out_dir, preview=True)
    if not sheet:
        return out_dir
    n = len(story["scenes"])
    cols = 8
    rows = (n + cols - 1) // cols
    sheet_path = out_dir / "sheet.jpg"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-pattern_type", "glob", "-i", str(out_dir / "scene*.jpg"),
                    "-vf", f"scale=320:-1,tile={cols}x{rows}:padding=6:color=white", "-frames:v", "1", "-q:v", "4",
                    str(sheet_path)], check=True)
    return sheet_path


def render(story: dict, out: str | Path) -> Path:
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    _run_make(story, out, preview=False)
    return out
