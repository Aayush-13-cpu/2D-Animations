"""Regression tests for script -> storyboard -> manifest, on the committed videos (no network, no rendering).

python -m unittest discover tests      (the schema check needs pydantic; it skips without it)
"""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "engine")]
import adapt  # noqa: E402
import qa  # noqa: E402

VIDEOS = sorted(p.parent.name for p in ROOT.glob("videos/*/source.json") if (p.parent / "beats.json").exists())
BUILT = {v: adapt.build(v) for v in VIDEOS}


def shot(video, sid):
    manifest, board = BUILT[video]
    return next(s for s in manifest["scenes"] if s["id"] == sid), next(n for n in board if n["id"] == sid)


class Pipeline(unittest.TestCase):
    def test_qa_clean(self):
        for v, (m, _) in BUILT.items():
            with self.subTest(v):
                self.assertEqual(qa.check(m), [])

    def test_custom_scripts_drawn(self):  # scripts written here (generate.py makes them first): every person, prop and place has art
        import generate
        for path in ROOT.glob("videos/*/source.json"):
            src = json.loads(path.read_text(encoding="utf-8"))
            if not src.get("custom"):
                continue
            with self.subTest(path.parent.name):
                self.assertIn(path.parent.name, generate.custom(next(c for c, r in generate.CHANNELS.items() if r == src["channel"])))
                for b in (b for ch in src["chapters"] for b in ch["beats"]):
                    self.assertTrue((ROOT / "assets/backgrounds" / b["land"]).is_dir(), b["land"])
                    for c in b["cast"] + adapt.script_cast(b):
                        k = c["k"]
                        self.assertTrue(k == "crowd" or (ROOT / f"assets/characters/{k}.svg").exists() or (ROOT / f"assets/props/{k}.svg").exists(), k)

    def test_schema(self):
        try:
            from schemas.manifest_schema import Manifest
        except ImportError:
            self.skipTest("pydantic not installed")
        for v, (m, _) in BUILT.items():
            with self.subTest(v):
                Manifest.model_validate(m)

    def test_climb_is_vertical(self):  # Zacchaeus comes down the tree; he does not slide sideways
        s, _ = shot("the-life-of-jesus", "c09b02")
        z = next(c for c in s["characters"] if c["asset"] == "man")
        moves = [b["transform"] for b in z["beats"] if "transform" in b]
        self.assertTrue(any(t.get("y", 0) > z["rig"]["transform"]["y"] + 100 for t in moves))
        self.assertFalse(any("x" in t for t in moves))

    def test_speaker_attribution(self):
        self.assertEqual(shot("short-the-annunciation", "c01b02")[1]["subject"], "angel")  # unattributed greeting
        board = BUILT["the-life-of-jesus"][1]  # "he ... saying:" after "the Master": the close-up is on Jesus
        self.assertEqual({n["subject"] for n in board if n["id"].startswith("c10b02") and n["shot"] == "close"}, {"jesus"})

    def test_walks_use_gait(self):  # legs come from stage.html's gait cycle, not 8-frame leg keys
        for v, (m, _) in BUILT.items():  # (a lunge or a recoil is a short shift, not a walk)
            for c in (c for s in m["scenes"] for c in s["characters"] if c["asset"] in adapt.PEOPLE and c["asset"] != "angel"):
                x0, s = c["rig"]["transform"]["x"], c["rig"]["transform"]["scale"]
                walks = [b for b in c["beats"] if abs((b.get("transform") or {}).get("x", x0) - x0) > 30 * s]
                self.assertTrue(all(b.get("gait") for b in walks), f"{v} {c['id']}")

    def test_captions_karaoke(self):
        for v, (m, _) in BUILT.items():
            for t in (t for s in m["scenes"] for t in s["text"] if t["style"] == "cc"):
                self.assertEqual(len(t["words"]), len(t["text"].split(" ")))
                self.assertEqual(t["words"], sorted(t["words"]))

    def test_theme_and_dips(self):
        self.assertEqual(BUILT["the-life-of-jesus"][0]["theme"], "gospel")
        self.assertEqual(BUILT["the-art-of-awareness"][0]["theme"], "zen")
        for v, (m, _) in BUILT.items():
            self.assertEqual(m["scenes"][0]["transition"], "cut")
            self.assertTrue(all(s["id"].endswith("b01") for s in m["scenes"] if s["transition"] == "dip"), v)

    def test_camera_is_motivated(self):
        for v, (m, board) in BUILT.items():
            kinds = [n["shot"] for n in board]
            self.assertGreaterEqual(len(set(kinds)), 3 if len(kinds) > 10 else 2, v)  # not one move for everything
            for s in m["scenes"]:
                if s["shot"] == "full":
                    self.assertEqual(s["camera"], s["camera_end"])  # a hold is a hold

    def test_characters_match_registry(self):  # art on disk is the approved model sheet (run build_cutout.py after edits)
        import hashlib
        reg = json.loads((ROOT / "style_guide.json").read_text())["cutout"]["characters"]
        for cid, entry in reg.items():
            art = (ROOT / "assets/characters" / f"{cid}.svg").read_text()
            self.assertEqual(hashlib.sha1(art.encode()).hexdigest()[:10], entry["version"], cid)
        used = {c["asset"] for m, _ in BUILT.values() for s in m["scenes"] for c in s["characters"]}
        self.assertEqual(used - set(reg), set())  # every cast member is a registered character

    def test_no_lockstep_gestures(self):  # profiles: two figures given the same gesture never land the same pose
        for v, (m, _) in BUILT.items():
            for s in m["scenes"]:
                keys = [(b["frame"], json.dumps(b["pose"], sort_keys=True)) for c in s["characters"]
                        if c["asset"] in adapt.PEOPLE for b in c["beats"] if b.get("pose") and len(b["pose"]) > 2]
                self.assertEqual(len(keys), len(set(keys)), f"{v} {s['id']}")


    def test_quotes_and_speakers(self):  # who speaks decides the voice (narrate.py) and the moving mouth (adapt.py)
        q = lambda s: [s.split()[a:b + 1] for a, b in adapt.quote_spans(s.split())]
        self.assertEqual(q('The angel said: "Do not be afraid." She trembled.'), [['"Do', 'not', 'be', 'afraid."']])
        self.assertEqual(q("Jesus said: Blessed are the meek. Then he left."), [["Blessed", "are", "the", "meek."]])
        self.assertEqual(q("They had made a bet: one of them would roam the villages."), [])  # a colon is not speech
        self.assertEqual(q("I am a policeman, he says. Then, she said, he vomited flame."), [["I", "am", "a", "policeman,"]])
        self.assertEqual(adapt.quote_speakers('"Who touched me?" asked Jesus.'.split(), ["woman", "jesus"]), ["jesus"])
        d = {}  # dialogue across beats: an unattributed line goes to who the story just turned to
        adapt.quote_speakers("When Elisabeth heard the salutation of Mary, the babe leaped.".split(), ["woman", "elder"], [], d)
        self.assertEqual(adapt.quote_speakers("Blessed art thou among women.".split(), ["woman", "elder"], [], d), ["elder"])
        adapt.quote_speakers("The young woman was troubled.".split(), ["woman", "elder"], [], d)  # narration between: a reply
        self.assertEqual(adapt.quote_speakers("Be it unto me according to thy word.".split(), ["woman", "elder"], [], d), ["woman"])
        self.assertEqual(adapt.quote_speakers("And lo a voice from heaven, saying: This is my beloved Son.".split(), ["jesus"]), [None])

    def test_coverage_cuts(self):  # beats are cut into shots; never the same size on the same subject twice running
        for v, (m, board) in BUILT.items():
            with self.subTest(v):
                runs = [(n["shot"], n["subject"]) for n in board]
                if m["width"] > m["height"] and len(m["scenes"]) > 10:  # long videos are cut finer than one shot a beat
                    self.assertGreater(len(board), len(m["scenes"]))
                    self.assertLess(max(n["end"] - n["start"] for n in board), 12)
                for a, b in zip(runs, runs[1:]):
                    if a == b and a[0] in ("close", "medium"):
                        self.fail(f"jump cut: {a}")
                for s in m["scenes"]:
                    for k in s.get("shots") or []:
                        self.assertTrue(s["start_frame"] <= k["start_frame"] < s["end_frame"])


