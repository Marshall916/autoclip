import copy
import json
import shutil
import subprocess
from pathlib import Path

import pytest

from kids_studio import bible, director, media_qa, script_qa, writer
from kids_studio import template as T
from kids_studio.episode import count_phrase, count_word, load, normalize, total_seconds

EP = Path(__file__).resolve().parents[1] / "episodes" / "ep003.json"


@pytest.fixture
def ep():
    return load(EP)


def codes(report, level="fail"):
    return {f.code for f in report.findings if f.level == level}


# ---------- القالب والنص

def test_template_is_five_minutes():
    assert sum(s.seconds for s in T.EPISODE_5MIN) == 300
    assert [s.kind for s in T.EPISODE_5MIN][0] == "hook"


def test_arabic_normalization_and_counting():
    assert normalize("دَوْرُكَ، نلعبُ معاً!") == "دورك نلعب معا"
    assert normalize("أإآ ى ة") == "ااا ي ه"
    text = "دَوْري ودَوْرُكَ والدور بالدور دورك"
    assert count_word(text, "دَوْر") == 5
    assert count_word("يدور حولها", "دَوْر") == 0
    assert count_phrase("دَوْري ودَوْرُكَ، نلعبُ معاً ثم دوري ودورك نلعب معا", "دوري ودورك نلعب معاً") == 2


# ---------- فحص السيناريو

def test_sample_episode_passes(ep):
    r = script_qa.check(ep)
    assert r.ok, r.text()
    assert r.metrics["total_seconds"] == 300
    assert 5 <= r.metrics["mean_shot"] <= 7
    assert r.metrics["hook_repeats"] >= T.MIN_HOOK_REPEATS
    assert r.metrics["asks_with_pause"] >= T.MIN_ASKS


def test_duration_and_segment_errors(ep):
    ep["segments"][2]["shots"][0]["seconds"] += 6
    r = script_qa.check(ep)
    assert {"duration", "segment_time"} <= codes(r)


def test_short_shot_rejected(ep):
    shots = ep["segments"][2]["shots"]
    shots[0]["seconds"], shots[1]["seconds"] = 3, 9
    assert "short_shot" in codes(script_qa.check(ep))


def test_missing_asks_and_hook(ep):
    for seg in ep["segments"]:
        for shot in seg["shots"]:
            for line in shot["lines"]:
                if line.get("kind") == "ask":
                    line["kind"] = "say"
    ep["song"]["hook"] = "جملة غير موجودة في الأغنية"
    r = script_qa.check(ep)
    assert {"asks", "hook"} <= codes(r)


def test_ask_needs_pause(ep):
    for seg in ep["segments"]:
        for shot in seg["shots"]:
            for line in shot["lines"]:
                line.pop("pause_after", None)
    assert "asks" in codes(script_qa.check(ep))


def test_banned_words(ep):
    ep["segments"][2]["shots"][0]["lines"][0]["text"] = "هيا اشتري لعبة"
    assert "banned" in codes(script_qa.check(ep))


def test_overfull_shot(ep):
    ep["segments"][2]["shots"][0]["lines"] = [
        {"who": "nono", "kind": "say", "text": "كلمة " * 8}, {"who": "nono", "kind": "say", "text": "كلمة " * 8}]
    assert "overfull" in codes(script_qa.check(ep))


def test_unknown_names(ep):
    shot = ep["segments"][2]["shots"][0]
    shot["actors"][0]["mood"] = "furious"
    shot["sfx"] = ["explosion"]
    shot["place"] = "mars"
    assert {"mood", "sfx", "place"} <= codes(script_qa.check(ep))


def test_history_blocks_repeats(ep):
    prev = copy.deepcopy(ep)
    prev["id"] = "ep002"
    r = script_qa.check(ep, [prev])
    assert {"repeat", "similar"} <= codes(r)
    assert r.metrics["max_similarity"] == 1.0


def test_history_allows_different_episode(ep):
    other = writer.skeleton({"id": "ep001", "value": "النوم مهم", "place": "home", "lead": "dabdoub"})
    other["segments"][0]["shots"][0]["lines"] = [{"who": "nono", "kind": "say", "text": "تصبحون على خير يا أصدقاء"}]
    r = script_qa.check(ep, [other])
    assert r.ok, r.text()


