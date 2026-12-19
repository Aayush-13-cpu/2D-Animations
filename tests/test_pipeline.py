"""Regression tests on every committed video script (run by workflow 2; locally: python -m unittest discover tests).

Narration is not needed: each script is timed synthetically (about 150 words a minute, with narrate.py's gaps) and
built into a manifest the way workflow 2 builds the real one.
"""
import json
import math
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "engine"), str(ROOT / "schemas"), str(ROOT / "review")]
import adapt  # noqa: E402
import gate  # noqa: E402
import manifest_schema  # noqa: E402
import qa  # noqa: E402
import script_schema as SS  # noqa: E402

VIDEOS = sorted(p.parent.name for p in ROOT.glob("*/videos/*/script.json"))
STAGE = (ROOT / "engine" / "stage.html").read_text(encoding="utf-8")
WPS, GAP, PART_GAP, TAIL, LEAD = 2.5, 0.45, 0.12, 1.0, 1.6  # words a second; narrate.py's pauses


def fake_timing(flat: list[dict]) -> tuple[dict, list[dict]]:
    """(beats.json, timestamps words) as narrate.py would write them, without a voice."""
    beats, words, t = [], [], 0.0
    for b in flat:
        if b["beat"] == 0:
            t += LEAD
        t0 = t
        for k, ln in enumerate(b["lines"]):
            t += PART_GAP if k else 0
            ws = (ln["say"] if ln["by"] == "narrator" else f'"{ln["say"]}"').split()
            for w in ws:
                words.append({"word": w, "start": round(t, 3), "end": round(t + 0.9 / WPS, 3)})
                t += 1 / WPS
            t += ln.get("pause", 0)
        beats.append({"chapter": b["chapter"], "beat": b["beat"], "start": round(t0, 3), "end": round(t, 3), "spoken": []})
        t += GAP
    return {"duration": round(t + TAIL, 3), "beats": beats}, words


class Tables(unittest.TestCase):
    def test_emotions_in_step(self):  # a feeling the script may name must have a face (stage) and a body (adapt)
        face = re.search(r"const FACE = \{(.*?)\n\};", STAGE, re.S).group(1)
        self.assertEqual(set(re.findall(r"(\w+): \[", face)), set(SS.EMOTIONS))
        self.assertEqual(set(adapt.EMOTION_BODY), set(SS.EMOTIONS))

    def test_every_genre_has_a_look(self):  # a channel's genre is a stage theme, a pace and a manifest theme
        themes = re.search(r"const THEMES = \{(.*?)\n\};", STAGE, re.S).group(1)
        for genre in SS.CHANNELS.values():
            self.assertRegex(themes, rf"\b{genre}:\s*\{{")
            self.assertIn(genre, adapt.PACE)
            self.assertIn(genre, manifest_schema.Manifest.model_fields["theme"].annotation.__args__)


    def test_stage_script_parses(self):  # a syntax error leaves window.renderFrame undefined and every chunk fails
        node = shutil.which("node")
        if not node:
            self.skipTest("node not installed")
        js = "\n".join(re.findall(r"<script(?![^>]*src)[^>]*>(.*?)</script>", STAGE, re.S))
        with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False) as fh:
            fh.write(js)
        try:
            run = subprocess.run([node, "--check", fh.name], capture_output=True, text=True)
        finally:
            Path(fh.name).unlink()
        self.assertEqual(run.returncode, 0, run.stderr)


