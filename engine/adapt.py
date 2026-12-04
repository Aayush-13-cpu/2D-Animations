"""Stage a video: videos/<id>/script.json plus its narration timing -> videos/<id>/manifest.json and storyboard.json.

python engine/adapt.py <video_id>

The script says, line by line, who speaks, who acts, how each of them feels and what they do (schemas/script_schema.py);
beats.json says when each scene is spoken and timestamps.json when each word is. This file turns that into
performance (lips on the speaker's words, faces and body language for each feeling, actions on the line's first word,
listeners turning to the speaker), coverage (shots cut at lines, framed on whoever the line is about) and lettering
(captions; in the motion comic, caption boxes, speech balloons and sound effects). The world is 1920x1080 with the
ground at y=850 and figures ~190 units tall at s=1.
"""
from __future__ import annotations

import difflib
import json
import math
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"  # the art always comes from this checkout (tests point ROOT at temporary videos)
sys.path.insert(0, str(ASSETS.parent / "schemas"))
import script_schema as SS  # noqa: E402

FPS, GF = 30, 850  # frame rate, world ground line
FR = dict(W=1920, H=1080, S0=1.5, CY=-20, CS=0.8, cc_y=968, cc_words=7, title_y=400)  # frame, default scale, crowd, text
SIZES = {"child": 0.62, "urchin": 0.7, "master": 1.06, "jesus": 1.06, "golem": 2.0, "jack": 1.15, "duke": 1.02,
         "ben": 1.12, "mephisto": 1.1, "doom_god": 1.1, "king": 1.04,
         **{d: 1.04 for d in ("doom", "doombot", "doom_ultimate", "doom_1602", "doom_iron", "doom_2099", "doom_6160")}}
# performance: (gesture size, tempo) per art. Holy figures and elders move less and slower, a child bigger and
# quicker; every instance also gets a seeded +-8% so two figures of one kind never gesture identically.
PROFILE = {"jesus": (0.85, 1.5), "master": (0.75, 1.6), "angel": (0.9, 1.3), "elder": (0.85, 1.3), "monk": (0.8, 1.4),
           "nun": (0.85, 1.3), "widow": (0.85, 1.3), "child": (1.15, 0.75), "nasruddin": (1.15, 0.9), "dancer": (1.1, 0.8),
           "golem": (1.2, 1.7), "rabbi": (0.85, 1.3), "jack": (1.25, 0.65), "herojack": (1.15, 0.75),
           "mayor": (0.8, 1.4), "duke": (0.8, 1.3), "emperor": (0.8, 1.5), "urchin": (1.15, 0.75), "soldier": (1.0, 0.85),
           "king": (0.8, 1.4), "householder": (0.95, 1.1), "pharisee": (0.85, 1.3), "beggar": (0.9, 1.2), "blind": (0.8, 1.3),
           "mephisto": (1.1, 0.9), "ben": (1.15, 1.2), "johnny": (1.15, 0.8), "strange": (0.9, 1.1), "cynthia": (0.95, 1.1),
           **{d: (0.85, 1.3) for d in ("doom", "doombot", "doom_ultimate", "doom_1602", "doom_god", "doom_iron", "doom_2099", "doom_6160")}}
GESTURE_JOINTS = {"arm_left", "forearm_left", "arm_right", "forearm_right", "head"}
SKY_OBJECTS = {"star", "moon", "cloud", "dove", "birds", "eagle"}  # never framed by the camera
FLICKER = {"lamp", "candle", "fire"}
FLYERS = {"angel"}  # no contact shadow
POSES = {
    "rest": {"arm_left": 0, "forearm_left": 0, "arm_right": 0, "forearm_right": 0, "head": 0},
    "raise": {"arm_left": 150, "forearm_left": 0, "arm_right": -150, "forearm_right": 0, "head": -3},
    "reach": {"arm_left": 0, "forearm_left": 0, "arm_right": -80, "forearm_right": -10, "head": -4},
    "bless": {"arm_left": 0, "forearm_left": 0, "arm_right": -130, "forearm_right": 30, "head": 4},
    "pray": {"arm_left": -25, "forearm_left": -60, "arm_right": 25, "forearm_right": 60, "head": 5},
    "explain": {"arm_left": 15, "forearm_left": -70, "arm_right": -15, "forearm_right": 70},
    "open": {"arm_left": 35, "forearm_left": -20, "arm_right": -60, "forearm_right": -30},
    "embrace": {"arm_left": -60, "forearm_left": -40, "arm_right": 60, "forearm_right": 40, "head": 4},
    "fear": {"arm_left": 70, "forearm_left": -70, "arm_right": -70, "forearm_right": 70, "head": -4},
    "sad": {"arm_left": -15, "forearm_left": -40, "arm_right": 15, "forearm_right": 40, "head": 10},
    "sit_arms": {"arm_left": 15, "forearm_left": -50, "arm_right": -15, "forearm_right": 50, "head": 0},
    "read": {"arm_left": -30, "forearm_left": -95, "arm_right": 30, "forearm_right": 95, "head": 12},
    "carry": {"arm_left": -20, "forearm_left": -75, "arm_right": 20, "forearm_right": 75, "head": 4},
    "eat": {"arm_left": 0, "forearm_left": 0, "arm_right": 20, "forearm_right": 150, "head": -3},
    "knead_a": {"arm_left": -30, "forearm_left": -40, "arm_right": 30, "forearm_right": 40, "head": 12},
    "knead_b": {"arm_left": -15, "forearm_left": -70, "arm_right": 15, "forearm_right": 70, "head": 10},
    "wave": {"arm_left": 0, "forearm_left": 0, "arm_right": -155, "forearm_right": -20, "head": -3},
}
# Body language of each feeling (intensity 2 at 70%, 3 in full; 1 is the face alone). None: the face says it all.
# The face of each is stage.html FACE; the names are script_schema.EMOTIONS.
EMOTION_BODY = {
    "neutral": None, "calm": {"arm_left": -15, "forearm_left": -55, "arm_right": 15, "forearm_right": 55, "head": 3},
    "serene": {"arm_left": -15, "forearm_left": -55, "arm_right": 15, "forearm_right": 55, "head": 2},
    "happy": {"arm_left": 30, "forearm_left": -10, "arm_right": -30, "forearm_right": 10, "head": -3},
    "joy": {"arm_left": 70, "forearm_left": -10, "arm_right": -70, "forearm_right": 10, "head": -5},
    "love": {"arm_left": -30, "forearm_left": -85, "arm_right": 30, "forearm_right": 85, "head": 7},  # hands to the heart
    "hope": {"arm_left": -25, "forearm_left": -65, "arm_right": 25, "forearm_right": 65, "head": -8},  # clasped, looking up
    "awe": {"arm_left": 40, "forearm_left": 20, "arm_right": -40, "forearm_right": -20, "head": -9},
    "curious": {"arm_left": 0, "forearm_left": 0, "arm_right": 20, "forearm_right": 140, "head": 9},  # hand to the chin
    "amused": {"arm_left": -15, "forearm_left": -45, "arm_right": 15, "forearm_right": 45, "head": 5},
    "surprise": {"arm_left": 50, "forearm_left": -40, "arm_right": -50, "forearm_right": 40, "head": -5},
    "shocked": {"arm_left": 60, "forearm_left": -60, "arm_right": -60, "forearm_right": 60, "head": -5},
    "fear": POSES["fear"],
    "worried": {"arm_left": -20, "forearm_left": -70, "arm_right": 20, "forearm_right": 70, "head": 5},  # wringing hands
    "sad": POSES["sad"], "grief": {"arm_left": -20, "forearm_left": -130, "arm_right": 20, "forearm_right": 130, "head": 14},
    "shame": {"arm_left": -10, "forearm_left": -30, "arm_right": 10, "forearm_right": 30, "head": 15},
    "weary": {"arm_left": -5, "forearm_left": -10, "arm_right": 5, "forearm_right": 10, "head": 9},
    "despair": {"arm_left": -5, "forearm_left": -140, "arm_right": 5, "forearm_right": 140, "head": 16},  # hands to the head
    "angry": {"arm_left": 22, "forearm_left": 18, "arm_right": -22, "forearm_right": -18, "head": -2},  # fists out, tense
    "rage": {"arm_left": 22, "forearm_left": 18, "arm_right": -125, "forearm_right": -30, "head": -4},  # a fist raised
    "contempt": {"arm_left": 38, "forearm_left": -95, "arm_right": -38, "forearm_right": 95, "head": -7},  # hands on hips
    "pride": {"arm_left": 38, "forearm_left": -95, "arm_right": -38, "forearm_right": 95, "head": -9},
    "cunning": {"arm_left": -20, "forearm_left": -100, "arm_right": 20, "forearm_right": 100, "head": 5},  # steepled fingers
    "determined": {"arm_left": 8, "forearm_left": 6, "arm_right": -8, "forearm_right": -6, "head": -3},
    "menace": {"arm_left": 30, "forearm_left": 30, "arm_right": -30, "forearm_right": -30, "head": 6},
}
STRONG = {"joy", "love", "awe", "surprise", "shocked", "fear", "sad", "grief", "despair", "angry", "rage", "shame", "menace", "hope"}
LEAP = {"jack": 300, "herojack": 220}  # how high a leap goes (x figure scale); others hop ~30
LEGS_STAND = {"leg_left": 0, "leg_right": 0}
LEGS_SIT = {"leg_left": -75, "leg_right": 75}  # folded inward: reads as cross-legged in front view
LEGS_KNEEL = {"leg_left": -40, "leg_right": 40}
SINK = {"stand": 0, "sit": 28, "kneel": 14}  # how far the hips drop (x figure scale)
MOUTH = {"a": "D", "e": "C", "i": "C", "o": "E", "u": "F", "y": "C", "m": "A", "b": "A", "p": "A", "f": "G", "v": "G", "l": "H", "w": "F"}
PACE = {"lore": (1.6, 3.6), "gospel": (2.0, 4.2), "zen": (2.4, 5.0)}  # seconds per shot: min, max
EST_MAX = 3.0  # seconds an establishing shot holds before cutting in to the people
JOIN = {"and", "but", "then", "when", "while", "so", "until", "because", "as", "who", "which"}
PROP_WORDS = {"lamp": r"lamps?|lanterns?", "candle": r"candles?", "scroll": r"scrolls?|parchment|letters?|books?",
              "fire": r"fires?|flames?|bonfire", "bread": r"bread|loaf|loaves", "cup": r"cup|chalice|wine",
              "cross": r"cross", "net": r"nets?", "boat": r"boats?", "bell": r"bells?", "drum": r"drums?",
              "mirror": r"mirror", "bucket": r"bucket", "stone": r"stone|boulder", "lotus": r"lotus|flower",
              "sheep": r"sheep|lambs?|flock", "donkey": r"donkey", "manger": r"manger", "tomb": r"tomb|grave",
              "table": r"table|desk", "mask": r"mask", "crown": r"crown", "portal": r"portal|gate"}