def test_skeleton_has_valid_timing():
    sk = writer.skeleton({"id": "ep777"})
    assert total_seconds(sk) == pytest.approx(300)
    r = script_qa.check(sk)
    assert not {"duration", "segment_time", "short_shot", "structure"} & codes(r)


# ---------- المخرج

def test_director_maps_episode(ep):
    story, notes = director.direct(ep)
    scenes = story["scenes"]
    assert len(scenes) == 50
    assert sum(s["duration"] for s in scenes) == pytest.approx(300)
    assert set(story["characters"]) == set(bible.CHARACTERS)
    assert scenes[0].get("theme") and scenes[2].get("theme") and not scenes[1].get("theme")
    for s in scenes:
        assert s["background"] in {"day", "dawn", "sunset", "night", "village", "beach", "forest", "snow", "space"}
        assert s["music"] in bible.ENGINE_MUSIC
        assert set(s["sounds"]) <= {"chime", "boing", "whoosh", "rain"}
        for a in s["actors"]:
            assert a.get("mood", "happy") in bible.ENGINE_MOODS
    # كل الممثلين يرقصون في song_b (اللقطات 37–46)
    for s in scenes[36:46]:
        assert all(a["action"] != "idle" for a in s["actors"])
    assert any("thinking" in n for n in notes)


def test_director_thinking_gets_question_bubble(ep):
    shot = ep["segments"][2]["shots"][0]
    shot["actors"][0].update(mood="thinking")
    shot["actors"][0].pop("bubble", None)
    story, _ = director.direct(ep)
    a = story["scenes"][4]["actors"][0]
    assert a["mood"] == "surprised" and a["bubble"] == "?"


# ---------- الكاتب

def test_prompt_carries_rules(ep):
    p = writer.build_prompt({"title": "تجربة", "age_band": "2-5", "new_word": "مظلة"}, [ep])
    for needle in ("300", "song_b", "ask", "lamaa", "ep003", "مظلة", "pause_after"):
        assert needle in p


def test_write_repairs_until_valid(ep):
    replies = iter(["ليس JSON", "```json\n" + json.dumps({**ep, "segments": ep["segments"][:3]}) + "\n```", json.dumps(ep)])
    prompts = []

    def fake(prompt):
        prompts.append(prompt)
        return next(replies)

    out, rep = writer.write({"id": "ep003"}, llm=fake, max_rounds=3, log=lambda _: None)
    assert rep.ok and out["id"] == "ep003"
    assert "structure" in prompts[2]  # الخطأ أُعيد إلى النموذج


# ---------- فحص الفيديو

def test_flash_counter():
    steady = [100.0] * 60
    assert media_qa.max_flashes_per_second(steady, 30) == 0
    strobe = [0.0, 200.0] * 30  # 15 ومضة في الثانية
    assert media_qa.max_flashes_per_second(strobe, 30) > T.MAX_FLASHES_PER_SEC
    slow = ([0.0] * 10 + [200.0] * 10) * 3
    assert media_qa.max_flashes_per_second(slow, 30) <= T.MAX_FLASHES_PER_SEC


@pytest.mark.skipif(not shutil.which("ffmpeg"), reason="ffmpeg غير مثبت")
def test_media_check_and_fix(tmp_path):
    src = tmp_path / "a.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y",
                    "-f", "lavfi", "-i", "color=c=navy:s=320x180:d=4:r=30",
                    "-f", "lavfi", "-i", "color=c=yellow:s=320x180:d=4:r=30",
                    "-f", "lavfi", "-i", "sine=f=440:d=8:sample_rate=48000",
                    "-filter_complex", "[0][1]concat=n=2:v=1:a=0[v];[2]volume=0.9[a]",
                    "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-c:a", "aac", str(src)], check=True)
    r = media_qa.check(src, target_seconds=8)
    assert r.metrics["duration"] == pytest.approx(8, abs=0.1)
    assert r.metrics["cuts"] == 1
    assert r.metrics["max_flashes_per_sec"] == 0
    assert "loudness" in codes(r)  # نغمة عالية جداً
    fixed = tmp_path / "b.mp4"
    m = media_qa.fix_loudness(src, fixed)
    assert abs(float(m["input_i"]) - T.LOUDNESS_TARGET) <= T.LOUDNESS_TOL
    assert "loudness" not in codes(media_qa.check(fixed, target_seconds=8))
