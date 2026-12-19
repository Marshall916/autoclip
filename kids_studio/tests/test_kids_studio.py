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


@pytest.mark.parametrize("fmt,secs", [("shorts", 170), ("episode", 300)])
def test_skeleton_has_valid_timing(fmt, secs):
    sk = writer.skeleton({"id": "ep777", "format": fmt})
    assert sk["format"] == fmt and total_seconds(sk) == pytest.approx(secs)
    r = script_qa.check(sk)
    assert not {"duration", "segment_time", "short_shot", "structure", "platform"} & codes(r)


def test_new_episodes_default_to_shorts():
    assert writer.skeleton({"id": "ep777"})["format"] == "shorts"
    assert T.fmt({}).name == "episode"          # الحلقات القديمة بلا format تبقى أفقية
    F = T.fmt("shorts")
    assert F.size == (1080, 1920) and F.target_seconds < F.max_seconds <= 180


# ---------- المخرج

def test_director_maps_episode(ep):
    story, notes = director.direct(ep)
    scenes = story["scenes"]
    assert len(scenes) == 50
    assert sum(s["duration"] for s in scenes) == pytest.approx(300)
    assert set(story["characters"]) == set(bible.CHARACTERS)
    assert scenes[0].get("theme") and scenes[2].get("theme") and not scenes[1].get("theme")
    engine_bgs = {"day", "dawn", "sunset", "night", "village", "beach", "forest", "snow", "space",
                  "market", "kindergarten", "majlis", "room"}
    for s in scenes:
        assert s["background"] in engine_bgs
        assert s["music"] in bible.ENGINE_MUSIC
        assert set(s["sounds"]) <= {"chime", "boing", "whoosh", "rain"}
        assert s.get("shot", "wide") in bible.SHOTS
        for a in s["actors"]:
            assert a.get("mood", "happy") in bible.MOODS
    # كل الممثلين يرقصون في song_b (اللقطات 37–46)، على نبض الأغنية
    beat = 60 / ep["song"]["bpm"]
    for s in scenes[36:46]:
        assert all(a["action"] != "idle" for a in s["actors"])
        assert s["beat"] == pytest.approx(beat, abs=1e-3)
    assert scenes[36]["t0"] == 0 and scenes[37]["t0"] == pytest.approx(6)
    # الطائرة الورقية مرئية، والطائرة في الجو تُصوَّر بلقطة عامة
    kites = [s for s in scenes if any(p["kind"] == "kite" for p in s.get("props", []))]
    assert len(kites) >= 20
    for s in scenes:
        if any(p.get("fly") or not p.get("held_by") for p in s.get("props", [])):
            assert s.get("shot", "wide") == "wide"
    assert any("أحجام اللقطات" in n for n in notes)


def test_director_shot_variety(ep):
    plan = director.plan_shots(ep)
    sizes = [s for s, _ in plan]
    assert {"wide", "medium", "close"} <= set(sizes)
    run = best = 1
    for x, y in zip(sizes, sizes[1:]):
        run = run + 1 if x == y and x == "close" else 1
        best = max(best, run)
    assert best <= director.MAX_CLOSE_RUN
    for (size, focus), (_, _, shot) in zip(plan, __import__("kids_studio.episode", fromlist=["iter_shots"]).iter_shots(ep)):
        if size != "wide":
            assert focus in {a["who"] for a in shot["actors"]}


def test_director_close_up_for_emotion_and_ask(ep):
    shot = ep["segments"][4]["shots"][6]       # ماما نجمة تسأل الطفل مرة ثانية
    assert any(l["kind"] == "ask" for l in shot["lines"])
    size, focus = director.choose_shot(shot, "act2", first_in_segment=False)
    assert size == "close" and focus == "mama"
    forced = {**shot, "camera": {"shot": "medium", "focus": "nono"}}
    assert director.choose_shot(forced, "act2", False) == ("medium", "nono")


def test_director_new_places_and_moods(ep):
    shot = ep["segments"][2]["shots"][0]
    shot.update(place="grandma", time="evening")
    shot["actors"][0].update(mood="thinking")
    shot["actors"][0].pop("bubble", None)
    story, _ = director.direct(ep)
    sc = story["scenes"][4]
    assert sc["background"] == "majlis" and sc["tod"] == "evening"
    assert sc["actors"][0]["mood"] == "thinking" and sc["actors"][0]["bubble"] == "?"


def test_script_qa_checks_props_and_shots(ep):
    shot = ep["segments"][2]["shots"][1]
    shot["props"] = [{"kind": "spaceship", "x": .5}, {"kind": "kite", "held_by": "mama"}]
    shot["camera"] = {"shot": "close"}
    r = script_qa.check(ep)
    assert {"prop", "prop_holder", "shot_focus"} <= codes(r)


def test_sung_lipsync_follows_melody():
    from kids_studio import voice
    shot = {"lines": [{"who": "nono", "kind": "sing", "text": "أ"}, {"who": "mishmish", "kind": "sing", "text": "ب"}]}
    notes = [(10.5, 11.0), (11.2, 11.4), (13.1, 13.6)]
    lips = voice.sung_lipsync(shot, 10.0, 14.0, notes)
    assert [c[2] for c in lips["nono"]] == ["D", "B", "C", "B"]
    assert lips["mishmish"][0][0] == pytest.approx(3.1)


def test_song_composition_is_stable_and_structured(ep):
    from kids_studio import music
    a, b = music.compose_song(ep), music.compose_song(ep)
    assert a.chorus == b.chorus and a.root in music.KEYS and a.bpm == ep["song"]["bpm"]
    assert sum(1 for x in music._song_sections(27, "song_b") if x == "C") >= 3
    assert a.chorus[-1][2] % 12 == a.root % 12       # اللازمة تنتهي على القرار
    runs = music.plan_runs(ep)
    assert runs[0].start == 0 and runs[-1].end == pytest.approx(300)
    assert [r.kind for r in runs if r.song] == ["song_a", "song_b"]


@pytest.mark.skipif(not __import__("kids_studio.music", fromlist=["available"]).available()[0], reason="FluidSynth غير متاح")
def test_music_renders_full_length(ep, tmp_path):
    from kids_studio import music
    t = music.build(ep, tmp_path / "m.wav", log=lambda *_: None)
    a = music.read_wav(t.path)
    assert len(a) / music.SR == pytest.approx(300, abs=0.05)
    assert 0.5 < abs(a).max() <= 1.0
    assert len(t.sung_notes) > 50


# ---------- الكاتب

def test_prompt_carries_rules(ep):
    p = writer.build_prompt({"title": "تجربة", "age_band": "2-5", "new_word": "مظلة"}, [ep])
    for needle in ("170", "شورتس", "9:16", "song_b", "ask", "lamaa", "ep003", "مظلة", "pause_after"):
        assert needle in p
    p = writer.build_prompt({"title": "تجربة", "format": "episode"}, [ep])
    assert "300" in p and "شورتس" not in p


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


# ---------- أدوات مفتوحة المصدر: التشكيل والعناوين والخط

@pytest.mark.skipif(not __import__("kids_studio.tashkeel", fromlist=["available"]).available(), reason="onnxruntime غير متاح")
def test_tashkeel_matches_upstream_and_keeps_author_marks():
    from kids_studio.tashkeel import libtashkeel, tashkeel
    # نفس اختبار libtashkeel الأصلي
    import unicodedata
    nfc = lambda x: unicodedata.normalize("NFC", x)   # ترتيب الشدة والفتحة لا يهم
    assert nfc(libtashkeel("بسم الله الرحمن الرحيم")) == nfc("بِسْمِ اللَّهِ الرَّحْمَنِ الرَّحِيم")
    for fn in (libtashkeel, tashkeel):   # والمحرّك المدموج كذلك: لا يغيّر الحروف ولا الأرقام والرموز
        out = fn("هذه طائرتي! لن أعطيها لأحد 3 مرات")
        assert normalize(out) == normalize("هذه طائرتي! لن أعطيها لأحد 3 مرات")   # الحروف لم تتغير
        assert "!" in out and "3" in out
        assert out.count("َ") + out.count("ِ") + out.count("ُ") >= 8
        assert fn("") == ""


def test_director_adds_title_cards(ep):
    story, _ = director.direct(ep)
    assert story["scenes"][2]["title"] == bible.SERIES_NAME
    assert story["scenes"][3]["title"] == ep["title"]
    assert sum(1 for s in story["scenes"] if s.get("title")) == 2


def test_engine_vendor_assets_present():
    eng = Path(director.__file__).resolve().parent / "engine"
    assert (eng / "vendor" / "fonts" / "BalooBhaijaan2.ttf").stat().st_size > 100_000
    assert (eng / "vendor" / "fonts" / "OFL-BalooBhaijaan2.txt").is_file()
    assert "SimplexNoise" in (eng / "vendor" / "simplex-noise.js").read_text()
    js = (eng / "engine.js").read_text()
    for needle in ("Baloo Bhaijaan 2", "function blurred", "soft-light", "hopDy"):
        assert needle in js


def test_choreography_from_song_gestures(ep):
    moves = director.choreography(ep)
    assert moves[:3] == ["point_self", "point", "clap"]
    assert set(moves) <= bible.ACTIONS
    assert director.choreography({"song": {"gestures": ["شيء غير مفهوم"]}}) == list(bible.DANCE_ACTIONS)


def test_song_dance_is_synchronised(ep):
    story, _ = director.direct(ep)
    synced = 0
    for sc in story["scenes"]:
        acts = {a.get("action") for a in sc.get("actors", []) if a.get("action") not in (None, "idle", "walk")}
        if sc.get("beat") and acts & {"point_self", "clap", "arms_up", "spin"}:  # رقص song_b من حركات الأغنية
            synced += 1
            assert len(acts) == 1
    assert synced >= 8


def test_engine_draws_every_action_and_accessory():
    js = (Path(director.__file__).parent / "engine" / "engine.js").read_text(encoding="utf-8")
    for a in bible.ACTIONS - {"idle", "walk", "hop", "jump"}:
        assert f"case '{a}'" in js, a
    for c in bible.CHARACTERS.values():
        assert c.get("acc") and f"'{c['acc']}'" in js
    assert "function hopState" in js and "function handTarget" in js


# ---------- وضع الراوي
from kids_studio import narration  # noqa: E402


def test_narrator_script_and_saved_voices(ep):
    lines = narration.script(ep)
    assert len(lines) >= 30 and all(t for _, t in lines)
    b = narration.bank()
    assert b["narrator"] in b["voices"] and b["voices"]["kareem"]["provider"] == "local"
    assert all(v.get("voice_id") for v in b["voices"].values() if v["provider"] == "vidiq")
    assert narration.key(" نص ") == narration.key("نص")


def test_import_narration_saves_by_text(ep, tmp_path, monkeypatch):
    monkeypatch.setattr(narration, "RECORDINGS", tmp_path)
    mp3 = tmp_path / "x.mp3"; mp3.write_bytes(b"ID3")
    text = narration.script(ep)[0][1]
    assert narration.import_lines(ep, "sara", [{"text": text, "path": str(mp3)}]) == 1
    assert narration.key(text) in narration.saved(ep, "sara")
    assert text not in narration.missing(ep, "sara") and len(narration.missing(ep, "sara")) == len(narration.script(ep)) - 1


def test_narrated_scenes_have_no_mouths_and_act(ep):
    from kids_studio.voice import VoiceTrack
    vt = VoiceTrack(None, acting={0: [["nono", 0.35, 3.0]]})
    story, _ = director.direct(ep, voice=vt)
    assert story["scenes"][0]["narrated"] and story["scenes"][0]["acting"] == [["nono", 0.35, 3.0]]
    assert not any(sc.get("narrated") for sc in story["scenes"] if sc.get("beat"))


def test_qa_flags_long_narration(ep):
    bad = copy.deepcopy(ep)
    bad["segments"][0]["shots"][0]["narration"] = "كلام طويل جداً " * 12
    assert "narration_long" in {f.code for f in script_qa.check(bad).findings if f.level == "fail"}


# ---------- الجولة الثالثة: خطوط الحبر والنوابض وضبابية الحركة والمؤثرات وIRIS
def test_vendor_libraries_load_in_page():
    from playwright.sync_api import sync_playwright
    from kids_studio.engine import make
    eng = Path(make.__file__).parent / "vendor"
    for lib in ("perfect-freehand", "wobble", "zzfx", "flubber", "culori", "poisson-disk-sampling", "explainer-video"):
        assert (eng / f"LICENSE-{lib}").is_file(), lib
    with sync_playwright() as p:
        b, pg = make.open_page(p)
        r = pg.evaluate("""()=>({pf:typeof PF.getStroke, wb:typeof Wobble.Spring, zz:ZZFX.buildSamples(1,0,440,0,.01,.05).length,
                         cs:ell2(0,0,10,10).cs[0].length, ink:typeof inkLoop, mb:typeof motionBlur})""")
        b.close()
    assert r == {"pf": "function", "wb": "function", "zz": 2655, "cs": 44, "ink": "function", "mb": "function"}