class Lore(unittest.TestCase):
    """lore-engine legend videos (fixtures: real scripts via fetch_source) with synthetic narration timing."""

    def build(self, name):
        import shutil
        import tempfile
        src = json.loads((ROOT / "tests/fixtures" / f"{name}.source.json").read_text())
        beats, words, t = [], [], 0.0
        for ci, ch in enumerate(src["chapters"]):
            for bi, b in enumerate(ch["beats"]):
                t0 = t
                for w in b["say"].split():  # ~2.6 words a second, like the narrator
                    words.append({"word": w, "start": t, "end": t + 0.35})
                    t += 0.38
                beats.append({"chapter": ci, "beat": bi, "start": t0, "end": t})
                t += 0.5
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp)
        (tmp / "videos" / name).mkdir(parents=True)
        for f, d in (("source.json", src), ("beats.json", {"beats": beats, "duration": t}), ("timestamps.json", {"words": words})):
            (tmp / "videos" / name / f).write_text(json.dumps(d))
        root, adapt.ROOT = adapt.ROOT, tmp
        try:
            return adapt.build(name)
        finally:
            adapt.ROOT = root

    def test_legends_build_clean(self):
        for name in ("lore-vid026", "lore-vid025", "lore-vid026-s1"):
            with self.subTest(name):
                m, board = self.build(name)
                self.assertEqual(m["theme"], "lore")
                self.assertEqual(qa.check(m), [])
                assets = {c["asset"] for s in m["scenes"] for c in s["characters"]} | {p["asset"] for s in m["scenes"] for p in s["props"]}
                missing = [a for a in assets if not (ROOT / "assets/characters" / f"{a}.svg").exists()
                           and not (ROOT / "assets/props" / f"{a}.svg").exists()]
                self.assertEqual(missing, [])
                self.assertTrue(all((ROOT / "assets/backgrounds" / s["background"]).is_dir() for s in m["scenes"]))
                try:
                    from schemas.manifest_schema import Manifest
                    Manifest.model_validate(m)
                except ImportError:
                    pass

    def test_sentence_beats(self):  # each sentence of a lore row is its own beat (its own shot design)
        src = json.loads((ROOT / "tests/fixtures/lore-vid025.source.json").read_text())
        beats = [b for c in src["chapters"] for b in c["beats"]]
        self.assertTrue(any(b.get("cont") for b in beats))
        self.assertTrue(all(len(b["say"].split()) < 60 for b in beats))
        self.assertIn("jack", {c["k"] for b in beats for c in b["cast"]})

    def test_period_cast(self):  # legends are cast in their own period's dress, never the gospels' robes
        for name, era_kinds, wrong in (("lore-vid025", {"mayor", "duke", "soldier", "lady", "gent"}, {"man", "woman", "townsman"}),
                                       ("lore-vid026", {"emperor", "townsman", "golem", "rabbi"}, {"man", "woman", "gent", "soldier"})):
            m, _ = self.build(name)
            kinds = {c["asset"] for s in m["scenes"] for c in s["characters"]}
            self.assertTrue(era_kinds <= kinds, (name, era_kinds - kinds))
            self.assertFalse(kinds & wrong, name)
            self.assertFalse({k for k in kinds if k.startswith("crowd_") and not k.startswith(("crowd_v", "crowd_p"))}, name)

    def test_script_demands(self):  # people the narration makes act and objects it names join the shot
        add = lambda say, cast, era=None: [e["k"] for e in adapt.script_cast({"say": say, "cast": cast, **({"era": era} if era else {})})]
        self.assertEqual(add("Then the soldiers fired at him.", [{"k": "jack", "x": 960}], "victorian"), ["soldier"])
        self.assertEqual(add("Then the soldiers fired at him.", [{"k": "jesus", "x": 960}]), ["man"])  # no redcoats in Galilee
        self.assertEqual(add("He ran the way a child runs to its mother.", [{"k": "man", "x": 960}]), [])  # a simile
        self.assertEqual(add("She lit a candle and wept.", [{"k": "woman", "x": 960}]), ["candle"])

    def test_golem_cast(self):
        m, board = self.build("lore-vid026")
        kinds = {c["asset"] for s in m["scenes"] for c in s["characters"]}
        self.assertTrue({"golem", "rabbi"} <= kinds)
        self.assertIn("river", {s["background"] for s in m["scenes"]})  # the Vltava clay scenes


if __name__ == "__main__":
    unittest.main()