_VB = {}


def F(t: float) -> int:
    return max(0, round(t * FPS))


def norm(w: str) -> str:
    return re.sub(r"[^a-z]", "", w.lower())


def act_beats(c: dict, person: bool, t0: float, t1: float, x: float, y: float, s: float) -> tuple[list, dict]:
    """Timed staging moves (script cast/prop `acts`) -> engine beats, and overrides (enter/exit/scale/idle)."""
    beats, extra = [], {}
    for a in c.get("acts", []):
        do, at = a["do"], t0 + (a.get("at") or 0)
        dur = a.get("dur") or (1.5 if do == "run" else 3.0)
        f = F(at)
        if do in ("walk", "run", "climb", "fly", "drift", "glide", "roll"):
            if do == "climb":
                tx, ty = x, (GF + (a["to"] - GF)) if a.get("to") is not None else y
            else:
                tx = a["to"] if a.get("to") is not None else x
                ty = a["toy"] if a.get("toy") is not None else y
            tr = {"y": ty} if do == "climb" else {"x": tx, "y": ty}
            if do == "roll":
                tr["rotation"] = -math.degrees((tx - x) / (60 * s))
            gait = {"gait": do} if do in ("walk", "run") and person else {}  # stage.html cycles the legs
            beats.append({"frame": f, "ease": F(dur), "transform": tr, **gait})
            if do == "climb" and person:
                k = 0
                for g in range(f, F(at + dur), 8):  # hand over hand: limbs swing every 8 frames
                    sw = 18 if k % 2 else -18
                    beats.append({"frame": g, "pose": {"leg_left": sw, "leg_right": -sw, "arm_left": -sw / 2, "arm_right": -sw / 2, "head": sw / 6}})
                    k += 1
                beats.append({"frame": F(at + dur), "pose": {**LEGS_STAND, "arm_left": 0, "arm_right": 0}})
            x, y = tx, ty
        elif do in ("raise", "reach", "bless"):
            beats.append({"frame": f, "pose": POSES[do]})
        elif do in ("lower", "stand"):
            beats.append({"frame": f, "pose": {**POSES["rest"], **(LEGS_STAND if do == "stand" else {})},
                          **({"transform": {"y": y, "rotation": 0}} if do == "stand" else {})})
        elif do in ("kneel", "bow"):
            sink = (SINK["kneel"] if do == "kneel" else 6) * s
            beats.append({"frame": f, "pose": {**POSES["pray"], **(LEGS_KNEEL if do == "kneel" else {})}, "transform": {"y": y + sink}})
        elif do == "sit":
            beats.append({"frame": f, "pose": {**LEGS_SIT, **POSES["sit_arms"]}, "transform": {"y": y + SINK["sit"] * s}})
        elif do == "breathe":
            beats.append({"frame": f, "expression": "calm"})
        elif do in ("lie", "collapse"):
            beats.append({"frame": f, "ease": 6 if do == "collapse" else 10, "transform": {"rotation": -90, "y": y - 40 * s}})
        elif do in ("rock", "dance", "whirl"):
            amp, period = 4 if do == "rock" else 8, 1.2
            end, k, g = F(min(t1, at + (a.get("dur") or t1 - at))), 0, f
            while g < end:
                sw = amp if k % 2 else -amp
                b = {"frame": g, "ease": max(2, F(period / 2)), "transform": {"rotation": sw}}
                if do != "rock" and person:
                    b["pose"] = POSES["raise"] if k % 2 else POSES["rest"]
                beats.append(b)
                g, k = g + max(2, F(period / 2)), k + 1
            beats.append({"frame": end, "transform": {"rotation": 0}})
        elif do == "sink":
            beats.append({"frame": f, "ease": F(dur), "transform": {"y": y + 60 * s}})
        elif do == "grow":
            extra["scale0"] = 0.15 * s
            beats.append({"frame": f, "ease": F(dur), "transform": {"scale": s}})
        elif do == "appear":
            extra["enter_frame"] = f
        elif do == "vanish":
            extra["exit_frame"] = f
        elif do == "flicker":
            extra["idle"] = "flicker"
    return beats, extra