def test_motion_sfx_follow_the_drawn_actions(ep):
    from kids_studio.engine import make
    story, _ = director.direct(ep)
    a, b = make.motion_sfx(story), make.motion_sfx(story)
    assert len(a) == len(b) > 50                     # نفس المؤثرات في كل إخراج
    assert all(x[0] == y[0] and (x[1] == y[1]).all() for x, y in zip(a, b))
    total = sum(s["duration"] for s in story["scenes"])
    assert all(0 < t < total and -1 <= pan <= 1 for t, _, pan in a)
    t0 = 0.0   # لا مؤثرات قفز في مشهد لا يقفز فيه أحد
    for sc in story["scenes"]:
        quiet = not any(x.get("action") in ("hop", "jump", "cheer", "clap", "spin") for x in sc.get("actors", [])) and not sc.get("effects")
        if quiet:
            assert not [t for t, _, _ in a if t0 + .01 < t < t0 + sc["duration"] - .01]
        t0 += sc["duration"]


def test_iris_absent_is_a_warning(tmp_path, monkeypatch):
    from kids_studio import iris
    monkeypatch.setattr(iris, "binary", lambda: None)
    assert iris.analyse(tmp_path / "x.mp4") is None


# ---------- يوتيوب شورتس
EP_S = EP.with_name("ep003s.json")


def test_shorts_episode_passes_and_is_vertical():
    eps = load(EP_S)
    r = script_qa.check(eps, [load(EP)] if eps.get("adapted_from") != "ep003" else [])
    assert r.ok, r.text("shorts")
    story, _ = director.direct(eps)
    assert story["format"] == "shorts"
    assert sum(s["duration"] for s in story["scenes"]) == pytest.approx(170)
    assert story["scenes"][0].get("title") == eps["title"]          # اسم الحلقة فوق أول لقطة، بلا شارة
    for sc in story["scenes"]:
        xs = sorted(a["x"] for a in sc["actors"] if 0 <= a["x"] <= 1 and a.get("y", .84) > .6)
        assert all(b - a >= director.SHORTS_GAP * .82 - 1e-3 for a, b in zip(xs, xs[1:]))
        assert all(.2 <= x <= .8 for x in xs)


def test_shorts_history_skips_its_source():
    from kids_studio import cli
    ids = {e["id"] for e in cli._history(None, "ep003s", "ep003")}
    assert "ep003" not in ids and "ep003s" not in ids
    assert "ep003s" not in {e["id"] for e in cli._history(None, "ep003")}


def test_engine_renders_vertical_frame():
    from playwright.sync_api import sync_playwright
    from kids_studio.engine import make
    import base64, io
    from PIL import Image
    story, _ = director.direct(load(EP_S))
    with sync_playwright() as p:
        b, pg = make.open_page(p)
        im = Image.open(io.BytesIO(make.grab(pg, story, 1, 2.0)))
        b.close()
    assert im.size == (1080, 1920)
    px = im.convert("RGB").resize((9, 16)).load()
    assert all(sum(px[x, 0]) > 300 for x in range(9))        # سماء ممتدة أعلى الإطار لا فراغ أسود
    assert all(sum(px[x, 15]) > 150 for x in range(9))       # أرض ممتدة أسفله


def test_media_check_rejects_wrong_size(tmp_path):
    src = tmp_path / "h.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=c=navy:s=320x180:d=2:r=30",
                    "-c:v", "libx264", str(src)], check=True)
    r = media_qa.check(src, target_seconds=2, photosensitivity=False, fmt="shorts")
    assert "size" in codes(r)


def test_camera_keys_outside_camera_warn(ep):
    bad = copy.deepcopy(ep)
    bad["segments"][2]["shots"][0]["shot"] = "wide"
    assert "camera_keys" in codes(script_qa.check(bad), "warn")
    assert "camera_keys" not in codes(script_qa.check(ep), "warn")


# ---------- بيانات يوتيوب لكل شورتس: عنوان وصورة مصغّرة ووسوم
@pytest.mark.parametrize("name", ["ep003s.json", "ep004.json"])
def test_shorts_have_youtube_metadata(name):
    from kids_studio import thumbnail
    ep = load(EP.with_name(name))
    assert thumbnail.problems(ep) == []
    assert thumbnail.tags_length(ep["youtube"]["tags"]) <= 500


def test_tags_length_counts_quotes_and_commas():
    from kids_studio import thumbnail
    assert thumbnail.tags_length(["أ", "ب ج"]) == 1 + 5 + 1


def test_thumbnail_is_vertical_jpeg(tmp_path):
    from PIL import Image
    from kids_studio import thumbnail
    img, md = thumbnail.publish(load(EP.with_name("ep004.json")), tmp_path)
    im = Image.open(img)
    assert im.format == "JPEG" and im.size == (1080, 1920) and img.stat().st_size < 2_000_000
    text = md.read_text(encoding="utf-8")
    assert "العنوان" in text and "الوسوم" in text and "## الوصف" in text and "مخصّص للأطفال" in text
    assert (tmp_path / "ep004.thumbnails.jpg").is_file() and (tmp_path / "ep004.thumbnail.B.jpg").is_file()


def test_sample_names_and_layers_parse():
    from kids_studio import orchestra as O
    assert O.note_of("VlnEns_susVib_A#2_v1") == 46 and O.note_of("KSHarp_C5_mf1") == 72
    assert O.note_of("Clap_rr1") is None
    assert O.LAYER_RE.search("Marimba_hit_Outrigger_B2_loud_01")[1] == "loud"


def test_orchestra_split_routes_programs(monkeypatch):
    import pretty_midi
    from kids_studio import orchestra as O
    monkeypatch.setattr(O, "manifest", lambda: {"instruments": {"harp": {"sfz": "/x/harp.sfz", "programs": [46]},
                                                                "glock": {"sfz": "/x/g.sfz", "programs": [9], "shift": 12}},
                                                "drums": "/x/kit.sfz", "drum_keys": [39, 42]})
    pm = pretty_midi.PrettyMIDI()
    for prog in (24, 46, 9):
        ins = pretty_midi.Instrument(program=prog)
        ins.notes.append(pretty_midi.Note(80, 72, 0, 1))
        pm.instruments.append(ins)
    d = pretty_midi.Instrument(program=0, is_drum=True)
    d.notes += [pretty_midi.Note(80, 36, 0, .1), pretty_midi.Note(80, 42, 0, .1)]
    pm.instruments.append(d)
    real, gm, channels, drums = O.split(pm)
    assert sorted(i.program for i in gm.instruments) == [0, 24]          # الجيتار والطبل الكبير يبقيان GM
    assert [n.pitch for i in gm.instruments if i.is_drum for n in i.notes] == [36]
    assert channels == {0: "/x/harp.sfz", 1: "/x/g.sfz"} and drums == "/x/kit.sfz"
    assert [n.pitch for n in real.instruments[1].notes] == [84]           # الجلوكنشبيل أوكتافاً أعلى


@pytest.mark.skipif(not __import__("kids_studio.orchestra", fromlist=["x"]).available()[0], reason="install-orchestra")
def test_orchestra_renders_real_instruments():
    import numpy as np
    from kids_studio import orchestra as O
    pm = O._probe_midi(46, [60, 67])
    a = O.render(pm, None)
    assert len(a) > 44100 and np.abs(a).max() > .01


def test_graphics_libraries_drive_the_engine():
    from playwright.sync_api import sync_playwright
    from kids_studio.engine import make
    with sync_playwright() as p:
        b, pg = make.open_page(p)
        r = pg.evaluate("""()=>{const m=visMorph([[0,.5,'A'],[.5,1,'D']],.53);
          return {m:[m.a,m.b,m.k>0&&m.k<1], stops:gradStops('#49b6f5','#d9f4ff').length,
                  pts:scatter(5,0,0,1000,400,90,40).length, same:JSON.stringify(scatter(5,0,0,1000,400,90,40))===JSON.stringify(SCAT['5:0:0:1000:400:90'])}}""")
        b.close()
    assert r["m"] == ["A", "D", True] and r["stops"] == 9 and 20 <= r["pts"] <= 40 and r["same"]


def test_director_plans_transitions():
    from kids_studio import director
    m = lambda kind, place="park", time="day", tr=None: (kind, place, time, tr)
    sc = [{} for _ in range(6)]
    director.plan_transitions(sc, [m("hook"), m("act1"), m("song_a"), m("act2"), m("act3", "home"), m("outro", "home", "day", None)])
    assert [s["tout"] for s in sc] == ["cut", "wipe", "page", "iris", "cut", "iris"]
    assert sc[0]["tin"] == "iris" and all(sc[n]["tin"] == sc[n - 1]["tout"] for n in range(1, 6))
    sc = [{}, {}]
    director.plan_transitions(sc, [m("act1", tr="page"), m("act1")])
    assert sc[0]["tout"] == "page"


def test_transitions_cover_the_cut_and_paper_is_steady():
    """كل انتقال يغطي الشاشة لحظة القطع ويتلاشى بعيداً عنه؛ والقطع العادي بلا إظلام؛ وورق الألوان المائية ثابت."""
    import io
    import numpy as np
    from PIL import Image
    from playwright.sync_api import sync_playwright
    from kids_studio.engine import make
    sc = lambda tin, tout: {"background": "kindergarten", "tod": "morning", "duration": 3, "actors": [], "tin": tin, "tout": tout}
    story = {"format": "shorts", "characters": {}, "scenes": [sc("iris", "wipe"), sc("wipe", "page"), sc("page", "cut"), sc("cut", "iris")]}
    with sync_playwright() as p:
        b, pg = make.open_page(p)
        f = lambda i, t: np.asarray(Image.open(io.BytesIO(make.grab(pg, story, i, t))).convert("RGB"), dtype=float)
        mid = f(2, 1.5)
        near = {k: f(i, t) for k, (i, t) in {"iris": (0, .02), "wipe_out": (0, 2.99), "wipe_in": (1, .01),
                                              "page_out": (1, 2.99), "page_in": (2, .01), "cut_in": (3, .01), "end": (3, 2.99)}.items()}
        again = f(2, 1.5)
        b.close()
    assert np.array_equal(mid, again)                     # حتمي: الإطار نفسه في كل مرة
    for k in ("iris", "end"):
        assert near[k].mean() < 70, k                      # الدائرة شبه مغلقة لحظة القطع
    for k in ("wipe_out", "wipe_in", "page_out", "page_in"):
        assert np.abs(near[k] - mid).mean() > 40, k        # الشاشة مغطاة بالأشرطة أو الصفحة
    assert np.abs(near["cut_in"] - mid).mean() < 25     # القطع العادي: لا إظلام في أول اللقطة


def test_explainer_camera_and_dust_are_calm():
    """كاميرا explainer-video حية لكن هادئة وحتمية، والغبار لا يومض (سلامة عين الطفل)."""
    from playwright.sync_api import sync_playwright
    from kids_studio.engine import make
    with sync_playwright() as p:
        b, pg = make.open_page(p)
        r = pg.evaluate("""()=>{const o={baseZoom:1,pushZoom:0,punchZoom:0,punchShake:0,driftX:7,driftY:5,seed:38};
          const cs=[];for(let i=0;i<300;i++)cs.push(EXV.computeBeatCamera(i/30,[],o));
          const a=EXV.computeBeatCamera(2.5,[],o),b2=EXV.computeBeatCamera(2.5,[],o);
          const step=Math.max(...cs.slice(1).map((c,i)=>Math.hypot(c.x-cs[i].x,c.y-cs[i].y)));
          const c=document.createElement('canvas');c.width=200;c.height=200;const x=c.getContext('2d');
          const lum=t=>{x.clearRect(0,0,200,200);EXV.drawBokehDust(x,200,200,t,{count:30,alpha:.3,seed:900});
            const d=x.getImageData(0,0,200,200).data;let s=0;for(let i=3;i<d.length;i+=4)s+=d[i];return s/(d.length/4)/255};
          const L=[];for(let i=0;i<60;i++)L.push(lum(i/30));
          return {same:JSON.stringify(a)===JSON.stringify(b2), maxX:Math.max(...cs.map(c=>Math.abs(c.x))),
                  maxA:Math.max(...cs.map(c=>Math.abs(c.angle))), zoom:cs.every(c=>Math.abs(c.zoom-1)<1e-9), step,
                  flick:Math.max(...L.slice(1).map((v,i)=>Math.abs(v-L[i])))}}""")
        b.close()
    assert r["same"] and r["zoom"]
    assert r["maxX"] <= 8 and r["maxA"] < .01 and r["step"] < 1.5     # انجراف بضعة بكسلات، ميلان < نصف درجة، بلا قفزات
    assert r["flick"] < .01                                              # لا تغيّر مفاجئ في الإضاءة بين إطارين