class Hands(unittest.TestCase):  # adapt's hand and head numbers are the rig's, by forward kinematics
    def test_rig(self):
        for genre in adapt.RIGS:
            with self.subTest(genre):
                adapt.rig(genre)
                self.check((ROOT / "assets" / "characters" / genre / "man.svg").read_text())

    def check(self, svg):
        build = float(re.search(r'<g transform="scale\(([\d.]+)\)">', svg).group(1))  # the build's body scale
        piv = {j: tuple(map(float, re.search(rf'id="{j}" data-pivot="([^"]+)"', svg).group(1).split()))
               for j in ("arm_left", "forearm_left", "arm_right", "forearm_right")}
        hand = tuple(map(float, re.search(r'id="hand_right_rest"[^>]*translate\(([-\d.]+) ([-\d.]+)\)', svg).group(1, 2)))

        def rot(p, deg, c):  # SVG rotate(deg cx cy): clockwise on screen (y down)
            a, (x, y) = math.radians(deg), (p[0] - c[0], p[1] - c[1])
            return c[0] + x * math.cos(a) - y * math.sin(a), c[1] + x * math.sin(a) + y * math.cos(a)

        def at(pose, side):
            h = hand if side == "right" else (-hand[0], hand[1])
            h = rot(h, pose.get(f"forearm_{side}", 0), piv[f"forearm_{side}"])
            return tuple(build * v for v in rot(h, pose.get(f"arm_{side}", 0), piv[f"arm_{side}"]))
        for k, v in zip(at(adapt.POSES["hold"], "right"), adapt.HOLD_HAND):
            self.assertAlmostEqual(k, v, delta=1.5)
        for side in ("left", "right"):
            for pose in ("hold", "show", "carry", "reach"):  # adapt.hand (qa, where a held thing must be) follows the drawing
                self.assertLess(math.dist(adapt.hand(adapt.POSES[pose], side), at(adapt.POSES[pose], side)), 2, (pose, side))
            x, y = at(adapt.POSES["carry"], side)
            self.assertLess(abs(x), 6)
            self.assertAlmostEqual(y, adapt.CARRY_Y, delta=3)
        R, Y = adapt.HEAD_R, adapt.HEAD_Y  # hands that meet the body (adapt.HANDS_MEET, solved on this rig): where they land
        for pose, (tx, ty) in {"ears": (R, -Y + 0.08 * R), "haul": (0.3 * R, -(Y - R) + 0.22 * R), "weep": (None, -Y + 0.4 * R)}.items():
            x, y = at(adapt.POSES[pose], "right")
            self.assertLess(abs(y - ty), 0.45 * R, pose)
            if tx is not None:
                self.assertLess(abs(x - tx), 0.25 * R, pose)
        sx, sy = map(float, re.search(r'<g id="head"[^>]*><g transform="translate\(0 -96\) scale\(([\d.]+) ([\d.]+)\)', svg).group(1, 2))
        self.assertAlmostEqual(build * (96 + 42 * sy), adapt.HEAD_Y, delta=1)  # skull centre 42 above the neck, radius 44
        self.assertAlmostEqual(build * 44 * (sx + sy) / 2, adapt.HEAD_R, delta=1)