def posture(beats: list[dict], f: int) -> str:
    """stand / sit / kneel at frame f, read from the last leg pose so far."""
    p = "stand"
    for b in sorted(beats, key=lambda b: b["frame"]):
        if b["frame"] > f:
            break
        leg = (b.get("pose") or {}).get("leg_left")
        if leg is not None and abs(leg) != 18:  # 18 = a climbing swing, not a posture
            p = "sit" if abs(leg) >= 70 else "kneel" if abs(leg) >= 30 else "stand"
    return p


def rest_arms(p: str) -> dict:
    return {"stand": POSES["rest"], "sit": POSES["sit_arms"], "kneel": POSES["pray"]}[p]


def perform_lines(people: list[dict], crowd: list[dict], said: list[dict], lines: list[dict], start_f: int, end_f: int) -> tuple[list, list]:
    """Act the scene's lines. people: {item, who, kind, x, y, s} (beats are added to item in place).
    Returns talk [(speaker item, first frame, last frame)] and cues, one per line: (f0, f1, subject item or None,
    emotion of the subject, intensity, speaker item or None) for the shot planner."""
    byid = {p["who"]: p for p in people}
    feeling = {p["who"]: p["item"]["rig"].get("expression", "neutral") for p in people}

    def add(p, f, **b):
        if start_f <= f <= end_f:
            p["item"]["beats"].append({"frame": f, **b})

    def near(p, f, gap=18):  # something already moves this character around f
        return any(abs(b["frame"] - f) <= gap and ("pose" in b or "transform" in b) for b in p["item"]["beats"])

    def transient(p, f, pose, hold=40):
        if near(p, f):
            return
        add(p, f, pose=pose)
        add(p, f + hold, pose=rest_arms(posture(p["item"]["beats"], f)))

    def set_posture(p, f, new):
        if posture(p["item"]["beats"], f) == new or near(p, f, 30):
            return
        legs = {"stand": LEGS_STAND, "sit": LEGS_SIT, "kneel": LEGS_KNEEL}[new]
        add(p, f, ease=12, pose={**legs, **rest_arms(new)}, transform={"y": p["y"] + SINK[new] * p["s"], "rotation": 0})

    def other(p, to=None):  # who an action is aimed at: the line's addressee, else the nearest figure
        if to in byid and byid[to] is not p:
            return byid[to]
        return min((q for q in people if q is not p), key=lambda q: abs(q["x"] - p["x"]), default=None)

    def perform(p, act, f, to=None):
        target = None
        if ":" in act:
            act, target = act.split(":")[0], float(act.split(":")[1])
        s, standing = p["s"], posture(p["item"]["beats"], f) == "stand"
        if act in ("pray", "raise", "reach", "point", "bless", "embrace", "read", "carry", "eat"):
            transient(p, f, POSES["reach" if act == "point" else act], {"pray": 70, "read": 70, "carry": 70}.get(act, 45))
        elif act in ("kneel", "sit", "stand"):
            set_posture(p, f, act)
        elif act == "meditate":
            set_posture(p, f, "sit")
            add(p, f, expression="calm")
        elif act == "bow":
            transient(p, f, {**POSES["pray"], "head": 14}, 36)
        elif act in ("nod", "shake"):
            a = 7 if act == "nod" else -7
            for k, d in enumerate((a, -a if act == "shake" else -1, a, 0)):
                add(p, f + k * 6, ease=5, pose={"head": d})
        elif act in ("look", "listen"):
            o = other(p, to)
            if o:
                transient(p, f, {"head": (-6 if o["x"] > p["x"] else 6) + (4 if act == "listen" else 0)}, 50)
        elif act == "laugh":
            for k in range(4):
                add(p, f + k * 6, ease=4, pose={"head": -6 if k % 2 else 2, "torso": 2 if k % 2 else -2})
            add(p, f + 26, ease=8, pose={"head": 0, "torso": 0})
        elif act == "weep":
            transient(p, f, EMOTION_BODY["grief"], 75)
        elif act == "jump" and standing and not near(p, f, 24):
            up = LEAP.get(p["kind"], 30) * s
            add(p, f, ease=4, pose={"leg_left": 12, "leg_right": -12, **POSES["fear"]}, transform={"y": p["y"] + 6 * s})
            add(p, f + 4, ease=10, pose={"leg_left": -25, "leg_right": 25, **POSES["raise"]}, transform={"y": p["y"] - up})
            add(p, f + 22, ease=9, transform={"y": p["y"]})
            add(p, f + 31, ease=6, pose={**LEGS_STAND, **POSES["rest"]})
        elif act == "strike" and standing and not near(p, f, 20):
            o = other(p, to)
            d = 1 if (o["x"] if o else 1920) > p["x"] else -1
            arm = {"arm_right": -95, "forearm_right": -10} if d > 0 else {"arm_left": 95, "forearm_left": 10}
            add(p, f - 4, ease=4, pose={"arm_right": 20, "arm_left": -20, "head": -4})  # wind-up
            add(p, f, ease=3, pose=arm, transform={"x": p["x"] + 24 * s * d})
            add(p, f + 16, ease=10, pose=POSES["rest"], transform={"x": p["x"]})
            if o and not near(o, f + 3, 10):
                add(o, f + 3, ease=4, pose=POSES["fear"], transform={"x": o["x"] + 18 * o["s"] * d})
                add(o, f + 30, ease=12, pose=rest_arms(posture(o["item"]["beats"], f)), transform={"x": o["x"]})
        elif act == "work" and not near(p, f, 30):
            for k in range(6):
                add(p, f + k * 10, ease=8, pose=POSES["knead_a" if k % 2 else "knead_b"])
            add(p, f + 62, ease=10, pose=rest_arms(posture(p["item"]["beats"], f)))
        elif act == "fall" and not near(p, f, 20):
            d = -1 if p["x"] >= 960 else 1
            add(p, f, ease=4, pose=POSES["fear"])
            add(p, f + 6, ease=12, transform={"rotation": 82 * d, "y": p["y"] - 30 * s}, pose=POSES["rest"])
        elif act == "cower" and not near(p, f, 20):
            o = other(p, to)
            d = -1 if o and o["x"] > p["x"] else 1
            add(p, f, ease=6, pose={**POSES["fear"], "head": 8}, transform={"x": p["x"] + 22 * s * d, "y": p["y"] + 8 * s})
            add(p, f + 60, ease=14, pose=rest_arms(posture(p["item"]["beats"], f)), transform={"x": p["x"], "y": p["y"]})
        elif act == "scream":
            add(p, f, mouth="D")
            add(p, f + 20, mouth="X")
            transient(p, f, POSES["fear"], 40)
        elif act in ("sleep", "lie") and not near(p, f, 20):
            add(p, f, ease=14, transform={"rotation": -90, "y": p["y"] - 40 * s})
            if act == "sleep":
                add(p, f, expression="calm")
        elif act == "wave" and not near(p, f, 20):
            for k in range(4):
                add(p, f + k * 7, ease=6, pose={**POSES["wave"], "forearm_right": -35 if k % 2 else -5})
            add(p, f + 34, ease=10, pose=rest_arms(posture(p["item"]["beats"], f)))
        elif act in ("walk", "run") and standing:
            dx = (target - p["x"]) if target is not None else (100 if act == "walk" else 200) * s * (1 if p["x"] < 960 else -1)
            dur = max(24, round(abs(dx) / (4.5 if act == "walk" else 10)))  # walking ~135 units a second
            add(p, f, ease=dur, transform={"x": p["x"] + dx}, gait=act)
            p["x"] += dx  # later lines act from where they stopped
        elif act == "appear":
            p["item"].update(enter_frame=min(max(f, start_f), end_f), animation="fade")
        elif act == "vanish":
            p["item"]["exit_frame"] = min(max(f, start_f), end_f)

    def feel(p, emo, k, f0, f1, keep):
        add(p, f0, expression=emo)
        feeling[p["who"]] = emo
        body, s = EMOTION_BODY.get(emo), p["s"]
        if k >= 2 and body and not near(p, f0, 6):
            amt = 1.0 if k == 3 else 0.7
            add(p, f0, ease=10, pose={j: round(v * amt, 1) for j, v in body.items()})
            if not keep:
                add(p, f1 + 15, ease=14, pose=rest_arms(posture(p["item"]["beats"], f1)))
        if k == 3 and posture(p["item"]["beats"], f0) == "stand" and not any(abs(b["frame"] - f0) <= 20 and "transform" in b for b in p["item"]["beats"]):
            o = other(p)
            d = 1 if o and o["x"] > p["x"] else -1
            if emo in ("joy", "happy", "amused"):  # a little hop
                add(p, f0 + 2, ease=5, transform={"y": p["y"] - 12 * s})
                add(p, f0 + 9, ease=6, transform={"y": p["y"]})
            elif emo in ("fear", "shocked", "surprise"):  # recoil
                add(p, f0 + 1, ease=5, transform={"x": p["x"] - 20 * s * d})
                add(p, max(f0 + 40, f1), ease=14, transform={"x": p["x"]})
            elif emo in ("angry", "rage", "menace", "determined"):  # lean in
                add(p, f0 + 2, ease=8, transform={"x": p["x"] + 16 * s * d})
                add(p, max(f0 + 40, f1 + 10), ease=14, transform={"x": p["x"]})
            elif emo in ("grief", "despair"):
                set_posture(p, f0 + 4, "kneel")

    talk, cues = [], []
    for li, ln in enumerate(lines):
        ws = said[ln["w0"]:ln["w1"] + 1]
        if not ws:
            continue
        f0, f1 = F(ws[0]["start"]), F(ws[-1]["end"])
        nxt = lines[li + 1] if li + 1 < len(lines) else {}
        for k, (who, act) in enumerate(ln["action"].items()):
            if who in byid:
                perform(byid[who], act, f0 + 3 * k, ln.get("to"))
            elif who == "crowd" and act in ("raise", "cower", "scream", "laugh", "wave"):
                for j, c in enumerate(crowd):
                    c["beats"] += [b for b in ({"frame": f0 + j % 5, "pose": POSES["raise" if act in ("raise", "laugh", "wave") else "fear"]},
                                               {"frame": f0 + 36 + j % 5, "pose": POSES["rest"]}) if start_f <= b["frame"] <= end_f]
        for i, (who, emo) in enumerate(ln["emotion"].items()):
            if who in byid:  # each actor a few frames apart: two figures never move as one
                feel(byid[who], emo, ln["intensity"], f0 + 3 * i, f1 + 5 * i, keep=(nxt.get("emotion") or {}).get(who) == emo)
            elif who == "crowd" and emo in ("joy", "fear", "awe", "shocked", "surprise", "angry"):
                for j, c in enumerate(crowd):
                    c["beats"] += [b for b in ({"frame": f0 + j % 5, "pose": POSES["raise" if emo in ("joy", "awe") else "fear"]},
                                               {"frame": f0 + 40 + j % 5, "pose": POSES["rest"]}) if start_f <= b["frame"] <= end_f]
        speaker = byid.get(ln["by"])
        if speaker is not None:  # lips on the spoken words, hands talking in the line's feeling, listeners turn
            for k, w in enumerate(ws):
                a, b = F(w["start"]), F(w["end"])
                letters = norm(w["word"]) or "a"
                n = max(1, round((b - a) / 3))
                for m in range(n):
                    add(speaker, a + m * 3, mouth=MOUTH.get(letters[min(len(letters) - 1, m * len(letters) // n)], "B"))
                after = F(ws[k + 1]["start"]) if k + 1 < len(ws) else b + 99
                if after - b > 4:
                    add(speaker, b, mouth="X")
            body = EMOTION_BODY.get(feeling.get(speaker["who"])) or POSES["explain"]
            for k, g in enumerate(range(f0, f1, 45)):
                if not near(speaker, g, 10):
                    add(speaker, g, ease=10, pose=body if k % 2 == 0 else POSES["open"])
            add(speaker, f1 + 6, ease=10, pose=rest_arms(posture(speaker["item"]["beats"], f1)))
            if ln.get("to") in byid:  # face the one spoken to
                o = byid[ln["to"]]
                if not near(speaker, f0 - 4, 4):
                    add(speaker, f0 - 4, ease=8, pose={"head": -5 if o["x"] > speaker["x"] else 5})
            for n_, q in enumerate(p for p in people if p is not speaker):
                toward = -6 if speaker["x"] > q["x"] else 6
                if not near(q, f0 + 4 + 3 * n_, 12):
                    add(q, f0 + 4 + 3 * n_, ease=14, pose={"head": toward})
                if q["who"] == ln.get("to") and not near(q, f1 + 6, 12):  # heard: a small nod
                    for k, d in enumerate((5, -1, 4, 0)):
                        add(q, f1 + 6 + k * 6, ease=5, pose={"head": d})
            talk.append((speaker["item"], f0, f1))
        subject = speaker or next((byid[w] for w in ln["actors"] + list(ln["emotion"]) + list(ln["action"]) if w in byid), None)
        emo = feeling.get(subject["who"]) if subject else None
        cues.append((f0, f1, subject["item"] if subject else None, emo, ln["intensity"], speaker["item"] if speaker else None))

    for k, p in enumerate(people):  # small life between bigger moves: head tilts and weight shifts
        for n, g in enumerate(range(start_f + 20 + 11 * k, end_f - 20, 80)):
            if not near(p, g, 26):
                add(p, g, ease=20, pose={"head": 3 if n % 2 else -3, "torso": 1.2 if n % 2 else -1.2})
    for k, c in enumerate(crowd):
        for n, g in enumerate(range(start_f + (k * 17) % 90, end_f - 10, 90)):
            c["beats"].append({"frame": g, "ease": 20, "pose": {"head": 4 if (n + k) % 2 else -4}})
    return talk, cues


def build_cast(beat: dict, chars: dict, t0: float, t1: float, start_f: int, end_f: int, said: list[dict], sid: str):
    """Scene cast and props -> manifest characters and props, acted. Returns (characters, props, focus xs, talk, cues)."""
    characters, props, focus, people, crowd = [], [], [], [], []
    for j, c in enumerate(beat["cast"]):
        x, y = c["x"], c["y"] if c.get("y") is not None else GF
        if c["who"] == "crowd":
            n, cs, cy = c.get("n") or 12, c.get("s") or FR["CS"], c["y"] if c.get("y") is not None else GF + FR["CY"]
            prefix = {"victorian": "crowd_v", "prague": "crowd_p"}.get(beat.get("era"), "crowd_")  # period dress
            for i in range(n):
                h = (i * 7919 + len(sid) * 31) % 97 / 97  # deterministic jitter
                fx = x + (i - (n - 1) / 2) * 62 * cs + (h - 0.5) * 20
                characters.append({"id": f"{sid}-crowd{j}-{i}", "asset": f"{prefix}{1 + (i + j) % 6}", "z": cy + h * 14 - 30,
                                   "rig": {"transform": {"x": fx, "y": cy + h * 14, "scale": cs * (0.85 + 0.25 * h)}},
                                   "animation": "none", "beats": []})
                crowd.append(characters[-1])
            focus.append(x)
            continue
        ch = chars[c["who"]]
        kind = ch.art
        s = (c.get("s") or FR["S0"]) * SIZES.get(kind, 1.0)
        z = y + j * 0.01 + (2000 if y < GF - 60 else 0)  # perched up high: in front of the props
        beats, extra = act_beats(c, True, t0, t1, x, y, s)
        item = {"id": f"{sid}-{c['who']}", "asset": kind, "flip": bool(c.get("flip")), "z": z,
                "rig": {"transform": {"x": x, "y": y, "scale": extra.get("scale0", s)}, "expression": ch.default_emotion},
                "beats": [b for b in beats if start_f <= b["frame"] <= end_f], "animation": "none"}
        if kind in FLYERS or z >= 2000:
            item["shadow"] = False
        if "enter_frame" in extra:
            item.update(enter_frame=min(max(extra["enter_frame"], start_f), end_f), animation="fade")
        if "exit_frame" in extra:
            item["exit_frame"] = min(max(extra["exit_frame"], start_f), end_f)
        people.append({"item": item, "who": c["who"], "kind": kind, "x": x, "y": y, "s": s})
        characters.append(item)
        focus += [x] + [b["transform"]["x"] for b in beats if "x" in b.get("transform", {})]
    for j, p in enumerate(beat["props"]):
        x, y, s = p["x"], p["y"] if p.get("y") is not None else GF, p.get("s") or 1.2
        beats, extra = act_beats(p, False, t0, t1, x, y, s)
        item = {"id": f"{sid}-p{j}-{p['art']}", "asset": p["art"], "flip": bool(p.get("flip")), "z": y + j * 0.01 - 1,
                "transform": {"x": x, "y": y, "scale": extra.get("scale0", s)}, "beats": [b for b in beats if start_f <= b["frame"] <= end_f],
                "animation": "none", "idle": extra.get("idle", "flicker" if p["art"] in FLICKER else None)}
        if "enter_frame" in extra:
            item.update(enter_frame=min(max(extra["enter_frame"], start_f), end_f), animation="pop")
        if "exit_frame" in extra:
            item["exit_frame"] = min(max(extra["exit_frame"], start_f), end_f)
        props.append(item)
        if p["art"] not in SKY_OBJECTS:
            focus.append(x)
    talk, cues = perform_lines(people, crowd, said, beat["lines"], start_f, end_f)
    for c in characters:
        c["beats"].sort(key=lambda b: b["frame"])
        if not c["asset"].startswith("crowd"):
            amp, tempo = PROFILE.get(c["asset"], (1.0, 1.0))
            amp *= 0.92 + 0.16 * (sum(map(ord, c["id"])) % 101) / 100
            for b in c["beats"]:
                if b.get("pose") and not b.get("gait"):
                    b["pose"] = {j: round(v * amp, 1) if j in GESTURE_JOINTS else v for j, v in b["pose"].items()}
                    b.setdefault("ease", max(4, round(8 * tempo)))
    focus += [b["transform"]["x"] for p in people for b in p["item"]["beats"] if "x" in b.get("transform", {})]
    return characters, props, focus, talk, cues


def prop_box(asset: str) -> tuple[float, float]:
    """(width, height) of a prop's art, from its SVG viewBox."""
    if asset not in _VB:
        m = re.search(r'viewBox="[-\d.]+ [-\d.]+ ([\d.]+) ([\d.]+)"', (ASSETS / f"props/{asset}.svg").read_text())
        _VB[asset] = (float(m.group(1)), float(m.group(2))) if m else (120.0, 120.0)
    return _VB[asset]


def segments(said: list[dict], lines: list[dict], sf: int, ef: int, theme: str, pace: dict = PACE) -> list[tuple[int, int, int, int]]:
    """Cut points inside one scene: at its lines, and in a long line at the comma nearest the middle. Returns (first
    word, last word, start frame, end frame) per shot; shots shorter than the theme's minimum join their neighbour."""
    lo, hi = pace.get(theme, pace["gospel"])
    if not said:
        return [(0, -1, sf, ef)]
    groups = [list(range(ln["w0"], ln["w1"] + 1)) for ln in lines if ln["w1"] < len(said)]

    def cut(g):  # a long line splits at the comma (else the "and"/"but"...) nearest its middle, until it fits
        dur = said[g[-1]]["end"] - said[g[0]]["start"]
        if dur <= hi or len(g) < 6:
            return [g]
        inner = g[2:-2]
        at = [k for k in inner if said[k]["word"].endswith((",", ";", ":"))] or [k - 1 for k in inner if norm(said[k]["word"]) in JOIN]
        t0, t1 = said[g[0]]["start"], said[g[-1]]["end"]
        at = [k for k in at if said[k]["end"] - t0 >= lo and t1 - said[k + 1]["start"] >= lo]  # both halves a real shot
        if not at:
            return [g]
        c = min(at, key=lambda k: abs(said[k]["end"] - (t0 + dur / 2)))
        return cut([k for k in g if k <= c]) + cut([k for k in g if k > c])

    span = lambda g: said[g[-1]]["end"] - said[g[0]]["start"]
    out = []  # gather pieces into shots of at least `lo` seconds, closing a shot before it runs past `hi`
    for g in (h for g in groups for h in cut(g)):
        if out and (span(out[-1]) < lo or (span(g) < 0.8 and span(out[-1]) + span(g) <= hi)):
            out[-1] = out[-1] + g
        else:
            out.append(g)
    if len(out) > 1 and span(out[-1]) < 0.6 * lo:  # only a real scrap joins the shot before
        out[-2:] = [out[-2] + out[-1]]
    starts = [sf] + [max(sf, F(said[g[0]]["start"]) - 3) for g in out[1:]]  # cut a beat before the words
    return [(g[0], g[-1], s0, s1) for g, s0, s1 in zip(out, starts, starts[1:] + [ef])]


def plan_coverage(chars: list, props: list, focus: list[float], said: list[dict], lines: list[dict], talk: list, cues: list,
                  new_place: bool, prev: dict | None, i: int, sf: int, ef: int, theme: str) -> tuple[list[dict], list[dict]]:
    """Cover one scene like a film editor: cut it into shots at its lines, and frame each on what that line does.

    establishing  first shot in a new place: wide on everything, a slow pull-back reveal
    tracking      someone walks: follow them for the length of the walk
    close         a spoken line: the speaker, head and shoulders (a long speech cuts to the listener and back)
    reaction      the listener, while a long speech runs on
    insert        the words name a prop in the shot: cut in on it
    push          a strong feeling (intensity 2-3): move in from medium to close on who feels it
    medium        a line acted by someone: on them (and who they face), knees up
    full          otherwise: the people framed full-figure, held still
    pan/drift-in  no one in the shot: travel across or ease into the scenery
    Two shots in a row never have the same size on the same subject (no jump cuts)."""
    W, H = FR["W"], FR["H"]
    base, zmax = 1.0, 1.9
    people = [c for c in chars if not c["asset"].startswith("crowd")]
    at = lambda c: (c["rig"]["transform"]["x"], c["rig"]["transform"]["y"], c["rig"]["transform"]["scale"])

    def fit(group: list[tuple], fill: float, xs_extra=()) -> tuple[float, float, float]:
        """zoom and centre so the group fills `fill` of the frame height and fits its width, feet ~78% down."""
        xs = [g[0] for g in group] + list(xs_extra)
        smax = max([g[2] for g in group] or [1.5])
        width = max(xs) - min(xs) + 220 * smax if xs else 2400
        z = max(base, min(zmax, W * 0.85 / width, fill * H / (200 * smax)))
        feet = max([g[1] for g in group] or [GF])
        return z, (max(xs) + min(xs)) / 2 if xs else 960, feet - 0.28 * H / z

    def close(c) -> tuple[float, float, float]:  # head and shoulders: the top ~70% of the figure fills the frame
        x, y, s = at(c)
        z = max(base, min(1.45 * H / (200 * s), W / (150 * s), 4.2))
        return z, x, y - 195 * s + 0.42 * H / z

    def cam(z: float, cx: float, cy: float) -> dict:  # keep the 2400x1080 backdrop covering the frame
        mx, my = max(0.0, 1200 - W / (2 * z) - 0.5), max(0.0, 540 - H / (2 * z) - 0.5)
        return {"x": round(max(-mx, min(mx, cx - 960)), 1), "y": round(max(-my, min(my, cy - 540)), 1),
                "zoom": round(z, 3), "easing": "easeInOutCubic"}

    leads = [at(c) for c in people]
    main = next((c for c in people), None)
    walk = next(((b["frame"], b["frame"] + (b.get("ease") or 8), c, b["transform"]["x"])
                 for c in people for b in c["beats"] if b.get("gait") and "x" in (b.get("transform") or {})), None)
    shots, notes, last = [], [], (prev["shot"], prev["subject"]) if prev else (None, None)
    pace = PACE if people else {k: (max(lo, 3.0), max(hi, 6.0)) for k, (lo, hi) in PACE.items()}  # empty set: longer moves
    segs = segments(said, lines, sf, ef, theme, pace)
    if people and new_place and (not prev or prev["shot"] != "establishing") and segs[0][3] - segs[0][2] > (EST_MAX + 2) * FPS:
        w0, w1, a, b = segs[0]  # hold the wide shot ~3 s, then cut in to the people for the rest of the line
        k = next((k for k in range(w0 + 1, w1 + 1) if F(said[k]["start"]) >= a + EST_MAX * FPS), None)
        if k is not None:
            segs = [(w0, k - 1, a, F(said[k]["start"]) - 3), (k, w1, F(said[k]["start"]) - 3, b)] + list(segs[1:])
    for n, (w0, w1, s0, s1) in enumerate(segs):
        wl = [norm(w["word"]) for w in said[w0:w1 + 1]] if w1 >= w0 else []
        cue = next((c for c in cues if c[0] < s1 - 6 and c[1] > s0 + 6), None) or next((c for c in reversed(cues) if c[0] <= s1), None)
        subject = (cue[2] if cue and cue[2] is not None and cue[2] in people else None) or main
        speaker = next((it for it, g0, g1 in talk if g0 < s1 - 6 and g1 > s0 + 6), None)
        strong = cue and cue[2] is not None and cue[3] in STRONG and cue[4] >= 2 and s1 - cue[0] > 20
        acting = next((c for c in people for b in c["beats"] if s0 <= b["frame"] < s1 and
                       (b.get("pose") and len(b["pose"]) > 2 or b.get("expression") not in (None, "neutral"))), None)
        thing = next((p for p in props if p["asset"] in PROP_WORDS and p["asset"] not in SKY_OBJECTS
                      and any(re.fullmatch(PROP_WORDS[p["asset"]], x) for x in wl)), None)
        walking = walk if walk and walk[0] < s1 and walk[1] > s0 and walk[1] - walk[0] >= 12 else None
        frames = None
        kind, why, subj = "full", "the people in the scene, held still", subject
        if n == 0 and new_place and (not prev or prev["shot"] != "establishing"):
            kind, why = "establishing", "new place: show where we are"
        elif walking:
            kind, why, subj = "tracking", f"{walking[2]['asset']} walks: follow the move", walking[2]
        elif speaker is not None and people:
            spk = next(c for c in people if c is speaker)
            listener = min((c for c in people if c is not spk), key=lambda c: abs(at(c)[0] - at(spk)[0]), default=None)
            if last == ("close", spk["asset"]) and listener is not None:
                kind, why, subj = "reaction", f"{listener['asset']} listens to {spk['asset']}", listener
            else:
                kind, why, subj = "close", f"{spk['asset']} speaks: on the speaker", spk
        elif thing is not None and (s1 - s0) >= 1.4 * FPS and last[0] != "insert":
            kind, why, subj = "insert", f"the words name the {thing['asset']}: cut in on it", thing
        elif strong and subject is not None and last[0] != "push":
            kind, why = "push", f"{subject['asset']} feels {cue[3]}: move in on the line"
            frames = [max(s0, cue[0] - 6), min(s1, cue[0] + 75)]
        elif (acting or cue and cue[2] is not None) and subject is not None:
            subj = subject if cue and cue[2] is not None else acting
            kind, why = "medium", f"{subj['asset']} acts: on the action"
        if subj is not None and kind in ("medium", "close", "full") and last == (kind, subj["asset"]):
            kind, why = ("full" if kind != "full" else "medium"), why + " (size changed: no jump cut)"
        if kind == "full" and len(people) == 1 and last[0] == "full":
            kind = "medium"

        if kind == "establishing":
            z, cx, cy = fit(leads, 0.3, focus)
            c0, c1, frames = cam(z * 1.12, cx, cy), cam(z, cx, cy), [s0, min(s1, s0 + 120)]
        elif kind == "tracking":
            f0, f1, mover, x1 = walking
            moved = [(x1, p[1], p[2]) if c is mover else p for c, p in ((c, at(c)) for c in people)]
            z, cx, cy = fit(leads + moved, 0.42)
            c0, c1, frames = cam(z, *fit(leads, 0.42)[1:]), cam(z, *fit(moved, 0.42)[1:]), [max(s0, f0), min(s1, f1)]
        elif kind in ("close", "reaction"):
            z, cx, cy = close(subj)
            if kind == "reaction":
                z *= 0.85
            c0, c1 = cam(z, cx, cy), cam(z * 1.04, cx, cy)
        elif kind == "insert":
            x, y, s = subj["transform"]["x"], subj["transform"]["y"], subj["transform"]["scale"]
            pw, ph = prop_box(subj["asset"])
            z = max(base, min(H * 0.5 / (ph * s), W * 0.5 / (pw * s), 4.0))
            c0, c1 = cam(z, x, y - ph * s * 0.45), cam(z * 1.08, x, y - ph * s * 0.45)
        elif kind == "push":
            z0, cx0, cy0 = fit([at(subject)], 0.62)
            z1, cx1, cy1 = close(subject)
            c0, c1 = cam(z0, at(subject)[0], cy0), cam(max(z1, z0 * 1.15), cx1, cy1)
        elif kind == "medium":
            sx, sy, ss = at(subj)
            partner = min((at(c) for c in people if c is not subj), key=lambda p: abs(p[0] - sx), default=None)
            z, cx, cy = fit([(sx, sy, ss)] + ([partner] if partner and abs(partner[0] - sx) < 500 else []), 0.7)
            drift = (1 if (i + n) % 2 else -1) * 0.015 * W / z  # moving hold: alive, never a "move"
            c0, c1 = cam(z, cx - drift, cy), cam(z * 1.02, cx + drift, cy)
        elif leads:
            z, cx, cy = fit(leads, 0.52)
            c0 = c1 = cam(z, cx, cy)
        else:  # scenery or objects only: move across them so the shot is not a still picture; alternate pan / push
            z, cx, cy = fit([], 0.3, focus or [960])
            z = max(z, base * 1.15)
            if last[0] == "drift-in":
                kind, why = "drift-out", "no one in shot, after a drift-in: ease back from the scenery"
                c0, c1 = cam(z * 1.12, cx, cy), cam(z, cx, cy)
            elif last[0] == "pan":
                kind, why = "drift-in", "no one in shot, after a pan: ease in on the scenery"
                c0, c1 = cam(z, cx, cy), cam(z * 1.12, cx, cy)
            else:
                kind, why = "pan", "no one in shot: travel across the scenery"
                span = (1 if (i + n) % 2 else -1) * 0.06 * W / z
                c0, c1 = cam(z, cx - span, cy), cam(z, cx + span, cy)
                if c0 == c1:
                    kind, c1 = "drift-in", cam(z * 1.12, cx, cy)
        sub_name = subj["asset"] if subj is not None else None
        shot = {"start_frame": s0, "shot": kind, "camera": c0, "camera_end": c1, **({"subject": sub_name} if sub_name else {})}
        if frames:
            shot["camera_frames"] = frames
        if kind in ("close", "reaction", "insert", "push"):
            shot["focus"] = True  # shallow depth of field: the backdrop softens behind the subject
        shots.append(shot)
        notes.append({"shot": kind, "why": why, "subject": sub_name, "start": round(s0 / FPS, 2), "end": round(s1 / FPS, 2),
                      "say": " ".join(w["word"] for w in said[w0:w1 + 1]) if w1 >= w0 else ""})
        last = (kind, sub_name)
    return shots, notes


def align(say: str, heard: list[dict], t0: float, t1: float) -> list[dict]:
    """Script words with times borrowed from Whisper (which misspells names, e.g. "O Show" for Osho)."""
    key = lambda w: re.sub(r"[^a-z0-9]", "", w.lower())
    words = say.split()
    times: list = [None] * len(words)
    sm = difflib.SequenceMatcher(None, [key(w) for w in words], [key(h["word"]) for h in heard], autojunk=False)
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == "equal":
            for k in range(i2 - i1):
                times[i1 + k] = (heard[j1 + k]["start"], heard[j1 + k]["end"])
        elif op == "replace":
            a, b, n = heard[j1]["start"], heard[j2 - 1]["end"], i2 - i1
            for k in range(n):
                times[i1 + k] = (a + (b - a) * k / n, a + (b - a) * (k + 1) / n)
    k = 0
    while k < len(words):  # words Whisper missed: spread them between their timed neighbours
        if times[k] is None:
            e = k
            while e < len(words) and times[e] is None:
                e += 1
            a = times[k - 1][1] if k else t0
            b = times[e][0] if e < len(words) else max(a, t1)
            for m in range(k, e):
                times[m] = (a + (b - a) * (m - k) / (e - k), a + (b - a) * (m - k + 1) / (e - k))
            k = e
        k += 1
    return [{"word": w, "start": t[0], "end": t[1]} for w, t in zip(words, times)]


def captions(words: list[dict], t0: float, t1: float) -> list[dict]:
    """Subtitles: blocks of up to 7 words, each word lit as it is spoken."""
    blocks, cur = [], []
    for w in (w for w in words if t0 <= w["start"] < t1):
        if cur and (len(cur) >= FR["cc_words"] or w["start"] - cur[-1]["end"] > 0.6 or (len(cur) >= 3 and cur[-1]["word"][-1:] in ".,?!;:")):
            blocks.append(cur)
            cur = []
        cur.append(w)
    if cur:
        blocks.append(cur)
    out, end = [], F(t1)
    for k, b in enumerate(blocks):
        enter = F(b[0]["start"])
        if enter >= end - 2:  # word straddles the cut; the next scene's caption carries on
            continue
        nxt = F(blocks[k + 1][0]["start"]) if k + 1 < len(blocks) else end
        exit_ = min(max(F(b[-1]["end"] + 0.4), enter + 6), nxt, end)
        out.append({"text": " ".join(x["word"] for x in b), "x": FR["W"] / 2, "y": FR["cc_y"], "enter_frame": enter,
                    "exit_frame": exit_, "style": "cc", "animation": "none",
                    "words": [max(F(x["start"]) for x in b[:k + 1]) for k in range(len(b))]})  # never step backwards
    return out


def chunks(ws: list[dict], most: int) -> list[list[dict]]:
    """Split a line's words into pieces of at most `most`, breaking after punctuation where it can."""
    out, cur = [], []
    for k, w in enumerate(ws):
        cur.append(w)
        left = len(ws) - k - 1
        if len(cur) >= most or (len(cur) >= most * 0.6 and w["word"][-1:] in ".,;:!?" and left >= 4):
            out.append(cur)
            cur = []
    if cur:
        if out and len(cur) < 4:
            out[-1] += cur
        else:
            out.append(cur)
    return out


def lettering(beat: dict, chars: dict, said: list[dict], sid: str, s0: float, s1: float, theme: str) -> list[dict]:
    """The words on screen for a scene. Motion comic: narration in caption boxes, speech in balloons over the speaker,
    sound effects and focus lines. Otherwise subtitles, with a zen teaching held as a quote card and a gospel line's
    verse shown beneath the frame."""
    sf, ef, out = F(s0), F(s1), []
    clip = lambda f: min(max(f, sf), ef)
    if theme != "lore":
        quoted = set()
        for ln in beat["lines"]:
            ws = said[ln["w0"]:ln["w1"] + 1]
            if not ws:
                continue
            if ln.get("teaching"):  # the saying itself, large and still, instead of subtitles
                quoted |= set(range(ln["w0"], ln["w1"] + 1))
                a, b = clip(F(ws[0]["start"]) - 4), clip(F(ws[-1]["end"] + 0.8 + ln.get("pause", 0)))
                if b > a + 6:
                    out.append({"text": " ".join(w["word"] for w in ws).strip('"'), "x": FR["W"] / 2, "y": 210,
                                "enter_frame": a, "exit_frame": b, "style": "quote", "animation": "fade"})
            if ln.get("verse") and ln["verse"] != (out[-1]["text"] if out and out[-1]["style"] == "ref" else None):
                a = clip(F(ws[0]["start"]))
                out.append({"text": ln["verse"], "x": FR["W"] - 170, "y": 110, "enter_frame": a,
                            "exit_frame": clip(a + 4 * FPS), "style": "ref", "animation": "fade"})
        return out + captions([w for k, w in enumerate(said) if k not in quoted], s0, s1)
    last_box = None
    for ln in beat["lines"]:
        ws = said[ln["w0"]:ln["w1"] + 1]
        if not ws:
            continue
        f0 = F(ws[0]["start"])
        if ln["by"] == "narrator":
            for piece in chunks(ws, 26):
                a = clip(F(piece[0]["start"]) - 3)
                box = {"text": " ".join(w["word"] for w in piece), "x": 0, "y": 0, "enter_frame": a,
                       "exit_frame": clip(F(piece[-1]["end"] + 0.6)), "style": "box", "animation": "none"}
                if last_box and last_box["exit_frame"] > a:
                    last_box["exit_frame"] = a
                out.append(box)
                last_box = box
        else:
            c = chars[ln["by"]]
            shape = ln.get("balloon") or {"shout": "shout", "whisper": "whisper"}.get(ln["delivery"]) or c.balloon.shape
            for piece in chunks(ws, 18):
                out.append({"text": " ".join(w["word"] for w in piece).replace('"', ""), "x": 0, "y": 0,
                            "enter_frame": clip(F(piece[0]["start"]) - 4), "exit_frame": clip(F(piece[-1]["end"] + 0.5)),
                            "style": "balloon", "animation": "none", "speaker": f"{sid}-{ln['by']}", "kind": shape,
                            "fill": c.balloon.fill, "border": c.balloon.border, "color": c.balloon.color})
        who = ln["by"] if ln["by"] != "narrator" else next(iter(ln["actors"] + list(ln["action"])), None)
        if ln.get("sfx"):
            out.append({"text": ln["sfx"], "x": 0, "y": 0, "enter_frame": clip(f0), "exit_frame": clip(f0 + 42), "style": "sfx",
                        "animation": "none", **({"speaker": f"{sid}-{who}"} if who and who != "crowd" else {})})
        if ln.get("focus"):
            out.append({"text": "", "x": 0, "y": 0, "enter_frame": clip(f0), "exit_frame": clip(min(F(ws[-1]["end"]), f0 + 50)),
                        "style": "focus", "animation": "none"})
    return [t for t in out if t["exit_frame"] > t["enter_frame"]]


def build(video: str, timing: dict | None = None, words: list[dict] | None = None) -> tuple[dict, list[dict]]:
    """(manifest, storyboard): the storyboard is one reviewable line of intent per shot. timing/words default to the
    video's beats.json/timestamps.json (tests pass synthetic ones)."""
    vdir = ROOT / "videos" / video
    script = SS.load(video, ROOT)
    flat = SS.beats(script)
    timing = timing or json.loads((vdir / "beats.json").read_text(encoding="utf-8"))
    words = words if words is not None else json.loads((vdir / "timestamps.json").read_text(encoding="utf-8"))["words"]
    spoken = timing["beats"]
    if [(b["chapter"], b["beat"]) for b in flat] != [(t["chapter"], t["beat"]) for t in spoken]:
        raise SystemExit(f"{video}: beats.json does not match script.json; re-run workflow 1")
    starts, prev_end = [], 0.0  # a scene starts at its chapter start (holding the title card) or at its beat
    for b, t in zip(flat, spoken):
        starts.append(prev_end if b["beat"] == 0 else t["start"])
        prev_end = t["end"]
    starts[0] = 0.0
    theme = SS.CHANNELS[script.channel]
    scenes, notes = [], []
    for i, (beat, t) in enumerate(zip(flat, spoken)):
        ci, bi = beat["chapter"], beat["beat"]
        s0 = starts[i]
        s1 = starts[i + 1] if i + 1 < len(flat) else timing["duration"]
        sf, ef = F(s0), F(s1)
        sid = f"c{ci + 1:02d}b{bi + 1:02d}"
        heard = [w for w in words if t["start"] - 0.3 <= w["start"] < t["end"] + 0.3]
        said = align(beat["say"], heard, t["start"], t["end"])
        chars, props, focus, talk, cues = build_cast(beat, script.characters, t["start"], s1, sf, ef, said, sid)
        new_place = i == 0 or bi == 0 or beat["place"] != flat[i - 1]["place"]
        shots, shot_notes = plan_coverage(chars, props, focus, said, beat["lines"], talk, cues, new_place,
                                          notes[-1] if notes else None, i, sf, ef, theme)
        for k, note in enumerate(shot_notes):
            note.update(id=sid if k == 0 else f"{sid}.{k + 1}", place=f"{beat['place']}/{beat['sky']}",
                        cast=[c["asset"] for c in chars if not c["asset"].startswith("crowd")], props=[p["asset"] for p in props],
                        transition=("dip" if bi == 0 and ci > 0 else "cut") if k == 0 else "cut")
        notes += shot_notes
        texts = lettering(beat, script.characters, said, sid, s0, s1, theme)
        if bi == 0:  # a full-frame chapter card, never over a face
            ch = script.chapters[ci]
            title, sub = (script.title, ch.title if ch.title != script.title else ch.ref) if ci == 0 else (ch.title, ch.ref)
            card_end = min(F(t["start"] + 0.8), ef)
            texts.insert(0, {"text": title, "x": FR["W"] / 2, "y": FR["title_y"] + 140, "enter_frame": sf, "exit_frame": card_end, "style": "title",
                             "animation": ("slam" if theme == "lore" else "fade") if sf else "none", "card": True})
            if sub:
                texts.insert(1, {"text": sub, "x": FR["W"] / 2, "y": FR["title_y"] + 240, "enter_frame": sf, "exit_frame": card_end,
                                 "style": "subtitle", "animation": "fade" if sf else "none"})
        scenes.append({"id": sid, "start_frame": sf, "end_frame": ef, "background": beat["place"], "sky": beat["sky"],
                       "fx": beat["fx"], "transition": "dip" if bi == 0 and ci > 0 else "cut", "shot": shots[0]["shot"],
                       "camera": shots[0]["camera"], "camera_end": shots[0]["camera_end"],
                       **({"camera_frames": shots[0]["camera_frames"]} if "camera_frames" in shots[0] else {}),
                       **({"shots": shots} if len(shots) > 1 or shots[0].get("focus") else {}), "characters": chars,
                       "props": props, "text": texts})
    return {"title": script.title, "theme": theme, "fps": FPS, "width": FR["W"], "height": FR["H"], "scenes": scenes}, notes


def main() -> int:
    if len(sys.argv) != 2 or not re.fullmatch(r"[a-z0-9-]+", sys.argv[1]):
        print("usage: python engine/adapt.py <video_id>", file=sys.stderr)
        return 2
    manifest, storyboard = build(sys.argv[1])
    out = ROOT / "videos" / sys.argv[1] / "manifest.json"
    out.write_text(json.dumps(manifest, indent=1) + "\n", encoding="utf-8")
    (out.parent / "storyboard.json").write_text(json.dumps({"title": manifest["title"], "theme": manifest["theme"], "shots": storyboard},
                                                           indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    sc = manifest["scenes"]
    print(f"{out.relative_to(ROOT)}: {len(sc)} scenes, {sc[-1]['end_frame']} frames ({sc[-1]['end_frame'] / FPS / 60:.1f} min)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