def test_storybook_look_is_gentle(tmp_path, monkeypatch):
    import numpy as np
    from kids_studio.engine import make
    monkeypatch.setenv("KIDS_STUDIO_CACHE", str(tmp_path))
    lut = make.look_lut(size=9)
    rows = [l for l in lut.read_text().splitlines() if l[:1].isdigit()]
    assert len(rows) == 9 ** 3
    g = make._grade(np.array([[0, 0, 0], [1, 1, 1], [.5, .5, .5]]))
    assert g[0].min() > .01 and g[1].min() > .9 and abs(g[2] - .5).max() < .04   # لا أسود ميت، والرمادي يبقى رمادياً
    monkeypatch.setenv("KIDS_STUDIO_LOOK", "0")
    assert make.look_lut() is None and "lut3d" not in make._vf()


# ---------- درس ep005: مراجعة التكوين (وجه مقطوع أو مغطى) والكاميرا التي تتجنب الجار المقطوع
def test_review_flags_cut_and_covered_faces():
    from kids_studio import review
    lay = lambda faces, props=(): {"W": 1080, "H": 1920, "faces": faces, "props": list(props)}
    f = lambda who, x, y=900, r=200: {"who": who, "x": x, "y": y, "r": r}
    assert review.frame_issues(lay([f("nono", 540)]), 0, 1) == []
    assert [i.kind for i in review.frame_issues(lay([f("nono", 40)]), 0, 1)] == ["cut"]          # نصف الوجه خارج الحافة
    assert review.frame_issues(lay([f("nono", -400)]), 0, 1) == []                               # خارج اللقطة كلياً: مقبول
    apple = {"kind": "apple", "held_by": None, "x": 560, "y": 920, "r": 90}
    assert [i.kind for i in review.frame_issues(lay([f("nono", 540)], [apple]), 0, 1)] == ["covered"]
    apple["y"] = 1400
    assert review.frame_issues(lay([f("nono", 540)], [apple]), 0, 1) == []
    assert [i.kind for i in review.frame_issues(lay([f("nono", 540), f("mishmish", 560)]), 0, 1)] == ["crowded"]


def test_close_shot_never_half_cuts_a_neighbour():
    """لقطة قريبة على مشمش وبجانبها نونو: إما يظهر وجهه كاملاً أو يخرج كله، لا نصفه (كما حدث في ep005)."""
    from playwright.sync_api import sync_playwright
    from kids_studio import review
    from kids_studio.engine import make
    from kids_studio.director import characters
    sc = {"background": "market", "duration": 6, "shot": "close", "focus": "mishmish", "tin": "cut", "tout": "cut",
          "actors": [{"who": "mishmish", "x": .566}, {"who": "nono", "x": .412}]}
    story = {"format": "shorts", "characters": characters(), "scenes": [sc]}
    with sync_playwright() as p:
        b, pg = make.open_page(p)
        issues = review.story_issues(story, pg)
        b.close()
    assert issues == []


def test_jump_cut_rule_and_shorts_edges():
    from kids_studio import director, review
    f = lambda who, x, r=200: {"who": who, "x": x, "y": 900, "r": r}
    lay = lambda *faces: {"W": 1080, "H": 1920, "faces": list(faces), "props": []}
    # الشخصيتان نفسهما بالحجم نفسه، حتى مع انزياح كبير: قطع قافز
    assert review.is_jump(lay(f("nono", 330), f("mishmish", 740)), lay(f("nono", 500), f("mishmish", 920)))
    # تغيّر الحجم (لقطة قريبة) أو دخول شخصية أو تبدّل الترتيب: قطع حقيقي
    assert not review.is_jump(lay(f("nono", 330), f("mishmish", 740)), lay(f("nono", 330, 300), f("mishmish", 740, 300)))
    assert not review.is_jump(lay(f("nono", 330)), lay(f("nono", 330), f("mishmish", 740)))
    assert not review.is_jump(lay(f("nono", 330), f("mishmish", 740)), lay(f("nono", 740), f("mishmish", 330)))
    # الشورتس: بلا دائرة في الأول والآخر (الثانية الأولى حركة، والنهاية تتصل بالبداية)
    sc = [{} for _ in range(3)]
    m = lambda kind, place="market": (kind, place, "day", None)
    director.plan_transitions(sc, [m("hook"), m("act1", "home"), m("act1")], shorts=True)
    assert sc[0]["tin"] == "cut" and sc[-1]["tout"] == "cut" and sc[0]["tout"] == "iris"


def test_director_fixes_jump_cuts_in_ep005():
    import json
    from kids_studio import director, review
    ep = json.loads((Path(__file__).parents[1] / "episodes" / "ep005.json").read_text(encoding="utf-8"))
    story, _ = director.direct(ep)
    notes = review.direct_fixes(story)
    assert notes and not any(n.startswith("!") for n in notes)


def test_walk_feet_stay_planted_and_gait_follows_mood():
    """المشي (من جداول walk-cycle-character-motion): القدم المرتكزة لا تنزلق، والمشية تتبع المزاج (الحزين أهدأ من الضاحك)."""
    from playwright.sync_api import sync_playwright
    from kids_studio.engine import make
    from kids_studio.director import characters

    def probe(pg, mood):
        sc = {"background": "market", "duration": 6, "shot": "wide", "tin": "cut", "tout": "cut",
              "actors": [{"who": "nono", "x": .75, "from": .2, "mood": mood}]}
        story = {"format": "shorts", "characters": characters(), "scenes": [sc]}
        fr = [[f for f in pg.evaluate("([s,t])=>window.layout(s,0,t)", [story, i / 30])["feet"] if f["who"] == "nono"]
              for i in range(15, 90)]
        slide = [abs(b["x"] - a["x"]) for fa, fb in zip(fr, fr[1:]) for a, b in zip(fa, fb) if a["lift"] < .5 and b["lift"] < .5]
        ys = [min(f["y"] for f in x) for x in fr]
        return sum(slide) / len(slide), max(ys) - min(ys)
    with sync_playwright() as p:
        b, pg = make.open_page(p)
        happy, sad, laugh = probe(pg, "happy"), probe(pg, "sad"), probe(pg, "laugh")
        b.close()
    for s, _ in (happy, sad, laugh):
        assert s < 1.5  # كانت ~4 بكسل لكل إطار قبل ربط الخطوة بالمسافة
    assert sad[1] < happy[1] < laugh[1]


def _diac_errors(fn, gold_lines):
    from kids_studio import tashkeel as T
    def norm(w):
        L = [[a, set(d) - {T.SUKUN}] for a, d in T._letters(w)]
        for k in range(1, len(L)):   # تنوين الفتح على الألف أو قبلها: سواء
            if L[k][0] in "اى" and L[k][1] & T.TANWEEN:
                L[k - 1][1] |= L[k][1]
                L[k][1] = set()
        return L
    e = n = 0
    for g in gold_lines:
        for pw, gw in zip(fn(T._strip(g)).split(), g.split()):
            P, G = norm(pw), norm(gw)
            if [a for a, _ in P] != [a for a, _ in G]:
                e += len(G); n += len(G); continue
            for (_, p), (_, q) in zip(P, G):
                if p or q:
                    n += 1; e += p != q
    return e / n


def test_tashkeel_merge_beats_libtashkeel_and_keeps_author_marks():
    """جولة الأدوات ١: text2tashkeel (rawi) + قواعد الدمج أدقّ بكثير من libtashkeel وحده على جمل الأطفال."""
    import pytest
    from kids_studio import tashkeel as T
    if not T.available():
        pytest.skip("libtashkeel غير متاح")
    if T.engine() == "libtashkeel":
        pytest.skip("text2tashkeel غير مثبت")
    gold = [l for l in (Path(__file__).parent / "data" / "tashkeel_gold.txt").read_text(encoding="utf-8").splitlines() if l]
    new, old = _diac_errors(T.tashkeel, gold), _diac_errors(T.libtashkeel, gold)
    assert new < .08 and new < old / 2, (new, old)
    # تشكيل المؤلف يبقى، والأسماء من القاموس، ولا تنوين مزدوج، والتعجب الممدود بلا تشكيل
    out = T.tashkeel("ولوّحت مشمش: وغداً أقول مرحباً! واااو!")
    assert "لَوّحَ" in out and "مِشْمِش" in out and "اًً" not in out and "ًاً" not in out and "واااو" in out


# ---------- تطوير حزمة يوتيوب: عنوان مُقيَّم، ووصف آلي، ووسوم نظيفة، وصورة مصغّرة تُختار من بدائل
def test_youtube_package_for_ep005_is_clean():
    from kids_studio import youtube as Y
    pk = Y.package(load(EP.with_name("ep005.json")))
    assert pk.ok, pk.report()
    first = pk.description.split("\n")[0]
    assert "ألوان السوق" in first and "🍎" not in first
    assert len(__import__("re").findall(r"#\w+", pk.description)) == 3
    assert "اسألوا طفلكم" in pk.description and "تعليق" not in pk.description
    assert Y.TAGS_MIN <= len(pk.tags) <= Y.TAGS_MAX and Y.tags_length(pk.tags) <= 500


def test_youtube_checks_catch_brands_clickbait_and_fill_tags():
    from kids_studio import youtube as Y
    ep = {"title": "x", "new_word": "أزرق", "value": "الصبر", "lead": "nono", "place": "beach",
          "song": {"title": "أزرقُ أزرق", "hook": "أزرق"}, "summary": "",
          "youtube": {"title": "صدمة!!! نونو مثل كوكوميلون 😱😱",
                      "tags": ["بحر", "البحر", "Baby Shark arabic", "نونو"]}}
    t = Y.check_title(ep)
    assert any("إثارة" in e for e in t.errors) and any("كوكوميلون" in e for e in t.errors)
    tags = Y.build_tags(ep)
    assert not any("shark" in x.lower() for x in tags)          # علامة قناة أخرى تُحذف
    assert sum(Y.norm(x) in ("بحر",) for x in tags) == 1        # «البحر» ليست «بحر»، لكن المكرر حرفياً يُحذف
    assert len(tags) >= Y.TAGS_MIN and "اللون أزرق" in tags and "حي الأصدقاء" in tags
    assert any("shark" in e.lower() or "Shark" in e for e in Y.check_tags(ep, tags).errors)


def test_thumbnail_rules_from_measurements():
    from kids_studio import thumbnail as TH
    face = lambda who, x, y, r=180: {"who": who, "x": x, "y": y, "r": r}
    m = {"W": 1080, "H": 1920, "t": 2, "bytes": 10, "words": 3, "moods": ["surprised", "laugh"], "cast": ["nono", "mishmish"],
         "boxes": [{"kind": "head", "x0": 300, "y0": 100, "x1": 780, "y1": 500, "fs": 150}],
         "faces": [face("nono", 330, 1000), face("mishmish", 760, 1000)]}
    m["lay"] = {"W": 1080, "H": 1920, "faces": m["faces"], "props": []}
    assert TH.check(m).score == 100
    over = {**m, "boxes": m["boxes"] + [{"kind": "badge", "x0": 600, "y0": 900, "x1": 1000, "y1": 1050, "fs": 100}]}
    assert any("الفقاعة فوق وجه مشمش" in e for e in TH.check(over).errors)
    lost = {**m, "faces": m["faces"][:1], "lay": {**m["lay"], "faces": m["faces"][:1]}}
    assert any("مشمش خارج الصورة" in e for e in TH.check(lost).errors)
    same = {**m, "moods": ["laugh", "laugh"]}
    assert TH.check(same).score < 100 and not TH.check(same).errors
    low = {**m, "faces": [face("nono", 330, 1700, 150), face("mishmish", 760, 1000)]}
    low["lay"] = {**m["lay"], "faces": low["faces"]}
    assert any("أسفل الصورة" in w for w in TH.check(low).warnings)


# ---------- جولة الأدوات ٢ + درس ep006: سماء CL-4، وأغراض الشاطئ، وغرض أرضي يحجب الجسد
def test_review_flags_ground_prop_blocking_body():
    from kids_studio import review
    lay = lambda faces, props: {"W": 1080, "H": 1920, "faces": faces, "props": props}
    nono = {"who": "nono", "x": 732, "y": 1042, "r": 164}
    castle = {"kind": "sandcastle", "held_by": None, "x": 585, "y": 1416, "r": 259}   # ختام ep006 كما رُسم أولاً
    assert [i.kind for i in review.frame_issues(lay([nono], [castle]), 0, 1)] == ["blocked"]
    assert "blocked" not in [i.kind for i in review.frame_issues(lay([dict(nono, x=907)], [castle]), 0, 1)]   # بعد إبعادهما: لا حجب
    assert review.frame_issues(lay([nono], [dict(castle, r=60)]), 0, 1) == []            # غرض صغير عند القدمين مقبول
    assert review.frame_issues(lay([nono], [dict(castle, held_by="nono")]), 0, 1) == []  # المحمول في اليد مقبول


