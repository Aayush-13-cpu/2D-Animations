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
        self.assertEqual(shot("the-life-of-jesus", "c10b02")[1]["subject"], "jesus")  # "he ... saying:" after "the Master"

    def test_walks_use_gait(self):  # legs come from stage.html's gait cycle, not 8-frame leg keys
        for v, (m, _) in BUILT.items():
            beats = [b for s in m["scenes"] for c in s["characters"] if c["asset"] in adapt.PEOPLE for b in c["beats"]]
            self.assertTrue(any(b.get("gait") for b in beats), v)
            walking_x = [b for b in beats if "x" in (b.get("transform") or {})]
            self.assertTrue(all(b.get("gait") for b in walking_x), v)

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


if __name__ == "__main__":
    unittest.main()