class Holding(unittest.TestCase):
    def setUp(self):
        adapt.rig("zen")

    def test_hands_at_the_sides_of_a_load(self):  # both hands level, one at each side, their middle where the load is carried
        for art in ("pot", "bowl", "basket", "crate"):
            arms = adapt.arms_on({"art": art, "s": 1.2}, {"s": 1.5}, "hold")
            (rx, ry), (lx, ly) = adapt.hand(arms), adapt.hand(arms, "left")
            self.assertAlmostEqual(rx + lx, 0, delta=0.5)
            self.assertAlmostEqual(rx, min(0.42 * adapt.prop_box(art)[0] * 0.8, 36), delta=1, msg=art)
            self.assertAlmostEqual((ry + ly) / 2, adapt.CARRY_Y, delta=1, msg=art)

    def staged(self, lines, cast, props):  # one scene of these lines, staged on synthetic timing
        chars = SS.load("empty-your-cup", ROOT).characters
        beat = {"cast": [{"acts": [], **c} for c in cast], "props": [{"acts": [], **p} for p in props], "places": True,
                "lines": [{"by": "narrator", "actors": [], "emotion": {}, "action": {}, "intensity": 1, **ln} for ln in lines]}
        said, k = [], 0
        for ln in beat["lines"]:
            ln["w0"] = k
            said += [{"word": w, "start": 0.4 * (k + i), "end": 0.4 * (k + i) + 0.36} for i, w in enumerate(ln["say"].split())]
            k = len(said)
            ln["w1"] = k - 1
        end = adapt.F(0.4 * k + 3)
        people, things, *_ = adapt.build_cast(beat, chars, 0.0, end / adapt.FPS, 0, end, said, "t")
        return {c["id"]: c for c in people}, {p["id"]: p for p in things}

    def test_tea_lands_in_the_cup(self):
        _, props = self.staged([{"say": "He reaches over and the tea goes into the cup on the table now", "actors": ["nanin"], "action": {"nanin": "hold:teapot"}},
                                {"say": "And then he pours and pours and pours until it is full to the brim", "actors": ["nanin"], "action": {"nanin": "reach@pours"}}],
                               [{"who": "nanin", "x": 600}], [{"art": "teapot", "x": 600}, {"art": "lowtable", "x": 900, "s": 1.5}, {"art": "teacup", "x": 900, "y": 800, "s": 0.8}])
        stream = next(p for k, p in props.items() if "-pour" in k)
        self.assertAlmostEqual(stream["transform"]["x"], 900, delta=20)

    def test_a_boat_takes_everyone_with_it(self):
        people, props = self.staged([{"say": "The boat goes down the river in the morning light and he rows it", "actors": ["nanin"], "action": {"nanin": "work"}, "move": {"hull": "walk:1100"}},
                                     {"say": "He walks to the shore he thinks but there is water all round him now", "actors": ["nanin"], "action": {"nanin": "walk:1900"}}],
                                    [{"who": "nanin", "x": 700, "y": 800}], [{"art": "hull", "x": 700, "y": 870, "s": 2.7}])
        end = [qa.at(next(v for k, v in d.items() if who in k), 400)["x"] for d, who in ((people, "nanin"), (props, "hull"))]
        self.assertEqual(end[1], 1100)
        self.assertLessEqual(end[0] - end[1], 90 * 2.7)

    def test_carried_across_and_set_down(self):  # up in his arms for the walk, on her feet beside him at its end
        people, _ = self.staged([{"say": "And Tanzan picks her up in his arms and he does not even look at the mud", "actors": ["tanzan", "girl"], "action": {"tanzan": "carry:girl"}},
                                 {"say": "He carries her right across the mud and puts her down on the other side", "actors": ["tanzan", "girl"], "action": {"tanzan": "walk:1400"}}],
                                [{"who": "tanzan", "x": 500}, {"who": "girl", "x": 760, "dir": "left"}], [])
        him, her = (next(v for k, v in people.items() if who in k) for who in ("tanzan", "girl"))
        walk = next(b for b in him["beats"] if b.get("gait") == "walk" and b["transform"]["x"] == 1400)
        mid, end = walk["frame"] + walk["ease"] // 2, walk["frame"] + walk["ease"] + 14
        self.assertLess(qa.at(her, mid)["y"], 850 - 40)  # off the ground, going with him
        self.assertLess(abs(qa.at(her, mid)["x"] - qa.at(him, mid)["x"]), 130)
        self.assertEqual(qa.at(her, end)["y"], 850)  # set down, beside him
        self.assertGreater(qa.at(her, end)["x"], 1400)

    def test_dropped_things_land_where_they_fall(self):  # a broom lies down; a bowl let go over the table stays on it
        _, props = self.staged([{"say": "He picks up the broom and the bowl and he looks at them both for a while", "actors": ["nanin"], "action": {"nanin": "hold:broom"}},
                                {"say": "Then he lets the broom fall down on the floor and he walks over here", "actors": ["nanin"], "action": {"nanin": "drop:broom+hold:bowl"}},
                                {"say": "And he puts the bowl down on the table in front of him very gently", "actors": ["nanin"], "action": {"nanin": "drop:bowl"}}],
                               [{"who": "nanin", "x": 600}], [{"art": "broom", "x": 600}, {"art": "table", "x": 820, "s": 1.5}, {"art": "bowl", "x": 700}])
        broom, bowl = (next(v for k, v in props.items() if k.endswith(art)) for art in ("broom", "bowl"))
        self.assertEqual(abs(qa.at(broom, 10 ** 6)["rotation"]), 90)
        self.assertEqual(bowl["rests"][-1][1], next(k for k in props if k.endswith("table")))
        self.assertEqual(broom["rests"][-1][1], "floor")


class ReferenceGate(unittest.TestCase):  # review/gate.py: the reference passes its own bars, a still slow film fails
    def test_bars(self):
        for genre in gate.GENRES:
            self.assertTrue(gate.gate(gate.target(genre)["reference"], genre)["pass"], genre)
        slow = {**gate.target("lore")["reference"], "cuts_per_min": 6, "inside_motion_median": 10}
        self.assertEqual({r["metric"] for r in gate.gate(slow, "lore")["rows"] if not r["pass"]}, {"cuts_per_min", "inside_motion_median"})