def test_cl4_sky_shows_clouds_and_beach_props_animate():
    import io
    import numpy as np
    from PIL import Image
    from playwright.sync_api import sync_playwright
    from kids_studio.engine import make
    from kids_studio.director import characters
    eng = Path(make.__file__).parent / "vendor"
    assert (eng / "LICENSE-CL-4").is_file() and "MIT" in (eng / "LICENSE-CL-4").read_text()

    def story(**kw):
        sc = {"background": "beach", "duration": 6, "tin": "cut", "tout": "cut", "actors": [{"who": "dabdoub", "x": .3}], **kw}
        return {"format": "shorts", "characters": characters(), "scenes": [sc]}

    def clouds(png):   # نسبة البكسلات البيضاء غير المشبعة في أعلى السماء
        a = np.asarray(Image.open(io.BytesIO(png)).convert("RGB")).astype(int)[:700]
        return ((a.min(2) > 225) & (a.max(2) - a.min(2) < 30)).mean()

    def pix(png):
        return np.asarray(Image.open(io.BytesIO(png)).convert("RGB")).astype(int)

    with sync_playwright() as p:
        b, pg = make.open_page(p)
        assert pg.evaluate("()=>typeof CL4.fbm") == "function"
        after = clouds(make.grab(pg, story(), 0, 2))
        pg.evaluate("()=>{window._P=CLSKY.P;CLSKY.P={};return 1}")
        before = clouds(make.grab(pg, story(), 0, 2))           # الغيوم القديمة: لا تكاد تظهر في الإطار العمودي
        pg.evaluate("()=>{CLSKY.P=window._P;return 1}")
        cs = story(props=[{"kind": "sandcastle", "x": .7, "y": .86, "lfrom": 1, "level": .12, "at": .45}])
        r = [pg.evaluate("([s,t])=>window.layout(s,0,t).props[0].r", [cs, t]) for t in (2.5, 5.5)]
        wave, calm = (pix(make.grab(pg, story(**kw), 0, 3)) for kw in ({"effects": ["wave"]}, {}))
        early = pix(make.grab(pg, story(effects=["wave"]), 0, 1)) - pix(make.grab(pg, story(), 0, 1))
        b.close()
    assert before < .03 and after > .05 and after > 4 * before     # قيس عند الاعتماد: 1.1% ← 7.5%
    assert r[1] < .6 * r[0]                                       # القلعة تنهار بعد «at»
    diff = np.abs(wave - calm).sum(2) > 40
    rows = np.where(diff.any(1))[0]
    assert diff.mean() > .03 and 1300 < rows.min() and rows.max() < 1800    # الموجة شريط على خط الشاطئ لا يغطي الشخصيات
    assert (np.abs(early).sum(2) > 40).mean() < .001       # ولا تأتي إلا في منتصف اللقطة


# ---------- ep007: نبتة تكبر على مراحل (بذرة ← برعم ← زهرة) وأفعال الصبر في قاموس التشكيل
def test_plant_prop_grows_through_stages():
    import io
    import numpy as np
    from PIL import Image
    from playwright.sync_api import sync_playwright
    from kids_studio.engine import make
    from kids_studio.director import characters
    assert "plant" in bible.PROPS

    def story(**p):
        sc = {"background": "day", "duration": 6, "tin": "cut", "tout": "cut", "actors": [{"who": "mishmish", "x": .3}],
              "props": [{"kind": "plant", "x": .4, "y": .86, "scale": 1.4, **p}]}
        return {"format": "shorts", "characters": characters(), "scenes": [sc]}

    def pix(png):
        return np.asarray(Image.open(io.BytesIO(png)).convert("RGB")).astype(int)

    with sync_playwright() as pw:
        b, pg = make.open_page(pw)
        r = {lev: pg.evaluate("(s)=>window.layout(s,0,2).props[0].r", story(level=lev)) for lev in (0, .3, 1)}
        grow = [pg.evaluate("([s,t])=>window.layout(s,0,t).props[0].r", [story(level=1, lfrom=.1, at=.4), t]) for t in (.5, 5.5)]
        seed, sprout, flower = (pix(make.grab(pg, story(level=lev), 0, 2)) for lev in (0, .3, 1))
        b.close()
    assert r[0] < r[.3] < r[1]                  # تكبر دائرة الحجب مع النبتة فيراها فحص التكوين
    assert grow[0] < grow[1]                    # lfrom/at: تنمو داخل اللقطة
    changed = lambda a, c: (np.abs(a - c).sum(2) > 60).mean()
    assert changed(seed, flower) > 3 * changed(seed, sprout) > 0    # الساق والزهرة أكبر بكثير من البرعم


# ---------- ep008: الفانوس ينطفئ ويضيء (level)، والغابة ترسم وقت اليوم بنفسها (لا سياج حديقة في الليل)
def test_lantern_level_and_forest_time_of_day():
    import io
    import numpy as np
    from PIL import Image
    from playwright.sync_api import sync_playwright
    from kids_studio.engine import make
    from kids_studio.director import characters
    assert bible.place_background("forest", "night") == ("forest", "night")

    def story(tod="night", props=()):
        sc = {"background": "forest", "tod": tod, "duration": 6, "tin": "cut", "tout": "cut",
              "actors": [{"who": "nono", "x": .45}], "props": list(props)}
        return {"format": "episode", "characters": characters(), "scenes": [sc]}

    def pix(png):
        return np.asarray(Image.open(io.BytesIO(png)).convert("RGB")).astype(int)

    lamp = lambda lev: [{"kind": "lantern", "held_by": "nono", "level": lev}]
    with sync_playwright() as pw:
        b, pg = make.open_page(pw)
        off, on = (pix(make.grab(pg, story(props=lamp(lev)), 0, 2)) for lev in (0, 1))
        day, night = (pix(make.grab(pg, story(tod), 0, 2)) for tod in ("day", "night"))
        b.close()
    bright = lambda a: a.sum(2).mean()
    assert bright(on) > bright(off) + 2           # الفانوس المضاء يضيء ما حوله
    sky = lambda a: a[:200].sum(2).mean()
    assert sky(night) < .6 * sky(day)             # سماء الليل داكنة فعلاً
    assert bright(night) < bright(day)


# ---------- درس ep008: القمر يظهر في الإطار العمودي أيضاً (كان عند x=1560 خارج الشورتس)
def test_forest_moon_is_inside_vertical_frame():
    import io
    import numpy as np
    from PIL import Image
    from playwright.sync_api import sync_playwright
    from kids_studio.engine import make
    from kids_studio.director import characters
    sc = {"background": "forest", "tod": "night", "duration": 6, "tin": "cut", "tout": "cut", "actors": [{"who": "dabdoub", "x": .5}]}
    with sync_playwright() as pw:
        b, pg = make.open_page(pw)
        im = np.asarray(Image.open(io.BytesIO(make.grab(pg, {"format": "shorts", "characters": characters(), "scenes": [sc]}, 0, 2))).convert("L"))
        b.close()
    sky = im[: im.shape[0] * 2 // 5]
    assert (sky > 200).sum() > 1000            # قرص القمر لا النجوم الصغيرة وحدها (قبل الإصلاح ~570، بعده ~1400)


# ---------- درس ep008: انتقال الصفحة الليلي ليس لقطة، وقفزة داخل لقطة ليست قطعاً
def test_video_qa_ignores_page_transition_and_motion_inside_a_shot(monkeypatch):
    import numpy as np
    from kids_studio import media_qa as M
    # قطعات حقيقية كل 5ث؛ صفحة حول 90 (90.8 و91.3)، وقفزة هتاف عند 112.0 و113.2
    edits = [5.0 * k for k in range(1, 34)]
    det = [e for e in edits if e not in (90.0, 115.0)] + [89.8, 90.33, 112.0, 113.23]
    monkeypatch.setattr(M, "duration", lambda p: 170.0)
    monkeypatch.setattr(M, "scene_cuts", lambda p: sorted(det))
    monkeypatch.setattr(M, "luma_series", lambda p: (np.zeros(300), 30))
    monkeypatch.setattr(M, "has_audio", lambda p: False)
    codes = lambda r: {f["code"] for f in r.to_dict()["findings"] if f["level"] == "fail"}
    assert "short_shot" in codes(M.check("x.mp4", 170, photosensitivity=False))          # بلا القصة: لقطة 1.2ث وهمية
    r = M.check("x.mp4", 170, photosensitivity=False, edits=edits)
    assert "short_shot" not in codes(r)
    assert any(f["code"] == "motion_cut" for f in r.to_dict()["findings"])


# ---------- جولة الأدوات ٤: CATT يصوّت؛ نغيّر جذع rawi فقط إن اتفق CATT وlibtashkeel ضده
def test_catt_majority_vote_on_stem_vowels():
    from kids_studio import tashkeel as T
    # rawi وحده يقرأ «هَنَا»؛ المحرّكان الآخران «هُنَا» ← الأغلبية، والترقيم يبقى (CATT يحذفه من ناتجه)
    assert T.vote("تَعَالَ هَنَا!", "تَعَالَ هُنَا!", "تَعَالَ هُنَا") == "تَعَالَ هُنَا!"
    # CATT وحده يخالف ← يبقى rawi
    assert T.vote("زَهْرَةٌ", "زَهْرَةٌ", "زُهْرَةٌ") == "زَهْرَةٌ"
    # الثلاثة مختلفون ← يبقى rawi
    assert T.vote("سَأَحَاوِلُ", "سِأَحَاوِلُ", "سَأُحَاوِلُ") == "سَأَحَاوِلُ"
    # آخر الكلمة (الإعراب) من rawi، والشدة التي حذفها CATT تبقى
    assert T.vote("أُرِيدَهَا وَلَوَّحَتُ", "أُرِيدُهَا وَلَوُّحَتْ", "أُرِيدُهَا وَلُوحَتْ") == "أُرِيدُهَا وَلَوَّحَتُ"
    # الأرقام واللاتيني تُحذف من ناتج CATT فلا تفسد المطابقة
    assert T.vote("هَنَا 3 Hi هَنَا", "هُنَا 3 Hi هُنَا", "هُنَا هُنَا") == "هُنَا 3 Hi هُنَا"
    # عدد كلمات لا يتطابق ← لا تغيير
    assert T.vote("هَنَا هَنَا", "هُنَا هُنَا", "هُنَا") == "هَنَا هَنَا"


def test_tashkeel_ep007_patience_words():
    from kids_studio import tashkeel as T
    model = "مَتَى تَكَبَّرَ؟ رَكِضَتْ وَقَالَتْ سَأَصْبَرُ، إِذِنْ لَأَرَى بِرَعَمٌ وَالْمَطِرُ يُفْسِّدُ"
    out = T.merge("متى تكبرُ؟ ركضت وقالت سأصبرُ، إذن لأرى برعمٌ والمطر يفسدُ", model, model)
    assert out.split() == ["مَتَى", "تَكْبُرُ؟", "رَكَضَتْ", "وَقَالَتْ", "سَأَصْبِرُ،", "إِذَنْ", "لِأَرَى", "بُرْعُمٌ", "وَالْمَطَرُ", "يُفْسِدُ"]


# ---------- درس ep006: التشكيل على نص جديد (أفعال لم يرها الضبط: غضِب، عانَق، هتَف) وكلمات ملتبسة (عَلَم)
def test_tashkeel_stems_and_uncertain_words():
    from kids_studio import tashkeel as T
    # قواعد خالصة لا تحتاج نموذجاً: القاموس حرفاً حرفاً، والتقاء الساكنين، والحركة المكررة
    model = "غَضَبَ دَبْدُوبَ وَقَالَ: لَنَّ أُبَنِي عَنْ الْمَوَجِ وَمِنْ الْبَحْرِ"
    fb = "غَضَبَ دُبْدُوبٌ وَقَال: لَنْ أَبَنِي عَنِ الْمُوج وَمِنَ الْبَحْرِ"
    out = T.merge("غضبَ دبدوب وقال: لن أبنيَ عن الموج ومن البحر", model, fb)
    assert out.split() == ["غَضِبَ", "دَبْدُوب", "وَقَالَ:", "لَنْ", "أَبْنِيَ", "عَنِ", "الْمَوْجِ", "وَمِنَ", "الْبَحْرِ"]
    assert T._DUP.sub(r"\1", "أبنيََ") == "أبنيَ"
    # المحرّكان يختلفان على جذع «سبح»، و«علم» ملتبسة دائماً؛ وما في القاموس (عانق) أو شكّله المؤلف لا يُعرض
    u = T.disagreements("سبح وعليها علم أزرق وعانق", "سَبْحُ وَعَلَيْهَا عِلْمٌ أَزْرَقُ وَعَانِقَ", "سَبَحَ وَعَلَيْهَا عِلْمُ أَزْرَقَ وَعَانِقَ")
    assert u == ["سبح", "علم"]
    assert T.disagreements("عَلَمٌ", "عِلْمٌ", "عِلْمُ") == []


def test_tashkeel_on_unseen_ep006_text():
    """مقياس على نص لم يُضبط عليه الدمج (ep006): كان 9.9٪، وصار 5.3٪ بالقاموس وقاعدة التقاء الساكنين."""
    from kids_studio import tashkeel as T
    if not T.available() or T.engine() == "libtashkeel":
        pytest.skip("text2tashkeel غير مثبت")
    gold = [l for l in (Path(__file__).parent / "data" / "tashkeel_gold_ep006.txt").read_text(encoding="utf-8").splitlines() if l]
    assert _diac_errors(T.tashkeel, gold) < .07


# ---------- درس ep006: ذروة AAC بعد loudnorm، ومدة الرواية الحقيقية
@pytest.mark.skipif(not shutil.which("ffmpeg"), reason="ffmpeg غير مثبت")
def test_loudness_fix_falls_back_to_limiter(tmp_path, monkeypatch):
    src = tmp_path / "a.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=c=navy:s=160x90:d=2:r=30",
                    "-f", "lavfi", "-i", "sine=f=440:d=2:sample_rate=48000", "-c:v", "libx264", "-c:a", "aac", str(src)], check=True)
    real, seen, calls = media_qa.loudness, [], []
    run = media_qa._run
    monkeypatch.setattr(media_qa, "_run", lambda cmd: (calls.append(" ".join(cmd)), run(cmd))[1])

    def fake(path):          # أول قياسين بعد الإصلاح كما في ep006 الكامل: ‎+0.05 dBTP
        m = real(path)
        seen.append(path)
        if len(seen) in (2, 3):
            m["input_tp"] = "0.05"
        return m
    monkeypatch.setattr(media_qa, "loudness", fake)
    out = media_qa.fix_loudness(src, tmp_path / "b.mp4")
    assert any(media_qa.LIMITER in c for c in calls) and float(out["input_tp"]) <= T.TRUE_PEAK_MAX


