"""Stage a video: videos/<id>/script.json plus its narration timing -> videos/<id>/manifest.json and storyboard.json.

python engine/adapt.py <video_id>

The script says, line by line, who speaks, who acts, how each of them feels and what they do (schemas/script_schema.py);
beats.json says when each scene is spoken and timestamps.json when each word is. This file turns that into
performance (lips on the speaker's words, faces and body language for each feeling, actions on the line's first word,
listeners turning to the speaker), coverage (shots cut at lines, framed on whoever the line is about) and lettering
(name labels; in the motion comic, speech balloons and sound effects). The world is 1920x1080 with the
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
FR = dict(W=1920, H=1080, S0=1.5, CY=-20, CS=0.8, title_y=400)  # frame, default scale, crowd, text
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
SKY_OBJECTS = {"star", "moon", "sun", "cloud", "dove", "birds", "eagle"}  # never framed by the camera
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
    "shoulder": {"arm_left": 125, "forearm_left": -105, "arm_right": -125, "forearm_right": 105, "head": 4},  # hands up on the load
    "sweep_a": {"arm_left": -45, "forearm_left": -25, "arm_right": 5, "forearm_right": 35, "head": 10, "torso": -3},
    "sweep_b": {"arm_left": -5, "forearm_left": -35, "arm_right": 45, "forearm_right": 25, "head": 10, "torso": 3},
    "fly": {"arm_left": 10, "forearm_left": 0, "arm_right": -165, "forearm_right": 0, "head": -4, "leg_left": 8, "leg_right": -6},
    "thrust": {"arm_left": 0, "forearm_left": 0, "arm_right": -90, "forearm_right": 0, "head": -3},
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
LEGS_RIDE = {"leg_left": 38, "leg_right": -38}  # astride: one leg down each flank
CROWD_POSES = {"raise": POSES["raise"], "laugh": POSES["raise"], "wave": POSES["wave"], "cower": POSES["fear"], "scream": POSES["fear"],
               "bow": {**POSES["pray"], "head": 14}, "pray": POSES["pray"], "point": POSES["reach"], "reach": POSES["reach"], "bless": POSES["bless"]}
STRIKE_L, STRIKE_R = {"arm_left": 95, "forearm_left": 10, "arm_right": 20}, {"arm_right": -95, "forearm_right": -10, "arm_left": -20}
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
              "table": r"table|desk", "mask": r"mask", "crown": r"crown", "portal": r"portal|gate",
              "basket": r"baskets?", "fish": r"fish|fishes", "coin": r"coins?|denarii|denarius", "coins": r"coins?|silver|denarii",
              "purse": r"purse|money", "ring": r"ring", "robe": r"robe", "sandals": r"sandals?", "broom": r"brooms?",
              "calf": r"calf", "horse": r"horses?", "pods": r"pods", "pig": r"pigs?|swine", "jar": r"jars?",
              "pot": r"pots?", "chest": r"chest|treasure", "seed": r"seeds?", "well": r"well", "rope": r"rope",
              "teapot": r"teapot|tea", "rock": r"rock", "pearl": r"pearls?", "baby": r"baby|child|infant", "birds": r"birds?", "thorns": r"thorns?",
              "plant": r"plants?|grain|wheat|blade", "tree": r"tree", "dove": r"dove", "eagle": r"eagle", "oxen": r"oxen|ox", "flock": r"flock", "stones": r"stones|rocky", "vine": r"vines?|vineyard"}
_VB = {}
EDGE = (-170, 2090)  # just outside the frame: where entrances start and exits end
ARMS = {"arm_left", "forearm_left", "arm_right", "forearm_right"}
def carry_spot(th: dict, p: dict, kind: str) -> tuple[float, float]:
    """(base y offset from the holder's feet, prop scale) for a carried prop. In the hands: its base at chest height,
    as drawn. Across the shoulders (an animal): centred on the neck behind the head, widened to show past both sides
    of it; anything else shouldered is carried on the head."""
    pw, ph = prop_box(th["art"])
    if kind == "hold":
        return (-4 if th["art"] in LONG_TOOLS else -62) * p["s"], th["s"]  # a broom stands on the floor in the hands
    if th["art"] not in GRAZERS:  # an upright load (jar, basket, bundle) rides on the head, as drawn
        return -186 * p["s"], th["s"]
    ps = max(th["s"], 2.6 * 88 * p["s"] / pw)  # ~2.6 head widths: the load shows well past both sides of the head
    return -112 * p["s"] + 0.5 * ph * ps, ps
LONG_TOOLS = {"broom", "spear", "staff", "crook"}
SWAYERS = {"tree", "bush", "plant", "bamboo", "lily", "lotus", "vine", "thorns", "reed"}
GRAZERS = {"sheep", "flock", "pig", "oxen", "donkey", "hen", "calf", "frog", "fish", "wolf"}  # small idle life
FX_DEFAULT = "blue"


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


def walk_frames(dist: float, how: str) -> int:
    """How long a walk/run of `dist` units takes: ~150 units a second walking, ~330 running (never over 5 s)."""
    return max(18, min(150, round(dist / (5 if how == "walk" else 11))))


def perform_lines(people: list[dict], crowd: list[dict], said: list[dict], lines: list[dict], start_f: int, end_f: int,
                  things: dict | None = None, extra_props: list | None = None, fxs: dict | None = None,
                  stay: set | None = None) -> tuple[list, list]:
    """Act the scene's lines. people: {item, who, kind, x, y, s} (beats are added to item in place); things: prop id ->
    {item, id, art, x, y, s}. Everyone and everything comes on and goes off on the line that cues it (`enter`/`exit`,
    or, for a person, the first line that uses them), props move and are carried (hold/shoulder/give/drop).
    Returns talk [(speaker item, first frame, last frame)] and cues, one per line: (f0, f1, subject item or None,
    emotion of the subject, intensity, speaker item or None, the crowd acts) for the shot planner."""
    things, extra_props, fxs = things or {}, extra_props if extra_props is not None else [], fxs or {}
    byid = {p["who"]: p for p in people}
    attached = []  # [thing, holder, kind, from frame, to frame or None]
    riding = []  # [rider, animal, backwards, seat offset] while mounted
    feeling = {p["who"]: p["item"]["rig"].get("expression", "neutral") for p in people}

    def add(p, f, **b):
        if start_f <= f <= end_f:
            p["item"]["beats"].append({"frame": f, **b})

    # ---- who and what is on screen when: entrances on their cue, everything else from the start
    lf = []
    for ln in lines:
        ws = said[ln["w0"]:ln["w1"] + 1]
        lf.append((F(ws[0]["start"]), F(ws[-1]["end"])) if ws else None)
    first, entr, exits = {}, {}, {}
    for li, ln in enumerate(lines):
        uses = {ln["by"], ln.get("to"), *ln["actors"], *ln["emotion"], *ln["action"]} - {"narrator", None}
        uses |= {a.split(":")[1] for a in ln["action"].values() if ":" in a and a.split(":")[1] in things}
        for w in uses | set(ln.get("move") or {}):
            first.setdefault(w, li)
        for e in ln.get("enter") or []:
            who, _, how = e.partition(":")
            entr[who] = (li, how or None)
        for e in ln.get("exit") or []:
            who, _, how = e.partition(":")
            exits[who] = (li, how or None)
    for who, li in first.items():  # a person the script first uses after the opening line walks on for it
        if li > 0 and who not in entr and who not in (stay or ()) and (who in byid or who == "crowd"):  # (unless still here from the last scene)
            entr[who] = (li, None)

    def edge(x):
        return EDGE[0] if x < 960 else EDGE[1]

    def come_on(it, x, y, s, how, f, person):
        how = how or ("walk" if person else "pop")
        f = max(start_f, f - (8 if how in ("walk", "run") else 0))
        tr = it["rig"]["transform"] if "rig" in it else it["transform"]
        fl = bool(it.get("flip"))
        if how in ("walk", "run"):
            tr["x"] = edge(x)
            dur = go(it, x, None, f, how, s)
            it["beats"].append({"frame": f + dur + 4, "flip": fl})  # arrived: turn to face the scene again
            it.update(enter_frame=f, animation="none")
        elif how == "fly":
            tr["y"], tr["x"] = y - 900, x
            it["beats"].append({"frame": f, "ease": 30, "transform": {"y": y}, "gait": "fly"})
            it.update(enter_frame=f, animation="none")
        else:
            it.update(enter_frame=f, animation=how if how in ("pop", "fade") else "fade")

    def go_off(it, x, y, s, how, f, person):
        how = how or ("walk" if person else "vanish")
        if how in ("walk", "run"):
            go(it, edge(x), None, f, how, s, gone=True)
        elif how == "fly":
            it["beats"].append({"frame": f, "ease": 30, "transform": {"y": y - 900}, "gait": "fly"})
            it["exit_frame"] = min(end_f, f + 30)
        else:
            it["exit_frame"] = min(end_f, f + 8)

    def cue_frame(li, word_rx=None):
        if lf[li] is None:
            return start_f
        if word_rx:  # a prop pops in on the word that names it
            for w in said[lines[li]["w0"]:lines[li]["w1"] + 1]:
                if re.fullmatch(word_rx, norm(w["word"])):
                    return F(w["start"])
        return lf[li][0]


    def near(p, f, gap=18):  # something already moves this character around f
        return any(abs(b["frame"] - f) <= gap and (set(b.get("pose") or {}) - {"head", "torso"} or "transform" in b)  # head bobs don't count
                   for b in p["item"]["beats"])

    def transient(p, f, pose, hold=40):
        if near(p, f):  # busy (arriving, nudged): do the gesture a beat later rather than drop it
            f += 20
            if near(p, f):
                return
        add(p, f, pose=pose)
        add(p, f + hold, pose=rest_arms(posture(p["item"]["beats"], f)))

    def set_posture(p, f, new):
        if posture(p["item"]["beats"], f) == new or near(p, f, 30):
            return
        legs = {"stand": LEGS_STAND, "sit": LEGS_SIT, "kneel": LEGS_KNEEL}[new]
        add(p, f, ease=12, pose={**legs, **rest_arms(new)}, transform={"y": p["y"] + SINK[new] * p["s"], "rotation": 0})

    def other(p, to=None, f=None):  # who an action is aimed at: the line's addressee, else the nearest figure
        if to in byid and byid[to] is not p:
            return byid[to]
        return min((q for q in people if q is not p and (f is None or q["item"].get("enter_frame", 0) <= f)),  # only those on stage by then
                   key=lambda q: abs(q["x"] - p["x"]), default=None)

    def perform(p, act, f, to=None):
        act, _, arg = act.partition(":")
        target = float(arg) if re.fullmatch(r"-?\d+(\.\d+)?", arg) else None
        thing = things.get(arg)
        if act == "hug":
            act = "embrace"
        s, standing = p["s"], posture(p["item"]["beats"], f) == "stand"
        if (act in ("embrace", "give", "punch", "strike") or act == "reach" and to in byid) and standing and not moving(p, f):  # contact: close the gap first
            o = byid.get(to) if act == "give" else other(p, to, f)
            gap = (150 if act == "embrace" else 170 if act == "reach" else 190) * s
            if o is not None and o is not p and abs(o["x"] - p["x"]) > gap + 60:
                tx = o["x"] - gap * (1 if o["x"] > p["x"] else -1)
                dur = max(24, round(abs(tx - p["x"]) / 4.5))
                add(p, f, ease=dur, transform={"x": tx}, gait="walk")
                p["x"], f = tx, f + dur
        mount = next((r for r in riding if r[0] is p), None)
        if mount and (act in ("walk", "run", "stand", "jump", "dash", "fall") or act == "drop" and thing is mount[1]):  # climb down first
            riding.remove(mount)
            p["x"] = mount[1]["x"] + 110 * s * (-1 if facing_left(p, f) else 1)
            if act == "fall":  # thrown: flung clear and down in one motion, no polite step
                p["x"] = mount[1]["x"] + 200 * s * (-1 if facing_left(p, f) else 1)
                add(p, f, ease=6, pose={**LEGS_STAND, **POSES["fear"]}, transform={"x": p["x"], "y": p["y"] - 60 * s, "rotation": 0}, gait="walk")
                add(p, f + 7, ease=8, transform={"rotation": 82 * (-1 if p["x"] >= 960 else 1), "y": p["y"] - 30 * s}, pose=POSES["rest"])
                return
            add(p, f, ease=12, pose={**LEGS_STAND, **POSES["rest"]}, transform={"x": p["x"], "y": p["y"]}, gait="walk")
            if act in ("drop", "stand"):
                return
            f += 14
        if act == "ride" and thing and not mount:  # sit astride the animal's back, then go wherever it goes
            back = 0.55 * prop_box(thing["art"])[1] * thing["s"]
            dx = -40 * s * sum(r[1] is thing for r in riding)  # a second rider sits behind the first
            gap = thing["x"] + dx - p["x"]
            if abs(gap) > 40:  # walk up beside the animal before climbing on
                dur = max(12, round(abs(gap) / 4.5))
                add(p, f, flip=gap < 0)
                add(p, f, ease=dur, transform={"x": thing["x"] + dx - 30 * s * (1 if gap > 0 else -1)}, gait="walk")
                f += dur
            add(p, f, ease=14, pose={**LEGS_RIDE, **POSES["rest"]}, transform={"x": thing["x"] + dx, "y": thing["y"] - back + 34 * s})
            p["x"] = thing["x"] + dx
            p["item"]["z"] = max(p["item"]["z"], thing["item"]["z"] + 0.5)  # astride: in front of the animal's body
            riding.append([p, thing, facing_left(p, f) != bool(thing["item"].get("flip")), dx])
            return
        held = next((a[0] for a in attached if a[1] is p and a[4] is None), None)
        if act == "reach" and held and held["art"] in ("teapot", "jar", "pot", "bucket", "cup"):  # reaching with a vessel = pouring: tip it
            tip, x0 = -40 if facing_left(p, f) else 40, x_at(p, f)
            held["item"]["beats"] += [{"frame": f + 4, "ease": 10, "transform": {"rotation": tip, "x": x0 + 1.75 * tip * s}},
                                      {"frame": f + 70, "ease": 12, "transform": {"rotation": 0, "x": x0}}]
            return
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
            o = other(p, to, f)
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
            o = other(p, to, f)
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
            o = other(p, to, f)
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
            for q in sorted((q for q in people if q is not p), key=lambda q: abs(q["x"] - p["x"])):  # personal space: never end inside someone
                tx = p["x"] + dx
                if abs(tx - q["x"]) < 150 * s and (q["x"] - p["x"]) * dx > 0:
                    dx = q["x"] - 150 * s * (1 if dx > 0 else -1) - p["x"]
            dur = max(24, round(abs(dx) / (4.5 if act == "walk" else 10)))  # walking ~135 units a second
            add(p, f, ease=dur, transform={"x": p["x"] + dx}, gait=act)
            p["x"] += dx  # later lines act from where they stopped
        elif act == "appear":
            p["item"].update(enter_frame=min(max(f, start_f), end_f), animation="fade")
        elif act == "vanish":
            p["item"]["exit_frame"] = min(max(f, start_f), end_f)
        elif act in ("hold", "shoulder") and thing:
            attach(thing, p, act, f)
        elif act == "give" and thing and to in byid:
            o = byid[to]
            add(p, f, ease=8, pose=POSES["reach"])
            add(o, f + 6, ease=8, pose=POSES["reach"])
            release(thing, f + 8)
            attach(thing, o, "hold", f + 14)
            add(p, f + 30, ease=10, pose=rest_arms(posture(p["item"]["beats"], f)))
        elif act == "drop" and thing:
            release(thing, f)
            d = -1 if facing_left(p, f) else 1
            thing["item"]["beats"].append({"frame": f, "ease": 10, "transform": {"x": p["x"] + 50 * s * d, "y": thing["y"]}})
            thing["x"] = p["x"] + 50 * s * d
            add(p, f, ease=8, pose=POSES["reach"])
            add(p, f + 24, ease=10, pose=rest_arms(posture(p["item"]["beats"], f)))
        elif act == "sweep" and not near(p, f, 30):
            tool = next((a[0] for a in attached if a[1] is p and a[4] is None), None)
            for k in range(8):
                add(p, f + k * 9, ease=8, pose=POSES["sweep_a" if k % 2 else "sweep_b"], _keep=True)
                if tool:  # the broom swings about the hands: tilt it and slide its foot the other way (it pivots on its foot)
                    a = 16 if k % 2 else -16
                    lean = prop_box(tool["art"])[1] * tool["s"] * math.sin(math.radians(a))
                    tool["item"]["beats"].append({"frame": f + k * 9, "ease": 8, "transform": {"rotation": a, "x": p["x"] - lean}})
            if tool:
                tool["item"]["beats"].append({"frame": f + 76, "ease": 10, "transform": {"rotation": 0, "x": p["x"]}})
            add(p, f + 76, ease=10, pose=rest_arms(posture(p["item"]["beats"], f)))
        elif act == "dance" and standing:
            for k in range(8):
                add(p, f + k * 9, ease=8, pose=POSES["raise" if k % 2 else "open"], transform={"rotation": 6 if k % 2 else -6, "y": p["y"] - (10 * s if k % 2 else 0)})
            add(p, f + 74, ease=10, pose=POSES["rest"], transform={"rotation": 0, "y": p["y"]})
        elif act == "fly":  # rise and hover (fly:x travels there at that height); "land" comes down
            up = p["y"] - 170 * s
            tx = target if target is not None else p["x"]
            if tx != p["x"]:
                add(p, f, flip=tx < p["x"])
            add(p, f, ease=max(16, walk_frames(abs(tx - p["x"]), "run") // 2), pose=POSES["fly"], transform={"x": tx, "y": up, "rotation": 0}, gait="fly")
            p["item"]["shadow"] = p["item"].get("shadow", True)
            p["x"], p["air"] = tx, True
        elif act == "land":
            if not p.get("air") and p["y"] < GF - 60:  # perched (a tree, a wall): climb down to the ground
                p["y"] = GF
            add(p, f, ease=16, pose={**LEGS_STAND, **POSES["rest"]}, transform={"y": p["y"], "rotation": 0})
            p["air"] = False
        elif act == "dash":  # superspeed: there in a blink, a streak left behind
            tx = target if target is not None else p["x"] + 600 * (-1 if facing_left(p, f) else 1)
            x0 = p["x"]
            add(p, f, flip=tx < x0)
            add(p, f, ease=6, transform={"x": tx}, gait="run")
            fx = fxs.get(p["who"]) or FX_DEFAULT
            extra_props.append({"id": f"{p['item']['id']}-streak{f}", "asset": f"streak_{'gold' if fx == 'bolt' else fx}",
                                "transform": {"x": min(x0, tx), "y": p["y"] - 90 * s, "scale": abs(tx - x0) / 400, "rotation": 0},
                                "flip": False, "z": p["item"]["z"] - 0.2, "enter_frame": f, "exit_frame": f + 16,
                                "animation": "wipe", "beats": []})
            p["x"] = tx
        elif act in ("blast", "power", "punch"):
            fx = fxs.get(p["who"]) or FX_DEFAULT
            o = other(p, to, f)
            if act == "power":
                add(p, f, ease=10, pose=POSES["raise"])
                add(p, f + 50, ease=12, pose=rest_arms(posture(p["item"]["beats"], f)))
                extra_props.append({"id": f"{p['item']['id']}-aura{f}", "asset": f"aura_{'white' if fx == 'bolt' else fx}",
                                    "transform": {"x": p["x"], "y": p["y"] - 95 * s, "scale": s, "rotation": 0}, "flip": False,
                                    "z": p["item"]["z"] - 0.3, "enter_frame": f, "exit_frame": f + 60, "animation": "pop",
                                    "idle": "flicker", "beats": []})
            elif act == "punch":
                perform(p, "strike", f, to)
                if o:
                    hx = (p["x"] + o["x"]) / 2
                    extra_props.append({"id": f"{p['item']['id']}-hit{f}", "asset": "impact", "transform": {"x": hx, "y": p["y"] - 110 * s, "scale": s * 0.9, "rotation": 0},
                                        "flip": False, "z": 3000, "enter_frame": f + 2, "exit_frame": f + 16, "animation": "pop", "beats": []})
            else:
                eyes = p.get("beam_from") == "eyes"
                d = 1 if (o["x"] if o else (0 if facing_left(p, f) else 1920)) > p["x"] else -1
                hy = p["y"] - (172 if eyes else 118) * s
                tx, ty = (o["x"], o["y"] - 100 * o["s"]) if o else (p["x"] + 800 * d, hy)
                hx = p["x"] + (12 if eyes else 115) * s * d
                length = max(60.0, math.hypot(tx - hx, ty - hy))
                ang = math.degrees(math.atan2(ty - hy, tx - hx))
                add(p, f, flip=d < 0)  # flip mirrors the rig, so one arm pose aims both ways
                add(p, f - 3, ease=4, pose={"head": -4} if eyes else {"arm_right": -90, "forearm_right": 0, "head": -3})
                add(p, f, expression="rage" if eyes else "determined")
                add(p, f + 34, ease=10, pose=rest_arms(posture(p["item"]["beats"], f)))
                extra_props.append({"id": f"{p['item']['id']}-beam{f}", "asset": "bolt" if fx == "bolt" else f"beam_{fx}",
                                    "transform": {"x": hx, "y": hy, "scale": length / 400, "rotation": round(ang, 1)}, "flip": False,
                                    "z": 3000, "enter_frame": f, "exit_frame": f + 28, "animation": "wipe", "idle": "flicker", "beats": []})
                if o and not near(o, f + 8, 10):
                    add(o, f + 8, ease=4, pose=POSES["fear"], transform={"x": o["x"] + 26 * o["s"] * d})
                    add(o, f + 40, ease=12, pose=rest_arms(posture(o["item"]["beats"], f)), transform={"x": o["x"]})
                    extra_props.append({"id": f"{p['item']['id']}-hit{f}", "asset": "impact", "transform": {"x": tx, "y": ty, "scale": 0.8, "rotation": 0},
                                        "flip": False, "z": 3001, "enter_frame": f + 6, "exit_frame": f + 22, "animation": "pop", "beats": []})

    def facing_left(p, f):
        left = bool(p["item"].get("flip"))
        for b in sorted(p["item"]["beats"], key=lambda b: b["frame"]):
            if b["frame"] > f:
                break
            if b.get("flip") is not None:
                left = b["flip"]
        return left

    def x_at(p, f):  # where p is at frame f, part way through any move (linear: close enough for a pickup)
        x = p["item"]["rig"]["transform"]["x"]
        for b in sorted(p["item"]["beats"], key=lambda b: b["frame"]):
            bx = (b.get("transform") or {}).get("x")
            if bx is None or b["frame"] > f:
                continue
            e = b.get("ease") or 1
            x = bx if f >= b["frame"] + e else x + (bx - x) * (f - b["frame"]) / e
        return x

    def attach(th, p, kind, f):
        release(th, f)
        it = th["item"]
        dy, ps = carry_spot(th, p, kind)
        it["beats"].append({"frame": f + 4, "ease": 12, "transform": {"x": x_at(p, f + 4), "y": p["y"] + dy, "scale": ps}})
        it["z"] = p["item"]["z"] + (0.5 if kind == "hold" else -0.5)  # in the hands in front; across the shoulders behind the head
        add(p, f, ease=10, pose=POSES["carry" if kind == "hold" else "shoulder"], _keep=True)
        attached.append([th, p, kind, f, None])

    def release(th, f):
        for a in attached:
            if a[0] is th and a[4] is None:
                a[4] = f
                th["item"]["beats"].append({"frame": f, "ease": 10, "transform": {"scale": th["s"]}})
                add(a[1], f + 10, ease=10, pose=rest_arms(posture(a[1]["item"]["beats"], f)), _keep=True)

    def go(it, x, y, f, how, s, gone=False):  # walk/run/fly an item to x (y) from frame f, facing the way it goes
        x0 = it["rig"]["transform"]["x"] if "rig" in it else it["transform"]["x"]
        for b in sorted(it["beats"], key=lambda b: b["frame"]):
            if b["frame"] <= f and "x" in (b.get("transform") or {}):
                x0 = b["transform"]["x"]
        dur = walk_frames(abs(x - x0), "run" if how in ("run", "fly") else "walk")
        if abs(x - x0) > 1:
            it["beats"].append({"frame": f, "flip": x < x0})
        it["beats"].append({"frame": f, "ease": dur, "transform": {"x": x, **({"y": y} if y is not None else {})},
                            **({"gait": how} if how in ("walk", "run", "fly", "ride", "lift") else {})})
        if gone:
            it["exit_frame"] = min(end_f, f + dur)
        return dur

    def moving(p, f):  # on the way somewhere (walk/run/fly): the feeling shows in the face, not the arms
        return any(b.get("gait") and b["frame"] - 4 <= f <= b["frame"] + (b.get("ease") or 8) for b in p["item"]["beats"])

    def free(p, g):  # standing or sitting on the ground, not walking, lying, kneeling or busy: can take a sub-beat
        bs = sorted((b for b in p["item"]["beats"] if b["frame"] <= g and b.get("transform")), key=lambda b: b["frame"])
        tilt = next((b["transform"]["rotation"] for b in reversed(bs) if "rotation" in b["transform"]), 0)
        y = next((b["transform"]["y"] for b in reversed(bs) if "y" in b["transform"]), p["item"]["rig"]["transform"]["y"])
        return (abs(tilt) <= 30 and y > p["item"]["rig"]["transform"]["y"] - 50 * p["s"] and not moving(p, g)
                and not near(p, g, 24) and posture(p["item"]["beats"], g) != "kneel")

    def feel(p, emo, k, f0, f1, keep):
        add(p, f0, expression=emo)
        feeling[p["who"]] = emo
        body, s = EMOTION_BODY.get(emo), p["s"]
        if moving(p, f0) or moving(p, f0 + 20):
            return
        if k >= 2 and body and not near(p, f0, 6):
            amt = 1.0 if k == 3 else 0.7
            add(p, f0, ease=10, pose={j: round(v * amt, 1) for j, v in body.items()})
            if not keep:
                add(p, f1 + 15, ease=14, pose=rest_arms(posture(p["item"]["beats"], f1)))
        if k == 3 and posture(p["item"]["beats"], f0) == "stand" and not any(abs(b["frame"] - f0) <= 20 and "transform" in b for b in p["item"]["beats"]):
            o = other(p, f=f0)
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

    for who, (li, how) in entr.items():
        if who in byid:
            p = byid[who]
            come_on(p["item"], p["x"], p["y"], p["s"], how, cue_frame(li), True)
        elif who == "crowd":
            for j, c in enumerate(crowd):
                tr = c["rig"]["transform"]
                come_on(c, tr["x"], tr["y"], tr["scale"], how, cue_frame(li) + 5 * j, True)
        elif who in things:
            t = things[who]
            rx = next((rx for rx, arts in SS.DEMANDS.items() if t["art"] in arts), re.escape(t["art"])) + r"|" + re.escape(t["id"])
            come_on(t["item"], t["x"], t["y"], t["s"], how, cue_frame(li, rf"(?:{rx})"), False)
    talk, cues = [], []
    for li, ln in enumerate(lines):
        ws = said[ln["w0"]:ln["w1"] + 1]
        if not ws:
            continue
        f0, f1 = F(ws[0]["start"]), F(ws[-1]["end"])
        nxt = lines[li + 1] if li + 1 < len(lines) else {}
        for k, (who, m) in enumerate((ln.get("move") or {}).items()):  # props (and people) moved by the line
            ent = things.get(who) or byid.get(who)
            if ent is None:
                continue
            if m == "hop":
                ent["item"]["beats"] += [{"frame": f0 + 2 * k, "ease": 6, "transform": {"y": ent["y"] - 40 * ent["s"]}},
                                         {"frame": f0 + 2 * k + 7, "ease": 6, "transform": {"y": ent["y"]}}]
            else:
                how, x = m.split(":")
                lift = how == "lift"  # carried in someone's arms: raised and tipped back, at the carrier's walking pace
                go(ent["item"], float(x), ent["y"] - (200 if how == "fly" else max(70 * ent["s"], 105) if lift else 0), f0 + 2 * k, how, ent["s"])
                for rp, an, back, dx in riding:  # a rider goes where the animal goes (facing its way, or the other way)
                    if an is ent:
                        go(rp["item"], float(x) + dx, None, f0 + 2 * k, "ride", rp["s"])
                        rp["x"] = float(x) + dx
                        fl = [b for b in rp["item"]["beats"] if b.get("flip") is not None and b["frame"] == f0 + 2 * k]
                        for b in fl:
                            b["flip"] = b["flip"] != back
                if lift or ent.pop("_lifted", None):
                    ent["item"]["beats"][-1]["transform"]["rotation"] = -20 if lift else 0
                    ent["_lifted"] = lift or None
                ent["x"] = float(x)
        for k, (who, act) in enumerate(ln["action"].items()):
            if who in byid:
                aim = ln.get("to") or next((a for a in ln["actors"] if a != who and a in byid), None)  # else the line's other actor
                perform(byid[who], act, f0 + 3 * k, aim)
            elif who == "crowd" and act == "dance":
                for j, c in enumerate(crowd):
                    for k in range(8):
                        g = f0 + j * 4 + k * 10
                        if start_f <= g <= end_f:
                            c["beats"].append({"frame": g, "ease": 9, "pose": POSES["raise" if (k + j) % 2 else "open"],
                                               "transform": {"rotation": 6 if (k + j) % 2 else -6}})
                    c["beats"].append({"frame": min(end_f, f0 + j * 4 + 84), "ease": 10, "pose": POSES["rest"], "transform": {"rotation": 0}})
            elif who == "crowd" and (act in CROWD_POSES or act == "strike"):
                for j, c in enumerate(crowd):  # strike = a punching drill, alternating fists
                    poses = [STRIKE_R if k % 2 else STRIKE_L for k in range(4)] if act == "strike" else [CROWD_POSES[act]]
                    bs = [{"frame": f0 + j % 5 + 12 * k, "ease": 4 if act == "strike" else 8, "pose": pz} for k, pz in enumerate(poses)]
                    c["beats"] += [b for b in (*bs, {"frame": f0 + 36 + 12 * len(poses) + j % 5, "pose": POSES["rest"]}) if start_f <= b["frame"] <= end_f]
        for i, (who, emo) in enumerate(ln["emotion"].items()):
            if who in byid:  # each actor a few frames apart: two figures never move as one
                feel(byid[who], emo, ln["intensity"], f0 + 3 * i, f1 + 5 * i, keep=(nxt.get("emotion") or {}).get(who) == emo)
            elif who == "crowd":  # the crowd's faces follow the line's feeling; strong ones move the body too
                for j, c in enumerate(crowd):
                    bs = [{"frame": f0 + j % 5, "expression": emo}]
                    if emo in ("joy", "fear", "awe", "shocked", "surprise", "angry"):
                        bs += [{"frame": f0 + j % 5, "pose": POSES["raise" if emo in ("joy", "awe") else "fear"]},
                               {"frame": f0 + 40 + j % 5, "pose": POSES["rest"]}]
                    c["beats"] += [b for b in bs if start_f <= b["frame"] <= end_f]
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
        if f1 - f0 > 100:  # sub-beats: a long line's actors keep acting through it, not only on its first word
            for i, w in enumerate(a for a in ln["actors"] if a in byid and byid[a] is not speaker):
                p, done = byid[w], False
                body = EMOTION_BODY.get(feeling.get(w)) or POSES["explain"]
                for n, g in enumerate(range(f0 + 70 + 9 * i, f1 - 25, 60)):
                    if not free(p, g):
                        continue
                    o = other(p, f=g)
                    look = (-6 if o["x"] > p["x"] else 6) if o and n % 2 else 3
                    add(p, g, ease=14, pose={**({j: round(v * 0.6, 1) for j, v in body.items()} if n % 2 == 0 else POSES["open"]), "head": look})
                    done = True
                if done:
                    add(p, f1 + 12 + 4 * i, ease=14, pose=rest_arms(posture(p["item"]["beats"], f1)))
        for k, (who, (xl, how)) in enumerate(exits.items()):
            if xl != li:
                continue
            if who in byid:
                p = byid[who]
                go_off(p["item"], p["x"], p["y"], p["s"], how, f0 + 4 + 3 * k, True)
            elif who == "crowd":
                for j, c in enumerate(crowd):
                    go_off(c, c["rig"]["transform"]["x"], c["rig"]["transform"]["y"], 1, how, f0 + 4 + 5 * j, True)
            elif who in things:
                t = things[who]
                release(t, f0)
                go_off(t["item"], t["x"], t["y"], t["s"], how, f0 + 4 + 3 * k, False)
        subject = speaker or next((byid[w] for w in ln["actors"] + list(ln["emotion"]) + list(ln["action"]) if w in byid), None)
        emo = feeling.get(subject["who"]) if subject else None
        cues.append((f0, f1, subject["item"] if subject else None, emo, ln["intensity"], speaker["item"] if speaker else None,
                     "crowd" in ln["actors"] or "crowd" in ln["action"]))

    for k, p in enumerate(people):  # small life between bigger moves: head tilts, weight shifts, every third a body sub-beat
        for n, g in enumerate(range(start_f + 20 + 11 * k, end_f - 20, 80)):
            if n % 3 == 2 and free(p, g) and free(p, g + 50):
                emo = next((b["expression"] for b in sorted(p["item"]["beats"], key=lambda b: -b["frame"]) if b["frame"] <= g and b.get("expression")),
                           p["item"]["rig"].get("expression"))  # the feeling at that moment, not the scene's last
                body = EMOTION_BODY.get(emo) or EMOTION_BODY["calm"]
                add(p, g, ease=20, pose={**{j: round(v * 0.5, 1) for j, v in body.items()}, "head": 4 if n % 2 else -4})
                add(p, g + 50, ease=20, pose=rest_arms(posture(p["item"]["beats"], g)))
            elif not near(p, g, 26):
                add(p, g, ease=20, pose={"head": 3 if n % 2 else -3, "torso": 1.2 if n % 2 else -1.2})
    for k, c in enumerate(crowd):
        for n, g in enumerate(range(start_f + (k * 17) % 90, end_f - 10, 90)):
            c["beats"].append({"frame": g, "ease": 20, "pose": {"head": 4 if (n + k) % 2 else -4}})
    for p in people:  # a walk owns the x: drop stale "settle back" x beats queued by earlier lines that land inside it
        walks = [(b["frame"], b["frame"] + (b.get("ease") or 8) + 20) for b in p["item"]["beats"] if b.get("gait") and "x" in (b.get("transform") or {})]
        for b in p["item"]["beats"]:
            tr = b.get("transform") or {}
            if "x" in tr and not b.get("gait") and any(g0 <= b["frame"] <= g1 for g0, g1 in walks):
                b["transform"] = {k: v for k, v in tr.items() if k != "x"}
                if not b["transform"]:
                    del b["transform"]
    for th, p, kind, fa, fb in attached:  # a carried thing goes where its holder goes; the holder's hands stay on it
        fb = end_f if fb is None else fb
        x, y = p["item"]["rig"]["transform"]["x"], p["item"]["rig"]["transform"]["y"]
        for b in sorted(p["item"]["beats"], key=lambda b: b["frame"]):
            tr = b.get("transform") or {}
            x, y = tr.get("x", x), tr.get("y", y)
            if fa + 4 < b["frame"] < fb and ("x" in tr or "y" in tr):
                th["item"]["beats"].append({"frame": b["frame"], "ease": b.get("ease", 8), "transform": {"x": x, "y": y + carry_spot(th, p, kind)[0]}})
            elif b["frame"] <= fa + 4 < b["frame"] + (b.get("ease") or 0) - 16 and "x" in tr:  # picked up mid-walk: keep walking with them
                th["item"]["beats"].append({"frame": fa + 16, "ease": b["frame"] + b["ease"] - fa - 16, "transform": {"x": x}})
            if fa < b["frame"] < fb and b.get("pose") and not b.get("_keep"):
                b["pose"] = {j: v for j, v in b["pose"].items() if j not in ARMS}
    for p in people:
        for b in p["item"]["beats"]:
            b.pop("_keep", None)
            if b.get("pose") == {}:
                del b["pose"]
        p["item"]["beats"] = [b for b in p["item"]["beats"] if set(b) - {"frame", "ease"}]
    for it in [p["item"] for p in people] + crowd + [t["item"] for t in (things or {}).values()] + list(extra_props or []):
        it["beats"] = [b for b in it.get("beats", []) if start_f <= b["frame"] <= end_f]  # timed moves never spill out of the scene
    return talk, cues


def build_cast(beat: dict, chars: dict, t0: float, t1: float, start_f: int, end_f: int, said: list[dict], sid: str,
               stay: set | None = None):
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
        kind = c.get("art") or ch.art  # a costume for this scene (rags), else their own art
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
        item["mark"] = [x, y, s]  # where they stand in the scene (the camera frames marks, not entrance edges)
        people.append({"item": item, "who": c["who"], "kind": kind, "x": x, "y": y, "s": s,
                       "beam_from": getattr(ch, "beam_from", "hands")})
        characters.append(item)
        focus += [x] + [b["transform"]["x"] for b in beats if "x" in b.get("transform", {})]
    things = {}
    for j, p in enumerate(beat["props"]):
        x, y, s = p["x"], p["y"] if p.get("y") is not None else GF, p.get("s") or 1.2
        beats, extra = act_beats(p, False, t0, t1, x, y, s)
        idle = "flicker" if p["art"] in FLICKER else "sway" if p["art"] in SWAYERS else "graze" if p["art"] in GRAZERS else None
        item = {"id": f"{sid}-p{j}-{p['art']}", "asset": p["art"], "flip": bool(p.get("flip")), "z": y + j * 0.01 - 1,
                "transform": {"x": x, "y": y, "scale": extra.get("scale0", s)}, "beats": [b for b in beats if start_f <= b["frame"] <= end_f],
                "animation": "none", "idle": extra.get("idle", idle), "mark": [x, y, s]}
        things[p.get("id") or p["art"]] = {"item": item, "id": p.get("id") or p["art"], "art": p["art"], "x": x, "y": y, "s": s}
        if "enter_frame" in extra:
            item.update(enter_frame=min(max(extra["enter_frame"], start_f), end_f), animation="pop")
        if "exit_frame" in extra:
            item["exit_frame"] = min(max(extra["exit_frame"], start_f), end_f)
        props.append(item)
        if p["art"] not in SKY_OBJECTS:
            focus.append(x)
    fxs = {cid: getattr(ch, "fx", None) for cid, ch in chars.items()}
    extra_props: list = []
    talk, cues = perform_lines(people, crowd, said, beat["lines"], start_f, end_f, things, extra_props, fxs, stay)
    for t in things.values():
        t["item"]["beats"].sort(key=lambda b: b["frame"])
        t["item"]["beats"] = [b for b in t["item"]["beats"] if start_f <= b["frame"] <= end_f]
    props += [e for e in extra_props if e["enter_frame"] < end_f]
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
    now = [sf]  # the frame the current shot frames people at

    def at(c, f=None) -> tuple:  # where c stands at frame f (default: the shot's middle): its mark, then any walk/move so far
        x, y, s = c["mark"] if c.get("mark") else (c["rig"]["transform"]["x"], c["rig"]["transform"]["y"], c["rig"]["transform"]["scale"])
        f = now[0] if f is None else f
        for b in sorted(c.get("beats", []), key=lambda b: b["frame"]):
            if b["frame"] > f:
                break
            x = (b.get("transform") or {}).get("x", x)
        return x, y, s
    on = lambda c, a, b: (c.get("enter_frame") or sf) < b - 8 and (c.get("exit_frame") is None or c["exit_frame"] > a + 8)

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
    movers = people + [p for p in props if p["asset"] not in SKY_OBJECTS]  # a walking sheep is followed like a walking man
    walks = sorted(((b["frame"], b["frame"] + (b.get("ease") or 8), c, b["transform"]["x"]) for c in movers
                    for b in c.get("beats", []) if b.get("gait") and "x" in (b.get("transform") or {})), key=lambda w: w[0])
    busy = lambda p, a, b: any(a <= q["frame"] < b and "transform" in q for q in p.get("beats", []))
    shots, notes, last = [], [], (prev["shot"], prev["subject"]) if prev else (None, None)
    pace = PACE if people else {k: (max(lo, 3.0), max(hi, 6.0)) for k, (lo, hi) in PACE.items()}  # empty set: longer moves
    segs = segments(said, lines, sf, ef, theme, pace)
    if people and new_place and (not prev or prev["shot"] != "establishing") and segs[0][3] - segs[0][2] > (EST_MAX + 2) * FPS:
        w0, w1, a, b = segs[0]  # hold the wide shot ~3 s, then cut in to the people for the rest of the line
        k = next((k for k in range(w0 + 1, w1 + 1) if F(said[k]["start"]) >= a + EST_MAX * FPS), None)
        if k is not None:
            segs = [(w0, k - 1, a, F(said[k]["start"]) - 3), (k, w1, F(said[k]["start"]) - 3, b)] + list(segs[1:])
    every, all_leads = people, leads
    for n, (w0, w1, s0, s1) in enumerate(segs):
        people = [c for c in every if on(c, s0, s1)]  # only who is on screen during this shot
        now[0] = (s0 + s1) // 2
        leads = [at(c) for c in people]
        main = people[0] if people else None
        wl = [norm(w["word"]) for w in said[w0:w1 + 1]] if w1 >= w0 else []
        cue = next((c for c in cues if c[0] < s1 - 6 and c[1] > s0 + 6), None) or next((c for c in reversed(cues) if c[0] <= s1), None)
        subject = (cue[2] if cue and cue[2] is not None and cue[2] in people else None) or main
        speaker = next((it for it, g0, g1 in talk if g0 < s1 - 6 and g1 > s0 + 6), None)
        strong = cue and cue[2] is not None and cue[3] in STRONG and cue[4] >= 2 and s1 - cue[0] > 20
        acting = next((c for c in people for b in c["beats"] if s0 <= b["frame"] < s1 and
                       (b.get("pose") and len(b["pose"]) > 2 or b.get("expression") not in (None, "neutral"))), None)
        thing = next((p for p in sorted(props, key=lambda p: not busy(p, s0, s1)) if p["asset"] in PROP_WORDS and p["asset"] not in SKY_OBJECTS and on(p, s0, s1)
                      and any(re.fullmatch(PROP_WORDS[p["asset"]], x) for x in wl)), None)
        if thing is None:  # a small thing that appears on this line is shown appearing
            thing = next((p for p in props if p["asset"] not in SKY_OBJECTS and s0 - 4 <= (p.get("enter_frame") or -99) < s1 - 20
                          and prop_box(p["asset"])[1] * p["transform"]["scale"] < 140), None)
        mob = [at(c) for c in chars if c["asset"].startswith("crowd") and on(c, s0, s1)] if cue and cue[6] and cue[2] is None else []
        walking = max((w for w in walks if min(w[1], s1) - max(w[0], s0) >= 12 and on(w[2], s0, s1)),
                      key=lambda w: min(w[1], s1) - max(w[0], s0), default=None)  # overlapping moves: follow the longest
        frames = None
        kind, why, subj = "full", "the people in the scene, held still", subject
        if n == 0 and new_place and (not prev or prev["shot"] != "establishing"):
            kind, why = "establishing", "new place: show where we are"
        elif walking:
            kind, why, subj = "tracking", f"{walking[2]['asset']} walks: follow the move", walking[2]
        elif speaker is not None and any(c is speaker for c in people):
            spk = speaker
            listener = min((c for c in people if c is not spk), key=lambda c: abs(at(c)[0] - at(spk)[0]), default=None)
            if last == ("close", spk["asset"]) and listener is not None:
                kind, why, subj = "reaction", f"{listener['asset']} listens to {spk['asset']}", listener
            else:
                kind, why, subj = "close", f"{spk['asset']} speaks: on the speaker", spk
        elif thing is not None and (s1 - s0) >= 1.4 * FPS and last[0] != "insert":
            kind, why, subj = "insert", f"the words name the {thing['asset']}: cut in on it", thing
        elif strong and subject is not None and last[0] != "push":
            kind, why = "push", f"{subject['asset']} feels {cue[3]}: move in on the line"
            a = max(s0, cue[0] - 6)
            frames = [a, min(s1, max(a + 45, cue[0] + 75))]
        elif mob:  # the crowd acts and no one named leads the line: show the crowd doing it
            kind, why, subj = "full", "the crowd acts: frame them with the people", None
        elif (acting or cue and cue[2] is not None) and subject is not None:
            subj = subject if cue and cue[2] is not None else acting
            kind, why = "medium", f"{subj['asset']} acts: on the action"
        if subj is not None and kind in ("medium", "close", "full") and last == (kind, subj["asset"]):
            kind, why = ("full" if kind != "full" else "medium"), why + " (size changed: no jump cut)"
        if kind == "full" and len(people) == 1 and last[0] == "full" and subj is not None:
            kind = "medium"

        if kind == "establishing":
            z, cx, cy = fit(leads, 0.3, focus)
            c0, c1, frames = cam(z * 1.12, cx, cy), cam(z, cx, cy), [s0, min(s1, s0 + 120)]
        elif kind == "tracking":
            f0, f1, mover, x1 = walking
            group = people + ([] if mover in people else [mover])
            start = [at(c, max(s0, f0) - 1) for c in group]
            moved = [(x1, p[1], p[2]) if c is mover else p for c, p in zip(group, start)]
            z, cx, cy = fit(start + moved, 0.5)
            c0, c1, frames = cam(z, *fit(start, 0.5)[1:]), cam(z, *fit(moved, 0.5)[1:]), [max(s0, f0), min(s1, f1)]
        elif kind in ("close", "reaction"):
            z, cx, cy = close(subj)
            if kind == "reaction":
                z *= 0.85
            c0, c1 = cam(z, cx, cy), cam(z * 1.04, cx, cy)
        elif kind == "insert":
            x, y, s = subj.get("mark") or (subj["transform"]["x"], subj["transform"]["y"], subj["transform"]["scale"])
            pw, ph = prop_box(subj["asset"])
            twins = [(p.get("mark") or [p["transform"]["x"]])[:1] for p in props if p["asset"] == subj["asset"] and on(p, s0, s1)]  # "twelve baskets": frame them all
            if len(twins) > 1:
                x, pw = (min(t[0] for t in twins) + max(t[0] for t in twins)) / 2, (max(t[0] for t in twins) - min(t[0] for t in twins)) / s + pw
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
        elif leads or mob:  # explainer framing: people fill the frame (waist-up when they stand close)
            z, cx, cy = fit(leads + mob, 0.66)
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


def lettering(beat: dict, chars: dict, said: list[dict], sid: str, s0: float, s1: float, theme: str, named: set) -> list[dict]:
    """The words on screen for a scene. Narration is voice only (explainer style: no subtitles); a name label points at
    each person the first time they act. Motion comic: speech in balloons over the speaker, sound effects and focus
    lines. Zen: a teaching held as a quote card; gospel: a line's verse beneath the frame. `named` carries across scenes."""
    sf, ef, out = F(s0), F(s1), []
    clip = lambda f: min(max(f, sf), ef)
    for ln in beat["lines"]:
        ws = said[ln["w0"]:ln["w1"] + 1]
        for who in ([ln["by"]] if ln["by"] != "narrator" else []) + ln["actors"]:
            if ws and who in chars and who not in named and who not in (ln.get("offscreen") or []):
                named.add(who)
                name = chars[who].name.lower()
                out.append({"text": name if len(name) <= 16 else name.split()[0], "x": 0, "y": 0, "enter_frame": clip(F(ws[0]["start"]) + 6),
                            "exit_frame": clip(F(ws[0]["start"]) + 6 + 3 * FPS), "style": "label", "animation": "none", "speaker": f"{sid}-{who}"})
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
        return [t for t in out if t["exit_frame"] > t["enter_frame"]]
    for ln in beat["lines"]:
        ws = said[ln["w0"]:ln["w1"] + 1]
        if not ws:
            continue
        f0 = F(ws[0]["start"])
        if ln["by"] != "narrator":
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
    named = set()  # who has had a name label
    for i, (beat, t) in enumerate(zip(flat, spoken)):
        ci, bi = beat["chapter"], beat["beat"]
        s0 = starts[i]
        s1 = starts[i + 1] if i + 1 < len(flat) else timing["duration"]
        sf, ef = F(s0), F(s1)
        sid = f"c{ci + 1:02d}b{bi + 1:02d}"
        heard = [w for w in words if t["start"] - 0.3 <= w["start"] < t["end"] + 0.3]
        said = align(beat["say"], heard, t["start"], t["end"])
        stay = set()  # same place as the last scene: whoever was still there at its end does not walk on again
        if i and beat["place"] == flat[i - 1]["place"]:
            gone = {e.partition(":")[0] for ln in flat[i - 1]["lines"] for e in ln.get("exit") or []}
            stay = {c["who"] for c in flat[i - 1]["cast"]} - gone
            stay -= {c["who"] for c in beat["cast"] if not 0 <= c.get("x", 960) <= 1920}  # marked offscreen: walks on again
        chars, props, focus, talk, cues = build_cast(beat, script.characters, t["start"], s1, sf, ef, said, sid, stay)
        new_place = i == 0 or bi == 0 or beat["place"] != flat[i - 1]["place"]
        shots, shot_notes = plan_coverage(chars, props, focus, said, beat["lines"], talk, cues, new_place,
                                          notes[-1] if notes else None, i, sf, ef, theme)
        for k, note in enumerate(shot_notes):
            note.update(id=sid if k == 0 else f"{sid}.{k + 1}", place=f"{beat['place']}/{beat['sky']}",
                        cast=[c["asset"] for c in chars if not c["asset"].startswith("crowd")], props=[p["asset"] for p in props],
                        transition=("dip" if bi == 0 and ci > 0 else "cut") if k == 0 else "cut")
        notes += shot_notes
        texts = lettering(beat, script.characters, said, sid, s0, s1, theme, named)
        for lb in texts:  # a name label waits until its person has arrived (walked or flown on), then stays 3 s
            c = next((c for c in chars if c["id"] == lb.get("speaker")), None) if lb["style"] == "label" else None
            if c is not None:
                came = [b["frame"] + (b.get("ease") or 0) for b in c["beats"] if b.get("gait") and b["frame"] <= c.get("enter_frame", sf) + 2]
                lb["enter_frame"] = min(max(lb["enter_frame"], max(came, default=0) + 4), ef - 1)
                lb["exit_frame"] = min(lb["enter_frame"] + 3 * FPS, ef)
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