class Beds(unittest.TestCase):
    def test_head_on_the_pillow(self):
        adapt.rig("lore")
        things = {"b": {"art": "bed", "x": 900.0, "y": 850.0, "s": 1.5, "item": {}}}
        spot = adapt.in_bed({"s": 1.5}, 960.0, things)
        head = spot["x"] + (1 if spot["rotation"] > 0 else -1) * adapt.HEAD_Y * 1.5
        self.assertAlmostEqual(head, 900 - 84 * 1.5, delta=1)
        self.assertIsNone(adapt.in_bed({"s": 1.5}, 1700.0, things))


class Cutaways(unittest.TestCase):  # B-roll is cut from what the words name, never from an idiom
    def test_named(self):
        self.assertEqual(adapt.named_place("monsters climbed out of the sea", "metro"), ("sea", 5))
        self.assertIsNone(adapt.named_place("he made space for her", "room"))  # space only as a place
        self.assertIsNone(adapt.named_place("the town square", "city"))  # town and city: close enough
        words = lambda t: [{"word": w} for w in t.split()]
        self.assertEqual(adapt.named_props(words("he gave him two silver coins"), set(), set()), [("coins", 4)])
        self.assertEqual(adapt.named_props(words("the sick were made well"), set(), set()), [])  # no determiner: not a well
        self.assertEqual(adapt.named_props(words("simple to a child"), set(), set()), [])
        self.assertEqual(adapt.named_props(words("he lit the lamp"), {"lamp"}, set()), [])  # already in the scene


class Staging(unittest.TestCase):  # the script's staging language: who does what to whom, on which word
    def test_parsing(self):
        st = SS.steps({"nat": "hold:vial@vial+run:900@ran", "scribe": "strike:jesus", "osho": "give:coin:beggar", "peter": "run:father"})
        self.assertEqual([(q.who, q.act, q.whom, q.word) for q in st], [("nat", "hold:vial", "", "vial"), ("nat", "run:900", "", "ran"),
                         ("scribe", "strike", "jesus", ""), ("osho", "give:coin", "beggar", ""), ("peter", "run", "father", "")])
        self.assertEqual(SS.cue("void:appear@darkness"), ("void", "appear", "darkness"))
        self.assertEqual(SS.graphics("year:1984+stamp:DENIED~refused+list:flask=poison~poisoned/tape=tapes"),
                         [("year", ["1984"], ""), ("stamp", ["DENIED"], "refused"), ("list", ["flask=poison~poisoned", "tape=tapes"], "")])
        self.assertEqual(SS.graphic_arts("headline:BIG/deck/@osho+many:rolls/93/cars"), ["@osho", "rolls"])

    def test_devices_on_their_words(self):  # a device comes in on its word, holds long enough to read, and leaves the next line alone
        ws = [{"word": w, "start": k * 0.4, "end": k * 0.4 + 0.35} for k, w in enumerate("They list the poison and the tapes and then at last they say no".split())]
        d = adapt.device("list", ["flask=poison", "tape=tapes"], "", ws, "c01b01", 0, 900)
        self.assertEqual(d["marks"], [36, 72])  # "poison" at 1.2 s, "tapes" at 2.4 s
        late = adapt.device("stamp", ["NO"], "no", ws, "c01b01", 0, 900)
        self.assertGreaterEqual(late["exit_frame"] - late["enter_frame"], adapt.HOLD["stamp"][0])
        self.assertLessEqual(late["exit_frame"], adapt.F(ws[-1]["end"]) + 15)

    def test_standard_2_frames(self):  # every shot of a standard 2 film shows someone or something, whole
        for video in VIDEOS:
            if SS.load(video).standard < 2:
                continue
            with self.subTest(video=video):
                flat = SS.beats(SS.load(video))
                m = json.loads(json.dumps(adapt.build(video, *fake_timing(flat))[0]))
                c = qa.composition(m)
                self.assertLess(len(c["sliced"]) / c["shots"], 0.08, c["sliced"][:5])
                self.assertLess(len(c["small"]) / c["shots"], 0.3 if m["theme"] in adapt.LONG_TAKE else 0.15, c["small"][:5])  # a long take keeps air round the figures
                self.assertLessEqual(len(c["empty"]), 3, c["empty"])