def test_narration_estimate_is_calibrated(ep):
    from kids_studio import narration
    # الحركات لا تطيل القراءة، والسرعة المقيسة لصوت kareem ‎8.3 حرف/ث (كان التقدير 11 فقُطعت جملة في ep006)
    assert narration.spoken_chars("بنى دبدوب قلعةً") == narration.spoken_chars("بنى دبدوب قلعة")
    assert narration.estimate("بنى دبدوب قلعةً رمليةً كبيرة، وعليها عَلَمٌ أزرق!") > 5.2
    d = narration.measure("هتفَ دبدوب: نجحنا!")
    if d is not None:      # Piper متاح: المقيس قريب من التقدير
        assert abs(d - narration.estimate("هتفَ دبدوب: نجحنا!")) < 1.0


def test_youtube_emoji_selector_and_thumbnail_edge_tolerance():
    from kids_studio import youtube as Y, thumbnail as TH
    # 🏖️ = إيموجي + محدِّد العرض FE0F: إيموجي واحد، ولا يبقى المحدِّد في الوصف (درس ep006)
    assert Y.emojis("دبدوب 🏖️ تعلّم") == ["🏖"]
    ep = load(EP.with_name("ep006.json"))
    first = Y.build_description(ep).split("\n")[0]
    assert "️" not in first and first.startswith("دبدوب والقلعة الرملية — ")
    # وجه يتجاوز الحافة قليلاً (11 من 192 بكسل): «ملاصق للحافة» لا «خارج الصورة»
    m = {"faces": [{"who": "dabdoub", "x": 181, "y": 1039, "r": 192}, {"who": "nono", "x": 700, "y": 1015, "r": 186}],
         "boxes": [], "cast": ["dabdoub", "nono"], "W": 1080, "H": 1920, "t": 2.2, "bytes": 300_000,
         "moods": ["surprised", "worried"], "words": 2,
         "lay": {"W": 1080, "H": 1920, "faces": [], "props": []}}
    c = TH.check(m)
    assert not any("خارج الصورة" in e for e in c.errors) and any("دبدوب" in w and "ملاصق" in w for w in c.warnings)


# ---------- جولة الأدوات ٣: PySceneDetect للقطعات، وpyloudnorm لتخفيض الموسيقى التكيّفي تحت الراوي
def test_adaptive_ducking_keeps_narrator_above_music(tmp_path):
    import importlib.util, sys as _sys
    pytest.importorskip("pyloudnorm")
    spec = importlib.util.spec_from_file_location("ks_make", Path(director.__file__).parent / "engine" / "make.py")
    mk = importlib.util.module_from_spec(spec); _sys.modules["ks_make"] = mk; spec.loader.exec_module(mk)
    import numpy as np
    sr, n = mk.SR, mk.SR * 6
    t = np.arange(n) / sr
    rng = np.random.default_rng(0)
    music = np.r_[.01 * rng.standard_normal(3 * sr), .35 * rng.standard_normal(3 * sr)]   # هادئة ثم صاخبة
    voice = np.zeros(n)
    for a in (.5, 3.5):                                                                   # جملة فوق كل جزء
        k = slice(int(a * sr), int((a + 1.5) * sr)); voice[k] = .2 * np.sin(2 * np.pi * 220 * t[k])
    env = np.abs(voice) > .01
    rep = tmp_path / "d.json"
    depth = mk.duck_depths(voice, music, env, 6.0, rep)
    rows = json.loads(rep.read_text())["phrases"]
    assert len(rows) == 2 and rows[0]["duck_db"] == 6.0 and rows[1]["duck_db"] > 6.0   # الصاخبة تُخفَّض أكثر
    assert all(r["after"] >= 12.0 - .05 or r["duck_db"] == mk.DUCK_MAX_DB for r in rows)
    assert np.abs(np.diff(depth)).max() < .05                                         # بلا قفزات في العمق


def test_dialogue_metric_and_scenedetect_cuts(tmp_path):
    src = tmp_path / "a.mp4"
    # ثلاث لقطات بالخلفية نفسها تقريباً وشخصية تتغير: كاشف ffmpeg القديم يفوته بعضها
    subprocess.run(["ffmpeg", "-v", "error", "-y",
                    "-f", "lavfi", "-i", "color=c=skyblue:s=320x568:d=6:r=30",
                    "-vf", "drawbox=x=20:y=180:w=280:h=380:color=brown:t=fill:enable='lt(t,2)',"
                    "drawbox=x=20:y=180:w=280:h=380:color=white:t=fill:enable='between(t,2,4)',"
                    "drawbox=x=20:y=180:w=280:h=380:color=orange:t=fill:enable='gte(t,4)'",
                    "-c:v", "libx264", str(src)], check=True)
    cuts = media_qa.scene_cuts(src)
    pytest.importorskip("scenedetect")
    assert len(cuts) == 2 and abs(cuts[0] - 2) < .1 and abs(cuts[1] - 4) < .1
    r = media_qa.check(src, target_seconds=6, photosensitivity=False,
                       dialogue={"phrases": [{"t": 1.0, "before": 4.0, "duck_db": 6.0, "after": 10.0},
                                             {"t": 3.0, "before": 0.5, "duck_db": 9.0, "after": 9.5}]})
    assert r.metrics["dialogue_min_lu"] == 9.5 and "dialogue" in {f.code for f in r.findings}


# ---------- نسختان لكل فيديو (طلب المستخدم 2026-12): حزمة يوتيوب للحلقة الكاملة الأفقية
def test_full_episode_youtube_chapters_and_tags():
    from kids_studio import youtube as Y
    ep, sh = load("kids_studio/episodes/ep007.json"), load("kids_studio/episodes/ep007s.json")
    ch = Y.chapters(ep)
    assert ch[0][0] == 0 and len(ch) >= Y.CHAPTERS_MIN
    starts = [a for a, _ in ch] + [total_seconds(ep)]
    assert all(b - a >= Y.CHAPTER_MIN for a, b in zip(starts, starts[1:]))       # شروط يوتيوب للفصول
    assert "أغنية «صبراً صبراً»" in [n for _, n in ch]
    desc = Y.build_description(ep)
    assert "0:00 البداية" in desc and "1:10 " in desc and "فوراً" in desc
    assert Y.chapters(sh) == [] and "0:00" not in Y.build_description(sh)        # الشورتس بلا فصول
    assert "kids shorts" not in Y.build_tags(ep) and "kids shorts" in Y.build_tags(sh)
    assert not Y.check_description(ep, desc).errors
    broken = desc.replace("0:00 البداية", "0:05 البداية")
    assert Y.check_description(ep, broken).errors                               # فهرس لا يبدأ بـ 0:00 يتجاهله يوتيوب
    # فصل قصير يُدمج فيما قبله بدل أن يُبطل الفهرس كله
    short_intro = copy.deepcopy(ep)
    short_intro["segments"][1]["shots"] = short_intro["segments"][1]["shots"][:1]   # intro 5 ث
    assert all(b - a >= 10 for a, b in zip([a for a, _ in Y.chapters(short_intro)], [a for a, _ in Y.chapters(short_intro)][1:]))
    assert Y.plain("صَبْراً صَبْرًا") == "صبراً صبراً"


def test_landscape_thumbnail_for_full_episode(tmp_path):
    from PIL import Image
    from kids_studio import thumbnail
    ep = load("kids_studio/episodes/ep007.json")
    assert thumbnail.size(ep) == (1280, 720) and thumbnail.size(load("kids_studio/episodes/ep007s.json")) == (1080, 1920)
    path, m = thumbnail.render(ep, tmp_path / "t.jpg")
    assert Image.open(path).size == (1280, 720) and m["vertical"] is False
    assert all(0 <= f["x"] <= 1280 and 0 <= f["y"] <= 720 for f in m["faces"])  # الوجوه بإحداثيات الصورة لا المحرك
    c = thumbnail.check(m)
    assert not c.errors and c.score >= 90
    corner = {**m, "boxes": m["boxes"] + [{"kind": "badge", "x0": 1100, "y0": 640, "x1": 1270, "y1": 710, "fs": 70}]}
    assert any("شارة مدة" in w for w in thumbnail.check(corner).lines())       # شارة المدة في الزاوية


# ---------- دروس ep007: المظلة عند الوجه، وشخصية تعانق خارج الإطار، وكومة البذرة على الحافة، وسيناريو على حافة المدة
def test_held_umbrella_is_above_the_head():
    from playwright.sync_api import sync_playwright
    from kids_studio import review
    from kids_studio.engine import make
    from kids_studio.director import characters
    with sync_playwright() as pw:
        b, pg = make.open_page(pw)
        for fmt in ("shorts", "episode"):
            s = {"format": fmt, "characters": characters(), "scenes": [{"background": "day", "duration": 6, "tin": "cut", "tout": "cut",
                 "actors": [{"who": "dabdoub", "x": .45}, {"who": "mishmish", "x": .6}], "props": [{"kind": "umbrella", "held_by": "dabdoub"}]}]}
            lay = pg.evaluate("(s)=>window.layout(s,0,2)", s)
            bear, umb = next(f for f in lay["faces"] if f["who"] == "dabdoub"), lay["props"][0]
            assert bear["y"] - umb["y"] > 1.3 * bear["r"]       # القبة فوق الرأس (كانت تحت مركز الوجه بنصف قطر: كالمروحة)
            assert review.frame_issues(lay, 0, 2) == []
        b.close()


def test_review_flags_missing_actor_and_cut_prop_and_director_keeps_them():
    from kids_studio import review
    W, H = 1080, 1920
    face = lambda who, x: {"who": who, "x": x, "y": 1000, "r": 150}
    lay = {"W": W, "H": H, "faces": [face("nono", 400)], "props": [{"kind": "plant", "held_by": None, "x": 1050, "y": 1500, "r": 300}]}
    assert [i.kind for i in review.frame_issues(lay, 0, 1)] == ["prop_cut"]
    lay["props"][0]["x"] = 700
    assert review.frame_issues(lay, 0, 1) == []
    # المخرج: المتكلمة (ماما) والآخرون يتعانقون ← لقطة واسعة لا متوسطة عليها
    shot = {"actors": [{"who": "mishmish", "x": .35, "action": "hug"}, {"who": "nono", "x": .52, "action": "hug"}, {"who": "mama", "x": .75}],
            "lines": [{"who": "mama", "kind": "say", "text": "مع الصبر تكبر البذرة"}]}
    assert director.choose_shot(shot, "calm", False) == ("wide", None)
    quiet = copy.deepcopy(shot)
    for a in quiet["actors"]:
        a.pop("action", None)
    assert director.choose_shot(quiet, "calm", False) == ("medium", "mama")


def test_script_duration_keeps_render_margin():
    ep = load("kids_studio/episodes/ep007s.json")
    assert script_qa.check(ep).ok
    longer = copy.deepcopy(ep)
    longer["segments"][1]["shots"][0]["seconds"] += 1            # 171ث: ضمن ±1 لكن الإخراج يزيد 0.1ث فيُرفض الفيديو
    r = script_qa.check(longer)
    assert not r.ok and any("حافة" in m for m in r.text("x").splitlines())


def test_no_close_up_on_umbrella_holder():
    from kids_studio import review
    shot = {"actors": [{"who": "mishmish", "x": .5, "mood": "thinking"}], "props": [{"kind": "umbrella", "held_by": "mishmish"}],
            "lines": [{"who": "mishmish", "kind": "say", "text": "إذن أنتظر"}]}
    assert director.choose_shot(shot, "act2", False) == ("medium", "mishmish")
    lay = {"W": 1920, "H": 1080, "faces": [], "props": [{"kind": "umbrella", "held_by": "mishmish", "x": 900, "y": 60, "r": 250}]}
    assert [i.kind for i in review.frame_issues(lay, 0, 1)] == ["prop_cut"]


# ---------- مراجعة الشخصيات والحركة ١ (بعد ep008): قواعد الفحص تلتقط ما رأيناه في المحرك القديم
def test_cast_review_rules_catch_old_engine_numbers():
    from kids_studio import cast
    cast_ = {"nono": {"kind": "rabbit"}, "lamaa": {"kind": "star"}}
    old = [{"who": "nono", "action": "idle", "motion": .004, "pop": 0, "thin": 0, "min_w": .96, "ghost": 0},
           {"who": "nono", "action": "hop", "motion": .145, "pop": .686, "thin": 0, "min_w": .81, "ghost": .09},
           {"who": "nono", "action": "spin", "motion": .006, "pop": .001, "thin": .36, "min_w": .21, "ghost": .003},
           {"who": "nono", "action": "wave", "motion": .004, "pop": 0, "thin": 0, "min_w": .96, "ghost": 0},
           {"who": "lamaa", "action": "idle", "motion": .012, "pop": 0, "thin": 0, "min_w": .96, "ghost": 0},
           {"who": "lamaa", "action": "wave", "motion": .012, "pop": 0, "thin": 0, "min_w": .96, "ghost": 0}]
    found = cast.issues(cast.add_life(old), cast_)
    assert any("hop" in x and "قفزة مفاجئة" in x for x in found)
    assert any("hop" in x and "مزدوج" in x for x in found)
    assert any("spin" in x and "خط رفيع" in x for x in found)
    assert any("wave" in x and "تمثالاً" in x for x in found)
    assert any("لمعة" in x and "تمثالاً" in x for x in found)   # منذ المراجعة ٢ النجمة أيضاً تومئ بجسدها (كانت معفاة)
    ep = {"segments": [{"shots": [{"actors": [{"who": "nono", "action": "hop", "mood": "proud"}, {"who": "lamaa"}]}]}]}
    use = cast.usage(ep)
    assert use["action:hop"] == 1 and use["action:idle"] == 1 and use["mood:proud"] == 1


# ---------- المحرك بعد المراجعة: قفز بلا طقطقة ولا شبح، دوران يُقرأ، وجسد يشارك في الإيماءة
def test_cast_motion_passes_review():
    from playwright.sync_api import sync_playwright
    from kids_studio import cast
    from kids_studio.director import characters
    from kids_studio.engine import make
    with sync_playwright() as pw:
        b, pg = make.open_page(pw)
        rows = cast.review(pg, characters(), who=["nono"], secs=2,
                           actions=("idle", "hop", "jump", "spin") + cast.GESTURES)
        b.close()
    by = {r["action"]: r for r in rows}
    assert cast.issues(rows, characters()) == []
    assert by["hop"]["pop"] < .35 and by["jump"]["pop"] < .3          # كانا 0.69 و0.41
    assert by["spin"]["thin"] < .1 and by["spin"]["min_w"] > .4        # كان 36٪ من الوقت خطاً رفيعاً بعرض 0.21
    assert min(by[g]["life"] for g in cast.GESTURES) >= 1.8            # كانت كلها 1.0


# ---------- التعبير «فخور» يُقرأ ثقةً وفرحاً لا سخرية: العينان مفتوحتان (كانتا نصف مغمضتين بابتسامة جانبية)
def test_proud_face_has_open_eyes():
    import io
    import numpy as np
    from PIL import Image
    from playwright.sync_api import sync_playwright
    from kids_studio import cast
    from kids_studio.director import characters
    from kids_studio.engine import make
    ch = characters()

    def eyes(mood):
        st = cast.scene(ch, "dabdoub", mood=mood, shot="close")
        f = pg.evaluate(cast._RAW, [st, 1.3, "dabdoub"])[-1]
        a = np.asarray(Image.open(io.BytesIO(make.grab(pg, st, 0, 1.3))).convert("RGB")).astype(int)
        x, y, r = int(f[0]), int(f[1]), f[2]
        box = a[int(y - .6 * r):int(y + .25 * r), int(x - .9 * r):int(x + .9 * r)]
        return int(((box > 235).all(2)).sum())                         # بياض العينين (الدب بنّي: لا أبيض غيره هنا)
    with sync_playwright() as pw:
        b, pg = make.open_page(pw)
        happy, proud = eyes("happy"), eyes("proud")
        b.close()
    assert proud > .85 * happy


# ---------- من أداة المستخدم khayal-studio: بتلات وثلج وشهاب، داخل الإطار الأفقي والعمودي
def test_khayal_effects_render_in_both_formats():
    import io
    import numpy as np
    from PIL import Image
    from playwright.sync_api import sync_playwright
    from kids_studio.engine import make
    from kids_studio.director import characters
    assert {"petals", "snow", "shooting_star"} <= bible.EFFECTS

    def story(fx, fmt, bg="forest", tod="day"):
        sc = {"background": bg, "tod": tod, "duration": 6, "effects": fx, "actors": [{"who": "dabdoub", "x": .5}], "props": []}
        return {"format": fmt, "characters": characters(), "scenes": [sc]}

    def pix(st, t=2.6):
        return np.asarray(Image.open(io.BytesIO(make.grab(pg, st, 0, t))).convert("RGB")).astype(int)
    white = lambda a: int(((a.min(2) > 185) & (a.max(2) - a.min(2) < 45)).sum())   # أبيض/أبيض شفاف فوق الأخضر
    pink = lambda a: int(((a[..., 0] > 240) & (a[..., 1] > 140) & (a[..., 1] < 215) & (a[..., 2] > 180)).sum())
    with sync_playwright() as pw:
        b, pg = make.open_page(pw)
        for fmt in ("episode", "shorts"):
            assert white(pix(story(["snow"], fmt))) > white(pix(story([], fmt))) + 1500
            assert pink(pix(story(["petals"], fmt, "day"))) > pink(pix(story([], fmt, "day"))) + 100
            night = story(["shooting_star"], fmt, tod="night")
            assert white(pix(night, 2.6)) > white(pix(night, .5)) + 50     # الشهاب يعبر السماء بعد ربع المشهد
        b.close()


# ---------- مشاهدة الحلقة (من فكرة letmewatch): الخط الزمني من القصة واللحظات التي حذّر منها الفحص
def test_watch_timeline_and_flagged_times():
    from kids_studio import watch
    ep = {"segments": [{"kind": "hook", "shots": [{"seconds": 6, "note": "n1", "narration": "جملة"}]},
                       {"kind": "act1", "shots": [{"seconds": 5, "lines": [{"text": "أهلاً"}]}, {"seconds": 4}]}]}
    tl = watch.timeline(ep)
    assert [(s["n"], s["t0"], s["t1"], s["segment"]) for s in tl] == [(0, 0, 6, "hook"), (1, 6, 11, "act1"), (2, 11, 15, "act1")]
    assert tl[1]["lines"] == "أهلاً"
    qa = {"video": {"findings": [{"message": "3 حركة كبيرة داخل لقطة رآها الكاشف قطعاً (عند 206.0, 207.2, 208.2ث)"},
                                 {"message": "4 مقطع انتقال قصير"}]}}
    assert watch.flagged_times(qa) == [206.0, 207.2, 208.2]
    assert watch.flagged_times(None) == [] and watch.stamp(83.4) == "01:23.4"


# ---------- درس ep008 (٢): الجار «نصفه خارج» في اللقطة الأفقية المتوسطة — الوجه كامل لكن الجسد والفانوس مقطوعان
def test_review_flags_clipped_body_and_held_prop():
    from kids_studio import review
    lay = lambda faces, props=(): {"W": 1920, "H": 1080, "faces": faces, "props": list(props)}
    nono = {"who": "nono", "x": 143, "y": 560, "r": 169}            # لقطة 24 في ep008 قبل الإصلاح: الوجه داخل الإطار، الأذن والكتف خارجه
    assert [i.kind for i in review.frame_issues(lay([nono]), 0, 3)] == ["edge"]
    assert review.frame_issues(lay([{**nono, "x": 314}]), 0, 3) == []
    lantern = {"kind": "lantern", "held_by": "nono", "x": 1900, "y": 600, "r": 99}
    assert [i.kind for i in review.frame_issues(lay([], [lantern]), 0, 3)] == ["prop_cut"]
    assert review.frame_issues(lay([], [{**lantern, "x": 1690}]), 0, 3) == []


def test_landscape_medium_shot_keeps_neighbour_and_lantern_whole():
    """لقطة 24 من ep008: ماما في البؤرة ونونو يحمل الفانوس عند x=.3 — كانت الكاميرا تتركه مقطوعاً عند الحافة اليسرى."""
    from playwright.sync_api import sync_playwright
    from kids_studio import review
    from kids_studio.engine import make
    from kids_studio.director import characters
    sc = {"background": "forest", "tod": "night", "duration": 6, "shot": "medium", "focus": "mama", "tin": "cut", "tout": "cut",
          "actors": [{"who": "mama", "x": .6}, {"who": "nono", "x": .3, "mood": "worried"}],
          "props": [{"kind": "lantern", "held_by": "nono", "level": 0}]}
    story = {"format": "episode", "characters": characters(), "scenes": [sc]}
    with sync_playwright() as p:
        b, pg = make.open_page(p)
        issues = review.story_issues(story, pg)
        lay = pg.evaluate("([s,i,t])=>window.layout(s,i,t)", [story, 0, 3])
        b.close()
    assert issues == []
    nono = next(f for f in lay["faces"] if f["who"] == "nono")
    assert nono["x"] - review.SIL * nono["r"] >= 0                     # كان x=143 مع r=169: الأذن والكتف خارج الإطار
    lantern = next(q for q in lay["props"] if q["kind"] == "lantern")
    assert lantern["x"] - lantern["r"] >= 0


# ---------- قوس الصوت: الهدوء قبل النوم أهدأ من القصة (كان الأعلى صوتاً في ep008s: ‎−13.4 LUFS)
def test_narration_level_arc_makes_calm_softest():
    import numpy as np
    from kids_studio import narration
    rng = np.random.default_rng(3)
    raw = rng.normal(0, .3, 24000).astype(np.float32)
    rms = lambda s: float(np.sqrt((s ** 2).mean()))
    assert abs(rms(narration.level(raw.copy(), "act1")) - narration.NARR_RMS) < 1e-3
    db = lambda kind: 20 * np.log10(rms(narration.level(raw.copy(), kind)) / narration.NARR_RMS)
    assert abs(db("calm") + 2.5) < .05 and abs(db("outro") + 1.5) < .05
    assert db("calm") < db("outro") < 0 and abs(db("song_a")) < 1e-4
    assert len(narration.level(np.zeros(0, dtype=np.float32), "calm")) == 0


# ---------- انزلاق القدم: القدم المرتكزة لا تتزحلق أثناء المشي
def test_cast_walk_has_no_foot_slide():
    from playwright.sync_api import sync_playwright
    from kids_studio import cast
    from kids_studio.director import characters
    from kids_studio.engine import make
    ch = characters()
    with sync_playwright() as pw:
        b, pg = make.open_page(pw)
        s = cast.slide(pg, ch, "nono", secs=1.5)
        rows = cast.review(pg, ch, who=["dabdoub"], actions=("walk",), secs=1.5)
        b.close()
    assert 0 <= s <= cast.LIMITS["slide"]
    assert rows[0]["slide"] is not None and rows[0]["slide"] <= cast.LIMITS["slide"]
    assert cast.issues(rows, ch) == []
    assert cast.issues([{**rows[0], "slide": .2}], ch) and "تنزلق" in cast.issues([{**rows[0], "slide": .2}], ch)[0]