class Videos(unittest.TestCase):
    def test_have_videos(self):
        self.assertTrue(VIDEOS, "no <genre>/videos/*/script.json")

    def test_scripts(self):
        for video in VIDEOS:
            with self.subTest(video=video):
                s = SS.load(video)  # raises on any format error, missing art or unlabelled line
                self.assertEqual(s.style, SS.STYLES[SS.CHANNELS[s.channel]])
                for ch in s.chapters:
                    for sc in ch.scenes:
                        self.assertTrue(sc.lines, f"{video}: empty scene in {ch.title!r}")

    def test_build_validate_qa(self):  # what workflow 2 does, on synthetic timing: no errors, every labelled person drawn
        for video in VIDEOS:
            with self.subTest(video=video):
                flat = SS.beats(SS.load(video))
                timing, words = fake_timing(flat)
                adapt.SKIPPED.clear()
                m, notes = adapt.build(video, timing, words)
                self.assertFalse(adapt.SKIPPED, f"scripted actions that staged nothing: {adapt.SKIPPED[:5]}")
                m = json.loads(json.dumps(m))
                manifest_schema.Manifest.model_validate(m)
                errors = [i for i in qa.check(m) if i[0] == "ERROR"]
                self.assertFalse(errors, errors[:5])
                self.assertEqual(len(m["scenes"]), len(flat))
                for b, sc in zip(flat, m["scenes"]):
                    drawn = {c["id"] for c in sc["characters"]}
                    for ln in b["lines"]:
                        for who in {ln["by"], *ln["actors"], *ln["emotion"]} - {"narrator", "crowd"}:
                            self.assertIn(f'{sc["id"]}-{who}', drawn, f"{video} {sc['id']}: {who} not drawn")
                for sc in m["scenes"]:  # one thing in hand at a time
                    grips = sorted((h[0], h[1], h[2], p["id"]) for p in sc["props"] for h in p.get("held") or [] if h[4] and p["asset"] not in adapt.TINY)
                    for a, b in zip(grips, grips[1:]):
                        self.assertFalse(a[0] == b[0] and a[3] != b[3] and b[1] < a[2] - 2, (a, b))
                self.assertTrue(all(n.get("shot") for n in notes))
                lines = sum(len(sc["lines"]) for sc in m["scenes"])  # whoever speaks or acts is on screen, head in frame
                self.assertEqual(qa.props(m), [])  # every prop rests, is held or floats where it should; none hides a face
                unseen = qa.unseen(m)
                self.assertLessEqual(len(unseen), 0.01 * lines, unseen[:5])
                cam = qa.camera_stats(m)  # as the reference explainer: the camera moves in nearly every shot, in and out alike
                locked = m["theme"] in adapt.LOCKED  # ...but a genre whose reference holds its camera does hold it
                self.assertGreaterEqual(cam["moving"], 0.3 if locked else 0.9, cam)
                self.assertTrue(not locked or cam["moving"] < 0.9, cam)  # zen long takes breathe (2026-12-19)
                self.assertLess(cam["push"], 0.6, cam)
                cuts = [k["start_frame"] for sc in m["scenes"] for k in sc.get("shots") or [sc]]  # each genre's pace (adapt.PACE)
                self.assertLessEqual(m["scenes"][-1]["end_frame"] / len(cuts) / adapt.FPS, adapt.PACE[m["theme"]][1])
                if m["theme"] in adapt.PULL:  # its places open on a detail and pull back past the set (but where that hid someone)
                    opens = [k["camera"]["zoom"] / k["camera_end"]["zoom"] for sc in m["scenes"] for k in sc.get("shots") or [] if k["shot"] == "establishing"]  # a long take: one shot, no list
                    self.assertGreaterEqual(sum(z > 1.2 for z in opens), 0.8 * len(opens), opens)
                on_top = [t for t in qa.trampled(m) if t[3] >= 20]  # whoever falls lands on clear floor
                self.assertLess(sum(t[3] for t in on_top) / adapt.FPS, 6, on_top)
                late = [a for a in adapt.ACTED if a[3] - a[2] > adapt.FPS // 2]  # actions land on their verb, not long after
                self.assertLess(len(late), 0.3 * len(adapt.ACTED), late[:5])
                if adapt.LANDED:  # poses land on their word (anticipated), not half a second after it
                    self.assertLess(sorted(adapt.LANDED)[len(adapt.LANDED) // 2], adapt.FPS // 2, adapt.LANDED[:10])
                if any(ln["by"] != "narrator" for b in flat for ln in b["lines"]):  # listeners' eyes go to the speaker
                    self.assertTrue(any(b.get("look") is not None for sc in m["scenes"] for c in sc["characters"] for b in c["beats"]))


if __name__ == "__main__":
    unittest.main()