def test_shorts_wide_three_shot_keeps_end_silhouettes_whole():
    """لقطة 17 من ep008s: ثلاثة يمشون معاً في الشورتس — كانت ذراع دبدوب وأذنه عند الحافة اليمنى مقصوصتين مع الدفع للأمام."""
    from playwright.sync_api import sync_playwright
    from kids_studio import review
    from kids_studio.engine import make
    from kids_studio.director import characters
    sc = {"background": "forest", "tod": "night", "duration": 5, "tin": "cut", "tout": "cut",
          "actors": [{"who": "nono", "x": .35, "action": "walk"}, {"who": "mishmish", "x": .5, "action": "walk"}, {"who": "dabdoub", "x": .65, "action": "walk"}],
          "props": [{"kind": "lantern", "held_by": "nono", "level": 1}]}
    story = {"format": "shorts", "characters": characters(), "scenes": [sc]}
    with sync_playwright() as p:
        b, pg = make.open_page(p)
        issues = review.story_issues(story, pg)
        lay = pg.evaluate("([s,i,t])=>window.layout(s,i,t)", [story, 0, 4.9])
        b.close()
    assert issues == []
    for f in lay["faces"]:
        assert f["x"] - review.SIL * f["r"] >= -review.SIL_CLIP * f["r"] and f["x"] + review.SIL * f["r"] <= lay["W"] + review.SIL_CLIP * f["r"]


# ---------- جولة الأدوات ٥: تباين نص الصورة المصغّرة مع ما خلفه (wcag-contrast-ratio، MIT، مضمّن)
def test_thumbnail_text_contrast_measured_with_wcag():
    from PIL import Image
    from kids_studio import thumbnail
    from kids_studio.vendor import wcag_contrast_ratio as wcag
    assert wcag.passes_AA(wcag.rgb((1, 1, 1), (0, 0, 0)))
    assert round(wcag.rgb((1, 1, 1), (0, 0, 0)), 1) == 21.0
    box = {"kind": "head", "x0": 0, "y0": 0, "x1": 100, "y1": 50, "fs": 40}
    light = thumbnail.text_contrast(Image.new("RGB", (200, 100), (235, 245, 255)), box, 1.0)   # سماء الثلج
    night = thumbnail.text_contrast(Image.new("RGB", (200, 100), (20, 24, 60)), box, 1.0)      # سماء الليل
    mid = thumbnail.text_contrast(Image.new("RGB", (200, 100), (120, 100, 150)), box, 1.0)     # بنفسجي متوسط: أسوأ حالة
    assert light["edge"] >= 3 > light["fill"] and night["fill"] >= 3 > night["edge"]
    # الأصفر بحافة بنفسجية داكنة تصميم يضمن 3.4 على الأقل مع أي خلفية (أسوأها بين اللونين)؛ الفحص يحرس تغيير الألوان مستقبلاً
    assert max(mid.values()) >= thumbnail.MIN_CONTRAST
    f = [{"who": "nono", "x": 540, "y": 900, "r": 220}]
    base = {"faces": f, "boxes": [], "lay": {"W": 1080, "H": 1920, "faces": f, "props": []}, "t": 1, "cast": ["nono"], "W": 1080, "H": 1920, "vertical": True,
            "bytes": 1000, "moods": ["laugh"], "words": 2, "props": []}
    assert thumbnail.check({**base, "contrast": [light]}).warnings == []
    assert any("تباين" in w for w in thumbnail.check({**base, "contrast": [{"fill": 1.6, "edge": 1.4}]}).warnings)


# ---------- درس ep009: غرض في اليد مع حركة تشغل اليدين → تحذير مبكر في check (المراجعة كانت تراه بعد الرسم فقط)
def test_check_warns_held_prop_in_two_hand_gesture(ep):
    shot = ep["segments"][2]["shots"][0]
    shot["actors"][0]["action"] = "clap"
    shot["props"] = [{"kind": "cup", "held_by": shot["actors"][0]["who"]}]
    r = script_qa.check(ep)
    w = [f for f in r.findings if f.code == "prop_gesture"]
    assert w and w[0].level == "warn" and "clap" in w[0].message
    shot["actors"][0]["action"] = "point"
    assert "prop_gesture" not in codes(script_qa.check(ep))


# ---------- مرشّح أسماء القنوات الأخرى يطابق كلمات كاملة (كان «دورا» يُمسك داخل «الدوران»)
def test_brand_filter_matches_whole_words():
    from kids_studio import youtube as Y
    assert Y._brand_hits("ثم نتعلم الدوران معاً") == []
    assert Y._brand_hits("أغاني دورا للأطفال") == ["دورا"]
    assert Y._brand_hits("مثل كوكوميلون وبيبي شارك") == ["كوكوميلون", "بيبي شارك"]
    assert Y._brand_hits("like paw patrol") == ["paw patrol"]
    assert Y._brand_hits("ولدورا") == ["دورا"]            # مع سابقة و+ل


# ---------- مراجعة الشخصيات ٢: النجمتان تومئان بالجسد كله (كانت life ≈ 1.0 في كل إيماءة: تطفوان فقط)
def test_star_gestures_move_the_whole_body():
    from playwright.sync_api import sync_playwright
    from kids_studio import cast
    from kids_studio.director import characters
    from kids_studio.engine import make
    with sync_playwright() as pw:
        b, pg = make.open_page(pw)
        rows = cast.review(pg, characters(), who=["lamaa"], secs=2, actions=("idle",) + cast.GESTURES)
        b.close()
    by = {r["action"]: r for r in rows}
    assert cast.issues(rows, characters()) == []                      # النجوم لم تعد معفاة من life
    assert min(by[g]["life"] for g in cast.GESTURES) >= 1.8            # كانت 0.98–1.03
    assert max(by[g]["pop"] for g in cast.GESTURES) < .35              # الإيماءة لا تطقطق


# ---------- درس ep010: الحيّ يرسم وقت اليوم بنفسه (كان يتحوّل إلى حديقة الغروب/الليل مساءً)
def test_village_draws_its_own_time_of_day():
    import io
    import numpy as np
    from PIL import Image
    from playwright.sync_api import sync_playwright
    from kids_studio.engine import make
    from kids_studio.director import characters
    assert bible.PLACES["village"]["bg"] == "village"
    def grab(pg, tod, fmt="episode"):
        sc = {"background": "village", "tod": tod, "duration": 6, "tin": "cut", "tout": "cut", "actors": [{"who": "dabdoub", "x": .5}]}
        return np.asarray(Image.open(io.BytesIO(make.grab(pg, {"format": fmt, "characters": characters(), "scenes": [sc]}, 0, 2))).convert("L"))
    with sync_playwright() as pw:
        b, pg = make.open_page(pw)
        day, eve, night, night_v = grab(pg, "day"), grab(pg, "evening"), grab(pg, "night"), grab(pg, "night", "shorts")
        b.close()
    sky = lambda im: im[: im.shape[0] // 3, :].mean()
    assert sky(day) > sky(eve) > sky(night)                     # السماء تُظلم مع الوقت
    assert sky(night) < 90 < sky(day)
    assert (night_v[: night_v.shape[0] * 2 // 5] > 200).sum() > 800   # القمر داخل الإطار العمودي


# ---------- جولة الأدوات ٦ (bezier-easing): دخول الإيماءة بسرعة صفر وتحضير صغير، لا طقطقة عند بدئها
def test_gesture_entry_has_no_pop():
    import math
    from playwright.sync_api import sync_playwright
    from kids_studio import cast
    from kids_studio.director import characters
    from kids_studio.engine import make
    RAW = "([s,t,w])=>{window.layout(s,0,t);const L=LAYOUT.faces.filter(f=>f.who===w).slice(-1)[0];return [L.x,L.y,L.r]}"
    C = characters()
    with sync_playwright() as pw:
        b, pg = make.open_page(pw)
        assert pg.evaluate("typeof BezierEasing") == "function"
        pops = {}
        for a in ("wave", "point", "arms_up"):
            st = cast.scene(C, "nono", a)
            pts = [pg.evaluate(RAW, [st, .02 + k / 30, "nono"]) for k in range(24)]
            v = [math.hypot(q[0] - p[0], q[1] - p[1]) / p[2] for p, q in zip(pts, pts[1:])]
            pops[a] = max(abs(y - x) for x, y in zip(v, v[1:]))
        b.close()
    assert max(pops.values()) < .03, pops          # كانت 0.044–0.075 مع easeOutBack


# ---------- درس ep010: فقاعة الصورة المصغّرة فوق كلمات العنوان تُرفض
def test_thumbnail_badge_over_headline_is_flagged():
    from kids_studio import thumbnail as TH
    base = {"faces": [{"who": "nono", "x": 540, "y": 1100, "r": 200}], "props": [], "lay": {"W": 1080, "H": 1920, "faces": [], "props": [], "feet": []},
            "t": 2, "W": 1080, "H": 1920, "vertical": True, "bytes": 300000, "contrast": [{"fill": 6, "edge": 6}],
            "moods": ["laugh"], "words": 2, "cast": ["nono"]}
    head = {"kind": "head", "x0": 300, "y0": 40, "x1": 1000, "y1": 330, "fs": 132}
    over = dict(base, boxes=[head, {"kind": "badge", "x0": 820, "y0": 60, "x1": 1040, "y1": 200, "fs": 60}])
    clear = dict(base, boxes=[head, {"kind": "badge", "x0": 820, "y0": 400, "x1": 1040, "y1": 540, "fs": 60}])
    assert any("تغطي كلمات العنوان" in e for e in TH.check(over).errors)
    assert not any("تغطي كلمات العنوان" in e for e in TH.check(clear).errors)

def test_thumbnail_attention_finds_the_face_and_flags_a_background_peak(tmp_path):
    """جولة الأدوات ٨ (pySaliencyMap، MIT): خريطة البروز تجد القرص الملوّن الوحيد في صورة رمادية؛ إن كان داخل دائرة
    الوجه فالذروة «face» وحصة الوجه كبيرة، وإن كان بعيداً عن الوجوه والنص فالفحص يحذّر «على الخلفية»."""
    from PIL import Image, ImageDraw
    from kids_studio import thumbnail as TH
    im = Image.new("RGB", (640, 360), (120, 120, 120)); ImageDraw.Draw(im).ellipse((420, 120, 540, 240), fill=(255, 40, 40))
    p = tmp_path / "t.jpg"; im.save(p)
    face_on = [{"who": "nono", "x": 480, "y": 180, "r": 70}]
    a = TH.attention(p, face_on, [], 640, 360)
    assert a["peak_on"] == "face" and a["faces"] > .25, a
    face_off = [{"who": "nono", "x": 120, "y": 180, "r": 70}]
    b = TH.attention(p, face_off, [], 640, 360)
    assert b["peak_on"] == "background" and b["faces"] < a["faces"], b
    base = {"faces": face_off, "props": [], "lay": {"W": 1920, "H": 1080, "faces": [], "props": [], "feet": []}, "t": 2, "W": 640, "H": 360,
            "vertical": False, "bytes": 1000, "contrast": [{"fill": 6, "edge": 6}], "moods": ["laugh"], "words": 2, "cast": ["nono"], "boxes": []}
    assert any("على الخلفية" in w for w in TH.check(dict(base, attention=b)).warnings)
    assert not any("على الخلفية" in w for w in TH.check(dict(base, faces=face_on, attention=a)).warnings)


# ---------- المراجعة اليومية للأدوات (2026-12-18): لا مكتبة GPL مربوطة بكودنا
def test_piper_is_a_separate_program_not_an_import(monkeypatch, tmp_path):
    from kids_studio import voice
    monkeypatch.delenv("KIDS_STUDIO_PIPER_LIB", raising=False)
    fake = tmp_path / "piper"
    fake.write_text("#!/bin/sh\nexit 0\n")
    monkeypatch.setenv("KIDS_STUDIO_PIPER", str(fake))
    P, Cfg = voice._piper()
    assert P is voice._CliVoice and Cfg is voice._CliConfig
    v = P.load(tmp_path / "m.onnx")
    cmd = v.command(tmp_path / "o.wav", Cfg(length_scale=1.18, noise_scale=.55, noise_w_scale=.7))
    assert cmd[0] == str(fake) and cmd[1:3] == ["-m", str(tmp_path / "m.onnx")]
    assert cmd[cmd.index("--length-scale") + 1] == "1.18" and "--noise-w-scale" in cmd
    # بلا الأمر piper: «غير متاح» برسالة واضحة، لا استيراد
    monkeypatch.setenv("KIDS_STUDIO_PIPER", str(tmp_path / "missing"))
    monkeypatch.setattr(voice.shutil, "which", lambda _: None)
    monkeypatch.setattr(voice.sys, "executable", str(tmp_path / "elsewhere" / "py"))
    ok, why = voice.available()
    assert not ok and "piper" in why


def test_polish_chain_is_gpl_free_and_keeps_the_shape(monkeypatch):
    import sys
    import numpy as np
    from kids_studio import polish, voice
    from kids_studio.music import SR
    monkeypatch.delenv("KIDS_STUDIO_POLISH", raising=False)
    # اختبار آخر (صدى الأوركسترا) قد يكون استورد pedalboard قبلنا؛ نُخرجه مؤقتاً من sys.modules
    # حتى يقيس التأكيد أدناه ما استوردته سلسلة voice.polish نفسها لا ترتيب الاختبارات.
    monkeypatch.delitem(sys.modules, "pedalboard", raising=False)
    t = np.arange(int(2.0 * SR)) / SR
    # صوت تجريبي: نغمة منخفضة (300 Hz) وأخرى في نطاق الحروف (3200 Hz) وإزاحة مستمرة، ونصفه الثاني أعلى بـ12 dB
    sig = 0.2 * np.sin(2 * np.pi * 300 * t) + 0.2 * np.sin(2 * np.pi * 3200 * t) + 0.15
    sig[len(sig) // 2:] *= 4.0
    out = voice.polish(sig, "narrator")
    assert "pedalboard" not in sys.modules
    assert len(out) == len(sig) and np.isfinite(out).all()
    assert abs(out.mean()) < 0.01 * abs(sig.mean())                      # المرشح العالي أزال الإزاحة
    spec_in, spec_out = np.abs(np.fft.rfft(sig)), np.abs(np.fft.rfft(out))
    f = np.fft.rfftfreq(len(sig), 1 / SR)
    band = lambda s, lo, hi: (s[(f >= lo) & (f < hi)] ** 2).sum()
    gain_hi = 10 * np.log10(band(spec_out, 3000, 3400) / band(spec_in, 3000, 3400))
    gain_lo = 10 * np.log10(band(spec_out, 250, 350) / band(spec_in, 250, 350))
    assert gain_hi - gain_lo > 3.0                                         # 3200 Hz رُفع نسبةً إلى 300 Hz
    # الضاغط يقلّص فرق المستوى بين النصف الهادئ والنصف العالي (12 dB → أقل من 8)
    rms = lambda x: np.sqrt((x ** 2).mean())
    half = len(sig) // 2
    assert 20 * np.log10(rms(out[half + SR // 4:]) / rms(out[SR // 4: half])) < 8.0
    assert polish.compress(np.zeros(0), SR).size == 0
    # الغرفة تترك ذيلاً قصيراً بعد توقف الصوت، ولا يزيد على 0.5 ثانية
    burst = np.zeros(SR); burst[: SR // 10] = np.sin(2 * np.pi * 1000 * t[: SR // 10])
    tail = polish.reverb(burst, SR, wet=0.10)
    assert np.abs(tail[SR // 10 + SR // 100: SR // 10 + SR // 5]).max() > 1e-3
    assert np.abs(tail[SR // 10 + SR // 2:]).max() < 1e-3


def test_face_distinctness_uses_perceptual_hash_at_phone_size():
    """الجولة ٧ (ImageHash، BSD-2): dHash 16×16 على 64 بكسل. تعبيران متطابقان مسافتهما 0 ويُبلَّغ عنهما؛
    تغيير الفم وحده (ابتسامة → موجة قلق) يبعد أكثر من تغيير لا شيء، والوجه المختلف كلياً أبعد من الحد."""
    from PIL import Image, ImageDraw
    from kids_studio import cast
    def face(mouth):
        im = Image.new("RGB", (200, 200), "white"); d = ImageDraw.Draw(im)
        d.ellipse((20, 20, 180, 180), fill="#ffd43b"); d.ellipse((60, 70, 85, 100), fill="black"); d.ellipse((115, 70, 140, 100), fill="black")
        if mouth == "smile": d.arc((60, 90, 140, 150), 10, 170, fill="black", width=8)
        else:
            for x in range(60, 140, 4): d.line((x, 130 + (6 if (x // 4) % 2 else -6), x + 4, 130 + (-6 if (x // 4) % 2 else 6)), fill="black", width=8)
        return im
    other = Image.new("RGB", (200, 200), "white"); ImageDraw.Draw(other).rectangle((40, 40, 160, 160), fill="black")
    rows = cast.face_distances({"happy": face("smile"), "proud": face("smile"), "worried": face("wave"), "surprised": other})
    got = {(x, y): dd for x, y, dd in rows}
    assert got[("happy", "proud")] == 0
    assert 0 < got[("happy", "worried")] < got[("happy", "surprised")]
    assert got[("happy", "surprised")] >= cast.FACE_DIST_MIN
    found = cast.similar_faces({"nono": rows})
    assert len(found) >= 1 and "happy" in found[0] and "proud" in found[0]


def test_star_sad_family_faces_read_apart_and_animals_keep_pupils():
    """المراجعة ٤ (ep011): وجه النجمة الحزين/القلق/الباكي كان يُقرأ كالسعيد من بعيد (dHash 12–24 بتاً)؛ بعد تضخيم الحاجبين
    والفم وإغماض العين الباكية صار ≥ الحد. وتبقى بؤبؤة الأرنب مرسومة (تعليق عربي ابتلع نداء الرسم مرة فاختفت البؤبؤات كلها)."""
    from playwright.sync_api import sync_playwright
    from kids_studio import cast
    from kids_studio.engine import make
    C = director.characters()
    faces = {}
    with sync_playwright() as p:
        b, pg = make.open_page(p)
        for who in ("mama", "nono"):
            for m in ("happy", "sad", "worried", "crying"):
                st = cast.scene(C, who, mood=m, shot="close")
                f = pg.evaluate(cast._RAW, [st, 1.3, who])[-1]; R = f[2]
                faces.setdefault(who, {})[m] = cast._grab(pg, st, 1.3).crop((int(f[0] - R), int(f[1] - R), int(f[0] + R), int(f[1] + R)))
        b.close()
    dist = {who: cast.face_distances(fs) for who, fs in faces.items()}
    assert not cast.similar_faces({"mama": dist["mama"]}), dist["mama"]
    # بؤبؤة الأرنب: بكسلات داكنة داخل بياض العين (في الربع الأعلى من لبّ الوجه)
    eye = faces["nono"]["happy"]; w, h = eye.size
    core = eye.crop((int(w * .25), int(h * .3), int(w * .75), int(h * .55)))
    assert sum(1 for px in core.get_flattened_data() if max(px) < 70) > 60


def test_bubble_stays_inside_vertical_camera_frame():
    """درس ep011s: فقاعة «؟» فوق دبدوب على x=.7 كانت تخرج عن الإطار العمودي لأن اختبار القلب استخدم عرض العالم W لا إطار الكاميرا."""
    from playwright.sync_api import sync_playwright
    from kids_studio.engine import make
    sc = {"background": "room", "duration": 6, "shot": "medium", "focus": "dabdoub", "still": True, "nofg": True, "props": [],
          "actors": [{"who": "nono", "x": .3, "mood": "worried"}, {"who": "dabdoub", "x": .7, "mood": "thinking", "bubble": "?"}]}
    story = {"format": "shorts", "characters": director.characters(), "scenes": [sc]}
    with sync_playwright() as p:
        b, pg = make.open_page(p)
        lay = pg.evaluate("([s,i,t])=>window.layout(s,i,t)", [story, 0, 1.5])
        b.close()
    assert lay["bubbles"], "المحرك يسجّل الفقاعة في LAYOUT"
    bub = lay["bubbles"][0]
    assert bub["who"] == "dabdoub" and bub["r"] > 0
    assert bub["x"] - bub["r"] * .5 >= 0 and bub["x"] + bub["r"] * .5 <= 1080, bub


def test_review_flags_silhouette_overlap_of_four_in_vertical_frame():
    """درس ep010s: أربع شخصيات في الإطار العمودي تتداخل أجسادها (0.21–0.24 في القياس) وإن كانت الوجوه كلها ظاهرة؛
    ثلاث شخصيات على .25/.5/.75 لا تتداخل."""
    from kids_studio import review
    face = lambda who, x, r=120: {"who": who, "x": x, "y": 1000, "r": r}
    four = {"W": 1080, "H": 1920, "faces": [face("nono", 238), face("mishmish", 454), face("lamaa", 648, 100), face("dabdoub", 864)], "props": []}
    kinds = [i.kind for i in review.frame_issues(four, 1, 1.5)]
    assert "overlap" in kinds and "crowded" not in kinds
    assert review.body_overlap(face("nono", 238), face("mishmish", 454)) > review.SIL_OVERLAP
    three = {"W": 1080, "H": 1920, "faces": [face("nono", 270, 100), face("mishmish", 540, 100), face("dabdoub", 810, 100)], "props": []}
    assert not [i for i in review.frame_issues(three, 1, 1.5) if i.kind == "overlap"]
    # لا تداخل حين لا يتقاطع الجسدان رأسياً (نجمة تطير فوق الرؤوس)
    assert review.body_overlap(face("nono", 500), {"who": "lamaa", "x": 560, "y": 200, "r": 80}) == 0


def test_review_ignores_overlap_of_an_actor_still_entering(monkeypatch):
    """ep011s اللقطة 13: لمعة تطير من .28 إلى .555 وتمرّ أمام نونو لحظة؛ تداخل الدخول مقصود فلا يُبلَّغ عنه قبل الوصول،
    لكن التداخل بعد الوصول (k ≥ .6) يبقى مُبلَّغاً."""
    from kids_studio import review
    sc = {"duration": 6, "actors": [{"who": "lamaa", "x": .55, "from": .28, "action": "hop"}, {"who": "nono", "x": .39}]}
    story = {"scenes": [sc]}
    face = lambda who, x: {"who": who, "x": x, "y": 1000, "r": 120}
    class PG:
        def evaluate(self, _js, args):
            t = args[2]
            return {"W": 1080, "H": 1920, "props": [], "bubbles": [],
                    "faces": [face("lamaa", 500 if t < 3.5 else 900), face("nono", 350)]}   # 500/350: تداخل أجساد لا تراكب وجوه
    issues = review.story_issues(story, PG())
    assert not [i for i in issues if i.kind == "overlap"], issues
    sc["actors"][0].pop("from")
    assert [i.kind for i in review.story_issues(story, PG()) if i.kind == "overlap"] == ["overlap"]


def test_review_flags_bubble_cut_at_frame_edge():
    """درس ep011s: فقاعة «؟» فوق دبدوب (x=.7) خرجت عن الإطار العمودي؛ المحرك يسجّل الفقاعات في LAYOUT والمراجعة تبلّغ عنها."""
    from kids_studio import review
    lay = {"W": 1080, "H": 1920, "faces": [{"who": "dabdoub", "x": 760, "y": 1000, "r": 120}], "props": [],
           "bubbles": [{"who": "dabdoub", "x": 1040, "y": 600, "r": 104}]}
    assert [i.kind for i in review.frame_issues(lay, 3, 1.5)] == ["bubble_cut"]
    lay["bubbles"][0]["x"] = 880
    assert not review.frame_issues(lay, 3, 1.5)


def test_parent_question_drops_the_address_to_the_viewer():
    """سؤال الأهل في الوصف: الأهل هم من يسألون، فلا يبقى «وأنتَ،» ولا «يا أصدقائي،» (ep012)."""
    from kids_studio import youtube
    assert youtube._parent_question("وأنتَ، ماذا تفعلُ إذا أسقطتَ شيئاً؟") == "ماذا تفعل إذا أسقطت شيئا؟"
    assert youtube._parent_question("يا أصدقائي، وأنتِ ماذا تحبين؟") == "ماذا تحبين؟"
    assert youtube._parent_question("هل تساعدُ ماما؟") == "هل تساعد ماما؟"


# ---------- مراجعة الشخصيات ٥ (ep012): «مسح الأرض» كان يُرسم بإيماءة wipe (مسح الدموع) فبدا الأصدقاء يبكون.
# scrub: اليد الأمامية تكنس قرب القدمين والجذع ينحني؛ wipe تبقى عند الوجه
def test_scrub_gesture_reaches_the_floor_and_moves_the_body():
    from playwright.sync_api import sync_playwright
    from kids_studio import cast
    from kids_studio.director import characters
    from kids_studio.engine import make
    RAW = ("([s,t,w])=>{const L=window.layout(s,0,t);const f=L.faces.filter(f=>f.who===w).slice(-1)[0];"
           "const fy=Math.max(...L.feet.filter(q=>q.who===w).map(q=>q.y));const h=L.hands.filter(q=>q.who===w&&q.sx>0)[0];return (fy-h.y)/f.r}")
    C = characters()
    with sync_playwright() as pw:
        b, pg = make.open_page(pw)
        above = {a: [pg.evaluate(RAW, [cast.scene(C, "dabdoub", a), .8 + k * .15, "dabdoub"]) for k in range(8)] for a in ("scrub", "wipe")}
        rows = cast.review(pg, C, who=["dabdoub", "lamaa"], secs=2, actions=("idle", "scrub"))
        b.close()
    assert max(above["scrub"]) < .4 and min(above["wipe"]) > 2       # scrub: اليد عند الأرض (0.04–0.25 نصف قطر وجه)؛ wipe: عند الوجه (2.4–2.8)
    by = {(r["who"], r["action"]): r for r in rows}
    for who in ("dabdoub", "lamaa"):
        r = by[(who, "scrub")]
        assert r["life"] >= 1.8 and r["pop"] < .35 and r["ghost"] <= .06, r   # الجسد يشارك (5.8 / 3.4) بلا طقطقة
    assert "scrub" in bible.ACTIONS and "scrub" in cast.GESTURES
