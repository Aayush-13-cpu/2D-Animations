"""Stage a video: <genre>/videos/<id>/script.json plus its narration timing -> manifest.json and storyboard.json.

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
FR = dict(W=1920, H=1080, S0=1.5, CS=0.8, title_y=400)  # frame, default scale, crowd, text
SIZES = {"child": 0.62, "master": 1.06, "jesus": 1.06, "mephisto": 1.1, "king": 1.04}
# performance: (gesture size, tempo) per art. Holy figures and elders move less and slower, a child bigger and
# quicker; every instance also gets a seeded +-8% so two figures of one kind never gesture identically.
PROFILE = {"jesus": (0.85, 1.5), "master": (0.75, 1.6), "elder": (0.85, 1.3), "monk": (0.8, 1.4), "nun": (0.85, 1.3),
           "widow": (0.85, 1.3), "child": (1.15, 0.75), "nasruddin": (1.15, 0.9), "dancer": (1.1, 0.8), "emperor": (0.8, 1.5),
           "soldier": (1.0, 0.85), "king": (0.8, 1.4), "householder": (0.95, 1.1), "pharisee": (0.85, 1.3), "beggar": (0.9, 1.2),
           "blind": (0.8, 1.3), "mephisto": (1.1, 0.9)}
GESTURE_JOINTS = {"arm_left", "forearm_left", "arm_right", "forearm_right", "head"}
# Where riders sit in a thing that carries people: (x, height, posture) in its own drawing units from its foot, in the
# order they climb in. They are drawn behind its body, or between its two halves when the near side is a drawing of its
# own (FRONTS); the scene may open with them already in.
RIDERS = {"rolls": [(0, 15, "stand"), (-62, 15, "stand")], "cabrio": [(-18, 14, "stand"), (-86, 14, "stand")], "oxcart": [(8, 44, "lie"), (-44, 96, "sit"), (-130, 96, "sit")], "crossking": [(0, 237, "cross")], "bike": [(-8, 40, "astride")]}
FRONTS = {"oxcart": "oxcart_front"}
VEHICLES = {"cabrio", "policecar", "bus", "jet", "helicopter", "tank", "truck", "car", "rolls", "propplane", "quinjet", "jetliner", "oxcart"}  # arrive when the narration names them
SKY_OBJECTS = {"star", "moon", "sun", "cloud", "dove", "birds", "eagle"}  # never framed by the camera
FLICKER = {"lamp", "candle", "fire"}
FLYERS = {"angel"}  # no contact shadow
POSES = {
    "rest": {"arm_left": 0, "forearm_left": 0, "arm_right": 0, "forearm_right": 0, "head": 0, "bow": 0},
    "raise": {"arm_left": 150, "forearm_left": 0, "arm_right": -150, "forearm_right": 0, "head": -3},
    "reach": {"arm_left": 0, "forearm_left": 0, "arm_right": -80, "forearm_right": -10, "head": -4},
    "bless": {"arm_left": 0, "forearm_left": 0, "arm_right": -130, "forearm_right": 30, "head": 4},
    "pray": {"arm_left": -35, "forearm_left": -108, "arm_right": 35, "forearm_right": 108, "head": 5, "bow": 0},  # palms together under the chin
    "bow": {"arm_left": -35, "forearm_left": -108, "arm_right": 35, "forearm_right": 108, "head": 6, "bow": 1},  # bow 0-1: bent forward, toward us (stage.html)
    "weep": {"arm_left": 134, "forearm_left": 108, "arm_right": -134, "forearm_right": -108, "head": 9, "bow": 0.25},  # both hands over the eyes
    "ears": {"arm_left": 123, "forearm_left": 63, "arm_right": -123, "forearm_right": -63, "head": -5, "bow": 0},  # both hands over the ears
    "haul": {"arm_left": -22, "forearm_left": -133, "arm_right": 22, "forearm_right": 133, "head": 6, "bow": 0},  # both fists pulled in to the collar
    "rend": {"arm_left": 74, "forearm_left": -60, "arm_right": -74, "forearm_right": 60, "head": -8, "torso": -3, "bow": 0},  # fists wrenched apart
    "explain": {"arm_left": 15, "forearm_left": -70, "arm_right": -15, "forearm_right": 70},
    "open": {"arm_left": 35, "forearm_left": -20, "arm_right": -60, "forearm_right": -30},
    "embrace": {"arm_left": -60, "forearm_left": -40, "arm_right": 60, "forearm_right": 40, "head": 4},
    "fear": {"arm_left": 70, "forearm_left": -70, "arm_right": -70, "forearm_right": 70, "head": -4},
    "sad": {"arm_left": -15, "forearm_left": -40, "arm_right": 15, "forearm_right": 40, "head": 10},
    "sit_arms": {"arm_left": 15, "forearm_left": -50, "arm_right": -15, "forearm_right": 50, "head": 0, "bow": 0},
    "read": {"arm_left": -30, "forearm_left": -95, "arm_right": 30, "forearm_right": 95, "head": 12},
    "carry": {"arm_left": -20, "forearm_left": -75, "arm_right": 20, "forearm_right": 75, "head": 4},  # both hands meet at (0, -64)
    "hold": {"arm_right": -25, "forearm_right": -55, "head": 2},  # one thing in the forward hand, out beside the body: HOLD_HAND
    "show": {"arm_right": -45, "forearm_right": -75},  # ...held up to be seen
    "eat": {"arm_left": 0, "forearm_left": 0, "arm_right": 59, "forearm_right": 128, "head": -3},  # the hand at the mouth
    "knead_a": {"arm_left": -30, "forearm_left": -40, "arm_right": 30, "forearm_right": 40, "head": 12},
    "knead_b": {"arm_left": -15, "forearm_left": -70, "arm_right": 15, "forearm_right": 70, "head": 10},
    "wave": {"arm_left": 0, "forearm_left": 0, "arm_right": -155, "forearm_right": -20, "head": -3},
    "shoulder": {"arm_left": 125, "forearm_left": -105, "arm_right": -125, "forearm_right": 105, "head": 4},  # hands up on the load
    "sweep_a": {"arm_left": -45, "forearm_left": -25, "arm_right": 5, "forearm_right": 35, "head": 10, "torso": -3},
    "sweep_b": {"arm_left": -5, "forearm_left": -35, "arm_right": 45, "forearm_right": 25, "head": 10, "torso": 3},
    "point": {"arm_left": 4, "forearm_left": 12, "arm_right": -88, "forearm_right": 0, "head": -3},
    "hug": {"arm_left": -62, "forearm_left": -38, "arm_right": -74, "forearm_right": -20, "head": 8, "torso": 6},  # both arms go round the other, the near one over their back
    "kick": {"arm_left": 60, "forearm_left": -70, "arm_right": 30, "forearm_right": 80, "leg_right": -88, "leg_left": 4, "torso": -8, "head": 4},
    "belly": {"arm_left": -35, "forearm_left": -60, "arm_right": 35, "forearm_right": 60},  # hands on the belly: laughing
    "flat": {"arm_left": 35, "forearm_left": 20, "arm_right": -50, "forearm_right": -30, "leg_left": 14, "leg_right": -10, "head": 4},  # sprawled
    "fly": {"arm_left": 10, "forearm_left": 0, "arm_right": -165, "forearm_right": 0, "head": -4, "leg_left": 8, "leg_right": -6},
    "touch": {"arm_left": 15, "forearm_left": -50, "arm_right": -8, "forearm_right": 2, "head": 9},  # sitting: a hand down to the ground by the knee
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
TENDER = {"love", "sad", "grief", "worried", "hope", "calm", "serene", "weary", "shame", "despair", "fear"}  # reach out to the other
HOSTILE = {"angry", "rage", "menace", "contempt", "cunning", "pride", "determined"}  # point at the other
UPRIGHT = {"embrace", "punch", "strike", "jump", "dance", "dash", "fly", "cower"}  # done on one's feet
FROM_LYING = {"kneel", "bow", "pray", "sit", "raise", "point", "bless", "wave", "work", "hold", "give", "meditate", "touch"}  # someone lying down gets up for these
CONTACT = {"give", "embrace", "hug", "reach", "punch", "strike", "point", "walk", "run", "fly", "dash", "kneel", "help", "lift", "carry"}
MOODS = {"joy": "joy", "happy": "joy", "amused": "joy", "love": "love", "hope": "love", "awe": "love", "calm": "calm", "serene": "calm",
         "sad": "sad", "grief": "sad", "shame": "sad", "weary": "sad", "despair": "sad", "fear": "fear", "worried": "fear", "shocked": "fear",
         "surprise": "fear", "angry": "anger", "rage": "anger", "contempt": "anger", "menace": "anger", "pride": "will", "determined": "will",
         "cunning": "will", "curious": "will"}  # the colour behind a face in close-up (stage.html THEMES moods); neutral: the set itself
STRONG = {"joy", "love", "awe", "surprise", "shocked", "fear", "sad", "grief", "despair", "angry", "rage", "shame", "menace", "hope"}
LEGS_STAND = {"leg_left": 0, "leg_right": 0}
# leg angles are also codes: from 30 up stage.html folds the legs instead of turning them (30-60 the rig's lap_kneel, 70-85
# lap_sit, 90 lap_chair)
LEGS_SIT = {"leg_left": -75, "leg_right": 75}  # cross-legged on the ground
LEGS_CHAIR = {"leg_left": -90, "leg_right": 90}  # on a seat, feet down to the floor
LEGS_RIDE = {"leg_left": 25, "leg_right": -25}  # astride: one leg down each flank
CROWD_POSES = {"raise": POSES["raise"], "laugh": POSES["raise"], "wave": POSES["wave"], "cower": POSES["fear"], "scream": POSES["fear"],
               "bow": POSES["bow"], "pray": POSES["pray"], "point": POSES["reach"], "reach": POSES["reach"], "bless": POSES["bless"], "ears": POSES["ears"]}
# The words that say an action happens: a narrated action lands on its verb, not on the line's first word
VERB_WORDS = {k: re.compile(v) for k, v in {
    "fly": r"fl(y|ew|ies|ying|own)|soar\w*|launch\w*|rocket\w*|swoop\w*|zoom\w*", "land": r"land\w*|touch\w*",
    "punch": r"punch\w*|hits?|struck|strikes?|knock\w*|smash\w*|slam\w*|fought|beat|beats|crash\w*|threw|throws?",
    "strike": r"strikes?|struck|hits?|swung|swing\w*|smash\w*|beat\w*|knock\w*|punch\w*",
    "blast": r"blast\w*|fire[sd]?|firing|shot|shoots?|spray\w*|beam\w*|burn\w*", "power": r"power\w*|glow\w*|charg\w*|switch\w*|roar\w*",
    "fall": r"f[ae]ll\w*|crash\w*|collaps\w*|tumbl\w*|slid|slips?|dropped|flying", "dash": r"dash\w*|blur\w*|sped|zip\w*|flash\w*",
    "run": r"ran|run\w*|rush\w*|rac(e|ed|es|ing)|fled|flee\w*|hurri\w*|charg\w*", "jump": r"jump\w*|leap\w*|sprang|hop\w*",
    "walk": r"walk\w*|came|comes|went|goes|step\w*|stroll\w*|limp\w*|wander\w*|climb\w*",
    "raise": r"rais\w*|lift\w*|held|hold\w*|toss\w*|threw|throws?|cheer\w*", "point": r"point\w*|show\w*|order\w*",
    "laugh": r"laugh\w*|chuckl\w*|grin\w*|smil\w*|whoop\w*", "weep": r"wept|weep\w*|cr(y|ied|ies)|tears|sob\w*",
    "tear": r"t[eo]ars?|tore|torn|rip\w*|rent", "ears": r"ears?|cover\w*|deaf\w*",
    "nod": r"nod\w*|agree\w*", "shake": r"shook|shak\w*|refus\w*", "embrace": r"embrac\w*|hug\w*|arms", "hug": r"embrac\w*|hug\w*|held|arms",
    "kneel": r"kneel\w*|knelt", "sit": r"sat|sits?|sitting|seated", "stand": r"stood|stands?|standing|rose|climb\w*|jump\w*|got|gets",
    "look": r"look\w*|star(e|ed|es|ing)|watch\w*|saw|sees?|gaz\w*|turn\w*|noticed", "listen": r"listen\w*|heard|hears?",
    "give": r"gave|giv\w*|hand\w*|offer\w*", "hold": r"held|holds?|took|takes?|picked|grab\w*|carr\w*|clicked",
    "drop": r"drop\w*|threw|throws?|smash\w*", "work": r"work\w*|buil[dt]\w*|hammer\w*|weld\w*|cut\w*|chisel\w*|row\w*",
    "pray": r"pray\w*", "bow": r"bow\w*", "bless": r"bless\w*", "cower": r"cower\w*|hid\w*|flinch\w*|shr[ai]nk|crouch\w*",
    "scream": r"scream\w*|shout\w*|yell\w*|cried", "read": r"read\w*|found", "eat": r"ate|eat\w*", "sleep": r"sl(ept|eep\w*)|asleep",
    "wave": r"wav\w*", "dance": r"danc\w*", "reach": r"reach\w*|grab\w*|pull\w*", "meditate": r"meditat\w*", "touch": r"touch\w*", "pour": r"pour\w*",
    "sweep": r"sweep\w*|swept", "shoulder": r"shoulder\w*|lift\w*|carr\w*", "ride": r"r[oi]de\w*|riding", "lie": r"l(ie|ay|ying)\w*",
}.items()}


def stresses(ws: list[dict], lo: int, hi: int, gap: int, lead: int = 8) -> list[int]:
    """Frames for gestures that land on the stressed words (long words, names, numbers, a word before a comma or a
    full stop), at least `gap` apart; a long run without one gets an evenly spaced beat so nobody freezes."""
    out = []
    for k, w in enumerate(ws):
        core = re.sub(r"[^\w]", "", w["word"])
        if len(core) >= 6 or re.search(r"[,;:!?.]$", w["word"]) or (k and core[:1].isupper()) or any(c.isdigit() for c in core):
            g = F(w["start"]) - lead
            if lo <= g <= hi and (not out or g - out[-1] >= gap):
                out.append(g)
    pts, fill = [lo - gap] + out + [hi + gap], []
    for a, b in zip(pts, pts[1:]):
        k = int((b - a) // (1.35 * gap))  # beats 0.4-0.8 s apart, 0.6 s on average: the reference speaker's cadence
        fill += [round(a + (b - a) * j / (k + 1)) for j in range(1, k + 1)]
    return sorted(out + [g for g in fill if lo <= g <= hi])


def talk_pose(body: dict, k: int) -> dict:
    """The k-th talking gesture: the feeling's pose, open hands, a smaller feeling with the head tilted, open hands
    mirrored, the smaller feeling tilted the other way."""
    small = lambda tilt: {**{j: round(v * 0.55, 1) for j, v in body.items()}, "head": tilt}
    o = POSES["open"]
    mirrored = {"arm_left": -o["arm_right"], "forearm_left": -o["forearm_right"], "arm_right": -o["arm_left"], "forearm_right": -o["forearm_left"]}
    # the reference's speaker moves the head with every pose change, not only the hands
    return [body, {**o, "head": -3}, small(7), {**mirrored, "head": 3}, small(-7)][k % 5]


def on_verb(ws: list[dict], act: str, after: int = 0) -> int | None:
    """The frame of the first word (from `after`) that says this action happens, if the line has one."""
    rx = VERB_WORDS.get(act.partition(":")[0])
    return next((F(w["start"]) for w in ws[after:] if rx and rx.fullmatch(norm(w["word"]))), None) if rx else None


STRIKE_L, STRIKE_R = {"arm_left": 95, "forearm_left": 10, "arm_right": 20}, {"arm_right": -95, "forearm_right": -10, "arm_left": -20}
LEGS_KNEEL = {"leg_left": -40, "leg_right": 40}
SINK = {"stand": 0, "sit": 28, "kneel": 34}  # how far the hips drop (x figure scale)
MOUTH = {"a": "D", "e": "C", "i": "C", "o": "E", "u": "F", "y": "C", "m": "A", "b": "A", "p": "A", "f": "G", "v": "G", "l": "H", "w": "F"}
# seconds per shot: min, max. The reference explainer cuts every 2.1 s (median 1.9, 90% under 3.2 s, 28 cuts a minute)
# gospel and zen have their own targets (<genre>/reference): BibleProject holds shots ~8 s, TED-Ed ~4 s; a long video
# cuts faster than they do, inside each genre's band (target.json)
PACE = {"lore": (1.1, 2.4), "gospel": (2.0, 4.6), "zen": (6.0, 12.0)}
# zen is told in long takes (user, 2026-12-19: "too many cuts"): a shot holds several lines, whoever speaks, a spoken
# line is not split into two-shot + close-up, at most one b-roll cutaway a scene (~3.5 s); the camera breathes slowly
LONG_TAKE = {"zen"}
# how hard figures act (vigor): feelings snap in (ease / ACT) and from intensity 2 the body takes them (hop, recoil, lean x ACT).
# The gospel and zen targets get their energy from acting, not cutting (inside motion p90 122 and 129, lore 104)
ACT = {"lore": 1.0, "gospel": 1.6, "zen": 1.2}  # zen 2.0 -> 1.2 (2026-12-19): rubbery hops read cheap in long, quiet takes
# how slowly a genre talks with its hands: x the gap between hand beats and their travel (zen: a gesture ~ every 1.5 s)
CALM = {"zen": 2.5}
MOVE = {"lore": 1.0, "gospel": 0.75, "zen": 0.5}  # how far a motivated camera move travels: zen barely moves
# an establishing shot travels sideways across the set by this share of the frame each way: BibleProject's biggest
# moments are dollies past its painted layers. cam() keeps the frame on the 2400 px backdrop, which at a wide zoom
# (1.0-1.2) caps the travel near +-280 px: 0.30 moved no further than 0.16 (2026-12-16 window, inside median 47 both)
REVEAL = {"lore": 0.0, "gospel": 0.16, "zen": 0.0}
# ...and pulls back as it travels: it opens PULL times closer at one edge of the set and ends on the whole place, the
# people coming in past the near layers (a 3 s shot; a shorter one pulls back less, at the same speed; compose() lays it
# out). Simulated on the film's own lands (2026-12-16): 32% of establishing samples reach the gate's p90 bar, 8% without
PULL = {"gospel": 1.7, "zen": 1.6}  # zen: TED-Ed's still conversations are broken by sweeps past a whole place
# scenes fade into each other (a chapter dips; inside it a scene fades): the gospel and zen references' other peaks of
# inside motion are fades, light swells and blooms between scenes. Lore cuts hard (its bar is 26 cuts a minute)
SOFT = {"gospel", "zen"}
# a held shot is never locked off: the reference moves the camera in 96% of its shots, at a median 1.2 % zoom or
# 0.7 % of the frame's width a second, pushing in and pulling out about equally. DRIFT scales that rate per genre.
DRIFT = {"lore": 0.9, "gospel": 1.1, "zen": 1.05}  # raised 2026-12-09 (twice): gate inside motion gospel 37, zen 21.6 (bars 40, 24)
# ...but TED-Ed's camera stands still in 80% of its time and lets the figures move: a zen conversation drifts in one shot of
# LOCKED, the others are locked off (walks, pushes, inserts and places keep their moves)
LOCKED = {"zen": 5}
DRIFT_ZOOM, DRIFT_PAN = 0.012, 0.015  # per second: zoom factor, pan in frame widths (study.py at 640 px: the
# reference camera slides in 74% of moments, median ~1.4 % of the width a second; its pushes slide too)
EST_MAX = 3.0  # seconds an establishing shot holds before cutting in to the people
JOIN = {"and", "but", "then", "when", "while", "so", "until", "because", "as", "who", "which"}
PROP_WORDS = {"lamp": r"lamps?|lanterns?", "candle": r"candles?", "scroll": r"scrolls?|parchment|letters?|books?",
              "fire": r"fires?|flames?|bonfire", "bread": r"bread|loaf|loaves", "cup": r"cup|chalice|wine", "teacup": r"cup|tea", "teacup_full": r"cup|tea", "elephant": r"elephants?", "lute": r"lute", "raft": r"raft", "salt": r"salt", "dharmawheel": r"wheel",
              "cross": r"cross", "net": r"nets?", "boat": r"boats?", "bell": r"bells?", "drum": r"drums?",
              "mirror": r"mirror", "bucket": r"bucket", "stone": r"stone|boulder", "lotus": r"lotus|flower",
              "sheep": r"sheep|lambs?|flock", "donkey": r"donkey", "manger": r"manger", "tomb": r"tomb|grave",
              "table": r"table|desk", "crown": r"crown", "portal": r"portal",
              "basket": r"baskets?", "fish": r"fish|fishes", "coin": r"coins?|denarii|denarius", "coins": r"coins?|silver|denarii",
              "purse": r"purse|money", "ring": r"ring", "robe": r"robe", "sandals": r"sandals?", "broom": r"brooms?",
              "calf": r"calf", "horse": r"horses?", "pods": r"pods", "pig": r"pigs?|swine", "jar": r"jars?",
              "pot": r"pots?", "chest": r"chest|treasure", "seed": r"seeds?", "well": r"well", "rope": r"rope",
              "sword": r"swords?", "book": r"books?", "bowl": r"bowls?", "bag": r"bags?|sacks?", "knife": r"knife|knives",
              "staff": r"staff|rod", "palm": r"palms?|branch(es)?", "key": r"keys?", "bed": r"beds?", "throne": r"thrones?",
              "crate": r"crates?|weapons", "car": r"cars?", "truck": r"trucks?", "jet": r"jets?", "helicopter": r"helicopters?",
              "tank": r"tanks?", "tv": r"television|tv|news", "computer": r"computers?|screens?", "camera": r"cameras?",
              "case": r"case", "phone": r"phones?", "torch": r"torch(es)?",
              "teapot": r"teapot|tea", "rock": r"rock", "pearl": r"pearls?", "baby": r"baby|child|infant", "birds": r"birds?", "thorns": r"thorns?",
              "plant": r"plants?|grain|wheat|blade", "tree": r"tree", "dove": r"dove", "eagle": r"eagle", "oxen": r"oxen|ox", "flock": r"flock", "stones": r"stones|rocky", "vine": r"vines?|vineyard"}
PROP_WORDS |= SS.SAID
_VB = {}
EDGE = (-170, 2090)  # just outside the frame: where entrances start and exits end
ARMS = {"arm_left", "forearm_left", "arm_right", "forearm_right"}
def carry_spot(th: dict, p: dict, kind: str) -> tuple[float, float, float]:
    """(x offset toward the way the holder faces, base y offset from their feet, prop scale) for a carried prop: where
    the hand that holds it is. One thing in one hand: its grip in the forward hand of POSES["hold"], out beside the
    body, never over the face. A load or a long tool: in both arms in front (POSES["carry"]). Across the shoulders
    (an animal): centred on the neck behind the head, at its own size; anything else shouldered is carried on the head."""
    pw, ph = prop_box(th["art"])
    s, h = p["s"], ph * th["s"]
    if kind == "wear":  # round the neck its top at the chin, on the head its brim over the brows, a vest on the chest
        spot = WORN.get(th["art"], "chest")
        return 0, {"neck": -(HEAD_Y - HEAD_R - 4) * s + 0.92 * h, "head": -(HEAD_Y + 0.82 * HEAD_R) * s, "chest": -(HEAD_Y - HEAD_R - 2) * s + h, "heart": -0.5 * HEAD_Y * s}[spot], th["s"]
    if kind in ("hold", "close"):  # close: kept to the chest, someone's face being where the hand would be
        if th["art"] in LONG_TOOLS:  # a staff stands on the floor in the forward hand, beside the body
            return HOLD_HAND[0] * s, -4 * s, th["s"]
        if th["art"] in TWO_HANDS or kind == "close":  # its middle at the hands; a tall load never covers the face
            return 0, min(-30 * s, max(CARRY_Y * s + 0.5 * h, h - (HEAD_Y - HEAD_R) * s)), th["s"]
        out, up = GRIP.get(th["art"], HAND)
        return HOLD_HAND[0] * s + out * pw * th["s"], min(-4 * s, HOLD_HAND[1] * s + up * h), th["s"]
    if th["art"] not in GRAZERS:  # an upright load (jar, basket, bundle) rides on the head, as drawn
        return 0, -186 * s, th["s"]
    return 0, -112 * s + 0.5 * h, th["s"]


# Hands and head, from the rig of the video's genre (assets/build_cutout.py BUILD; a pose rotates the arm about the
# shoulder, then the forearm about the elbow): POSES["hold"] puts the forward hand at HOLD_HAND, POSES["carry"] both
# hands at (0, CARRY_Y); HEAD_Y is the head centre above the feet, HEAD_R its radius (figure units); CLOSE is how far a
# close-up goes in (head size against the frame, highest zoom); ARM is the body's scale and how far out the shoulder,
# the elbow and the closed hand are. tests/test_pipeline.py recomputes them from the drawings.
BIG = {"HOLD_HAND": (70, -69), "CARRY_Y": -64, "HEAD_Y": 138, "HEAD_R": 44, "CLOSE": (1.45, 4.2), "KICKS": False, "HIP": 34, "ARM": (1.0, 30, 36, 39)}
RIGS = {"lore": {**BIG, "KICKS": True}, "zen": BIG, "gospel": {"KICKS": False, "HOLD_HAND": (88, -97), "CARRY_Y": -89, "HEAD_Y": 163, "HEAD_R": 28, "CLOSE": (2.0, 5.4), "HIP": 47, "ARM": (1.4, 23, 29, 32)}}


# where hands meet (right arm, forearm; the left mirrors them): the gospel figure has longer arms and a smaller head
HANDS_MEET = {"big": {"pray": (35, 108), "bow": (35, 108), "weep": (-134, -108), "ears": (-123, -63), "haul": (22, 133), "rend": (-74, 60)},
              "gospel": {"pray": (12, 114), "bow": (7, 103), "weep": (-147, -119), "ears": (-121, -132), "haul": (46, 137), "rend": (-86, 155)}}


def rig(theme: str) -> None:  # build() and qa set it first: one video has one genre
    globals().update(RIGS[theme])
    for pose, (a, b) in HANDS_MEET.get(theme, HANDS_MEET["big"]).items():
        POSES[pose].update(arm_right=a, forearm_right=b, arm_left=-a, forearm_left=-b)


rig("lore")


def hand(pose: dict, side: str = "right") -> tuple[float, float]:
    """Where a pose puts the closed hand, from the feet (figure units, the rig's own kinematics)."""
    scale, shoulder, elbow, x = ARM
    def turn(x, y, px, py, deg):
        a = math.radians(deg)
        return px + (x - px) * math.cos(a) - (y - py) * math.sin(a), py + (x - px) * math.sin(a) + (y - py) * math.cos(a)
    d = 1 if side == "right" else -1
    x, y = turn(*turn(d * x, -42, d * elbow, -65, pose.get(f"forearm_{side}", 0)), d * shoulder, -92, pose.get(f"arm_{side}", 0))
    return scale * x, scale * y


def reach_to(x: float, y: float) -> dict:
    """The arms that put the closed hands at (x, y) and its mirror image (figure units from the feet), elbows out; at
    full stretch toward it if that is too far."""
    scale, shoulder, elbow, hx = ARM
    up, fore = math.dist((shoulder, -92), (elbow, -65)), math.dist((elbow, -65), (hx, -42))
    X, Y = x / scale - shoulder, y / scale + 92
    d = min(max(math.hypot(X, Y), abs(up - fore) + 1), up + fore - 0.1)
    to, bend = math.atan2(Y, X), math.acos((up * up + d * d - fore * fore) / (2 * up * d))
    a = min(to + bend, to - bend, key=lambda a: -math.cos(a))
    b = math.atan2(d * math.sin(to) - up * math.sin(a), d * math.cos(to) - up * math.cos(a))
    arm = math.degrees(a - math.atan2(27, elbow - shoulder))
    arm, fold = (round((v + 180) % 360 - 180, 1) for v in (arm, math.degrees(b - math.atan2(23, hx - elbow)) - arm))
    return {"arm_left": -arm, "forearm_left": -fold, "arm_right": arm, "forearm_right": fold}


def arms_on(th: dict, p: dict, kind: str, lift: float = 0) -> dict:
    """The pose that holds a thing: in the forward hand, by the two sides of a load (raised by `lift`), or up on
    whatever is carried across the shoulders or on the head."""
    if kind == "shoulder":
        return POSES["shoulder"] if th["art"] in GRAZERS else {**reach_to(HEAD_R + 14, -HEAD_Y - 10), "head": 0}
    if carry_spot(th, p, kind)[0]:
        return POSES["hold"]
    return {**reach_to(min(0.42 * prop_box(th["art"])[0] * th["s"] / p["s"], 36), CARRY_Y - lift), "head": 4}


# Where the hand closes on a thing: how far out from the hand its middle lies (of its width; 0.45: held by its near
# edge) and how far up from its base (of its height). HAND: the default. stage.html puts that point at the drawn hand.
HAND = (0.0, 0.4)
GRIP = {"sword": (0, 0.1), "katana": (0, 0.14), "bokken": (0, 0.14), "suitcase": (0, 0.95), "batons": (0, 0.5), "pistols": (0.2, 0.5), "knife": (0, 0.2), "torch": (0, 0.25), "teapot": (0.35, 0.6), "candle": (0, 0.25), "lamp": (0.1, 0.1), "cup": (0, 0.3), "phone": (0, 0.25),
        "scroll": (0.44, 0.5), "newspaper": (0.44, 0.3), "slate": (0.44, 0.35), "exam": (0.3, 0.2), "letter": (0.38, 0.4), "dossier": (0.4, 0.4), "tablets": (0.4, 0.3),
        "tape": (0.38, 0.4), "revolver": (0.25, 0.25), "key": (0.32, 0.5), "gavel": (0.3, 0.5), "icepick": (0.3, 0.3), "bow": (0.1, 0.5), "quill": (0, 0.3),
        "book": (0, 0.15), "codex": (0, 0.15), "passport": (0, 0.15), "photostrip": (0, 0.15), "linen": (0.1, 0.1), "bread": (0, 0.2), "coins": (0, 0.1), "salt": (0, 0.2),
        "purse": (0, 0.9), "mala": (0, 0.9), "garland": (0, 0.6), "flask": (0, 0.65), "lily": (0, 0.2), "lotus": (0, 0.15), "umbrella": (0, 0.1), "arrow": (0, 0.5)}
TURNS = {"revolver", "key", "lamp", "gavel", "icepick", "bow", "fish", "teapot", "quill"}  # has a front: turns with whoever holds it (nothing with writing on it)
TWO_HANDS = {"chains", "vialcase", "lute", "books", "drum", "earth", "baby", "jar", "basket", "crate", "chest", "pot", "case", "bag", "bucket", "bowl", "stone", "stones", "pods", "robe", "net", "rope"}  # (cloth and rope: folded in the arms)
VESSELS = {"teapot", "jar", "pot", "bucket", "cup", "teacup", "flask", "vial"}  # reaching with one is pouring
CUPS = {"cup": 0.6, "teacup": 0.6, "bowl": 0.9}  # what can be poured into: its mouth, as a share of the art's height (steam rises above)
BACKS = {"donkey": 0.53, "horse": 0.61}  # how high the back is, of the whole animal: whoever rides sits behind that line
FLAT = {"mat", "puddle", "stream"}  # lies on the ground: under everyone's feet
TINY = {"ring", "coin", "coins", "seed", "pearl", "key"}  # held along with whatever else is in the hand
LONG_TOOLS = {"rifle", "broom", "spear", "staff", "crook"}
WORN = {"garland": "neck", "mala": "neck", "woolcap": "head", "vest": "chest", "crown": "head", "crown_gold": "head", "arrowin": "heart"}  # wear:it, or given: on the body, not in the hand
HANDHELD = {"teacup", "salt", "revolver", "exam", "letter", "cup", "bread", "coin", "coins", "ring", "key", "phone", "scroll", "book", "pearl", "bowl", "knife", "seed", "fish",
            "teapot", "candle", "lamp", "purse", "bag", "sandal", "sandals", "reactor", "torch", "vial", "drive", "photostrip", "soulstone", "bomb", "dossier",
            "icepick", "mala", "flask", "tape", "passport", "gavel", "newspaper", "garland", "woolcap", "slate", "codex", "quill", "nails", "seal", "linen", "crown_gold", "tablets", "chains", "bow", "batons", "vest", "vialcase"}
HAND_MAX = 0.4 * 285  # a thing for one hand is never taller than a forearm and a half (a figure is ~285 tall at S0)
# Where a prop rests. Every prop rides the 1.0x layer, so it can only stand on the floor (y >= GF: the set's floor
# starts there) or on another prop: never on furniture painted in the set (that layer slides at 0.6x as the camera
# moves). SURFACE: a support's top (art units above its base) and half its width there, measured from the art.
SURFACE = {"table": (60, 104), "lowtable": (28, 81), "chest": (55, 30), "crate": (100, 58), "bed": (46, 110), "rock": (84, 40), "stone": (130, 30),
           "case": (70, 56), "desk": (108, 120), "well": (60, 60), "mat": (10, 74), "cushion": (44, 30), "stones": (38, 30), "fold": (40, 130), "pyre": (66, 50)}
AIRBORNE = {"star", "moon", "sun", "cloud", "dove", "birds", "eagle", "jet", "helicopter", "butterfly", "impact", "bolt", "portal", "parachute", "dovelight"}
SEATS = {"stool": 48, "armchair": 66, "throne": 70, "swing": 44, "bunkbed": 44, "bed": 46, "crate": 70, "rock": 60, "chest": 48}  # height of the seat, art units: whoever sits by one sits on it
BEDS = {"bed": (-84, 48, True), "bunkbed": (-70, 52, True), "pallet": (0, 18, False), "mat": (0, 8, False)}  # lying on it: the pillow (or the middle) across, how high, and whether there is a pillow
LIFTED = re.compile(r"\b(pick\w*|f[io]nds?|found|lift\w*|t[ao]kes?|took|grab\w*|reach\w*|snatch\w*)\b", re.I)  # it was lying there
STANDS = {"lamp": "stand", "candle": "stand", "camera": "tripod"}  # raised with nothing under it: it stands on one
STAND_H, STAND_MAX, ICON_UP = {"stand": 300, "tripod": 180}, 250, 120  # art heights; tallest stand; how high a symbol floats


def in_bed(p: dict, x: float, things: dict, side: int = -1) -> dict | None:
    """Where someone lies who goes to bed at x: head on the pillow, or the body along the middle of a mat (head to
    `side`). None: there is no bed there."""
    for t in things.values():
        if t["art"] in BEDS and abs(t["x"] - x) <= prop_box(t["art"])[0] / 2 * t["s"] + 60:
            at, up, pillow = BEDS[t["art"]]
            side = (1 if t["item"].get("flip") else -1) if pillow else side
            head = t["x"] + abs(at) * side * t["s"] if pillow else t["x"] + 0.5 * (HEAD_Y + HEAD_R) * p["s"] * side - HEAD_R * p["s"] * side
            return {"x": round(head - HEAD_Y * p["s"] * side, 1), "y": round(t["y"] - up * t["s"] - 34 * p["s"], 1), "rotation": 90 * side}
    return None


def rest_on(x: float, y: float, supports: list[dict], skip=None) -> tuple[float, dict | None]:
    """(base y, support) for a thing let go of at (x, y): the top of the support under it that is nearest to where it
    is (no higher than 40 above it), else the floor."""
    tops = [(u["y"] - SURFACE[u["art"]][0] * u["s"], u) for u in supports
            if u is not skip and u["art"] in SURFACE and abs(u["x"] - x) <= SURFACE[u["art"]][1] * u["s"] and u["y"] - SURFACE[u["art"]][0] * u["s"] >= y - 40]
    return min(tops, key=lambda t: abs(t[0] - y), default=(GF, None))


def settle(things: dict, cued: set, people: list[dict] = (), picked: dict | None = None) -> list[dict]:
    """Puts every script prop where it can be: on the support under it, on a stand (a lamp, a camera), on the floor,
    or, popping in well above the ground, a symbol that floats on purpose (it bobs). Marks each with `rest`
    (what it rests on: floor / support id / stand / icon / air) for qa.props; returns the stands it needed. People
    (`spots`: every x the script puts them at) come in front of anything tall they stand at; a thing someone will pick
    up (`picked`: id -> who) lies clear of everyone else's face, so it is not in it once it is lifted."""
    stands, supports = [], [t for t in things.values() if t["art"] in SURFACE]
    for t in things.values():
        it = t["item"]
        if t["art"] in HANDHELD and prop_box(t["art"])[1] * t["s"] > HAND_MAX:  # a hand-sized thing drawn too big
            t["s"] = it["transform"]["scale"] = it["mark"][2] = round(HAND_MAX / prop_box(t["art"])[1], 3)
        if t["art"] in AIRBORNE or t["y"] >= GF:
            it["rest"] = "air" if t["art"] in AIRBORNE else "floor"
            continue
        y, u = rest_on(t["x"], t["y"], supports, t)
        if u is not None:
            it["rest"], it["z"] = u["item"]["id"], u["item"]["z"] + 0.5
        elif t["art"] in STANDS:
            kind = STANDS[t["art"]]
            y = GF - min(GF - t["y"], STAND_MAX)
            stands.append({"id": f"{it['id']}-{kind}", "asset": kind, "flip": False, "z": it["z"] - 0.5, "beats": [], "animation": "none",
                           "transform": {"x": t["x"], "y": GF, "scale": round((GF - y) / STAND_H[kind], 3)}, "mark": [t["x"], GF, 1], "rest": "floor"})
            it["rest"] = stands[-1]["id"]
        elif t["id"] in cued and GF - t["y"] >= ICON_UP:
            it["rest"], it["idle"], y = "icon", it.get("idle") or "bob", t["y"]
        else:
            it["rest"] = "floor"
        t["y"] = it["transform"]["y"] = it["mark"][1] = round(y, 1)
    for tid, who in (picked or {}).items():
        t, pw = things[tid], prop_box(things[tid]["art"])[0]
        if t["item"]["rest"] != "floor":  # on its table or stand it stays
            continue
        for q in sorted((q for q in people if q["who"] != who), key=lambda q: min(abs(x - t["x"]) for x in q["spots"])):
            for x in q["spots"]:
                clear = 0.7 * HEAD_R * q["s"] + pw * t["s"] + 20  # (the whole width: the anchor may sit anywhere in it)
                if abs(t["x"] - x) < clear:
                    t["x"] = t["item"]["transform"]["x"] = t["item"]["mark"][0] = round(x + (clear if t["x"] >= x else -clear), 1)
    for q in people:  # whoever the script puts (or sends, to pick something up) at a grounded thing tall enough to reach their face is drawn in front of it
        for t in things.values():
            l, top, r, _ = art_box(t["art"])
            if (t["item"]["rest"] not in ("air", "icon") and t["item"]["z"] >= q["item"]["z"] and t["y"] + top * t["s"] < q["y"] - (HEAD_Y - HEAD_R) * q["s"]
                    and any(tx + l * t["s"] - HEAD_R * q["s"] < x < tx + r * t["s"] + HEAD_R * q["s"] for x in q["spots"] + [things[k]["x"] for k, w in (picked or {}).items() if w == q["who"]] for tx in [t["x"], *t["spots"][1:]])):
                q["item"]["z"] = t["item"]["z"] + 0.01  # (in the boat, at the staff: never behind its mast or shaft)
    return stands
SETTING = {"water", "glow", "reddust", "cellbars"}  # part of where we are, not a thing to cut in on
SWAYERS = {"tree", "bush", "plant", "bamboo", "lily", "lotus", "vine", "thorns", "reed"}
GRAZERS = {"sheep", "flock", "pig", "oxen", "donkey", "horse", "elephant", "hen", "calf", "frog", "fish", "wolf"}  # small idle life
FX_DEFAULT = "blue"
SKIPPED = []  # scripted actions that staged nothing (test_pipeline keeps this empty)
AIMS: dict = {}  # (id, staged frame) -> the id of the person that action is done to
CROWD_ACTS: list = []  # (a crowd member's id, staged frame) of every scripted crowd action
ACTED = []  # every scripted action: (id, act, cue frame, staged frame); a busy figure makes it land late
LANDED = []  # frames from each scripted action's cue to the moment its pose lands (0 = on the word)


def F(t: float) -> int:
    return max(0, round(t * FPS))


norm = SS.norm


def z_at(it: dict, f: int) -> float:
    """An item's draw order at frame f: each `layer` entry switches it (a thing picked up, someone on a donkey's back)."""
    return next((z for fr, z in reversed(it.get("layer") or []) if fr <= f), it.get("z") or 0)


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
                  stay: set | None = None, vigor: float = 1.0, calm: float = 1.0) -> tuple[list, list]:
    """Act the scene's lines. people: {item, who, kind, x, y, s} (beats are added to item in place); things: prop id ->
    {item, id, art, x, y, s}. Everyone and everything comes on and goes off on the line that cues it (`enter`/`exit`,
    or, for a person, the first line that uses them), props move and are carried (hold/shoulder/give/drop).
    Returns talk [(speaker item, first frame, last frame)] and cues, one per line: (f0, f1, subject item or None,
    emotion of the subject, intensity, speaker item or None, the crowd acts, items acting on the line) for the shot planner."""
    things, extra_props, fxs = things or {}, extra_props if extra_props is not None else [], fxs or {}
    byid = {p["who"]: p for p in people}
    attached = []  # [thing, holder, kind, from frame, to frame or None]
    in_hand = set()  # ids of the `attached` entries a thing starts the scene (or its entrance) in: placed by the follow loop
    riding = []  # [rider, animal, backwards, seat offset, the ground they came from] while mounted
    carried = {}  # id(carrier) -> (the person in their arms, where they sit from the carrier's feet)
    boats = {p["who"]: t for p in people for t in things.values() if t["art"] == "hull" and p["y"] <= t["y"] - 30 and abs(p["x"] - t["x"]) < 0.5 * prop_box("hull")[0] * t["s"]}
    rocked = []  # (boat, frame) each time something jolts one

    def mounted(p, thing, dx, y, f, z):  # in the saddle (or the car): drawn at its depth, and home is the seat until they get down
        p["item"].setdefault("layer", []).append([f, z])
        riding.append([p, thing, facing_left(p, f) != bool(thing["item"].get("flip")), dx, p["y"]])
        p["x"], p["y"] = thing["x"] + dx, y

    def deck(p, x):  # someone in a boat stays in it, whoever they reach for
        b = boats.get(p["who"])
        return x if b is None else min(max(x, b["x"] - 90 * b["s"]), b["x"] + 90 * b["s"])
    feeling = {p["who"]: p["item"]["rig"].get("expression", "neutral") for p in people}

    scripted = [False]  # set while a scripted action is staged: its beats outrank the automatic gestures

    def at_ease(p, f):  # the arms once an act is over: back on whatever they still hold, else at rest
        a = next((a for a in attached if a[1] is p and a[4] is None and a[2] in ("hold", "close", "shoulder") and a[3] <= f + 12), None)
        if a is None:
            return rest_arms(posture(p["item"]["beats"], f))
        return dict(arms_on(a[0], p, a[2]))

    def add(p, f, **b):
        if start_f <= f <= end_f:
            if "x" in (b.get("transform") or {}):
                b["transform"] = {**b["transform"], "x": deck(p, b["transform"]["x"])}
            p["item"]["beats"].append({"frame": f, **b, **({"_act": True} if scripted[0] else {})})

    # ---- who and what is on screen when: entrances on their cue, everything else from the start
    lf = []
    for ln in lines:
        ws = said[ln["w0"]:ln["w1"] + 1]
        lf.append((F(ws[0]["start"]), F(ws[-1]["end"])) if ws else None)
    first, entr, exits, named_at = {}, [], [], {}  # entr / exits: (who, line, how) in script order; someone may leave and come back
    on_word: dict = {}  # (who, line[, "exit"]) -> the word the script puts it on, if it names one
    for li, ln in enumerate(lines):
        uses = {ln["by"], ln.get("to"), *ln["actors"], *ln["emotion"], *ln["action"]} - {"narrator", None}
        uses |= {v for st in SS.steps(ln["action"]) for v in (st.arg, st.whom) if v in things or v in byid}
        for w in uses | set(ln.get("move") or {}):
            first.setdefault(w, li)
        for tid, t in things.items():  # where each thing is first named
            rx = PROP_WORDS.get(t["art"])
            if rx and tid not in named_at and t["art"] not in SKY_OBJECTS and tid not in (ln.get("offscreen") or ()) \
                    and t["art"] not in (ln.get("offscreen") or ()) and any(re.fullmatch(rx, norm(w)) for w in ln["say"].split()):
                named_at[tid] = li
        for e in ln.get("enter") or []:
            who, how, word = SS.cue(e)
            entr.append((who, li, how or None))
            on_word[who, li] = word
        for e in ln.get("exit") or []:
            who, how, word = SS.cue(e)
            exits.append((who, li, how or None))
            on_word[who, li, "exit"] = word
    for tid, li in named_at.items():  # the words name a thing: it is there while they do
        cued = [k for k, e in enumerate(entr) if e[0] == tid]
        if cued and entr[cued[0]][1] > li and not any(x[0] == tid and x[1] < entr[cued[0]][1] for x in exits):
            entr[cued[0]] = (tid, li, entr[cued[0]][2])  # named before its cue: it arrives on the word that names it
        elif not cued and li > 0 and first.get(tid, li + 1) > li and not any(x[0] == tid for x in exits) \
                and things[tid]["art"] not in {**SURFACE, **SEATS, **BEDS} and (things[tid]["art"] in VEHICLES or prop_box(things[tid]["art"])[1] * things[tid]["s"] < 140):
            entr.append((tid, li, None))  # a vehicle or a small thing first named partway through arrives on its word
    for who, li in first.items():  # a person the script first uses after the opening line walks on for it
        if li > 0 and who not in {e[0] for e in entr} and who not in (stay or ()) and (who in byid or who == "crowd"):  # (unless still here from the last scene)
            entr.append((who, li, None))

    def edge(x):
        return EDGE[0] if x < 960 else EDGE[1]

    def come_on(it, x, y, s, how, f, person, back=False):
        how = how or ("walk" if person else "pop")
        f = max(start_f, f - (8 if how in ("walk", "run") else 0))
        tr = it["rig"]["transform"] if "rig" in it else it["transform"]
        fl = bool(it.get("flip"))
        if back:  # back again after leaving earlier in the scene: waits off stage meanwhile
            it["beats"].append({"frame": min(f, it.pop("exit_frame", f)), "transform": {"x": edge(x)}})
            if how == "fly":
                it["beats"].append({"frame": f, "ease": 30, "transform": {"x": x, "y": y}, "gait": "fly"})
            else:
                it["beats"].append({"frame": f + go(it, x, None, f, "run" if how == "run" else "walk", s) + 4, "flip": fl})
            return
        if how in ("walk", "run"):
            tr["x"] = max(EDGE[0], x - 760) if x < 960 else min(EDGE[1], x + 760)
            dur = go(it, x, None, f, how, s)
            if how == "walk":  # they come in at a purposeful pace: the line is waiting for them
                it["beats"][-1]["ease"] = dur = min(dur, round(760 / 7))
            if person:
                it["_in"] = it["beats"][-1]  # (come_into_frame() sets where from, once the camera is known)
            it["beats"].append({"frame": f + dur + 4, "flip": fl})  # arrived: turn to face the scene again
            it.update(enter_frame=f, animation="none" if abs(tr["x"] - edge(x)) < 1 else "fade")
        elif how == "land":  # a plane: down a long slope, then along the ground to its place
            d, f = -1 if fl else 1, max(start_f, f - 45)  # already over the field when the words say it lands
            tr.update(x=x - 1700 * d, y=y - 640, rotation=-6 * d)
            it["beats"] += [{"frame": f, "ease": 96, "transform": {"x": x}, "gait": "fly"}, {"frame": f, "ease": 60, "transform": {"y": y}},
                            {"frame": f + 58, "ease": 16, "transform": {"rotation": 0}}]
            it.update(enter_frame=f, animation="none")
        elif how == "lower":  # let down slowly on ropes, as they are (lying on their mat, say)
            end_y = next((b["transform"]["y"] for b in reversed(it["beats"]) if b["frame"] <= f and "y" in (b.get("transform") or {})), y)
            it["beats"] += [{"frame": f, "ease": 1, "transform": {"y": end_y - 520}}, {"frame": f + 2, "ease": 112, "transform": {"y": end_y}, "gait": "fly"}]
            it.update(enter_frame=f + 1, animation="none", shadow=False) if person else it.update(enter_frame=f + 1, animation="none", ropes=[f + 1, end_f if it.get("rest") in ("icon", "air") else f + 114])  # (left hanging: so are its ropes)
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
        elif how == "takeoff":  # a plane: along the ground, nose up, away
            d = -1 if it.get("flip") else 1
            it["beats"] += [{"frame": f, "ease": 92, "transform": {"x": x + 1800 * d}, "gait": "fly"}, {"frame": f + 26, "ease": 18, "transform": {"rotation": -10 * d}},
                            {"frame": f + 32, "ease": 60, "transform": {"y": y - 760}}]
            it["exit_frame"] = min(end_f, f + 90)
        elif how == "fall":
            it["beats"] = [b for b in it["beats"] if b["frame"] < f]  # nothing they were doing goes on
            # over the edge and down out of the picture, turning as they go (a leap out first, unless they hang there already)
            x2 = x if y > GF + 60 else x + 150 * s * (1 if x > 960 else -1)
            it["beats"] += [{"frame": f, "ease": 10, "transform": {"x": x2, "y": y + (60 if x2 == x else -40) * s, "rotation": -8}, "gait": "fly", **({"pose": POSES["raise"]} if person else {})},
                            {"frame": f + 10, "ease": 26, "transform": {"y": y + 900, "rotation": -40}}]
            it["exit_frame"], it["shadow"] = min(end_f, f + 34), False
        else:
            it["exit_frame"] = min(end_f, f + 8)

    def cue_frame(li, word_rx=None, word=""):
        if lf[li] is None:
            return start_f
        if word or word_rx:  # on the word the script names, else a prop pops in on the word that names it
            for w in said[lines[li]["w0"]:lines[li]["w1"] + 1]:
                if re.fullmatch(word or word_rx, norm(w["word"])):
                    return F(w["start"])
        return lf[li][0]


    def near(p, f, gap=18):  # something already moves this character around f
        return any(abs(b["frame"] - f) <= gap and (set(b.get("pose") or {}) - {"head", "torso", "bow"} or "transform" in b)  # head bobs, a kneel's lean don't count
                   for b in p["item"]["beats"])

    def transient(p, f, pose, hold=40):
        if near(p, f):  # busy (arriving, nudged): do the gesture a beat later rather than drop it
            f += 20
            if near(p, f):
                return
        add(p, f, pose=pose)
        add(p, f + hold, pose=at_ease(p, f))

    def set_posture(p, f, new):
        if posture(p["item"]["beats"], f) == new and not lies_at(p, f)[1] or near(p, f, 30):  # lying down is not standing
            return
        legs = {"stand": LEGS_STAND, "sit": LEGS_SIT, "kneel": LEGS_KNEEL}[new]
        add(p, f, ease=12, pose={**legs, **rest_arms(new)}, transform={"y": p["y"] + SINK[new] * p["s"], "rotation": 0})

    def other(p, to=None, f=None):  # who (or what) an action is aimed at: the line's addressee, else the nearest figure
        if to in byid and byid[to] is not p:
            return byid[to]
        if to in things:
            return {"who": to, "hang": 10 ** 9, **things[to]}
        return min((q for q in people if q is not p and (f is None or q["item"].get("enter_frame", 0) <= f)),  # only those on stage by then
                   key=lambda q: abs(q["x"] - p["x"]), default=None)

    def perform(p, act, f, to=None, face=False):
        """A scripted action always happens: automatic gestures in its way give up their poses, and if the figure is
        still busy (arriving, walking, mid-action) the action waits for the next free moment instead of being lost."""
        for b in p["item"]["beats"]:
            if not b.get("_act") and not b.get("_keep") and f - 30 <= b["frame"] <= f + 60 and b.get("pose") and not set(b) & {"transform", "gait", "flip"}:  # 30 = near()'s reach
                del b["pose"]
        cue = f = max(f, start_f)  # (a line may start a few frames before its scene: a beat out there is never seen)
        if act.partition(":")[0] not in FACE_ACTS | {"walk", "run", "dash", "fly", "swim", "wave"}:  # on their way somewhere: they get there in time for it, or it waits
            way = next((b for b in p["item"]["beats"] if b.get("gait") in ("walk", "run") and "x" in (b.get("transform") or {}) and b["frame"] < f < b["frame"] + (b.get("ease") or 8)), None)
            if way:
                least = min(way["ease"], 30 if way is p["item"].get("_in") else way["ease"] // 2)
                for q in p["item"]["beats"]:
                    if q.get("flip") is not None and q["frame"] == way["frame"] + way["ease"] + 4:
                        q["frame"] = way["frame"] + max(least, f - way["frame"]) + 4
                way["ease"] = max(least, f - way["frame"])
                f = way["frame"] + way["ease"]
        f = next((g for g in range(f, end_f - 10, 6) if g > f + 90 or not near(p, g, 30)), f)
        aim = (byid.get(to) or things.get(to)) if face else None
        ax = (2 * lies_at(aim, f)[0] - aim["x"] if aim and to in byid else aim and aim["x"])  # (someone lying down: their head)
        if aim and ax != p["x"] and not moving(p, f):  # the script names who (or what) it is for: turned to them
            add(p, f - 2, flip=ax < p["x"], look=1 if ax > p["x"] else -1)
        ACTED.append((p["item"]["id"], act, cue, f))
        if (o := byid.get(to) or (things.get(to) if face else None)) is not None and o is not p and (face or act.partition(":")[0] in CONTACT):
            AIMS[p["item"]["id"], f] = o["item"]["id"]
        was, scripted[0] = scripted[0], True
        staged = lambda: (sum(len(q["item"]["beats"]) for q in people), len(extra_props), len(attached), len(riding),
                          sum(len(t["item"]["beats"]) for t in (things or {}).values()))
        n, before = staged(), {id(b) for b in p["item"]["beats"]}
        try:
            _perform(p, act, f, to)
        finally:
            scripted[0] = was
        p["x"] = deck(p, p["x"])
        new = [b for b in p["item"]["beats"] if id(b) not in before]
        land = lambda: min((b["frame"] + (b.get("ease") or 8) for b in new if set(b.get("pose") or {}) - {"head", "torso"}), default=None)
        if f == cue and new and land() is not None and staged()[1:] == n[1:] and staged()[0] - n[0] == len(new):
            # anticipation: only this figure moved, so start it early enough that its pose lands on the word, not after it
            lead = max(0, min(20, land() - cue, min(b["frame"] for b in new) - start_f))
            for b in new:
                b["frame"] -= lead
        if land() is not None:
            LANDED.append(land() - cue)
        if staged() == n and act.partition(":")[0] not in ("appear", "vanish", "stand", "sit", "kneel", "ride"):  # those may already hold
            SKIPPED.append((p["item"]["id"], act, f))

    def _perform(p, act, f, to=None):
        act, _, arg = act.partition(":")
        target = float(arg) if re.fullmatch(r"-?\d+(\.\d+)?", arg) else None
        thing = things.get(arg)
        if act == "hug":
            act = "embrace"
        s, standing = p["s"], posture(p["item"]["beats"], f) == "stand"
        drum = thing if thing is not None else things.get(to) if act == "strike" else None
        drums = drum is not None and act == "strike" and not standing and not lies_at(p, f)[1]  # sat at a thing: beat it where they sit
        if act in UPRIGHT and not drums and not (standing and not lies_at(p, f)[1]) or act in FROM_LYING and lies_at(p, f)[1]:  # sitting, kneeling or lying: on their feet first
            add(p, f, ease=10, pose={**LEGS_STAND, **rest_arms("stand")}, transform={"y": p["y"], "rotation": 0})
            f, standing = f + 12, True
        held, how = next(((a[0], a[2]) for a in attached if a[1] is p and a[4] is None), (None, None))
        pours = held is not None and (act == "pour" or act == "reach" and held["art"] in VESSELS)
        if (act in ("embrace", "give", "punch", "strike", "carry") or act == "reach" and to in byid and not pours) and standing and not moving(p, f):  # contact: close the gap first
            o = byid.get(to) if act in ("give", "carry") else other(p, to, f)
            gap = {"embrace": 150, "give": 155, "reach": 165, "carry": 70}.get(act, 150) * s
            if o is not None and o is not p and abs(o["x"] - p["x"]) > gap + 25:
                tx = o["x"] - gap * (1 if o["x"] > p["x"] else -1)
                dur = max(24, round(abs(tx - p["x"]) / 4.5))
                add(p, f, flip=o["x"] < p["x"])  # walk forwards, toward them
                add(p, f, ease=dur, transform={"x": tx}, gait="walk")
                p["x"], f = tx, f + dur
        mount = next((r for r in riding if r[0] is p), None)
        if mount and (act in ("walk", "run", "stand", "jump", "dash", "fall") or act == "drop" and thing is mount[1]):  # climb down first
            riding.remove(mount)
            p["y"] = mount[4]
            p["item"]["layer"].append([f, p["item"]["z"]])
            p["x"] = mount[1]["x"] + 110 * s * (-1 if facing_left(p, f) else 1)
            if act == "fall":  # thrown: flung clear and down in one motion, no polite step
                p["x"] = mount[1]["x"] + 200 * s * (-1 if facing_left(p, f) else 1)
                add(p, f, ease=6, pose={**LEGS_STAND, **POSES["fear"]}, transform={"x": p["x"], "y": p["y"] - 60 * s, "rotation": 0}, gait="walk")
                add(p, f + 7, ease=8, transform={"rotation": 82 * clear_side(p, f), "y": p["y"] - 30 * s}, pose=POSES["rest"])
                return
            add(p, f, ease=12, pose={**LEGS_STAND, **POSES["rest"]}, transform={"x": p["x"], "y": p["y"]}, gait="walk")
            if act in ("drop", "stand"):
                return
            f += 14
        if act == "ride" and thing and not mount:  # sit astride the animal's back, then go wherever it goes
            if thing["art"] in RIDERS:  # inside it, its body hiding what it should; riding as the scene opens: already in
                k, way = sum(r[1] is thing for r in riding), -1 if thing["item"].get("flip") else 1
                x, up, how = RIDERS[thing["art"]][min(k, len(RIDERS[thing["art"]]) - 1)]
                dur, dx = 1 if f == start_f else 14, x * thing["s"] * way
                pose, dy = {"stand": (LEGS_STAND, 0), "sit": ({**LEGS_SIT, **POSES["sit_arms"]}, SINK["sit"] * s), "lie": ({**LEGS_STAND, **POSES["rest"]}, -40 * s),
                            "astride": ({"leg_left": 22, "leg_right": -22, "arm_right": -48, "forearm_right": -14, "arm_left": -20, "forearm_left": -18, "torso": 5}, 0),
                            "cross": ({**LEGS_STAND, "arm_left": 88, "forearm_left": 2, "arm_right": -88, "forearm_right": -2, "head": 11}, (HEAD_Y - HEAD_R - 6) * s)}[how]
                add(p, f, ease=dur, pose=pose, transform={"x": thing["x"] + dx, "y": thing["y"] - up * thing["s"] + dy, "rotation": -88 * way if how == "lie" else 0},
                    gait="ride" if dur == 1 else "walk", **({"_grip": True} if how == "cross" else {}))
                if how == "cross":
                    p["hang"] = f
                mounted(p, thing, dx, p["y"], f, thing["item"]["z"] + (0.6 - 0.1 * k if thing["art"] in FRONTS else 0.5 if how == "cross" else -0.5))
                return
            back = BACKS.get(thing["art"], 0.55) * prop_box(thing["art"])[1] * thing["s"]
            dx = -40 * s * sum(r[1] is thing for r in riding)  # a second rider sits behind the first
            gap = thing["x"] + dx - p["x"]
            if abs(gap) > 40:  # walk up beside the animal before climbing on
                dur = max(12, round(abs(gap) / 4.5))
                add(p, f, flip=gap < 0)
                add(p, f, ease=dur, transform={"x": thing["x"] + dx - 30 * s * (1 if gap > 0 else -1)}, gait="walk")
                f += dur
            y = thing["y"] - back + 40 * s
            add(p, f, ease=14, pose={**LEGS_RIDE, **POSES["rest"]}, transform={"x": thing["x"] + dx, "y": y}, gait="ride")
            mounted(p, thing, dx, y, f + 5, thing["item"]["z"] - 0.5 - 0.1 * sum(r[1] is thing for r in riding))  # astride: its body and blanket hide their legs
            return
        if pours:
            return pour(held, how, p, f)
        if act == "reach" and (o := next((q for q in people if q is not p and q.get("hang", end_f) <= f), None)):  # over the edge: dive flat, arm down to theirs
            d = 1 if o["x"] > p["x"] else -1
            tx = o["x"] - 130 * s * d  # the shoulder comes to the edge, the hand straight below it
            dur = max(8, round(abs(tx - p["x"]) / 14))
            add(p, f, flip=d < 0)
            add(p, f, ease=dur, transform={"x": tx}, gait="run")
            add(p, f + dur, ease=7, pose={"arm_right": -86, "forearm_right": 0, "arm_left": 150, "forearm_left": 0, "head": -24, "leg_left": 6, "leg_right": -6},
                transform={"rotation": 86 * d, "y": p["y"] - 26 * s}, _grip=True)
            for k in range(1, (end_f - f - dur) // 22):  # the strain of it (cut off below when they fall)
                add(p, f + dur + 22 * k, ease=20, pose={"arm_left": 128 if k % 2 else 152, "leg_left": 12 if k % 2 else -4, "head": -18 if k % 2 else -26},
                    transform={"rotation": (84 if k % 2 else 87) * d}, _grip=True)
            p["x"], p["catch"] = tx, (f + dur, o)
            return
        if act in ("hold", "give", "drop", "throw") and thing and not any(a[0] is thing and a[4] is None for a in attached):  # their hands were full as the scene opened
            f = max([f] + [r[0] + 16 for r in thing["item"].get("rests") or []])  # (once it has landed)
            if thing["brought"] or not 0 <= thing["x"] <= FR["W"]:  # from off stage: they bring it out
                bring(thing, p, max(start_f, f - 16) if not thing["item"].get("enter_frame") else start_f)
            elif act != "hold":  # they pick it up first
                _perform(p, f"hold:{arg}", max(start_f, f - 40))
                f = max(f, attached[-1][3] + 14)
        if act == "embrace":  # two people hold each other: both step in, arms round, heads together, and stay there a moment
            o = other(p, to, f)
            mates = [q for q in (p, o) if q is p or q is not None and abs(q["x"] - p["x"]) < 320 * s and not lies_at(q, f)[1] and not moving(q, f)]
            for q in mates:  # what they carry comes in against the chest, a long tool falls: never across the other's face
                for a in [a for a in attached if a[1] is q and a[4] is None and a[2] == "hold" and a[3] <= f]:
                    if a[0]["art"] in LONG_TOOLS:
                        _perform(q, f"drop:{next(k for k, v in things.items() if v is a[0])}", f - 2)
                    else:
                        attach(a[0], q, "close", max(start_f, f - 16))
            for k, q in enumerate(mates):
                with_ = mates[1 - k] if len(mates) > 1 else None
                if with_ is not None:
                    add(q, f + 4 * k, flip=with_["x"] < q["x"])
                step = 0.2 * (with_["x"] - q["x"]) if with_ is not None else 0
                add(q, f + 4 * k, ease=10, pose=POSES["hug"], transform={"x": q["x"] + step}, gait="walk")
                add(q, f + 34, ease=12, pose={"head": 9, "torso": 7})
                add(q, f + 66, ease=14, pose={**at_ease(q, f), "torso": 0}, transform={"x": q["x"]}, gait="walk")
            return
        if act == "point":  # the whole body turns to it, the arm out straight
            o = other(p, to, f)
            if o is not None and not moving(p, f):
                add(p, f, flip=o["x"] < p["x"])
            transient(p, f, POSES["point"], 48)
            return
        if act == "carry" and (o := byid.get(to)) is not None and o is not p and standing:  # up in their arms: sat on the forward one, clear of their face
            d = 1 if o["x"] > p["x"] else -1
            add(p, f, flip=d < 0)
            add(p, f, ease=10, pose={**POSES["carry"], **{j: v for j, v in reach_to(60, -70).items() if j.endswith("right")}}, _keep=True)
            add(o, f + 4, flip=d > 0)  # facing them, an arm round their neck, feet off the ground
            add(o, f + 4, ease=12, pose={**LEGS_RIDE, **POSES["rest"], **{j: v for j, v in reach_to(50, -95).items() if j.endswith("right")}},
                transform={"x": p["x"] + d * 70 * s, "y": p["y"] - 40 * s, "rotation": 0}, gait="ride")
            o["item"].setdefault("layer", []).append([f + 4, z_at(p["item"], f + 4) + 0.5])
            carried[id(p)] = (o, d * 70 * s)
            o["x"] = p["x"] + d * 70 * s
        elif act in ("pray", "raise", "reach", "bless", "read", "carry", "eat", "touch"):
            transient(p, f, POSES[act], {"pray": 70, "read": 70, "carry": 70, "touch": 80}.get(act, 45))
        elif act in ("kneel", "sit", "stand", "meditate"):
            seat = min((t for t in things.values() if t["art"] in SEATS and abs(t["x"] - p["x"]) < 260 and not any(q is not p and abs(q["x"] - t["x"]) < 60 for q in people)),
                       key=lambda t: abs(t["x"] - p["x"]), default=None) if act in ("sit", "meditate") and standing and not moving(p, f) else None
            if seat is not None:  # to the chair, then down onto it
                gap = seat["x"] - p["x"]
                if abs(gap) > 25:
                    dur = max(12, round(abs(gap) / 4.5))
                    add(p, f, flip=gap < 0)
                    add(p, f, ease=dur, transform={"x": seat["x"]}, gait="walk")
                    f += dur
                p["x"], p["item"]["z"] = seat["x"], max(p["item"]["z"], seat["item"]["z"] + 0.5)
                up = min(SEATS[seat["art"]] * seat["s"], 62 * s)  # the hips come down on the seat
                add(p, f, ease=12, pose={**LEGS_CHAIR, **rest_arms("sit")}, transform={"y": p["y"] + (HIP + 3) * s - up, "rotation": 0})
            else:
                set_posture(p, f, "sit" if act == "meditate" else act)
                if act == "kneel":  # down, then the head bows and the body leans in: it reads behind a gunwale or a crowd
                    add(p, f + 14, ease=12, pose={"bow": 0.35, "head": 9}, _act=True)
                    add(p, f + 60, ease=16, pose={"bow": 0, "head": 2}, _act=True)
            if act == "meditate":
                add(p, f, expression="calm")
        elif act == "bow":
            transient(p, f, POSES["bow"], 44)
        elif act in ("nod", "shake"):
            a = 7 if act == "nod" else -7
            for k, d in enumerate((a, -a if act == "shake" else -1, a, 0)):
                add(p, f + k * 6, ease=5, pose={"head": d})
        elif act in ("look", "listen"):
            o = other(p, to, f)  # nobody else there: looks up and out
            transient(p, f, {"head": ((-6 if o["x"] > p["x"] else 6) if o else -9) + (4 if act == "listen" else 0)}, 50)
        elif act == "laugh":
            for k in range(9):
                add(p, f + k * 5, mouth="D" if k % 2 == 0 else "C")
            add(p, f + 46, mouth="X")
            for k in range(4):
                add(p, f + k * 6, ease=4, pose={**(POSES["belly"] if k == 0 else {}), "head": -9 if k % 2 else 2, "torso": 3 if k % 2 else -3})
            add(p, f + 34, ease=10, pose={**at_ease(p, f), "head": 0, "torso": 0})
        elif act == "tear":  # a robe rent: both fists at the collar, then wrenched apart
            if near(p, f):
                f += 20
            add(p, f, ease=6, pose=POSES["haul"])
            add(p, f + 10, ease=5, pose=POSES["rend"])
            add(p, f + 56, ease=14, pose=at_ease(p, f))
        elif act == "ears":
            transient(p, f, POSES["ears"], 70)
        elif act == "weep":
            transient(p, f, {**POSES["weep"], "torso": 4}, 80)
            add(p, f + 4, tears=True)
            for k in range(5):  # sobs shake the shoulders
                add(p, f + 14 + k * 11, ease=5, pose={"torso": 2 if k % 2 == 0 else 5, "head": 12 if k % 2 == 0 else 7}, _keep=True)
            add(p, f + 82, ease=10, pose={"torso": 0})
            add(p, f + 110, tears=False)
        elif act == "jump" and standing:
            up = 30 * s
            add(p, f, ease=4, pose={"leg_left": 12, "leg_right": -12, **POSES["fear"]}, transform={"y": p["y"] + 6 * s})
            add(p, f + 4, ease=10, pose={"leg_left": -25, "leg_right": 25, **POSES["raise"]}, transform={"y": p["y"] - up})
            add(p, f + 22, ease=9, transform={"y": p["y"]})
            add(p, f + 31, ease=6, pose={**LEGS_STAND, **POSES["rest"]})
        elif drums:  # a pot, a drum: the hands come down on it in turn, the head nods with them
            add(p, f - 4, flip=drum["x"] < p["x"])
            beat_l, beat_r = POSES["touch"], {"arm_right": -15, "forearm_right": 50, "arm_left": 8, "forearm_left": -2, "head": 9}
            for k in range(8):
                add(p, f + 6 * k, ease=3, pose={**(beat_l if k % 2 == 0 else beat_r), "head": 9 - 5 * (k % 2)}, _keep=True)
            add(p, f + 52, ease=10, pose=rest_arms(posture(p["item"]["beats"], f)))
        elif act == "strike" and standing:
            o = other(p, to, f)
            d = 1 if (o["x"] if o else 1920) > p["x"] else -1
            p["blows"] = p.get("blows", 0) + 1
            blow = POSES["kick"] if KICKS and p["blows"] % 2 == 0 else {"arm_right": -95, "forearm_right": -10, "torso": 6}
            add(p, f - 5, flip=d < 0)  # squared up to them: the rig mirrors, so one blow serves both sides
            add(p, f - 5, ease=5, pose={"arm_right": 35, "forearm_right": 70, "arm_left": -20, "torso": -6, "head": -4})  # wind-up
            add(p, f, ease=3, pose=blow, transform={"x": p["x"] + 30 * s * d})
            held = next((a[0] for a in attached if a[1] is p and a[4] is None), None)
            if held:  # armed: back out of reach after the blow, not left standing with it in their face
                p["x"] -= 0.6 * prop_box(held["art"])[0] * held["s"] * d
            add(p, f + 16, ease=10, pose={**LEGS_STAND, **POSES["rest"], "torso": 0}, transform={"x": p["x"]})
            if o and not near(o, f + 3, 10):  # it lands: the head snaps back, they stagger off it and find their feet
                add(o, f + 3, ease=4, pose={**POSES["fear"], "head": -16, "torso": -9}, transform={"x": o["x"] + 34 * o["s"] * d})
                add(o, f + 12, ease=10, pose={"head": 6, "torso": 4})
                add(o, f + 34, ease=12, pose={**at_ease(o, f), "torso": 0}, transform={"x": o["x"]})
        elif act == "work":  # hands busy in front (kneading, hammering); in a boat it is rowing: reach low, haul to the chest
            row = any(t["art"] == "hull" and abs(t["x"] - p["x"]) < 520 for t in things.values())
            strokes = ({**POSES["carry"], "torso": 4}, {**POSES["haul"], "torso": -5}) if row else (POSES["knead_b"], POSES["knead_a"])
            for k in range(6):
                add(p, f + k * 10, ease=8, pose=strokes[k % 2])
            add(p, f + 62, ease=10, pose=at_ease(p, f))
        elif act == "fall":
            d = clear_side(p, f)
            add(p, f, ease=5, pose={**POSES["fear"], "leg_left": 28, "leg_right": -22, "torso": 7}, transform={"y": p["y"] + 16 * s, "rotation": 14 * d})  # the knees go
            add(p, f + 6, ease=8, transform={"rotation": 84 * d, "y": p["y"] - 26 * s}, pose={**POSES["flat"], "torso": 0})
            add(p, f + 14, ease=4, transform={"rotation": 78 * d, "y": p["y"] - 36 * s})  # the ground gives them one bounce
            add(p, f + 18, ease=5, transform={"rotation": 83 * d, "y": p["y"] - 28 * s})
        elif act == "cower":
            o = other(p, to, f)
            d = -1 if o and o["x"] > p["x"] else 1
            add(p, f, ease=6, pose={**POSES["fear"], "head": 8}, transform={"x": x_at(p, f, "x", True) + 22 * s * d, "y": p["y"] + 8 * s})
            add(p, f + 60, ease=14, pose=at_ease(p, f), transform={"x": p["x"], "y": p["y"]})
        elif act == "scream":
            add(p, f, mouth="D")
            add(p, f + 20, mouth="X")
            transient(p, f, POSES["fear"], 40)
        elif act in ("sleep", "lie"):
            d = clear_side(p, f) if any(q is not p for q in people) else -1
            spot = in_bed(p, p["x"], things, d)
            f = max([f] + [b["frame"] + (b.get("ease") or 8) for b in p["item"]["beats"] if b.get("gait") and b["frame"] <= f])
            if spot and standing and abs(gap := spot["x"] - p["x"]) > 12:  # to the foot of the bed first
                dur = max(8, round(abs(gap) / 4.5))
                add(p, f, flip=gap < 0)
                add(p, f, ease=dur, transform={"x": spot["x"]}, gait="walk")
                f += dur
            add(p, f, ease=14, transform=spot or {"rotation": 90 * d, "y": p["y"] - 40 * s})
            p["x"] = spot["x"] if spot else p["x"]
            if act == "sleep":
                add(p, f, expression="calm")
        elif act == "wave":
            for k in range(4):
                add(p, f + k * 7, ease=6, pose={**POSES["wave"], "forearm_right": -35 if k % 2 else -5})
            add(p, f + 34, ease=10, pose=at_ease(p, f))
        elif act in ("walk", "run"):
            if not standing:  # sitting, kneeling or lying: get up first
                add(p, f, ease=12, pose={**LEGS_STAND, **rest_arms("stand")}, transform={"y": p["y"], "rotation": 0})
                f += 14
            dx =(target - p["x"]) if target is not None else (100 if act == "walk" else 200) * s * (1 if p["x"] < 960 else -1)
            load = carried.pop(id(p), None)
            for q in sorted((q for q in people if q is not p and q is not (load or [None])[0] and (q["item"].get("exit_frame") or end_f + 1) > f), key=lambda q: abs(q["x"] - p["x"])):  # personal space: never end inside someone still here
                tx, (qx, room) = p["x"] + dx, lies_at(q, f)  # someone lying down takes up the length of their body
                if abs(tx - qx) < 150 * s + room and (qx - p["x"]) * dx > 0 and abs(q["y"] - p["y"]) < 120:  # (not someone hanging below the edge)
                    dx = qx - (150 * s + room) * (1 if dx > 0 else -1) - p["x"]
            dur = max(24, round(abs(dx) / (4.5 if act == "walk" else 10)))  # walking ~135 units a second
            if abs(dx) > 1:
                add(p, f, flip=dx < 0)  # walk forwards, never backwards
            add(p, f, ease=dur, transform={"x": p["x"] + dx}, gait=act)
            p["x"] += dx  # later lines act from where they stopped
            if load:  # whoever they carry goes with them on the forward arm, and is set down beside them at the end
                o, ox = load[0], abs(load[1]) * (1 if dx > 0 else -1)
                add(o, f, flip=dx > 0)
                add(o, f, ease=dur, transform={"x": p["x"] + ox}, gait="ride")
                o["x"] = p["x"] + 1.6 * ox
                add(o, f + dur, ease=12, pose={**LEGS_STAND, **POSES["rest"]}, transform={"x": o["x"], "y": o["y"]}, gait="walk")
                o["item"]["layer"].append([f + dur + 12, o["item"]["z"]])
                add(p, f + dur, ease=10, pose=rest_arms("stand"), _keep=True)
        elif act == "appear":
            p["item"].update(enter_frame=min(max(f, start_f), end_f), animation="fade")
        elif act == "vanish":
            p["item"]["exit_frame"] = min(max(f, start_f), end_f)
        elif act == "wear" and thing:
            if abs(thing["x"] - p["x"]) < 60 and not any(a[0] is thing for a in attached):  # put where they are: they have it on already
                bring(thing, p, start_f, "wear")
            else:
                attach(thing, p, "wear", f)
        elif act in ("hold", "shoulder") and thing:
            holder = next((a[1] for a in attached if a[0] is thing and a[4] is None), None)
            if holder is not None and holder is not p:  # taken from someone: they hand it over
                return _perform(holder, f"give:{arg}", f, p["who"])
            if holder is p:  # already in their hand (brought on): on the word they hold it up, and look at it
                up, back = (POSES["show"], POSES["hold"]) if held is thing and how == "hold" and thing["art"] not in TWO_HANDS else ({}, {})
                add(p, f, ease=8, pose={**up, "head": 8}, _keep=True)
                return add(p, f + 34, ease=10, pose={**back, "head": 0}, _keep=True)
            if holder is None and standing:  # from the ground: finish any walk, walk to it, bend, lift it
                f = max([f] + [b["frame"] + (b.get("ease") or 8) for b in p["item"]["beats"]
                               if b.get("gait") and b["frame"] <= f < b["frame"] + (b.get("ease") or 8)])
                gap = thing["x"] - p["x"]
                if abs(gap) > 90 * s:
                    others = [x_at(q, f) for q in people if q is not p]
                    room = lambda x: min((abs(x - o) for o in others), default=1e9)
                    near_, far_ = thing["x"] - 60 * s * (1 if gap > 0 else -1), thing["x"] + 60 * s * (1 if gap > 0 else -1)
                    tx = near_ if room(near_) >= 100 * s or room(near_) >= room(far_) else far_  # never into someone standing there
                    dur = max(16, round(abs(tx - p["x"]) / 4.5))
                    busy = max((b["frame"] + (b.get("ease") or 0) for b in p["item"]["beats"]
                                if b["frame"] <= f and (b.get("_act") or "transform" in b)), default=start_f)
                    go_f = max(start_f, busy, f - dur)  # set off early, so the hands close on it as the words say so
                    add(p, go_f, flip=gap < 0)
                    add(p, go_f, ease=dur, transform={"x": tx}, gait="walk")
                    p["x"], f = tx, max(f, go_f + dur)
                add(p, f, ease=6, pose={"arm_right": -40, "forearm_right": -15, "arm_left": 15, "torso": 10, "head": 8}, transform={"y": p["y"] + 10 * s})
                add(p, f + 10, ease=8, pose={"torso": 0, "head": 0}, transform={"y": p["y"]})
                f += 6
            attach(thing, p, act, f)
        elif act == "give" and thing and to in byid:  # hand to hand: it crosses between them at arm's length
            o = byid[to]
            add(p, f, flip=o["x"] < p["x"])
            add(o, f, flip=p["x"] < o["x"])
            add(p, f, ease=8, pose=POSES["reach"], _keep=True)
            add(o, f + 6, ease=8, pose=POSES["reach"])
            release(thing, f + 8)
            thing["item"]["beats"].append({"frame": f + 2, "ease": 8, "transform": {
                "x": (p["x"] + o["x"]) / 2, "y": p["y"] + max(-80 * s, carry_spot(thing, p, "hold")[1])}})  # a tall load crosses as low as it is carried, under their faces
            attach(thing, o, "wear" if thing["art"] in WORN else "hold", f + 12)
            add(p, f + 30, ease=10, pose=at_ease(p, f))
        elif act == "drop" and thing:  # it falls and bounces once where it lands
            fall(thing, p, f, p["x"])
            add(p, f, ease=8, pose=POSES["reach"])
            add(p, f + 24, ease=10, pose=at_ease(p, f))
        elif act == "throw" and thing:  # wind up, let go, it turns over in the air and lands at their feet
            o = byid.get(to) or things.get(to)
            d = (1 if o["x"] > p["x"] else -1) if o else side(p, f)
            x1 = (o["x"] - 120 * s * d if to in byid else o["x"]) if o else p["x"] + 700 * d  # short of a person, right into a thing
            add(p, f - 7, flip=d < 0)
            add(p, f - 7, ease=7, pose={"arm_right": -165, "forearm_right": -35, "arm_left": 35, "torso": -8, "head": -5})
            add(p, f, ease=4, pose={"arm_right": -72, "forearm_right": 0, "torso": 10, "head": 4})
            add(p, f + 20, ease=12, pose={**rest_arms("stand"), "torso": 0})
            release(thing, f + 1)
            thing["item"]["beats"] += [{"frame": f + 2, "ease": 10, "transform": {"x": (p["x"] + x1) / 2, "y": p["y"] - 165 * s, "rotation": 360 * d}},
                                       {"frame": f + 12, "ease": 10, "transform": {"x": x1, "y": GF, "rotation": 720 * d}},
                                       {"frame": f + 22, "ease": 4, "transform": {"y": GF - 18 * thing["s"]}}, {"frame": f + 26, "ease": 4, "transform": {"y": GF}}]
            thing["item"].setdefault("rests", []).append([f, "floor"])
            thing["x"], thing["y"] = x1, GF
        elif act == "sink":  # through the surface (the script's water prop stands in front): down, arms up, until someone lifts them (rise)
            add(p, f, ease=34, pose={"arm_left": 150, "forearm_left": 20, "arm_right": -150, "forearm_right": -20, "head": -14}, transform={"y": p["y"] + 120 * s}, _keep=True)
            for k in range(1, 4):
                add(p, f + 24 + 12 * k, ease=11, pose={"arm_left": 125 if k % 2 else 160, "arm_right": -160 if k % 2 else -125}, _keep=True)
            p["item"]["shadow"], p["sunk"] = False, True
        elif act == "rise":  # up out of the water, onto their feet
            add(p, f, ease=22, pose={**LEGS_STAND, **rest_arms("stand"), "head": 0}, transform={"y": p["y"], "rotation": 0})
            p["sunk"] = False
        elif act == "swim":  # arm over arm, the body rolling; the script's water prop stands in front of them
            tx = target if target is not None else p["x"] + 260 * s * side(p, f)
            dur = max(44, round(abs(tx - p["x"]) / 3.6))
            add(p, f, flip=tx < p["x"])
            add(p, f, ease=dur, transform={"x": tx}, gait="fly")
            for k in range(dur // 11):
                add(p, f + 11 * k, ease=10, pose={"arm_right": -155 if k % 2 else -50, "forearm_right": -20, "arm_left": 45 if k % 2 else 150, "forearm_left": 20, "head": 5 if k % 2 else -5},
                    transform={"y": p["y"] + (7 if k % 2 else -7) * s, "rotation": 5 if k % 2 else -5}, _keep=True)
            add(p, f + dur, ease=12, pose=rest_arms("stand"), transform={"y": p["y"], "rotation": 0})
            p["x"] = tx
        elif act == "sweep":
            tool = next((a[0] for a in attached if a[1] is p and a[4] is None), None)
            hand = p["x"] + (carry_spot(tool, p, "hold")[0] * side(p, f) if tool else 0)  # where the hand holds it
            for k in range(8):
                add(p, f + k * 9, ease=8, pose=POSES["sweep_a" if k % 2 else "sweep_b"], _keep=True)
                if tool:  # the broom swings about the hands: tilt it and slide its foot the other way (it pivots on its foot)
                    a = 16 if k % 2 else -16
                    lean = prop_box(tool["art"])[1] * tool["s"] * math.sin(math.radians(a))
                    tool["item"]["beats"].append({"frame": f + k * 9, "ease": 8, "transform": {"rotation": a, "x": hand - lean}})
            if tool:
                tool["item"]["beats"].append({"frame": f + 76, "ease": 10, "transform": {"rotation": 0, "x": hand}})
            add(p, f + 76, ease=10, pose=at_ease(p, f))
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
        elif act == "hang":  # over an edge (hang:x): the drop, one arm up, the body swinging under it (reach: someone catches that hand)
            tx = target if target is not None else p["x"] + 70 * s * side(p, f)
            add(p, f, flip=tx < p["x"])
            add(p, f, ease=10, pose={"arm_right": -168, "forearm_right": 0, "arm_left": 30, "forearm_left": 20, "leg_left": 10, "leg_right": -6, "head": -10},
                transform={"x": tx, "y": p["y"] + 205 * s, "rotation": 0}, gait="fly", _grip=True)
            for k in range(1, max(2, (end_f - f) // 26)):
                add(p, f + 10 + 26 * (k - 1), ease=24, transform={"rotation": (4 if k % 2 else -4)}, pose={"leg_left": 18 if k % 2 else 4, "leg_right": -4 if k % 2 else -18}, _keep=True)
            p["item"]["shadow"] = False
            p["x"], p["y"], p["hang"] = tx, p["y"] + 205 * s, f
        elif act == "land":
            if not p.get("air") and p["y"] < GF - 60:  # perched (a tree, a wall): climb down to the ground
                p["y"] = GF
            add(p, f, ease=16, pose={**LEGS_STAND, **POSES["rest"]}, transform={"y": p["y"], "rotation": 0})
            p["air"] = False
        elif act == "dash":  # superspeed: there in a blink, a streak left behind
            super_, o, x0 = bool(fxs.get(p["who"])), other(p, to, f), p["x"]
            tx = target if target is not None else x0 + 600 * (-1 if facing_left(p, f) else 1) if super_ or o is None \
                else o["x"] - 190 * s * (1 if o["x"] > x0 else -1)  # a human lunge: straight at the other person
            if not super_:
                add(p, f - 4, ease=4, pose={"torso": -5})
                add(p, f, flip=tx < x0)
                add(p, f, ease=max(10, round(abs(tx - x0) / 16)), pose={"torso": 10}, transform={"x": tx}, gait="run")
                add(p, f + max(10, round(abs(tx - x0) / 16)), ease=8, pose={"torso": 0})
                p["x"] = tx
                return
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
                add(p, f + 50, ease=12, pose=at_ease(p, f))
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
                add(p, f + 34, ease=10, pose=at_ease(p, f))
                extra_props.append({"id": f"{p['item']['id']}-beam{f}", "asset": "bolt" if fx == "bolt" else f"beam_{fx}",
                                    "transform": {"x": hx, "y": hy, "scale": length / 400, "rotation": round(ang, 1)}, "flip": False,
                                    "z": 3000, "enter_frame": f, "exit_frame": f + 28, "animation": "wipe", "idle": "flicker", "beats": []})
                if o and not near(o, f + 8, 10):
                    add(o, f + 8, ease=4, pose=POSES["fear"], transform={"x": o["x"] + 26 * o["s"] * d})
                    add(o, f + 40, ease=12, pose=at_ease(o, f), transform={"x": o["x"]})
                    extra_props.append({"id": f"{p['item']['id']}-hit{f}", "asset": "impact", "transform": {"x": tx, "y": ty, "scale": 0.8, "rotation": 0},
                                        "flip": False, "z": 3001, "enter_frame": f + 6, "exit_frame": f + 22, "animation": "pop", "beats": []})

    def lies_at(q, f):  # (middle x, half length beyond a standing figure) of q at f: lying down, the body runs to the head
        r = 0
        for b in sorted(q["item"]["beats"], key=lambda b: b["frame"]):
            if b["frame"] > f:
                break
            r = (b.get("transform") or {}).get("rotation", r)
        if abs(r) < 45:
            return q["x"], 0
        return q["x"] + 0.5 * 195 * q["s"] * math.sin(math.radians(r)), 0.5 * 195 * q["s"]

    def clear_side(p, f):
        """Which way p goes down (1: head to the right): the side with nobody standing where the body will lie, on stage;
        as clear either way, toward the middle."""
        home = -1 if p["x"] >= 960 else 1
        def crowded(d):  # how deep anyone stands in the place the body will take
            lo, hi = sorted((p["x"] + 40 * d * p["s"], p["x"] + 195 * p["s"] * d))
            deep = sum(max(0, min(q["x"] - lo, hi - q["x"]) + 62 * q["s"]) for q in people
                       if q is not p and abs(q["y"] - p["y"]) < 70 and q["item"].get("enter_frame", 0) <= f + 30
                       and (q["item"].get("exit_frame") or 10 ** 9) > f + 18)
            return deep + 200 * (not 40 < p["x"] + 195 * p["s"] * d < 1880)
        return min((home, -home), key=crowded)

    def off_bodies(p, x, f):
        """Where p can stop at or next to x without standing on someone who is lying down."""
        for q in people:
            mid, half = lies_at(q, f)
            gap = half + 62 * p["s"]
            if q is not p and half and abs(x - mid) < gap and abs(q["y"] - p["y"]) < 70:
                x = min((mid - gap, mid + gap), key=lambda e: (any(o is not p and abs(o["x"] - e) < 80 * p["s"] for o in people), abs(e - x)))
        return x

    def facing_left(p, f):
        left = bool(p["item"].get("flip"))
        for b in sorted(p["item"]["beats"], key=lambda b: b["frame"]):
            if b["frame"] > f:
                break
            if b.get("flip") is not None:
                left = b["flip"]
        return left

    def side(p, f):  # +1 facing right, -1 facing left: the forward hand's side
        return -1 if facing_left(p, f) else 1

    def x_at(p, f, k="x", final=False):  # where p is at frame f, part way through any move (linear: close enough for a pickup)
        x = p["item"]["rig"]["transform"].get(k, 0)
        for b in sorted(p["item"]["beats"], key=lambda b: b["frame"]):
            bx = (b.get("transform") or {}).get(k)
            if bx is None or b["frame"] > f:
                continue
            e = b.get("ease") or 1
            x = bx if final or f >= b["frame"] + e else x + (bx - x) * (f - b["frame"]) / e
        return x

    def land(th, x, f, lie=0, y=GF):  # let go at (x, y), it comes down on a table there if there is one and bounces once; `lie` (+-1): topples that way
        gy, u = rest_on(x, y, [t for t in things.values() if t["art"] in SURFACE], th)
        th["item"].setdefault("rests", []).append([f, u["item"]["id"] if u else "floor"])  # from now on it rests there
        l, _, r, b = art_box(th["art"])
        gy -= ((r if lie > 0 else -l) - b) * th["s"] if lie else 0  # on its side its half-width is under the anchor
        th["item"]["beats"] += [{"frame": f, "ease": 9, "transform": {"x": x, "y": gy, **({"rotation": 90 * lie} if lie else {})}},
                                {"frame": f + 9, "ease": 4, "transform": {"y": gy - 14 * th["s"]}},
                                {"frame": f + 13, "ease": 4, "transform": {"y": gy}}]
        th["x"], th["y"] = x, gy

    def fall(th, p, f, x):  # out of the hand of someone standing at x: it lands by them, a long thing flat on the ground
        how = next((a[2] for a in attached if a[0] is th and a[4] is None), "hold")
        release(th, f)
        d, (w, h) = -1 if facing_left(p, f) else 1, prop_box(th["art"])
        land(th, x + 50 * p["s"] * d, f, d if h > 1.5 * w else 0, x_at(p, f, "y", True) + carry_spot(th, p, how)[1])  # (from the hand: onto the rim or the table it is over)

    def pour(th, how, p, f):
        """Tip a vessel. One in the forward hand goes over the nearest cup (a step closer if need be), its spout above
        the rim, and runs into it."""
        s, cups = p["s"], []
        for t in things.values():
            if t is th or t["art"] not in CUPS:
                continue
            q, kind = next(((a[1], a[2]) for a in attached if a[0] is t and a[4] is None), (None, None))
            x, y = t["x"], t["y"]
            if q:
                dx, dy, _ = carry_spot(t, q, kind)
                x, y = x_at(q, f) + dx * side(q, f), x_at(q, f, "y") + dy
            if q is not p and abs(x - p["x"]) < 480:
                cups.append((abs(x - p["x"]), x, y, t))
        d, tip = side(p, f), 40
        if cups and carry_spot(th, p, how)[0]:
            _, cx, cy, cup = min(cups, key=lambda c: c[0])
            (w, h), (_, ch), (out, up) = prop_box(th["art"]), prop_box(cup["art"]), GRIP.get(th["art"], HAND)
            a, ox, oy, rim = math.radians(tip), (out + 0.5) * w * th["s"], -(1 - up) * h * th["s"], cy - CUPS[cup["art"]] * ch * cup["s"]
            sx, sy = ox * math.cos(a) - oy * math.sin(a), ox * math.sin(a) + oy * math.cos(a)  # the spout from the hand, once tipped
            if not moving(p, f):
                d = 1 if cx > p["x"] else -1
                add(p, f, flip=d < 0)
                gap = cx - d * (sx + 50 * s) - p["x"]
                if posture(p["item"]["beats"], f) == "stand" and abs(gap) > 12:  # to where the spout comes down over the cup
                    dur = max(8, round(abs(gap) / 4.5))
                    add(p, f, ease=dur, transform={"x": p["x"] + gap}, gait="walk")
                    p["x"], f = p["x"] + gap, f + dur
            x0, y0 = p["x"], x_at(p, f, "y", True)
            arm = {j: v for j, v in reach_to((cx - d * sx - x0) * d / s, (rim - 12 - sy - y0) / s).items() if j.endswith("right")}
            hx, hy = hand(arm)
            x1, y1 = x0 + d * (hx * s + sx), y0 + hy * s + sy
            add(p, f, ease=10, pose={**arm, "head": 6}, _keep=True)
            add(p, f + 72, ease=12, pose=at_ease(p, f), _keep=True)
            if abs(x1 - cx) < 0.4 * prop_box(cup["art"])[0] * cup["s"] + 4 and y1 < rim and f + 24 < end_f:
                length = cy - 0.35 * CUPS[cup["art"]] * ch * cup["s"] - y1
                extra_props.append({"id": f"{th['item']['id']}-pour{f}", "asset": "teastream", "transform": {"x": round(x1, 1), "y": round(y1 + length, 1), "scale": round(length / 100, 3), "rotation": 0},
                                    "flip": False, "z": cup["item"]["z"] - 0.1, "enter_frame": f + 20, "exit_frame": min(end_f, f + 70), "animation": "fade", "beats": []})
        else:  # nothing to fill: it runs over the lip to the ground (or down a sleeve)
            tip = 65
            (w, h), a, (dx, dy, _) = prop_box(th["art"]), math.radians(tip), carry_spot(th, p, how)
            x1 = p["x"] + d * (dx + (0.5 * w * math.cos(a) + h * math.sin(a)) * th["s"])
            y1 = x_at(p, f, "y", True) + dy + (0.5 * w * math.sin(a) - h * math.cos(a)) * th["s"]
            add(p, f, ease=10, pose={"head": 8, "torso": 4}, _keep=True)
            add(p, f + 72, ease=12, pose={"head": 0, "torso": 0}, _keep=True)
            if f + 24 < end_f:
                extra_props.append({"id": f"{th['item']['id']}-pour{f}", "asset": "teastream", "transform": {"x": round(x1, 1), "y": round(GF, 1), "scale": round((GF - y1) / 100, 3), "rotation": 0},
                                    "flip": False, "z": p["item"]["z"] + 0.4, "enter_frame": f + 18, "exit_frame": min(end_f, f + 68), "animation": "fade", "beats": []})
        th["item"]["beats"] += [{"frame": f + 8, "ease": 10, "transform": {"rotation": tip * d}}, {"frame": f + 70, "ease": 12, "transform": {"rotation": 0}}]

    def attach(th, p, kind, f):
        release(th, f)
        if kind == "hold" and th["art"] in TINY and any(a[1] is p and a[4] is None and a[2] in ("hold", "close") and not carry_spot(a[0], p, a[2])[0] for a in attached):  # both arms are full: it lies on the load
            kind = "close"
        if kind == "hold":  # one thing in hand at a time: what they had is let go as they reach for this
            for a in [a for a in attached if a[1] is p and a[4] is None and a[2] in ("hold", "close") and a[3] <= f and not {a[0]["art"], th["art"]} & TINY]:
                fall(a[0], p, max(start_f, a[3] + 2, f - 14), x_at(p, f - 14))
        it = th["item"]
        dx, dy, ps = carry_spot(th, p, kind)
        if kind == "hold" and dx and th["art"] not in LONG_TOOLS:  # out in the hand, unless that is in someone's face
            l, t, r, b = art_box(th["art"])
            hx, hy = x_at(p, f + 4) + dx * side(p, f + 4), x_at(p, f + 4, "y", True) + dy
            for q in people:
                fx, fy, rr = x_at(q, f + 4), x_at(q, f + 4, "y", True) - HEAD_Y * q["s"], 0.7 * HEAD_R * q["s"]
                if q is not p and hx + l * ps < fx + rr and hx + r * ps > fx - rr and hy + t * ps < fy + rr and hy + b * ps > fy - rr:
                    kind = "close"
                    dx, dy, ps = carry_spot(th, p, kind)
                    break
        if it.get("ropes"):
            it["ropes"][1] = min(it["ropes"][1], f)
        it["beats"].append({"frame": f + 4, "ease": 12, "transform": {"x": x_at(p, f + 4) + dx * side(p, f + 4), "y": x_at(p, f + 4, "y", True) + dy, "scale": ps, "rotation": 0}})  # (upright again, if it fell)
        # in the hands: in front of the holder; across the shoulders: behind the head. Only from the grip (`layer`):
        # lying on the ground it stays behind whoever passes it
        it.setdefault("layer", []).append([f + 4, z_at(p["item"], f + 4) + (-0.5 if kind == "shoulder" else 0.5)])
        if kind != "wear":
            add(p, f, ease=10, pose=arms_on(th, p, kind), _keep=True)
        attached.append([th, p, kind, f, None])

    def bring(th, p, f, kind="hold"):  # in their hand (or on them) from f, or from when they (or it) come on
        fa = max(f, p["item"].get("enter_frame") or start_f, th["item"].get("enter_frame") or start_f)
        attach(th, p, kind, fa)
        th["item"]["enter_frame"] = fa  # never seen before the one who brings it
        th["item"]["beats"].pop()  # no flight into the hand: placed there, then every move of the holder's is copied
        th["item"]["transform"]["scale"] = carry_spot(th, p, kind)[2]  # (its spot: the follow loop, once every move is staged)
        th["brought"] = False  # (once)
        attached[-1][3] = fa - 1  # the follow loop copies moves that start after fa: include the entrance itself
        in_hand.add(id(attached[-1]))

    def release(th, f):
        for a in attached:
            if a[0] is th and a[4] is None:
                a[4] = f
                th["item"]["beats"].append({"frame": f, "ease": 10, "transform": {"scale": th["s"]}})
                th["item"]["layer"].append([f, th["item"]["z"]])  # out of the hand: back to its own place in depth
                add(a[1], f + 10, ease=10, pose=at_ease(a[1], f), _keep=True)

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
            if "rig" in it:
                it["_off"] = it["beats"][-1]  # (the camera lets them go: compose())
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
        f0 = max(f0, p["item"].get("enter_frame") or f0)  # (someone who comes on during the line feels it as they come)
        add(p, f0, expression=emo)
        feeling[p["who"]] = emo
        body, s = EMOTION_BODY.get(emo), p["s"]
        if moving(p, f0) or moving(p, f0 + 20):
            return
        if k >= 2 and body and not near(p, f0, 6):
            amt = 1.0 if k == 3 else 0.7
            add(p, f0, ease=max(3, round(10 / vigor)), pose={j: round(v * amt, 1) for j, v in body.items()})
            if not keep:
                add(p, f1 + 15, ease=14, pose=at_ease(p, f1))
        hop, s = s * vigor, s * min(vigor, 1.25)  # the take below: a hop as big as the genre acts; recoil and lean stay
        # near their mark (2x walked a zen figure into a sword)
        still = posture(p["item"]["beats"], f0) == "stand" and not any(abs(b["frame"] - f0) <= 20 and "transform" in b for b in p["item"]["beats"])
        holds = any(a[1] is p and a[3] - 10 <= f0 + 7 and (a[4] is None or a[4] >= f0) for a in attached)  # a held thing keeps its spot
        y0 = x_at(p, f0, "y", True)
        if k == 2 and vigor > 1 and still and not holds and emo in EMOTION_BODY and abs(x_at(p, f0, "rotation", True)) < 1:
            add(p, f0 + 1, ease=4, transform={"y": y0 - 6 * hop})  # a genre that acts big takes a smaller feeling too: a jolt
            add(p, f0 + 7, ease=6, transform={"y": y0})  # up and back where they are (sideways walked figures into props)
        goes = any(b.get("gait") and f0 <= b["frame"] <= f1 + 20 for b in p["item"]["beats"])
        here = x_at(p, f0, "x", True)  # (p["x"] is where the line's actions leave them, not where they are yet)
        if k == 3 and still:
            o = other(p, f=f0)
            d = 1 if o and o["x"] > p["x"] else -1
            if emo in ("joy", "happy", "amused"):  # a little hop
                add(p, f0 + 2, ease=5, transform={"y": p["y"] - 12 * (s if holds else hop)})
                add(p, f0 + 9, ease=6, transform={"y": p["y"]})
            elif emo in ("fear", "shocked", "surprise") and not goes:  # recoil
                add(p, f0 + 1, ease=5, transform={"x": here - 20 * s * d})
                add(p, max(f0 + 40, f1), ease=14, transform={"x": here})
            elif emo in ("angry", "rage", "menace", "determined") and not goes:  # lean in
                add(p, f0 + 2, ease=8, transform={"x": here + 16 * s * d})
                add(p, max(f0 + 40, f1 + 10), ease=14, transform={"x": here})
            elif emo in ("grief", "despair") and k == 3:  # kneeling is a story beat: only at full intensity
                set_posture(p, f0 + 4, "kneel")

    def enter(who, li, how, back=False):
        if who in byid:
            p = byid[who]
            come_on(p["item"], p["x"], p["y"], p["s"], how, cue_frame(li, word=on_word.get((who, li), "")), True, back)
        elif who == "crowd":
            for j, c in enumerate(crowd):
                tr = c["rig"]["transform"]
                come_on(c, tr["x"], tr["y"], tr["scale"], how, cue_frame(li, word=on_word.get((who, li), "")) + round(min(5, 45 / len(crowd)) * j), True, back)
        elif who in things:
            t = things[who]
            rx = next((rx for rx, arts in SS.DEMANDS.items() if t["art"] in arts), re.escape(t["art"])) + r"|" + re.escape(t["id"])
            come_on(t["item"], t["x"], t["y"], t["s"], how, cue_frame(li, rf"(?:{rx})", on_word.get((who, li), "")), False, back)

    returns = [e for e in entr if any(x[0] == e[0] and x[1] < e[1] for x in exits)]  # leave, then return: staged in line order
    for who, li, how in entr:
        if (who, li, how) not in returns:
            enter(who, li, how)
    for t in things.values():  # what stands on a table comes in with it, never before it
        u = next((u["item"] for u in things.values() if u["item"]["id"] == t["item"].get("rest")), {})
        if (u.get("enter_frame") or start_f) > (t["item"].get("enter_frame") or start_f):
            t["item"].update(enter_frame=u["enter_frame"], animation=u["animation"])
    for tid in things:  # given or dropped before anyone picks it up, or held while off stage: in their hand from the first
        use, th = next((st for ln in lines for st in SS.steps(ln.get("action")) if st.arg == tid), None), things[tid]
        if th["brought"] and (th["item"].get("enter_frame") or start_f) <= (byid[use.who]["item"].get("enter_frame") or start_f):
            bring(th, byid[use.who], start_f)  # (a thing that pops up later: when its line is staged, _perform)
    talk, cues = [], []
    for st in SS.steps(lines[0].get("action")) if lines else []:  # in the car or the cart as the scene opens
        if st.verb == "ride" and st.who in byid and things.get(st.arg, {}).get("art") in RIDERS:
            _perform(byid[st.who], st.act, start_f)
    for li, ln in enumerate(lines):
        for who, el, how in returns:
            if el == li:
                enter(who, li, how, True)
        ws = said[ln["w0"]:ln["w1"] + 1]
        if not ws:
            continue
        f0, f1 = F(ws[0]["start"]), F(ws[-1]["end"])
        nxt = lines[li + 1] if li + 1 < len(lines) else {}
        does = SS.steps(ln["action"])
        grabbed = {st.arg for st in does if st.verb in ("hold", "shoulder")}
        thrown = []
        at_word = lambda word, f: next((F(w["start"]) for w in ws if norm(w["word"]) == word), f) if word else f
        for k, (who, m) in enumerate((ln.get("move") or {}).items()):  # props (and people) moved by the line
            ent = things.get(who) or byid.get(who)
            if ent is None:
                continue
            m, _, word = m.partition("@")
            fm = max(start_f, at_word(word, f0)) + 2 * k
            if who in grabbed and m.startswith("fly"):  # picked up and thrown: leaves the hand after the grip (below)
                thrown.append((ent, float(m.partition(":")[2])))
                continue
            if who in things and (who in grabbed or any(a[0] is ent and a[4] is None for a in attached)):
                continue  # in someone's hand: it goes where they go
            if m == "flip":  # turned right over (a truck, a table): up, round, down with a bounce
                top = prop_box(ent["art"])[1] * ent["s"] if who in things else 200
                ent["item"]["beats"] += [{"frame": fm, "ease": 13, "transform": {"y": ent["y"] - 1.5 * top, "rotation": 100}},
                                         {"frame": fm + 13, "ease": 9, "transform": {"y": ent["y"] - top, "rotation": 180}},
                                         {"frame": fm + 22, "ease": 5, "transform": {"y": ent["y"] - 1.12 * top}}, {"frame": fm + 27, "ease": 5, "transform": {"y": ent["y"] - top}}]
                ent["item"]["rest"] = "air"
            elif m == "hop" and ent.get("art") == "hull":  # a wave or a bump: it heaves and rolls, and so does everyone in it (below)
                ent["item"]["beats"] += [{"frame": fm, "ease": 7, "transform": {"y": ent["y"] - 8 * ent["s"], "rotation": -1.6}},
                                         {"frame": fm + 8, "ease": 10, "transform": {"y": ent["y"], "rotation": 0.8}}, {"frame": fm + 19, "ease": 12, "transform": {"rotation": 0}}]
                rocked.append((ent, fm))
            elif m == "hop":
                ent["item"]["beats"] += [{"frame": fm, "ease": 6, "transform": {"y": ent["y"] - 40 * ent["s"]}},
                                         {"frame": fm + 7, "ease": 6, "transform": {"y": ent["y"]}}]
            else:
                how, x = m.split(":")
                if who in byid and how in ("walk", "run"):
                    x = off_bodies(ent, float(x), fm)
                lift = how == "lift"  # carried in someone's arms: raised and tipped back, at the carrier's walking pace
                dur = go(ent["item"], float(x), ent["y"] - (200 if how == "fly" else max(70 * ent["s"], 105) if lift else 0), fm, how, ent["s"])
                if how == "fly" and who in things:  # a thing in flight rests on nothing; thrown, it comes down where it was aimed
                    ent["item"].setdefault("rests", []).append([fm, "air"])
                    if ent["art"] not in AIRBORNE and 0 < float(x) < FR["W"]:
                        land(ent, float(x), fm + dur)
                if ent.get("art") == "hull":  # it floats along, with whoever is in it
                    ent["item"]["beats"][-1]["gait"] = "fly"
                    for q in people:
                        if boats.get(q["who"]) is ent:
                            q["x"] += float(x) - ent["x"]
                            q["item"]["beats"].append({"frame": fm, "ease": dur, "transform": {"x": q["x"]}, "gait": "ride"})
                for rp, an, back, dx, _ in riding:  # a rider goes where the animal goes (facing its way, or the other way)
                    if an is ent:
                        go(rp["item"], float(x) + dx, None, fm, "ride", rp["s"])
                        rp["item"]["beats"][-1]["ease"] = dur  # as fast as it goes
                        rp["x"] = float(x) + dx
                        fl = [b for b in rp["item"]["beats"] if b.get("flip") is not None and b["frame"] == fm]
                        for b in fl:
                            b["flip"] = b["flip"] != back
                if lift or ent.pop("_lifted", None):
                    ent["item"]["beats"][-1]["transform"]["rotation"] = -20 if lift else 0
                    ent["_lifted"] = lift or None
                ent["x"] = float(x)
        fv, mine = f0, {}  # actions land on the word the script names, else on their verbs, in order (a speaker acts as they start to speak)
        for k, st in enumerate(does):
            who, act = st.who, st.act
            if not st.word:
                fv = max(fv + 8 * bool(k), (on_verb(ws, act) if ln["by"] == "narrator" else None) or f0 + 3 * k)
                fv = min(fv, max(f0, F(ws[-1]["end"]) - 10))
            fa = mine[who] = max(at_word(st.word, fv), mine.get(who, -99) + 12)  # one thing after another
            if who == "crowd" and crowd:
                CROWD_ACTS.append((crowd[0]["id"], fa))
            if who in byid:
                if st.whom and act in ("walk", "run", "dash"):  # to a person (or a thing): up to them, never into them
                    o = byid.get(st.whom) or things[st.whom]
                    act = f"{act}:{round(o['x'] - (130 * byid[who]['s'] * (1 if o['x'] > byid[who]['x'] else -1) if st.whom in things else 0))}"
                aim = st.whom or ln.get("to") or next((a for a in ln["actors"] if a != who and a in byid), None)  # else the line's other actor
                perform(byid[who], act, fa, aim, face=bool(st.whom))
            elif who == "crowd" and act == "dance":
                for j, c in enumerate(crowd):
                    if posture(c["beats"], fa) != "stand":  # up off the ground first
                        c["beats"].append({"frame": fa, "ease": 8, "pose": LEGS_STAND, "transform": {"y": c["rig"]["transform"]["y"]}})
                    for k in range(8):
                        g = fa + j * 4 + k * 10
                        if start_f <= g <= end_f:
                            c["beats"].append({"frame": g, "ease": 9, "pose": POSES["raise" if (k + j) % 2 else "open"],
                                               "transform": {"rotation": 6 if (k + j) % 2 else -6}})
                    c["beats"].append({"frame": min(end_f, f0 + j * 4 + 84), "ease": 10, "pose": POSES["rest"], "transform": {"rotation": 0}})
            elif who == "crowd" and act == "fall":  # one after another, this way and that, and they lie there until they "stand"
                for j, c in enumerate(crowd):
                    tr, g, d = c["rig"]["transform"], fa + (j * 7) % 26, 1 if j % 2 else -1
                    c["beats"] += [b for b in ({"frame": g, "ease": 6, "pose": POSES["fear"], "transform": {"rotation": 14 * d}},
                                               {"frame": g + 6, "ease": 9, "pose": {**POSES["flat"]}, "transform": {"rotation": 84 * d, "y": tr["y"] - 26 * tr["scale"]}}) if start_f <= b["frame"] <= end_f]
            elif who == "crowd" and act in ("sit", "kneel", "meditate", "stand"):  # together, a few frames apart, and they stay so
                for j, c in enumerate(crowd):
                    tr, down = c["rig"]["transform"], act != "stand"
                    legs = LEGS_KNEEL if act == "kneel" else LEGS_SIT if down else LEGS_STAND
                    b = {"frame": fa + (j * 5) % 17, "ease": 14, "pose": {**legs, **rest_arms("kneel" if act == "kneel" else "sit" if down else "stand")},
                         "transform": {"y": tr["y"] + (SINK["kneel" if act == "kneel" else "sit"] * tr["scale"] if down else 0), "rotation": 0}}
                    c["beats"] += [b] if start_f <= b["frame"] <= end_f else []
            elif who == "crowd" and (act in CROWD_POSES or act == "strike"):
                for j, c in enumerate(crowd):  # strike = a punching drill, alternating fists
                    poses = [STRIKE_R if k % 2 else STRIKE_L for k in range(4)] if act == "strike" else [CROWD_POSES[act]]
                    bs = [{"frame": fa + j % 5 + 12 * k, "ease": 4 if act == "strike" else 8, "pose": pz} for k, pz in enumerate(poses)]
                    c["beats"] += [b for b in (*bs, {"frame": fa + 36 + 12 * len(poses) + j % 5, "pose": POSES["rest"]}) if start_f <= b["frame"] <= end_f]
        for ent, tx in thrown:  # an arm swing, then off the hand, up and out of the picture: gone
            a = next((a for a in attached if a[0] is ent and a[4] is None), None)
            if a is None:
                continue
            add(a[1], a[3] + 16, ease=6, pose=POSES["raise"], _keep=True)
            release(ent, a[3] + 24)
            ent["item"]["beats"].pop()  # (not back to its resting size: it is flying)
            go(ent["item"], tx, -300, a[3] + 24, "fly", ent["s"], gone=True)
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
            body = {j: round(v * min(vigor, 1.25), 1) for j, v in (EMOTION_BODY.get(feeling.get(speaker["who"])) or POSES["explain"]).items()}
            # hands beat on the stressed words, about every 0.6 s as a reference explainer's speaker does, through
            # five shapes of the line's feeling so the rhythm never reads as a loop
            for k, g in enumerate(stresses(ws, f0 - 6, f1 - 10, round(18 * calm))):
                if not near(speaker, g, 8):
                    add(speaker, g, ease=round(8 * calm), pose=talk_pose(body, k))  # seen to travel: at 4-5 frames it read as a snap and a freeze (Codex, 2026-12-16)
            add(speaker, f1 + 6, ease=10, pose=at_ease(speaker, f1))
            there = [q for q in people if q is not speaker and q["item"].get("enter_frame", 0) <= f0 < (q["item"].get("exit_frame") or 10 ** 9)]
            to = ln.get("to") if ln.get("to") in byid else there[0]["who"] if len(there) == 1 else None  # two on stage: said to the other
            if to is not None:  # face the one spoken to
                o = byid[to]
                for a_, b_ in ((speaker, o), (o, speaker)):  # the two turn to each other (bodies, not only eyes), as the cut lands
                    if a_["x"] != b_["x"] and not moving(a_, f0) and not lies_at(a_, f0)[1] and facing_left(a_, f0) != (b_["x"] < a_["x"]):
                        add(a_, f0 - 2, flip=b_["x"] < a_["x"])
                add(speaker, f0 - 6, look=(o["x"] > speaker["x"]) - (o["x"] < speaker["x"]))  # eyes lead the head
                if not near(speaker, f0 - 4, 4):
                    add(speaker, f0 - 4, ease=8, pose={"head": -5 if o["x"] > speaker["x"] else 5})
            for n_, q in enumerate(p for p in people if p is not speaker):
                toward = -6 if speaker["x"] > q["x"] else 6
                add(q, f0 + 1 + 2 * n_, look=(speaker["x"] > q["x"]) - (speaker["x"] < q["x"]))  # listeners' eyes go to the speaker
                if not near(q, f0 + 4 + 3 * n_, 12):
                    add(q, f0 + 4 + 3 * n_, ease=14, pose={"head": toward})
                if q["who"] == to and not near(q, f1 + 6, 12):  # heard: a small nod
                    for k, d in enumerate((5, -1, 4, 0)):
                        add(q, f1 + 6 + k * 6, ease=5, pose={"head": d})
            talk.append((speaker["item"], f0, f1))
        # two or more people on stage and no scripted contact: they deal with each other, not stand side by side - the
        # line's first actor turns to the one addressed (else the nearest) and reaches (tender), points (hostile) or opens
        # a hand (else); the other looks back and nods
        on_line = [q for q in people if (q["item"].get("enter_frame") or 0) <= f0 and (q["item"].get("exit_frame") or 10 ** 9) > f1]  # on stage
        contact = any(st.verb in CONTACT for st in does)
        if f1 - f0 > 24:  # sub-beats: a line's actors keep acting through it on its stressed words (~0.7 s apart, the reference's subject ~0.6 s)
            met = False  # one exchange a line
            for i, w in enumerate(a for a in ln["actors"] if a in byid and byid[a] is not speaker):
                p, done = byid[w], False
                body = EMOTION_BODY.get(feeling.get(w)) or POSES["explain"]
                for n, g in enumerate(stresses(ws, f0 + 14 + 9 * i, f1 - 12, 20)):  # on the stressed words
                    if not free(p, g):
                        continue
                    o = other(p, ln.get("to"), f=g)
                    if i == 0 and not met and len(on_line) > 1 and not contact and o in on_line and free(o, g) and 0 < abs(o["x"] - p["x"]) < 900 \
                            and not {w, o["who"]} & set(ln.get("action") or {}):  # a scripted action of either comes first
                        if facing_left(p, g) != (o["x"] < p["x"]):
                            add(p, g - 4, flip=o["x"] < p["x"])
                        how = feeling.get(w)
                        aim = POSES["reach"] if how in TENDER else {"arm_right": -90, "forearm_right": 0, "head": -3} if how in HOSTILE else POSES["open"]
                        add(p, g, ease=10, pose={**aim, "head": aim.get("head", 0) - 3})
                        add(o, g + 6, look=(p["x"] > o["x"]) - (p["x"] < o["x"]))
                        if not near(o, g + 10, 10):
                            add(o, g + 10, ease=8, pose={"head": 5})
                            add(o, g + 18, ease=8, pose={"head": 0})
                        done = met = True
                        continue
                    look = (-6 if o["x"] > p["x"] else 6) if o and n % 2 else 3
                    add(p, g, ease=12, pose={**({j: round(v * (0.8 if n % 4 == 0 else 0.55), 1) for j, v in body.items()} if n % 2 == 0 else POSES["open"]), "head": look})
                    done = True
                if done:
                    add(p, f1 + 12 + 4 * i, ease=14, pose=at_ease(p, f1))
        for k, (who, xl, how) in enumerate(exits):
            if xl != li:
                continue
            off = on_word.get((who, li, "exit"), "")
            if who in byid:
                p, fo = byid[who], at_word(off, on_verb(ws, how) or f0 + 4) + 3 * k
                if how in (None, "walk", "run") and posture(p["item"]["beats"], fo) != "stand":  # sitting or kneeling: on their feet first
                    add(p, fo, ease=12, pose={**LEGS_STAND, **rest_arms("stand")}, transform={"y": p["y"], "rotation": 0})
                    fo += 14
                go_off(p["item"], p["x"], p["y"], p["s"], how, fo, True)
            elif who == "crowd":
                for j, c in enumerate(crowd):
                    go_off(c, c["rig"]["transform"]["x"], c["rig"]["transform"]["y"], 1, how, at_word(off, f0 + 4) + 5 * j, True)
            elif who in things:
                t, fx_ = things[who], at_word(off, f0 + 4)
                release(t, fx_ - 4)
                go_off(t["item"], t["x"], t["y"], t["s"], how, fx_ + 3 * k, False)
        subject = speaker or next((byid[w] for w in list(ln["action"]) + ln["actors"] + list(ln["emotion"]) if w in byid), None)
        emo = feeling.get(subject["who"]) if subject else None
        cues.append((f0, f1, subject["item"] if subject else None, emo, ln["intensity"], speaker["item"] if speaker else None,
                     "crowd" in ln["actors"] or "crowd" in ln["action"], [byid[w]["item"] for w in ln["action"] if w in byid]))

    for k, p in enumerate(people):  # small life between bigger moves: head tilts, weight shifts, every third a body sub-beat
        for n, g in enumerate(range(start_f + 20 + 11 * k, end_f - 20, 52)):
            if n % 3 == 2 and free(p, g) and free(p, g + 50):
                emo = next((b["expression"] for b in sorted(p["item"]["beats"], key=lambda b: -b["frame"]) if b["frame"] <= g and b.get("expression")),
                           p["item"]["rig"].get("expression"))  # the feeling at that moment, not the scene's last
                body = EMOTION_BODY.get(emo) or EMOTION_BODY["calm"]
                add(p, g, ease=20, pose={**{j: round(v * 0.5, 1) for j, v in body.items()}, "head": 4 if n % 2 else -4})
                add(p, g + 50, ease=20, pose=at_ease(p, g))
            elif n % 3 == 2 and posture(p["item"]["beats"], g) == "kneel" and not near(p, g, 26) and not lies_at(p, g)[1]:  # on their knees the arms still feel it
                emo = next((b["expression"] for b in sorted(p["item"]["beats"], key=lambda b: -b["frame"]) if b["frame"] <= g and b.get("expression")), None)
                add(p, g, ease=20, pose={**{j: round(v * 0.6, 1) for j, v in (EMOTION_BODY.get(emo) or EMOTION_BODY["hope"]).items() if j in ARMS}, "head": 7})
                add(p, g + 46, ease=20, pose={**rest_arms("kneel"), "head": 0})
            elif not near(p, g, 26):
                add(p, g, ease=18, pose={"head": 4 if n % 2 else -4, "torso": 1.8 if n % 2 else -1.8})
    for k, c in enumerate(crowd):
        for n, g in enumerate(range(start_f + (k * 17) % 90, end_f - 10, 90)):
            c["beats"].append({"frame": g, "ease": 20, "pose": {"head": 4 if (n + k) % 2 else -4}})
    for p in people:  # a walk owns the x: drop stale "settle back" x beats queued by earlier lines that land inside it
        walks = [(b["frame"], b["frame"] + (b.get("ease") or 8)) for b in p["item"]["beats"] if b.get("gait") and "x" in (b.get("transform") or {})]
        for b in p["item"]["beats"]:
            tr = b.get("transform") or {}
            if "x" in tr and not b.get("gait") and abs(tr.get("rotation", 0)) < 45 and any(g0 <= b["frame"] <= g1 + (0 if b.get("_act") else 20) for g0, g1 in walks):  # (lying down has its own place: the bed)
                b["transform"] = {k: v for k, v in tr.items() if k != "x"}
                if not b["transform"]:
                    del b["transform"]
    for boat, f in rocked:
        for p in people:
            if boats.get(p["who"]) is boat and not any("y" in (b.get("transform") or {}) and abs(b["frame"] - f) < 18 for b in p["item"]["beats"]):
                y = x_at(p, f, "y", True)
                p["item"]["beats"] += [{"frame": f, "ease": 7, "transform": {"y": y - 8 * boat["s"]}}, {"frame": f + 8, "ease": 10, "transform": {"y": y}}]
    heft: dict = {}  # which way each laden speaker's load goes next
    for at in attached:  # a carried thing goes where its holder goes (and turns with them); the hands stay on it
        th, p, kind, fa, fb = at
        fb = end_f if fb is None else fb
        dx, dy, _ = carry_spot(th, p, kind)
        first = id(at) in in_hand
        if first:  # in the hand from the first: where the holder really is (and faces) by then
            th["item"]["transform"].update(x=x_at(p, fa + 1) + dx * side(p, fa + 1), y=x_at(p, fa + 1, "y") + dy)
            if th["item"].get("mark"):  # (the camera frames marks: its mark is the hand, not where the script set it down)
                th["item"]["mark"][:2] = th["item"]["transform"]["x"], th["item"]["transform"]["y"]
        for b in [] if first else th["item"]["beats"]:  # lands where the hand is now that every move is staged
            if b["frame"] == fa + 4 and "scale" in (b.get("transform") or {}):
                b["transform"].update(x=x_at(p, fa + 4) + dx * side(p, fa + 4))
        hands = 0 if kind in ("wear", "shoulder") else 1 if dx else 2
        hx, hy = (0, 0) if not hands else (HOLD_HAND[0] * p["s"], HOLD_HAND[1] * p["s"]) if dx else (0, CARRY_Y * p["s"])
        # in the hand from fa until fb; for the stage: how many hands, the thing's base from them (worn: from the
        # feet; a staff stands on the floor: no height), and whether it turns with its holder
        if fb == end_f and p["item"].get("exit_frame"):  # gone, and what they hold with them
            th["item"]["exit_frame"] = min(p["item"]["exit_frame"], th["item"].get("exit_frame") or end_f)
        th["item"].setdefault("held", []).append([p["item"]["id"], fa, fb, kind, hands, round(dx - hx, 1), None if th["art"] in LONG_TOOLS else round(dy - hy, 1), th["art"] in TURNS])
        x, y = p["item"]["rig"]["transform"]["x"], p["item"]["rig"]["transform"]["y"]
        goes = [(b["frame"], b["frame"] + (b.get("ease") or 8)) for b in p["item"]["beats"] if fa + 16 < b["frame"] < fb and b.get("gait") and "x" in (b.get("transform") or {})]
        for b in th["item"]["beats"]:  # its own moves (being poured) end when its holder sets off
            if b["frame"] < fb and any(g0 <= b["frame"] for g0, _ in goes) and "x" in (b.get("transform") or {}):
                b["transform"] = {k: v for k, v in b["transform"].items() if k != "x"}
        for b in sorted(p["item"]["beats"], key=lambda b: b["frame"]):
            tr = b.get("transform") or {}
            x, y = tr.get("x", x), tr.get("y", y)
            if fa < b["frame"] < fb and ("x" in tr or "y" in tr or dx and b.get("flip") is not None):
                th["item"]["beats"].append({"frame": b["frame"], "ease": b.get("ease", 8), "transform": {"x": x + dx * side(p, b["frame"]), "y": y + dy}})
            elif b["frame"] <= fa + 4 < b["frame"] + (b.get("ease") or 0) and "x" in tr:  # taken mid-walk: it goes on with them to the end
                end = b["frame"] + b["ease"]
                g = fa + 1 if first else min(fa + 16, end - 2)  # (else after its flight into the hand, or a catch-up as they arrive)
                th["item"]["beats"].append({"frame": g, "ease": max(2, end - g), "transform": {"x": x + dx * side(p, end)}})
            if kind != "wear" and fa < b["frame"] < fb and b.get("pose") and not b.get("_keep"):  # one hand holds: the other still talks
                moved = ARMS & set(b["pose"])
                b["pose"] = {j: v for j, v in b["pose"].items() if j not in (ARMS if not dx else {"arm_right", "forearm_right"})}
                if moved and not dx and kind in ("hold", "close"):  # both arms are full: they talk with the load, lifting and lowering it
                    heft[p["who"]] = up = 4 - heft.get(p["who"], 4)
                    b["pose"].update({j: v for j, v in arms_on(th, p, kind, 2.5 * up).items() if j in ARMS})
                    b["_keep"] = True
    for p in people:  # a grip holds until the hanging one falls: no gesture opens that hand
        fa, o = p.get("catch") or (p.get("hang"), p)
        if fa is not None:
            gone = (o["item"].get("exit_frame") or end_f) - 34
            p["item"]["beats"] = [b for b in p["item"]["beats"] if not b.get("_grip") or b["frame"] <= gone]
            for b in p["item"]["beats"]:
                if fa < b["frame"] <= gone and b.get("pose") and not b.get("_grip"):
                    b["pose"] = {j: v for j, v in b["pose"].items() if j not in ARMS}
    taken = set()  # no two people hit one pose on one frame: the second follows a few frames behind
    for p in people:
        bs = sorted(p["item"]["beats"], key=lambda b: b["frame"])
        for i, b in enumerate(bs):
            if len(b.get("pose") or {}) > 2:
                key, nxt = json.dumps(b["pose"], sort_keys=True), next((q["frame"] for q in bs[i + 1:] if q["frame"] > b["frame"]), end_f)
                while (b["frame"], key) in taken and b["frame"] + 3 < nxt:
                    b["frame"] += 3
                taken.add((b["frame"], key))
    for p in people:
        for b in p["item"]["beats"]:
            if b.pop("_keep", None) and ARMS & set(b.get("pose") or {}):
                b["_exact"] = True  # hands on a thing: never made bigger or smaller by how lively they are (build_cast)
            b.pop("_act", None)
            b.pop("_grip", None)
            if b.get("pose") == {}:
                del b["pose"]
        p["item"]["beats"] = [b for b in p["item"]["beats"] if set(b) - {"frame", "ease"}]
    for it in [p["item"] for p in people] + crowd + [t["item"] for t in (things or {}).values()] + list(extra_props or []):
        it["beats"] = [b for b in it.get("beats", []) if start_f <= b["frame"] <= end_f]  # timed moves never spill out of the scene
    return talk, cues


def build_cast(beat: dict, chars: dict, t0: float, t1: float, start_f: int, end_f: int, said: list[dict], sid: str,
               stay: set | None = None, vigor: float = 1.0, calm: float = 1.0):
    """Scene cast and props -> manifest characters and props, acted. Returns (characters, props, focus xs, talk, cues)."""
    characters, props, focus, people, crowd = [], [], [], [], []
    for j, c in enumerate(beat["cast"]):
        x, y = c["x"], c["y"] if c.get("y") is not None else GF
        if c["who"] == "crowd":
            n, cs, cy = c.get("n") or 12, c.get("s") or FR["CS"], max(GF, c.get("y") or GF)  # on the floor (it starts at GF), behind the cast
            rows = 1 if n <= 4 else 2 if n <= 10 else 3
            if beat.get("places"):  # standard 2: people of the cast's size, in rows, the back ones higher and smaller
                cs = c.get("s") or 1.2
                per = -(-n // rows)
                x = max(60 + 52 * cs * (per - 1), min(1860 - 52 * cs * (per - 1), x)) if 0 <= x <= FR["W"] else x
                for i in range(n):
                    r, k, h = i // per, i % per, (i * 7919 + len(sid) * 31) % 97 / 97
                    size = cs * (0.93 + 0.1 * h) * 0.94 ** r
                    characters.append({"id": f"{sid}-crowd{j}-{i}", "asset": f"{c.get('art') or 'crowd'}_{1 + (i + r + j) % 6}", "z": cy - 50 - 20 * r + h,
                                       "rig": {"transform": {"x": x + (k - (per - 1) / 2 + 0.5 * (r % 2)) * 104 * cs + (h - 0.5) * 16, "y": cy - 4 - 24 * r, "scale": round(size, 3)}},
                                       "animation": "none", "beats": []})
                    crowd.append(characters[-1])
                focus.append(x)
                continue
            for i in range(n):
                h = (i * 7919 + len(sid) * 31) % 97 / 97  # deterministic jitter
                fx = x + (i - (n - 1) / 2) * 62 * cs + (h - 0.5) * 20
                characters.append({"id": f"{sid}-crowd{j}-{i}", "asset": f"{c.get('art') or 'crowd'}_{1 + (i + j) % 6}", "z": cy + h * 14 - 50,
                                   "rig": {"transform": {"x": fx, "y": cy + h * 4, "scale": cs * (0.85 + 0.25 * h)}},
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
    things, fronts = {}, []
    for j, p in enumerate(beat["props"]):
        x, y, s = p["x"], p["y"] if p.get("y") is not None else GF, p.get("s") or 1.2
        beats, extra = act_beats(p, False, t0, t1, x, y, s)
        idle = "flicker" if p["art"] in FLICKER else "sway" if p["art"] in SWAYERS else "graze" if p["art"] in GRAZERS else None
        item = {"id": f"{sid}-p{j}-{p['art']}", "asset": p["art"], "flip": bool(p.get("flip")), "z": (GF - 90 if p["art"] in FLAT else y + 0.8 * (p["art"] in BACKS)) + j * 0.01 - 1,  # (an animal, and who rides it, pass in front of what stands there)
                "transform": {"x": x, "y": y, "scale": extra.get("scale0", s)}, "beats": [b for b in beats if start_f <= b["frame"] <= end_f],
                "animation": "none", "idle": extra.get("idle", idle), "mark": [x, y, s], **({"text": {"label": p["text"]}} if p.get("text") else {})}
        things[p.get("id") or p["art"]] = {"item": item, "id": p.get("id") or p["art"], "art": p["art"], "x": x, "y": y, "s": s}
        if "enter_frame" in extra:
            item.update(enter_frame=min(max(extra["enter_frame"], start_f), end_f), animation="pop")
        if "exit_frame" in extra:
            item["exit_frame"] = min(max(extra["exit_frame"], start_f), end_f)
        props.append(item)
        if p["art"] in FRONTS:
            fronts.append((item, {**item, "id": item["id"] + "-front", "asset": FRONTS[p["art"]], "z": item["z"] + 1.5}))
            props.append(fronts[-1][1])
        if p["art"] not in SKY_OBJECTS:
            focus.append(x)
    cued = {SS.cue(e)[0] for ln in beat["lines"] for e in ln.get("enter") or []}
    does = [st for ln in beat["lines"] for st in SS.steps(ln.get("action"))]
    for q in people + list(things.values()):  # every x the script puts each at
        q["spots"] = [q["x"]] + [float(a) for who, a in [(st.who, st.arg) for st in does] + [SS.cue(f"{w}:{m.split(':')[-1]}")[:2] for ln in beat["lines"] for w, m in (ln.get("move") or {}).items()]
                                 if who == q.get("who", q.get("id")) and re.fullmatch(r"-?\d+(\.\d+)?", a)]
    uses = {}  # the first thing done with each thing, in the order the words get to them
    for st in does:
        if st.arg in things:
            uses.setdefault(st.arg, st)
    laden = set()
    picked = {st.arg: st.who for st in does if st.verb in ("hold", "shoulder", "wear") and st.arg in things}
    for tid, t in sorted(things.items(), key=lambda kv: list(uses).index(kv[0]) if kv[0] in uses else 99):  # set down at its holder's own feet: theirs, so it is in their hand from the first, unless the words find it or pick it up
        ln, st = next(((ln, st) for ln in beat["lines"] for st in SS.steps(ln.get("action")) if st.arg == tid), (None, None))
        q = st and next((q for q in people if q["who"] == st.who), None)
        off = not 0 <= t["x"] <= FR["W"]
        near = q and tid not in cued and abs(q["x"] - t["x"]) <= 40 and t["y"] >= GF - 60 and t["art"] in HANDHELD | TWO_HANDS | LONG_TOOLS | set(GRIP) \
            and not any(abs((b.get("transform") or {}).get("rotation", 0)) > 45 for b in q["item"]["beats"]) and not LIFTED.search(ln["say"])
        t["brought"] = bool(q) and st.who not in laden and (st.verb in ("give", "drop", "throw") or st.verb == "hold" and (off or near))
        if t["brought"]:  # (one thing each: a second is picked up, or brought out, when it is needed: _perform)
            laden.add(st.who)
    for q in people:  # already lying as we come in, by a bed: in it
        if any(abs((b.get("transform") or {}).get("rotation", 0)) > 45 for b in q["item"]["beats"]) and (spot := in_bed(q, q["x"], things)):
            q["x"] = q["item"]["rig"]["transform"]["x"] = q["item"]["mark"][0] = spot["x"]
            for b in q["item"]["beats"]:
                if abs((b.get("transform") or {}).get("rotation", 0)) > 45:
                    b["transform"].update(spot)
    stands = settle(things, cued, people, picked)
    fxs = {cid: getattr(ch, "fx", None) for cid, ch in chars.items()}
    extra_props: list = []
    talk, cues = perform_lines(people, crowd, said, beat["lines"], start_f, end_f, things, extra_props, fxs, stay, vigor, calm)
    for back, front in fronts:  # the near side goes wherever the rest goes
        front.update({k: back[k] for k in ("beats", "enter_frame", "exit_frame", "animation", "transform", "rest") if k in back})
    for t in things.values():
        t["item"].get("layer", []).sort(key=lambda e: e[0])  # (stage.html and z_at read it in frame order)
    on = {t["item"]["rest"]: t["item"] for t in things.values()}
    for st in stands:  # a stand comes and goes with what stands on it
        st.update({k: on[st["id"]][k] for k in ("enter_frame", "exit_frame", "animation") if k in on[st["id"]]})
    props += stands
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
                exact = b.pop("_exact", False) or (b.get("pose") or {}).get("arm_right") in {POSES[k]["arm_right"] for k in HANDS_MEET["big"]}  # (or on each other)
                if b.get("pose") and not b.get("gait") and not exact:
                    b["pose"] = {j: round(v * amp, 1) if j in GESTURE_JOINTS else v for j, v in b["pose"].items()}
                    b.setdefault("ease", max(4, round(8 * tempo)))
    focus += [b["transform"]["x"] for p in people for b in p["item"]["beats"] if "x" in b.get("transform", {})]
    return characters, props, focus, talk, cues


def art_box(asset: str) -> tuple[float, float, float, float]:
    """(left, top, right, bottom) of a prop's art around its anchor (the point its transform places: stage.html reads
    data-anchor, else the centre of the viewBox), in art units."""
    if asset not in _VB:
        head = (ASSETS / f"props/{asset}.svg").read_text()[:400]
        vx, vy, w, h = map(float, re.search(r'viewBox="([^"]+)"', head).group(1).split())
        a = re.search(r'data-anchor="([^"]+)"', head)
        ax, ay = map(float, a.group(1).split()) if a else (vx + w / 2, vy + h / 2)
        _VB[asset] = (vx - ax, vy - ay, vx + w - ax, vy + h - ay)
    return _VB[asset]


def prop_box(asset: str) -> tuple[float, float]:
    """(width, height) of a prop's art."""
    l, t, r, b = art_box(asset)
    return r - l, b - t


def segments(said: list[dict], lines: list[dict], sf: int, ef: int, theme: str, pace: dict = PACE) -> list[tuple[int, int, int, int]]:
    """Cut points inside one scene: at its lines, and in a long line at the comma nearest the middle. Returns (first
    word, last word, start frame, end frame) per shot; shots shorter than the theme's minimum join their neighbour."""
    lo, hi = pace.get(theme, pace["gospel"])
    if not said:
        return [(0, -1, sf, ef)]
    groups = [list(range(ln["w0"], ln["w1"] + 1)) for ln in lines if ln["w1"] < len(said)]
    who = {k: (ln["by"], (ln["actors"] or [None])[0]) for ln in lines for k in range(ln["w0"], ln["w1"] + 1)}
    # a long take still breaks round a line where someone enters, leaves or travels: that line gets its own framing
    travels = lambda ln: ln.get("enter") or ln.get("exit") or ln.get("move") or any(
        st.split(":")[0] in ("walk", "run", "ride", "fly") for v in (ln.get("action") or {}).values() for st in v.split("+"))
    staged = {ln["w0"] for ln in lines if travels(ln)}
    same = lambda a, b: (theme in LONG_TAKE and not {a[0], b[0]} & staged) or who.get(a[-1]) == who.get(b[0])  # a short line by someone else gets its own shot
    def cut(g):  # a long line splits at the comma (else the "and"/"but"...) nearest its middle, until it fits
        dur = said[g[-1]]["end"] - said[g[0]]["start"]
        if dur <= hi or len(g) < 6:
            return [g]
        inner = g[2:-2]
        at = [k for k in inner if said[k]["word"].endswith((",", ";", ":"))] or [k - 1 for k in inner if norm(said[k]["word"]) in JOIN]
        t0, t1 = said[g[0]]["start"], said[g[-1]]["end"]
        at = [k for k in at if said[k]["end"] - t0 >= lo and t1 - said[k + 1]["start"] >= lo]  # both halves a real shot
        if not at:  # no comma or joining word: cut between any two words, preferring a breath near the middle
            at = [k for k in inner if said[k]["end"] - t0 >= lo and t1 - said[k + 1]["start"] >= lo]
            if not at:
                return [g]
            mid = t0 + dur / 2
            return (lambda c: cut([k for k in g if k <= c]) + cut([k for k in g if k > c]))(
                min(at, key=lambda k: abs(said[k]["end"] - mid) - 4 * (said[k + 1]["start"] - said[k]["end"])))
        c = min(at, key=lambda k: abs(said[k]["end"] - (t0 + dur / 2)))
        return cut([k for k in g if k <= c]) + cut([k for k in g if k > c])

    span = lambda g: said[g[-1]]["end"] - said[g[0]]["start"]
    out = []  # gather pieces into shots of at least `lo` seconds, closing a shot before it runs past `hi`
    for g in (h for g in groups for h in cut(g)):
        if out and same(out[-1], g) and (span(out[-1]) < lo or (span(g) < 0.8 and span(out[-1]) + span(g) <= hi)):
            out[-1] = out[-1] + g
        else:
            out.append(g)
    if len(out) > 1 and span(out[-1]) < 0.6 * lo and same(out[-2], out[-1]):  # only a real scrap joins the shot before
        out[-2:] = [out[-2] + out[-1]]
    starts = [sf] + [max(sf, F(said[g[0]]["start"]) - 3) for g in out[1:]]  # cut a beat before the words
    return [(g[0], g[-1], s0, s1) for g, s0, s1 in zip(out, starts, starts[1:] + [ef])]


ZMIN, ZMAX = 1.0, 2.3  # camera zoom range for framing people (close-ups go further); the reference fills the frame with them


def fit(group: list[tuple], fill: float, xs_extra=()) -> tuple[float, float, float]:
    """zoom and centre so the group [(x, feet y, scale)] fills `fill` of the frame height and fits its width, feet ~78% down."""
    W, H = FR["W"], FR["H"]
    xs = [g[0] for g in group] + list(xs_extra)
    smax = max([g[2] for g in group] or [1.5])
    width = max(xs) - min(xs) + 220 * smax if xs else 2400
    feet = max([g[1] for g in group] or [GF])
    top = min([g[1] - 212 * g[2] for g in group] or [feet - 212 * smax])  # the highest head (someone flying, on a rock)
    z = max(ZMIN, min(ZMAX, W * 0.85 / width, fill * H / (200 * smax), 0.88 * H / max(1.0, feet - top)))
    cy = feet - 0.28 * H / z
    if cy - H / (2 * z) > top - 25:  # that head would leave the frame: lower the framing to keep it in
        cy = top - 25 + H / (2 * z)
    return z, (max(xs) + min(xs)) / 2 if xs else 960, cy


def cam(z: float, cx: float, cy: float) -> dict:  # keep the 2400x1080 backdrop covering the frame
    W, H = FR["W"], FR["H"]
    mx, my = max(0.0, 1200 - W / (2 * z) - 0.5), max(0.0, 540 - H / (2 * z) - 0.5)
    return {"x": round(max(-mx, min(mx, cx - 960)), 1), "y": round(max(-my, min(my, cy - 540)), 1),
            "zoom": round(z, 3), "easing": "easeInOutCubic"}


def drift(z: float, cx: float, cy: float, secs: float, k: int, theme: str) -> tuple[dict, dict]:
    """The camera of a held shot: eases in, slides, eases out or slides back by turns (k), at the reference rate, at
    constant speed. A slide the backdrop has no room for becomes the next kind."""
    r = DRIFT.get(theme, 1.0) * secs
    for m in (k % 4, (k + 1) % 4, (k + 2) % 4, (k + 3) % 4):
        d = (1 if k % 2 else -1) * DRIFT_PAN * r * FR["W"] / (2 * z)
        if m in (0, 2):  # a push or pull that also slides: parallax is the motion inside the frame (a zoom alone measured
            a, b = cam(z, cx - d, cy), cam(z * (1 + DRIFT_ZOOM * r), cx + d, cy)  # 33 on the gate, a slide 39)
            c0, c1 = (a, b) if m == 0 else (b, a)
        else:
            d = abs(d) if m == 1 else -abs(d)
            c0, c1 = cam(z, cx - d, cy), cam(z, cx + d, cy)
        if c0 != c1:
            break
    return c0, {**c1, "easing": "linear"}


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
    full          otherwise: the people framed full-figure
    Held shots (close, reaction, medium, full, insert with its person) drift at the reference rate (drift()).
    pan/drift-in  no one in the shot: travel across or ease into the scenery
    Two shots in a row never have the same size on the same subject (no jump cuts)."""
    W, H = FR["W"], FR["H"]
    base, mv = ZMIN, MOVE.get(theme, 1.0)
    people = [c for c in chars if not c["asset"].startswith("crowd")]
    now = [sf]  # the frame the current shot frames people at

    def at(c, f=None) -> tuple:  # where c stands at frame f (default: the shot's middle): its mark, then any walk/move so far
        tr = (c.get("rig") or c)["transform"]
        x, y, s = c["mark"] if c.get("mark") else (tr["x"], tr["y"], tr["scale"])
        r = tilt(c, f)
        f = now[0] if f is None else f
        for b in sorted(c.get("beats", []), key=lambda b: b["frame"]):
            if b["frame"] > f:
                break
            tr = b.get("transform") or {}
            x, y = tr.get("x", x), tr.get("y", y)  # height too: flying, standing in a boat, seated
            s = s if "rig" in c else tr.get("scale", s)  # a thing grows when shouldered (a figure's scale is its size)
        if r and "rig" in c:  # lying down: frame the body where it lies (its middle, a figure as tall as the body is thick)
            return x + 0.5 * 195 * s * math.sin(math.radians(r)), y, s * 0.5
        return x, y, s

    def tilt(c, f=None) -> float:  # the figure's rotation at f when it lies down (past 45 degrees), else 0
        f, r = now[0] if f is None else f, 0
        for b in sorted(c.get("beats", []), key=lambda b: b["frame"]):
            if b["frame"] > f:
                break
            r = (b.get("transform") or {}).get("rotation", r)
        return r if abs(r) > 45 else 0
    on = lambda c, a, b: (c.get("enter_frame") or sf) < b - 8 and (c.get("exit_frame") is None or c["exit_frame"] > a + 8)

    def close(c) -> tuple[float, float, float]:  # head and shoulders: the top ~70% of the figure fills the frame
        if tilt(c) and "rig" in c:  # lying: the head and upper body, across the frame
            x, y, s = at(c)
            r, s0 = math.radians(tilt(c)), s * 2
            return max(base, min(W * 0.5 / (200 * s0), 3.0)), x + 0.35 * 195 * s0 * math.sin(r), y - 60 * s0
        x, y, s = at(c)
        z = max(base, min(CLOSE[0] * H / (200 * s), W / (150 * s), CLOSE[1]))
        return z, x, y - 205 * s + 0.44 * H / z

    leads = [at(c) for c in people]
    main = next((c for c in people), None)
    movers = people + [p for p in props if p["asset"] not in SKY_OBJECTS]  # a walking sheep is followed like a walking man
    walks = sorted(((b["frame"], b["frame"] + (b.get("ease") or 8), c, b["transform"]["x"]) for c in movers
                    for b in c.get("beats", []) if b.get("gait") and "x" in (b.get("transform") or {})
                    and b is not c.get("_off")), key=lambda w: w[0])  # (who walks out is let go: the camera stays with the scene)
    busy = lambda p, a, b: any(a <= q["frame"] < b and "transform" in q for q in p.get("beats", []))
    shots, notes, last, shown = [], [], (prev["shot"], prev["subject"]) if prev else (None, None), {}
    pace = PACE if people else {k: (max(lo, 3.0), max(hi, 6.0)) for k, (lo, hi) in PACE.items()}  # empty set: longer moves
    segs = segments(said, lines, sf, ef, theme, pace)
    if people and new_place and (not prev or prev["shot"] != "establishing") and segs[0][3] - segs[0][2] > (EST_MAX + 2) * FPS:
        w0, w1, a, b = segs[0]  # hold the wide shot ~3 s, then cut in to the people for the rest of the line
        k = next((k for k in range(w0 + 1, w1 + 1) if F(said[k]["start"]) >= a + EST_MAX * FPS), None)
        if k is not None:
            segs = [(w0, k - 1, a, F(said[k]["start"]) - 3), (k, w1, F(said[k]["start"]) - 3, b)] + list(segs[1:])
    # a spoken line shows who hears it: both of them first, then the speaker's face; the next line the other way round
    # (the face, then how it lands). One too short to cut stays on the two of them.
    by_who, two, turn, pieces = {c["id"].partition("-")[2]: c for c in chars}, {}, 0, []
    for w0, w1, a, b in segs:
        ln = next((ln for ln in lines if w1 >= w0 and ln["w0"] == w0 and ln["by"] in by_who), None)
        spk = by_who[ln["by"]] if ln else None
        hear = [by_who[ln["to"]]] if ln and ln.get("to") in by_who else \
            sorted((c for c in chars if c["asset"].startswith("crowd")), key=lambda c: abs(at(c, a)[0] - at(spk, a)[0]))[:3] if ln and ln.get("to") == "crowd" else \
            sorted((c for c in people if c is not spk and on(c, a, b) and abs(at(c, a)[0] - at(spk, a)[0]) < 800), key=lambda c: abs(at(c, a)[0] - at(spk, a)[0]))[:1] if ln else []
        hear = [c["id"] for c in hear if c is not spk and on(c, a, b)]
        if not hear:
            pieces.append((w0, w1, a, b))
            continue
        mid = [k for k in range(w0 + 1, w1 + 1) if F(said[k]["start"]) - 3 - a >= 34 and b - F(said[k]["start"]) + 3 >= 34]
        if b - a < 2.4 * FPS or not mid or theme in LONG_TAKE:
            two[len(pieces)] = hear
            pieces.append((w0, w1, a, b))
            continue
        k = min(mid, key=lambda k: abs(F(said[k]["start"]) - a - 0.46 * (b - a)))
        two[len(pieces) + turn % 2] = hear
        pieces += [(w0, k - 1, a, F(said[k]["start"]) - 3), (k, w1, F(said[k]["start"]) - 3, b)]
        turn += 1
    segs = pieces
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
        doers = [c for c in (cue[7] if cue else []) if c in people]  # who acts on this line: all of them stay in shot
        strong = len(doers) < 2 and cue and cue[2] is not None and cue[3] in STRONG and cue[4] >= 2 and s1 - cue[0] > 20
        acting = next((c for c in people for b in c["beats"] if s0 <= b["frame"] < s1 and
                       (b.get("pose") and len(b["pose"]) > 2 or b.get("expression") not in (None, "neutral"))), None)
        onstage = lambda p: on(p, s0, s1) and p["asset"] not in SETTING and (p.get("exit_frame") or 10 ** 9) >= s1 - 4 and all(0 <= at(p, g)[0] <= W and at(p, g)[1] > 160 for g in (s0, s1)) \
            and not any(b.get("gait") == "fly" and b["frame"] < s1 and b["frame"] + (b.get("ease") or 8) > s0 + 8 for b in p.get("beats", []))  # an insert can only show what is there, and stays
        thing = next((p for p in sorted(props, key=lambda p: not busy(p, s0, s1)) if p["asset"] in PROP_WORDS and p["asset"] not in SKY_OBJECTS and onstage(p)
                      and any(re.fullmatch(PROP_WORDS[p["asset"]], x) for x in wl)), None)
        if thing is not None and doers and all(abs(at(c)[0] - (thing.get("mark") or [thing["transform"]["x"]])[0]) > 700 for c in doers):
            thing = None  # the action is the story: do not cut away to a thing across the set
        if thing is None and n:  # a thing taken in hand is shown as the hand closes on it
            thing = next((p for p in props if p["asset"] not in SKY_OBJECTS | SETTING and any(s0 - 10 <= h[1] < s1 - 24 for h in p.get("held") or []) and onstage(p)), None)
        if thing is None:  # a small thing that appears on this line is shown appearing
            thing = next((p for p in props if p["asset"] not in SKY_OBJECTS and s0 - 4 <= (p.get("enter_frame") or -99) < s1 - 20 and onstage(p)
                          and prop_box(p["asset"])[1] * p["transform"]["scale"] < 140), None)
        extras = [c for c in chars if c["asset"].startswith("crowd") and on(c, s0, s1)]
        crowd_does = any(s0 - 6 <= b["frame"] < s1 and len(b.get("pose") or {}) > 1 for c in extras for b in c["beats"])
        # the crowd acts: a shot of its own, taking turns with whoever leads the line
        mob = [at(c) for c in extras] if cue and cue[6] and (cue[2] is None or crowd_does and speaker is None and last[0] != "mob") else []
        walking = max((w for w in walks if min(w[1], s1) - max(w[0], s0) >= 12 and on(w[2], s0, s1)),
                      key=lambda w: min(w[1], s1) - max(w[0], s0), default=None)  # overlapping moves: follow the longest
        frames = None
        kind, why, subj = "full", "the people in the scene", subject
        if n == 0 and new_place and (not prev or prev["shot"] != "establishing"):
            kind, why = "establishing", "new place: show where we are"
        elif walking:
            kind, why, subj = "tracking", f"{walking[2]['asset']} walks: follow the move", walking[2]
        elif speaker is not None and any(c is speaker for c in people):
            spk = speaker
            listener = min((c for c in people if c is not spk), key=lambda c: abs(at(c)[0] - at(spk)[0]), default=None)
            line = next((ln for ln in lines if ln["w0"] <= w0 <= ln["w1"]), None)
            mid_speech = line is not None and w0 > line["w0"] and not any(k.split("-", 1)[-1] == line["by"] for k in (line.get("action") or {}))
            if n in two:
                kind, why, subj = "medium", f"{spk['asset']} speaks to {', '.join(i.partition('-')[2] for i in two[n])}: both of them", spk
            elif last == ("close", spk["asset"]) and listener is not None and mid_speech:  # cut away only inside one long speech
                kind, why, subj = "reaction", f"{listener['asset']} listens to {spk['asset']}", listener
            else:
                kind, why, subj = "close", f"{spk['asset']} speaks: on the speaker", spk
        elif thing is not None and (s1 - s0) >= 1.0 * FPS and last[0] != "insert" and s0 - shown.get(thing["asset"], -10**9) > 20 * FPS:  # the same teapot once per 20 s
            kind, why, subj = "insert", f"the words name the {thing['asset']}: cut in on it", thing
        elif mob and cue[2] is not None and not (walking and walking[2] is cue[2]):
            kind, why, subj = "full", "the crowd acts: the shot is theirs", None
        elif strong and subject is not None and last[0] != "push" and not any(w[2] is subject and w[1] > s0 for w in walks):  # no push on a walker
            kind, why = "push", f"{subject['asset']} feels {cue[3]}: move in on the line"
            a = max(s0, cue[0] - 6)
            frames = [a, s1]  # in at one speed to the cut: an eased push stopped dead and held still
        elif mob:  # the crowd acts and no one named leads the line: show the crowd doing it
            kind, why, subj = "full", "the crowd acts: frame them with the people", None
        elif (acting or cue and cue[2] is not None) and subject is not None:
            subj = subject if cue and cue[2] is not None else acting
            if doers:  # a scripted action: the body must be seen
                kind, why = "medium", f"{subj['asset']} acts: on the action"
            else:  # told about them, no action: on their face (as the reference: close-ups, and a close<->full cut reads as a cut)
                kind, why = "close", f"the line is about {subj['asset']}: on their face"
        # the same subject twice: change the size. A full answers with a close-up, not a medium: on the 2026-12-10 Samaritan
        # render medium<->full cuts passed the gate's cut detector 30% of the time, close<->full 71-100% (a face fills it)
        if subj is not None and kind in ("medium", "close", "full") and last == (kind, subj["asset"]):
            kind, why = ("full" if kind != "full" else "close" if "rig" in subj else "medium"), why + " (size changed: no jump cut)"
        if kind == "full" and len(people) == 1 and last[0] == "full" and subj is not None:
            kind = "close" if "rig" in subj else "medium"
        if last[0] == "push" and kind in ("close", "reaction"):  # a push ends on the face: the next shot opens wide
            kind, why = "full", why + " (after a push: wide)"
        elif theme == "gospel" and kind in ("full", "medium") and last[0] in ("full", "medium") and subj is not None \
                and "rig" in subj and n not in two and not (kind == "medium" and doers):  # two loose shots look alike in the pale town (0.24-0.28
            kind, why = "close", why + " (after a wide: on the face)"  # on the gate's detector); zen's ink reads best wide (2026-12-10)

        face = False  # a follow on the walker's face (softened behind like a close-up)
        if kind == "establishing":
            z, cx, cy = fit(leads, 0.3, focus)
            span = (1 if (i + n) % 2 else -1) * REVEAL.get(theme, 0.0) * W / z
            c0, c1 = cam(z * (1 + 0.12 * mv), cx - span, cy), {**cam(z, cx + span, cy), "easing": "linear"}  # the reveal runs the whole shot at one speed
        elif kind == "tracking":
            f0, f1, mover, x1 = walking
            group = people + ([] if mover in people else [mover])
            start = [at(c, max(s0, f0) - 1) for c in group]
            moved = [(x1, at(c, min(s1, f1))[1], p[2]) if c is mover else p for c, p in zip(group, start)]
            z, cx, cy = fit(start + moved, 0.5)
            c0, c1 = cam(z, *fit(start, 0.5)[1:]), {**cam(z, *fit(moved, 0.5)[1:]), "easing": "linear"}  # whole shot: no still head or tail
            if last[0] == "tracking" and not (shots[-1] if shots else prev).get("focus") and "rig" in mover:  # a second follow in a row: on the walker's
                face, (zc, _, yc) = True, close(mover)  # face as they go  # (wide-to-wide follows passed the gate's cut detector 38% of the time)
                c0, c1 = cam(zc, at(mover, max(s0, f0))[0], yc), {**cam(zc, at(mover, min(s1, f1))[0], yc), "easing": "linear"}
        elif kind in ("close", "reaction"):  # the face does the work, the camera drifts
            z, cx, cy = close(subj)
            if kind == "reaction":
                z *= 0.85
            c0, c1 = drift(z, cx, cy, (s1 - s0) / FPS, i + n, theme)
        elif kind == "insert":
            s0 = min(max(s0, (subj.get("enter_frame") or 0) - 4), s0 + 18) if n else s0  # a thing that pops in on its word: cut as it appears, not to an empty frame
            l, t, r, b = art_box(subj["asset"])
            pts = [at(subj, g) for g in (s0, (s0 + s1) // 2, s1)]  # where it is in this shot (lifted, carried), all of it
            x0, x1 = min(p[0] + l * p[2] for p in pts), max(p[0] + r * p[2] for p in pts)
            y0, y1 = min(p[1] + t * p[2] for p in pts), max(p[1] + b * p[2] for p in pts)
            s = pts[1][2]
            x, y, pw, ph = (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0
            twins = [at(p)[0] for p in props if p["asset"] == subj["asset"] and on(p, s0, s1)]  # "twelve baskets": frame them all
            if len(twins) > 1:
                x, pw = (min(twins) + max(twins)) / 2 + 0.5 * (l + r) * s, max(twins) - min(twins) + pw
            z = min(max(base, min(H * 0.5 / ph, W * 0.5 / pw, 4.0)), H * 0.8 / ph, W * 0.8 / pw)  # close on the thing, all of it
            d = (1 if (i + n) % 2 else -1) * 0.01 * W * (s1 - s0) / FPS / z  # slide ~1 px a frame: a slower push on a still prop encodes as frozen frames
            d = min(abs(d), max(0, 0.5 * (W * 0.9 / (z * (1 + 0.08 * mv)) - pw))) * (1 if d > 0 else -1)  # never slides it out of the frame
            c0, c1 = cam(z, x - d, y), {**cam(z * (1 + 0.08 * mv), x + d, y), "easing": "linear"}
            shown[subj["asset"]] = s0
        elif kind == "push":
            z0, cx0, cy0 = fit([at(subject)], 0.62)
            z1, cx1, cy1 = close(subject)
            z1, x0 = max(z1, z0 * 1.15), at(subject)[0]  # a calmer genre stops part way in (mv of the way, in log zoom)
            c0, c1 = cam(z0, x0, cy0), {**cam(z0 * (z1 / z0) ** mv, x0 + (cx1 - x0) * mv, cy0 + (cy1 - cy0) * mv), "easing": "linear"}
        elif kind == "medium":
            sx, sy, ss = at(subj)
            partner = min((at(c) for c in people if c is not subj), key=lambda p: abs(p[0] - sx), default=None)
            group = [at(c) for c in doers] if len(doers) > 1 else [(sx, sy, ss)] + ([partner] if partner and abs(partner[0] - sx) < 500 else [])
            z, cx, cy = fit(group, 0.8)
            if len(group) == 1 and not tilt(subj):  # alone: knees up, a size of its own between full and close (no jump cut)
                z = max(base, min(2.8, H * 0.95 / (140 * ss)))
                cx, cy = sx, sy - 143 * ss
            c0, c1 = drift(z, cx, cy, (s1 - s0) / FPS, i + n, theme)
        elif leads or mob:  # explainer framing: people fill the frame (waist-up when they stand close)
            z, cx, cy = fit(leads + mob, SIZE["full"])
            c0, c1 = drift(z, cx, cy, (s1 - s0) / FPS, i + n, theme)
        else:  # scenery or objects only: a slow pan across them (alternating direction), else ease in
            z, cx, cy = fit([], 0.3, focus or [960])
            z = max(z, base * 1.15)
            kind, why = "pan", "no one in shot: travel across the scenery"
            span = (1 if (i + n) % 2 else -1) * 0.06 * mv * W / z
            c0, c1 = cam(z, cx - span, cy), cam(z, cx + span, cy)
            if c0 == c1:
                kind, why, c1 = "drift-in", "no one in shot, no room to pan: ease in on the scenery", cam(z * (1 + 0.12 * mv), cx, cy)
        if all(c0[k] == c1[k] for k in ("x", "y", "zoom")):  # a walk too short to follow, a fit the backdrop clamps: still never a locked frame
            c0, c1, frames = *drift(c0["zoom"], c0["x"] + 960, c0["y"] + 540, (s1 - s0) / FPS, i + n, theme), None
        sub_name = subj["asset"] if subj is not None else None
        shot = {"start_frame": s0, "shot": kind, "camera": c0, "camera_end": c1, **({"subject": sub_name} if sub_name else {}),
                **({"_subject": subj["id"]} if subj is not None else {}), **({"_mob": True} if mob else {}), **({"_with": set(two[n])} if n in two else {}),
                **({"_hold": True} if kind in ("medium", "full", "close", "reaction") and (i + n) % LOCKED.get(theme, 1) else {}),
                **({"_pull": (PULL[theme] ** min(1.0, (s1 - s0) / FPS / 3), math.copysign(1, span))} if kind == "establishing" and theme in PULL else {})}  # (for compose())
        if frames:
            shot["camera_frames"] = frames
        if face or kind in ("close", "reaction", "insert", "push", "medium"):  # the reference softens the set behind a medium too
            shot["focus"] = True  # shallow depth of field: the backdrop softens behind the subject
        if kind in ("close", "reaction", "push") and subj is not None and "rig" in subj:
            felt = next((b["expression"] for b in sorted(subj["beats"], key=lambda b: -b["frame"]) if b.get("expression") and b["frame"] <= (s0 + s1) // 2), None)
            if MOODS.get(felt) and (not cue or cue[4] >= 2):
                shot["mood"] = MOODS[felt]
        shots.append(shot)
        notes.append({"shot": kind, "why": why, "subject": sub_name, "start": round(s0 / FPS, 2), "end": round(s1 / FPS, 2),
                      "say": " ".join(w["word"] for w in said[w0:w1 + 1]) if w1 >= w0 else ""})
        last = ("mob" if mob and subj is None else kind, sub_name)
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


def lettering(beat: dict, chars: dict, said: list[dict], sid: str, s0: float, s1: float, theme: str, named: set) -> list[dict]:
    """The words on screen for a scene. Narration is voice only (explainer style: no subtitles); a name label points at
    each person the first time they act. Motion comic: sound effects and focus lines (speech stays voice only). Zen: a teaching held as a quote card; gospel: a line's verse beneath the frame. `named` carries across scenes."""
    sf, ef, out = F(s0), F(s1), []
    clip = lambda f: min(max(f, sf), ef)
    for ln in beat["lines"]:
        ws = said[ln["w0"]:ln["w1"] + 1]
        for who in ([ln["by"]] if ln["by"] != "narrator" else []) + ln["actors"]:
            if ws and who in chars and who not in named and who not in (ln.get("offscreen") or []):
                named.add(who)
                name = chars[who].name.lower()
                if re.match(r"(first|second|third|fourth|fifth|another|other|a|an|the)\b", name):  # "second robber" is no name
                    continue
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
                    out.append({"text": " ".join(w["word"] for w in ws).strip('"'), "x": FR["W"] / 2, "y": FR["H"] - 130,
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
        f0 = F(ws[0]["start"])  # speech is voice only, as everywhere (no balloons: they are subtitles)
        who = ln["by"] if ln["by"] != "narrator" else next(iter(ln["actors"] + list(ln["action"])), None)
        fv = next((x for x in (on_verb(ws, st.act) if not st.word else next((F(w["start"]) for w in ws if norm(w["word"]) == st.word), None)
                               for st in SS.steps(ln.get("action"))) if x), None) if ln["by"] == "narrator" else None
        f0 = fv or f0  # the sound lands with the action it belongs to
        if ln.get("sfx"):
            out.append({"text": ln["sfx"], "x": 0, "y": 0, "enter_frame": clip(f0), "exit_frame": clip(f0 + 42), "style": "sfx",
                        "animation": "none", **({"speaker": f"{sid}-{who}"} if who and who != "crowd" else {})})
        if ln.get("focus"):
            out.append({"text": "", "x": 0, "y": 0, "enter_frame": clip(f0), "exit_frame": clip(min(F(ws[-1]["end"]), f0 + 50)),
                        "style": "focus", "animation": "none"})
    return [t for t in out if t["exit_frame"] > t["enter_frame"]]


NUM = {w: i for i, w in enumerate("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen "
                                   "sixteen seventeen eighteen nineteen twenty".split())} | {"thirty": 30, "forty": 40, "fifty": 50,
       "sixty": 60, "seventy": 70, "eighty": 80, "ninety": 90, "a": 1}
MULT = {"hundred": 100, "thousand": 1000, "million": 1_000_000, "billion": 1_000_000_000}
YEAR_RX = re.compile(r"\b(?:in|by|of|around|until|since|from)\s+(\d{1,4}\s?(?:AD|BC|BCE|CE)|(?:1[0-9]{3}|20[0-9]{2})(?!,\d))\b|"
                     r"\b(?:in|around|until|since)\s+(?:the year\s+)?(\d{3,4})(?![\d]|,\d)(?!\s+(?:men|people|years|miles|metres|feet))\b|"
                     r"\b((?:1[5-9]|20)[0-9]{2})(?![\d]|,\d)(?!\s+(?:men|people|years|miles|metres|feet|of))\b|"
                     r"\b((?:1[5-9]|20)[0-9]0s)\b", re.I)  # a decade: "the early 1970s"
TV_RX = re.compile(r"\bon (?:the )?(?:television|tv|news)\b|\bnews (?:report|broadcast|channels?)\b", re.I)
NOT_NOUN = JOIN | {"the", "of", "and", "more", "was", "were", "had", "have", "has", "are", "is", "did", "for", "from", "with", "into"}
GRAPHIC_GAP = 6 * FPS  # at most one explainer graphic every 6 s: it punctuates, it does not wallpaper


def adapt_year(raw: str, nxt: str) -> bool:  # 1500-2099 with no unit after it is a year, not a count
    return bool(re.fullmatch(r"(1[5-9]|20)[0-9]{2}", raw)) and nxt not in ("men", "people", "years", "miles", "metres", "feet", "of")


def count_in(ws: list[dict]) -> tuple[int, int, str] | None:
    """(index of the number's first word, value, what is counted) for a big number in the words: "five thousand men",
    "5,000 people", "a hundred and twenty sheep" (100 and up; smaller numbers read fine as speech)."""
    plain = [norm(w["word"]) for w in ws]
    for k, t in enumerate(plain):
        raw = ws[k]["word"].strip(".,;:!?")
        if re.fullmatch(r"\d{1,3}(,\d{3})+|\d{3,}", raw) and not adapt_year(raw, plain[k + 1] if k + 1 < len(plain) else ""):
            val, j = int(raw.replace(",", "")), k + 1
        elif t in NUM and t != "a" or t == "a" and k + 1 < len(plain) and plain[k + 1] in MULT:
            val, cur, j = 0, 0, k
            while j < len(plain):
                w = plain[j]
                if w in NUM and not (w == "a" and j > k):
                    cur += NUM[w]
                elif w in MULT:
                    cur = max(cur, 1) * MULT[w]
                    if MULT[w] >= 1000:
                        val, cur = val + cur, 0
                elif not (w == "and" and j + 1 < len(plain) and plain[j + 1] in NUM):
                    break
                j += 1
            val += cur
        else:
            continue
        if val >= 100:
            nxt = plain[j] if j < len(plain) else ""
            what = nxt if len(nxt) > 2 and nxt not in NUM and nxt not in MULT and not nxt.endswith("ed") and nxt not in NOT_NOUN else ""
            return k, val, what
    return None


FULL_CARDS = {"headline", "carve", "many", "list", "route"}  # devices that take the whole frame
HOLD = {"whistle": (54, 70), "sing": (70, 150), "stamp": (26, 80), "think": (50, 900), "headline": (66, 100), "carve": (66, 96), "many": (60, 100), "list": (60, 900), "route": (80, 160)}  # frames: least, most


def device(kind: str, parts: list[str], word: str, ws: list[dict], sid: str, sf: int, ef: int, events: list[int] = ()) -> dict:
    """One explainer device (stage.html buildDevice) on its word, held to the end of the line within its limits. A card
    that takes the whole frame waits for what is just happening (events: an act landing, someone arriving or leaving),
    and goes before the next thing does."""
    at = lambda q: next((F(w["start"]) for w in ws if norm(w["word"]) == q), None) if q else None
    first, end = F(ws[0]["start"]), F(ws[-1]["end"])
    a, marks = at(word), None
    if kind == "list":  # each thing comes down on the word that names it: its ~word, else a word of its label, else spread out
        marks, clean = [], []
        for i, q in enumerate(parts):
            body, _, cue = q.partition("~")
            label = body.partition("=")[2]
            f = at(cue) or next((g for g in map(at, map(norm, label.split())) if g), None) or first + round((end - first) * i / len(parts))
            marks.append(max(f, marks[-1] + 8) if marks else f)
            clean.append(body)
        parts, a = clean, marks[0] - 5
    a = min(max(a if a is not None else first, sf), ef - 1) - (3 if kind == "stamp" and a else 0)
    least, most = HOLD[kind]
    b = min(ef, max(a + least, min(end + 5, a + most), (marks or [0])[-1] + 34))
    if kind in FULL_CARDS:
        for g in sorted(g for g in events if first - 12 <= g <= end + 8):
            if kind != "list" and a - 22 < g < a + 14 and end - (g + 24) >= 24:  # it would come down on an action: let that be seen first
                a = g + 24
            elif g >= a + 36 and g < b:  # gone before the next one
                b = g - 6
                break
    if kind not in ("whistle", "list", "stamp") and b > end + 12:  # named late in its line: come in early enough to be read, not over the next line
        a, b = max(sf, min(a, max(first, end + 8 - least))), min(b, max(end + 8, min(a, max(first, end + 8 - least)) + least))
    if b - a < least:
        a = max(sf, b - least)
    return {"text": "/".join(parts), "x": 0, "y": 0, "enter_frame": a, "exit_frame": b, "style": "graphic", "graphic": kind, "animation": "none",
            **({"marks": marks} if marks else {}), **({"speaker": f"{sid}-{parts[0]}"} if kind in ("think", "whistle", "sing") else {})}


def happenings(sid: str, chars: list, props: list, sf: int) -> list[int]:
    """The frames at which something can be seen to happen in a scene: an act landing, someone or something coming on, someone leaving."""
    return sorted({f + 8 for i, _, _, f in ACTED if i.startswith(f"{sid}-")} | {f + 8 for i, f in CROWD_ACTS if i.startswith(f"{sid}-")}
                  | {it["enter_frame"] + (26 if "_in" in it else 6) for it in chars + props if (it.get("enter_frame") or 0) > sf + 4 and not re.search(r"-crowd\d+-[1-9]", it["id"])}
                  | {it["_off"]["frame"] + 12 for it in chars if "_off" in it})


def graphics(beat: dict, said: list[dict], sf: int, ef: int, last: dict, sid: str, events: list[int] = ()) -> list[dict]:
    """Explainer graphics for a scene: a tagged line's (year / map / count / tv), else what the narration says: a
    year ("in 1963", "30 AD"), a big number ("five thousand men"), the news ("on the television"). Each lands on its
    words and holds at least 3.5 s; `last` (frame of the last one) carries across scenes."""
    out = []
    for ln in beat["lines"]:
        ws = said[ln["w0"]:ln["w1"] + 1]
        if not ws or ln.get("teaching"):  # a teaching already holds the top of the frame as a quote card
            continue
        text = " ".join(w["word"] for w in ws)
        kind = word = None
        simple = []
        for k, parts, cue in SS.graphics(ln.get("graphic")):  # the script's own: always shown
            if k in HOLD:
                out.append(device(k, parts, cue, ws, sid, sf, ef, events))
                last["f"] = out[-1]["enter_frame"]
                prev = out[-2] if len(out) > 1 and out[-2].get("graphic") in FULL_CARDS else None
                if prev and prev["exit_frame"] > out[-1]["enter_frame"] >= prev["enter_frame"] + 30:  # two in one line: the second takes over on its word
                    prev["exit_frame"] = out[-1]["enter_frame"]
            else:
                simple.append((k, parts[0], cue))
        for k, what, cue in simple[1:]:  # a second one (a map and a number): each has its own corner
            at = next((F(w["start"]) for w in ws if norm(w["word"]) == cue), F(ws[0]["start"]) + 6)
            out.append({"text": what, "x": 0, "y": 0, "enter_frame": at, "exit_frame": min(ef, max(at + 60, F(ws[-1]["end"] + 0.5))), "style": "graphic", "graphic": k, "animation": "none"})
        if simple:
            kind, word, cue = simple[0]
            at = next((F(w["start"]) for w in ws if norm(w["word"]) == cue), None) if cue else F(ws[0]["start"]) + 6
            last["f"] = -10 ** 9
        elif ln.get("graphic") or beat.get("places"):  # standard 2: only what the script asks for
            continue
        elif (m := YEAR_RX.search(text)):
            g = next(i for i in (1, 2, 3, 4) if m.group(i))
            kind, word = "year", m.group(g)
            at = F(ws[min(len(ws) - 1, len(text[:m.start(g)].split()))]["start"]) - 4
        elif (c := count_in(ws)):
            k, val, what = c
            kind, word, at = "count", f"{val} {what}".strip(), F(ws[k]["start"]) - 4
        elif TV_RX.search(text):
            kind, word, at = "tv", "NEWS", F(ws[0]["start"])
        if kind is None or at - last["f"] < GRAPHIC_GAP or (kind, word) in last.setdefault("seen", set()):
            continue  # spaced out, and the same fact is never shown twice in a video
        a = min(max(at, sf), ef - 1)
        b = min(max(a + int(3.5 * FPS), F(ws[-1]["end"] + 0.6)), ef)
        if kind == "tv":
            b = min(F(ws[-1]["end"] + 0.4), ef)  # the TV frame is the whole line, then back to the story
        if b - a > 20:
            out.append({"text": word, "x": 0, "y": 0, "enter_frame": a, "exit_frame": b, "style": "graphic", "graphic": kind, "animation": "none"})
            last["f"] = a
            last["seen"].add((kind, word))
    return out


CLOSING = {"gospel": "Which person in this story are you most like?", "zen": "What would you have done in their place?",
           "lore": "Who wins the rematch?"}  # every video ends on a question to the viewer (unless the script asks its own)
SUBSCRIBE_AT = 40  # seconds: the subscribe nudge comes at the first scene change after the hook
END_CARD = 10  # seconds of end screen (room for YouTube's end-screen links)


def engagement(beat: dict, said: list[dict], sf: int, ef: int, last: dict, final: bool, theme: str) -> list[dict]:
    """Prompts to the viewer: the script's questions (`prompt` ask: a comment card; pause: the frame dims to think),
    a subscribe nudge after the hook, and in the last scene a closing question and the end screen."""
    out = []
    card = lambda kind, text, a, secs: out.append({"text": text, "x": 0, "y": 0, "enter_frame": a, "exit_frame": min(ef, a + int(secs * FPS)),
                                                  "style": "graphic", "graphic": kind, "animation": "none"})
    a = sf + 20 if abs(sf + 20 - last["f"]) >= 5 * FPS else last["f"] + 5 * FPS  # never on top of another graphic
    if not last.get("sub") and sf >= SUBSCRIBE_AT * FPS and a + 5 * FPS <= ef:
        card("subscribe", "SUBSCRIBE", a, 4.5)
        last["sub"] = True
    for ln in beat["lines"]:
        ws = said[ln["w0"]:ln["w1"] + 1]
        if ws and ln.get("prompt"):
            kind, _, text = ln["prompt"].partition(":")
            secs = 6.0 if kind == "ask" else 4.5 + ln.get("pause", 0)
            a = max(sf, min(F(ws[-1]["end"]) - (10 if kind == "ask" else 0), ef - int(secs * FPS)))
            card(kind, text, a, secs)
            last["f"], last["asked"] = a, kind == "ask"
    if final:
        end = max(sf, ef - END_CARD * FPS)
        if not (last.get("asked") and last["f"] >= end - 20 * FPS):
            card("ask", CLOSING[theme], max(sf, end - 8 * FPS), 8)
        card("end", "Thanks for watching", end, END_CARD)
    return [t for t in out if t["exit_frame"] - t["enter_frame"] > FPS]


def build(video: str, timing: dict | None = None, words: list[dict] | None = None) -> tuple[dict, list[dict]]:
    """(manifest, storyboard): the storyboard is one reviewable line of intent per shot. timing/words default to the
    video's beats.json/timestamps.json (tests pass synthetic ones)."""
    vdir = SS.video_dir(video, ROOT)
    ACTED.clear()
    AIMS.clear()
    CROWD_ACTS.clear()
    LANDED.clear()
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
    rig(theme)
    scenes, notes = [], []
    named = set()  # who has had a name label
    last_graphic, last_cut = {"f": -GRAPHIC_GAP}, {}
    for i, (beat, t) in enumerate(zip(flat, spoken)):
        ci, bi = beat["chapter"], beat["beat"]
        s0 = starts[i]
        s1 = starts[i + 1] if i + 1 < len(flat) else timing["duration"] + (END_CARD - 2 if beat.get("places") else 0)  # standard 2: the end card comes after the last word
        sf, ef = F(s0), F(s1)
        sid = f"c{ci + 1:02d}b{bi + 1:02d}"
        heard = [w for w in words if t["start"] - 0.3 <= w["start"] < t["end"] + 0.3]
        said = align(beat["say"], heard, t["start"], t["end"])
        stay = set()  # same place as the last scene: whoever was still there at its end does not walk on again
        if i and beat["place"] == flat[i - 1]["place"]:
            gone = {SS.cue(e)[0] for ln in flat[i - 1]["lines"] for e in ln.get("exit") or []}
            stay = {c["who"] for c in flat[i - 1]["cast"]} - gone
            stay -= {c["who"] for c in beat["cast"] if not 0 <= c.get("x", 960) <= 1920}  # marked offscreen: walks on again
        chars, props, focus, talk, cues = build_cast(beat, script.characters, t["start"], s1, sf, ef, said, sid, stay, ACT[theme], CALM.get(theme, 1.0))
        if not beat.get("places"):  # standard 2 sets are drawn whole, and their props are the story's own
            props += dress(beat, theme, chars, props, sid)
        new_place = i == 0 or bi == 0 or beat["place"] != flat[i - 1]["place"] or beat["sky"] != flat[i - 1]["sky"]  # new light: re-establish
        shots, shot_notes = plan_coverage(chars, props, focus, said, beat["lines"], talk, cues, new_place,
                                          notes[-1] if notes else None, i, sf, ef, theme)
        texts = lettering(beat, script.characters, said, sid, s0, s1, theme, named) + graphics(beat, said, sf, ef, last_graphic, sid, happenings(sid, chars, props, sf))
        texts += engagement(beat, said, sf, ef, last_graphic, i == len(flat) - 1, theme)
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
            for lb in texts:  # a name label waits for the card to go: never over the title
                if lb["style"] == "label" and lb["enter_frame"] < card_end + 6:
                    lb["enter_frame"] = min(card_end + 6, ef - 1)
                    lb["exit_frame"] = min(lb["enter_frame"] + 3 * FPS, ef)
            texts.insert(0, {"text": title, "x": FR["W"] / 2, "y": FR["title_y"] + 140, "enter_frame": sf, "exit_frame": card_end, "style": "title",
                             "animation": ("slam" if theme == "lore" else "fade") if sf else "none", "card": True})
            if sub:
                texts.insert(1, {"text": sub, "x": FR["W"] / 2, "y": FR["title_y"] + 240, "enter_frame": sf, "exit_frame": card_end,
                                 "style": "subtitle", "animation": "fade" if sf else "none"})
            for t in texts:  # a device waits for the chapter card too
                if t.get("graphic") in HOLD and t["enter_frame"] < card_end + 2:
                    t.update(enter_frame=min(card_end + 2, ef - 1), exit_frame=min(ef, max(t["exit_frame"], card_end + 2 + HOLD[t["graphic"]][0])))
        cards = [(t["enter_frame"], t["exit_frame"]) for t in texts if t.get("graphic") in FULL_CARDS]
        for lb in texts:  # nothing else is lettered over a full card: names and dates wait for it to go
            if lb["style"] in ("label", "ref", "quote", "sfx") or lb.get("graphic") in ("year", "map", "count", "stamp", "think", "subscribe"):
                for a_, b_ in sorted(cards):
                    if lb["enter_frame"] < b_ and (lb["exit_frame"] or ef) > a_:
                        if a_ - lb["enter_frame"] >= 40:
                            lb["exit_frame"] = a_
                        else:
                            lb["exit_frame"] = min(ef, b_ + 2 + max(40, (lb["exit_frame"] or ef) - lb["enter_frame"]))
                            lb["enter_frame"] = min(b_ + 2, ef - 1)
        texts = [t for t in texts if t["exit_frame"] is None or t["exit_frame"] - t["enter_frame"] > 12]
        said_names = sorted((lb for lb in texts if lb["style"] == "label"), key=lambda lb: lb["enter_frame"])
        for a_, b_ in zip(said_names, said_names[1:]):  # one name at a time
            if b_["enter_frame"] < a_["exit_frame"]:
                a_["exit_frame"] = max(a_["enter_frame"] + 45, min(a_["exit_frame"], b_["enter_frame"]))
                b_["enter_frame"] = min(max(b_["enter_frame"], a_["exit_frame"] + 2), ef - 1)
                b_["exit_frame"] = min(b_["enter_frame"] + 2 * FPS, ef)
        cuts = cutaways(beat, said, shots, shot_notes, chars, props, sid, sf, ef, theme, i, texts, last_cut)
        trans = "dip" if bi == 0 and ci > 0 else "fade" if bi and theme in SOFT else "cut"
        for k, note in enumerate(shot_notes):
            note.update(id=sid if k == 0 else f"{sid}.{k + 1}", place=f"{beat['place']}/{beat['sky']}",
                        cast=[c["asset"] for c in chars if not c["asset"].startswith("crowd")], props=[p["asset"] for p in props],
                        transition=trans if k == 0 else "cut")
        notes += shot_notes
        lines = must_show(beat["lines"], said, sid, chars, props, beat["props"])
        compose(shots, lines, chars, props, sf, ef)
        holders = {h[0] for p in props for h in p.get("held") or [] if h[4]}
        for c in chars:
            if c["id"] in holders:  # the staff or blade drawn in the hand is left out: one thing in hand
                c["bare"] = True
        come_into_frame(shots, chars, props, sf, ef)
        for sh, note in zip(shots, shot_notes):
            note["shot"] = sh["shot"]
        inset_sides(texts, shots, chars, sf, ef)
        scenes.append({"id": sid, "start_frame": sf, "end_frame": ef, "background": setting(beat["place"], theme, beat.get("era")), "sky": beat["sky"],
                       "fx": [x for x in beat["fx"] if not (beat["place"] in INDOOR and x in ("mist", "fog", "rain", "snow"))], "transition": trans, "shot": shots[0]["shot"],
                       "camera": shots[0]["camera"], "camera_end": shots[0]["camera_end"],
                       **({"camera_frames": shots[0]["camera_frames"]} if "camera_frames" in shots[0] else {}),
                       **({"shots": shots} if len(shots) > 1 or shots[0].get("focus") or "cutaway" in shots[0] else {}), "characters": chars,
                       "props": props, "text": texts, "lines": lines, **({"cutaways": cuts} if cuts else {})})
    return {"title": script.title, "theme": theme, "fps": FPS, "width": FR["W"], "height": FR["H"], "scenes": scenes}, notes


# How big a figure stands in the frame: its height (hair to feet) in frame heights, by kind of shot
FACE_ACTS = {"nod", "shake", "look", "listen", "laugh", "weep", "scream", "stand", "appear", "vanish"}  # read on the face: a close-up may hold them
SIZE = {"close": 1.32, "reaction": 1.2, "push": 1.32, "medium": 1.08, "full": 0.88, "tracking": 0.64, "establishing": 0.42}
MIN_SIZE = 0.46  # nobody a line is about stands smaller than this, outside an establishing shot
TALL, HALF = 212, 54  # a figure's height with its hair and half its width at the shoulders, at scale 1


def compose(shots: list[dict], lines: list[dict], chars: list[dict], props: list[dict], sf: int, ef: int) -> None:
    """Frame every shot by cost. The planner says what a shot is on and how it moves; this tries sizes and placements
    and keeps the cheapest: who the shot is on wholly in the frame and the right size, nobody else sliced by its edge,
    heads clear of the top, feet low, the group balanced, and a real change of picture from the shot before. A line whose
    speaker, actors or props (qa.unseen) still miss half of it gets them added to its shots, which are framed again."""
    from qa import SEEN, camera_at, framed  # noqa: E402 (engine/ is on the path whenever adapt runs)
    W, H = FR["W"], FR["H"]
    items = {it["id"]: it for it in chars + props}
    folk = [c for c in chars]
    end = lambda k: shots[k + 1]["start_frame"] if k + 1 < len(shots) else ef
    paths: dict = {}

    def here(it, f) -> bool:
        return (it.get("enter_frame") or sf) <= f < (it.get("exit_frame") or 10 ** 9)

    def place(it, f) -> tuple[float, float, float, float]:  # x, y, scale, rotation at f, part way through any move
        if it["id"] not in paths:
            paths[it["id"]] = sorted((b for b in it.get("beats", []) if b.get("transform")), key=lambda b: b["frame"])
        tr = (it["rig"] if "rig" in it else it)["transform"]
        v = {"x": tr["x"], "y": tr["y"], "scale": tr.get("scale", 1), "rotation": tr.get("rotation", 0)}
        for b in paths[it["id"]]:
            if b["frame"] > f:
                break
            t = min(1.0, (f - b["frame"]) / (b.get("ease") or 8))
            for q, x in b["transform"].items():
                if q in v:
                    v[q] += (x - v[q]) * t
        return v["x"], v["y"], v["scale"], v["rotation"]

    def coming(it, f) -> bool:  # on their way in
        return bool(it.get("_in")) and it["_in"]["frame"] <= f < it["_in"]["frame"] + it["_in"]["ease"]

    def box(it, f, tight=False) -> tuple[float, float, float, float]:  # left, top, right, bottom; tight: head and chest
        x, y, s, r = place(it, f)
        if "rig" not in it:
            l, t, rt, b = art_box(it["asset"])
            return x + l * s, y + t * s, x + rt * s, y + b * s
        if coming(it, f):  # the camera waits where they are going
            x = it["_in"]["transform"]["x"]
        elif it.get("_off") and f > it["_off"]["frame"]:  # walking out: it stays where they were
            x = place(it, it["_off"]["frame"])[0]
        if abs(r) > 45:  # lying: the body runs to the head
            reach = 195 * s * math.sin(math.radians(r))
            return min(x, x + reach) - 20 * s, y - 70 * s, max(x, x + reach) + 20 * s, y + 10 * s
        return x - HALF * s, y - TALL * s, x + HALF * s, y - ((HEAD_Y - HEAD_R) * s if tight else 0)

    # what is done in this scene, by whom, to whom: no cut falls between the start of it and its landing, and the shot it
    # lands in is loose enough to show the body and holds both of them
    acts = sorted([(f, i, act, AIMS.get((i, f))) for i, act, _, f in ACTED if i in items] + [(f, i, "crowd", None) for i, f in CROWD_ACTS if i in items], key=lambda q: q[0])
    for k in range(1, len(shots)):
        c = shots[k]["start_frame"]
        for f, i, act, _ in acts:
            if act.partition(":")[0] in FACE_ACTS or not f - 3 < c < f + 18 or shots[k]["shot"] == "cutaway" or shots[k - 1]["shot"] == "cutaway":
                continue
            for to in sorted((f - 5, f + 20), key=lambda to: abs(to - c)):
                if to - shots[k - 1]["start_frame"] >= 26 and end(k) - to >= 26:
                    shots[k]["start_frame"] = c = to
                    break
    for f, i, act, aim in acts:
        k = max([k for k, sh in enumerate(shots) if sh["start_frame"] <= f + 9] or [0])
        sh, verb = shots[k], act.partition(":")[0]
        if sh["shot"] in ("cutaway", "establishing"):
            continue
        if verb in FACE_ACTS and sh["shot"] not in ("insert", "pan", "drift-in"):
            sh.setdefault("_with", set()).add(i)
            continue
        if sh["shot"] == "insert" and verb in ("hold", "give", "drop", "throw", "wear") and end(k) - sh["start_frame"] <= 54 and k and shots[k - 1]["shot"] not in ("insert", "cutaway"):
            continue  # the thing itself, as the hand takes it (the shot before shows whose hand)
        if sh["shot"] not in ("medium", "full", "tracking"):
            sh.update(shot="medium", focus=True, _subject=i, subject=items[i]["asset"])
            sh.pop("mood", None)
            sh.pop("camera_frames", None)
        sh.setdefault("_with", set()).update({i} | ({aim} if aim in items else set()))
        if act == "crowd":
            sh["_mob"] = True

    def solve(k: int, extra: set) -> None:
        sh = shots[k]
        kind, a, b = sh["shot"], sh["start_frame"], end(k)
        if kind not in SIZE:
            return
        subj, with_ = items.get(sh.get("_subject")), sh.get("_with") or set()
        if extra and kind in ("close", "reaction", "push", "medium"):
            kind = "full"
        if with_ - {sh.get("_subject")} and kind in ("close", "reaction", "push"):
            kind = "medium"
        tight = kind in ("close", "reaction", "push")
        if extra:  # someone a line is about, or an act, the pull-back kept out of frame too long: the plain reveal
            sh.pop("_pull", None)
        pull = sh.get("_pull") if kind == "establishing" else None
        f0, f1 = a + 2, max(a + 3, b - 3)
        fs = (f0, (f0 + f1) // 2, f1)
        there = [c for c in folk if any(here(c, f) and -60 < place(c, f)[0] < W + 60 for f in fs)]
        heard = {i for ln in lines if min(ln["end_frame"], b) - max(ln["start_frame"], a) >= 12 for i in ln["show"] if i in items}
        if tight and subj is not None:
            must = [subj]
        elif kind == "establishing":
            must = there or [items[i] for i in heard]
        else:
            ids = heard | extra | with_ | ({subj["id"]} if subj is not None else set()) | {c["id"] for c in there if sh.get("_mob") and c["asset"].startswith("crowd")}
            must = [it for it in items.values() if it["id"] in ids and any(here(it, f) for f in fs)] or there
        if kind == "establishing":  # the place: who is there and the things that make it
            must = there + [p for p in props if here(p, fs[1]) and p["asset"] not in SKY_OBJECTS and 0 < place(p, fs[1])[0] < W
                            and p["asset"] not in SETTING] or must
        if subj is not None and kind not in ("establishing", "close", "reaction", "push"):
            mid = lambda it: 0.5 * (box(it, fs[1])[0] + box(it, fs[1])[2])
            tall_ = TALL * max([place(it, fs[1])[2] for it in must if "rig" in it], default=1.5)
            spare = [it for it in must if it is not subj and it["id"] not in with_ | extra]
            while spare and max(box(it, fs[1])[2] for it in must) - min(box(it, fs[1])[0] for it in must) > 0.93 * W * tall_ / (MIN_SIZE * H):
                spare.remove(far := max(spare, key=lambda it: abs(mid(it) - mid(subj))))  # too far apart for one shot: the rest get theirs
                must.remove(far)
        empty = lambda f: not any(here(it, f) and not coming(it, f) for it in must)
        if must and kind != "establishing" and empty(f0) and empty(min(f0 + 16, f1)):  # nobody there yet: wait for them with someone who is
            also = [c for c in there if c not in must and here(c, f0) and not coming(c, f0)]
            if also:
                must.append(min(also, key=lambda c: abs(place(c, f0)[0] - box(must[0], f1)[0])))
                if tight:
                    kind, tight = "medium", False
                    sh.pop("mood", None)
                    sh.pop("camera_frames", None)
        people = [it for it in must if "rig" in it]
        if not must:
            return
        boxes = [[box(it, f if here(it, f) else next(g for g in (*fs[::-1], *fs) if here(it, g) or g == fs[0]), tight) for it in must] for f in fs]
        others = [[box(c, f) for c in there if c not in must and here(c, f)] for f in fs]
        span = [(min(q[0] for q in bx), min(q[1] for q in bx), max(q[2] for q in bx), max(q[3] for q in bx)) for bx in boxes]
        tall = max([TALL * place(c, f0)[2] * (0.5 if abs(place(c, f0)[3]) > 45 else 1) for c in people], default=0) or max(q[3] - q[1] for q in boxes[0]) / 0.55
        wide = max(q[2] - q[0] for q in span)
        high = max(q[3] - q[1] for q in span)
        old0, old1 = sh["camera"], sh["camera_end"]
        ratio = old1["zoom"] / old0["zoom"]
        # how the camera travels: with whoever it is on as they move, and the planner's drift on top
        along = [0.5 * (q[0] + q[2]) for q in span]
        cap = max(60.0, abs(old1["x"] - old0["x"])) if kind == "establishing" else 60.0  # a reveal keeps its travel
        slide = max(-cap, min(cap, (old1["x"] - old0["x"]) if kind != "tracking" and not extra else 0)) or 24.0
        size_ = SIZE[kind] * (CLOSE[0] / 1.45 if tight else 1)  # a small-headed rig (gospel) comes closer for a face
        goal = size_ * H / tall
        z0s = SIZE["medium"] * 0.86 * H / tall
        if kind == "push":
            ratio = max(1.15, min(1.6, goal / z0s))
        ratio = max(0.6, min(1.7, ratio))
        pe = next((shots[j]["camera_end"] for j in (k - 1,) if j >= 0 and shots[j]["shot"] not in ("insert", "cutaway")), None)
        best = None
        room = min(goal, 0.93 * W / wide, 4.2)  # all of the group across
        if not tight:
            room = min(room, 0.97 * H / high)
        for m in (1.0, 0.9, 0.8, 1.12, 0.7, 1.25, 0.6, 0.5):
            zm = max(ZMIN, room * m)
            za, zb = (zm / math.sqrt(ratio), zm * math.sqrt(ratio))
            za, zb = max(ZMIN, za), max(ZMIN, zb)
            for u in (0, -0.07, 0.07, -0.14, 0.14, -0.21, 0.21):
                cs = []
                for z, j, half in ((za, 0, -0.5), (zb, 2, 0.5)):
                    cx = along[j] + half * slide + u * W / z
                    top, foot = min(q[1] for q in span), max(q[3] for q in span)
                    cy = foot - 0.38 * H / z if (foot - top) * z < 0.86 * H and not tight else top + 0.43 * H / z  # feet low in the frame, or the head just under its top
                    cs.append(cam(z, cx, cy))
                if pull:  # opens on a detail of the place at its edge: only the middle and the end have to hold the people
                    cs[0] = cam(cs[1]["zoom"] * pull[0], 960 - 700 * pull[1], cs[1]["y"] + 540)
                cost = 0.0
                for j, f in enumerate(fs):
                    if pull and not j:
                        continue
                    t = j / 2
                    z, x, y = (cs[0][q] + (cs[1][q] - cs[0][q]) * t for q in ("zoom", "x", "y"))
                    sx, sy = (lambda v: W / 2 + z * (v - 960 - x)), (lambda v: H / 2 + z * (v - 540 - y))
                    for q in boxes[j]:
                        l, r = sx(q[0]), sx(q[2])
                        cost += 60 * (1 - max(0.0, min(r, 0.985 * W) - max(l, 0.015 * W)) / max(1.0, r - l)) + 45 * max(0.0, 0.035 * H - sy(q[1])) / H
                        cost += (12 if kind in ("full", "tracking", "establishing") else 4) * max(0.0, sy(q[3]) - H) / H
                    for q in others[j]:
                        l, r = sx(q[0]), sx(q[2])
                        v = max(0.0, min(r, W) - max(l, 0.0)) / max(1.0, r - l)
                        cost += 22 * v * (1 - v) * (0.7 if tight else 1)  # sliced by the edge of the frame
                        if v > 0.25:  # or their head cut off by its top (a child is in shot, the grown-up beside them is not)
                            cost += 14 * min(1.0, max(0.0, -sy(q[1])) / (0.12 * H)) * v
                    size = tall * z / H
                    cost += 6 * math.log(size / size_) ** 2 + (30 * math.log(MIN_SIZE / size) ** 2 if size < MIN_SIZE and kind != "establishing" else 0)
                    cost += 9 * ((0.5 * (sx(span[j][0]) + sx(span[j][2])) - W / 2) / W) ** 2 * 4
                if pe is not None:  # the cut must change the picture, in size or in place, or it is a jump cut. It outweighs a
                    # bystander sliced by the edge (22) and the size wishes, never someone the shot must hold (60): at 7, 9% of
                    # in-scene cuts kept the framing (2026-12-16 renders); at 30, 1-2%
                    change = abs(math.log(cs[0]["zoom"] / pe["zoom"])) / math.log(1.55) + abs(cs[0]["x"] - pe["x"]) * cs[0]["zoom"] / (0.35 * W)
                    cost += 30 * max(0.0, 1 - change)
                if best is None or cost < best[0] - 1e-9:
                    best = (cost, cs)
        c0, c1 = best[1]
        if all(abs(c0[q] - c1[q]) < (0.004 if q == "zoom" else 4) for q in ("x", "y", "zoom")):  # clamped still: never a locked frame
            c0 = cam(c0["zoom"] * 1.05, c0["x"] + 960, c0["y"] + 540)
        if sh.get("_hold") and kind in ("medium", "full", "close", "reaction"):
            c0 = c1
        sh.update(shot=kind, camera=c0, camera_end={**c1, "easing": "linear"})
        if kind == "full":
            sh["focus"] = False
        if extra:
            sh.pop("camera_frames", None)

    need: dict[int, set] = {}
    for turn in range(3):
        for k in range(len(shots)):
            if turn == 0 or k in need or k - 1 in need:
                solve(k, need.get(k, set()))
        scene = {"start_frame": sf, "end_frame": ef, "shots": shots}
        more = False
        for ln in lines:
            for i in ln["show"]:
                if i not in items:
                    continue
                r = [(f, framed(items[i], f, scene, W, H)) for f in range(ln["start_frame"], max(ln["start_frame"] + 1, ln["end_frame"]), 8)
                     if camera_at(scene, f)[1] not in ("reaction", "cutaway", "insert")]
                seen = [x for x in r if x[1] != "gone"] or r
                if seen and sum(x == "in" for _, x in seen) < SEEN * len(seen):
                    for f, x in seen:
                        k = max(k for k, sh in enumerate(shots) if sh["start_frame"] <= f or k == 0)
                        if x != "in" and i not in need.get(k, set()) and shots[k]["shot"] in SIZE:
                            need.setdefault(k, set()).add(i)
                            more = True
        for f, i, act, aim in acts:  # and whatever is done is done in the picture, where its pose has landed
            g = min(f + 12, ef - 1)
            k = max([k for k, sh in enumerate(shots) if sh["start_frame"] <= g] or [0])
            for q in {i, aim} & set(items):
                if shots[k]["shot"] in SIZE and q not in need.get(k, set()) and framed(items[q], g, scene, W, H) in ("out", "headcut"):
                    need.setdefault(k, set()).add(q)
                    more = True
        if not more:
            break
    for sh in shots:
        for q in ("_subject", "_mob", "_with", "_pull", "_hold"):
            sh.pop(q, None)


def come_into_frame(shots: list[dict], chars: list[dict], props: list[dict], sf: int, ef: int) -> None:
    """Whoever walks on starts just outside the picture the camera is holding at that moment, not somewhere in it, and
    takes as long as that walk needs; what they carry comes with them."""
    from qa import camera_at  # noqa: PLC0415
    scene, W = {"start_frame": sf, "end_frame": ef, "shots": shots}, FR["W"]
    for c in chars:
        b, _ = c.pop("_in", None), c.pop("_off", None)
        if b is None:
            continue
        tr, x = c["rig"]["transform"], b["transform"]["x"]
        cam_, _ = camera_at(scene, b["frame"])
        out = W / (2 * cam_["zoom"]) + 62 * tr["scale"]  # half the picture and half of them
        left, right = 960 + cam_["x"] - out, 960 + cam_["x"] + out
        if not (left < x < right or left < tr["x"] < right):
            continue
        old, tr["x"] = tr["x"], round(max(EDGE[0], left) if tr["x"] < x else min(EDGE[1], right), 1)
        dur = max(18, min(b["ease"], round(abs(x - tr["x"]) / 5)))
        for q in c["beats"]:  # turned back to the scene when they get there
            if q.get("flip") is not None and q["frame"] == b["frame"] + b["ease"] + 4 and set(q) == {"frame", "flip"}:
                q["frame"] = b["frame"] + dur + 4
        for p in props:
            if any(h[0] == c["id"] and h[1] <= b["frame"] for h in p.get("held") or []):
                p["transform"]["x"] += tr["x"] - old
                for q in p["beats"]:
                    if q["frame"] == b["frame"] and "x" in (q.get("transform") or {}):
                        q["ease"] = dur
        c["beats"].sort(key=lambda q: q["frame"])
        b["ease"], c["animation"] = dur, "none"


def inset_sides(texts: list[dict], shots: list[dict], chars: list[dict], sf: int, ef: int) -> None:
    """A map (top right), a year (top left) or a number (top middle) takes its other place (x = 1: the other corner, the
    foot of the frame) when a head is under its own and not there."""
    from qa import camera_at, pose_at  # noqa: PLC0415
    scene, W, H = {"start_frame": sf, "end_frame": ef, "shots": shots}, FR["W"], FR["H"]
    boxes = {"map": ((1370, 50, 1860, 400), (60, 50, 550, 400)), "year": ((60, 60, 470, 230), (1450, 60, 1860, 230)),
             "count": ((700, 50, 1220, 300), (700, 780, 1220, 1050))}
    for t in texts:
        who = next((c for c in chars if t.get("graphic") == "think" and c["id"] == t.get("speaker")), None)
        if who:  # a thought (stage.html: beside the thinker's head, x = side, y = size): the side and size that cover no face
            def covered(side, size):
                n = 0.0
                for f in range(t["enter_frame"] + 8, t["exit_frame"], 12):
                    cam, _ = camera_at(scene, f)
                    z, heads = cam["zoom"], {}
                    for c in chars:
                        if (c.get("enter_frame") or sf) <= f < (c.get("exit_frame") or ef) and not c["asset"].startswith("crowd"):
                            x, y, s, _ = pose_at(c, f)
                            heads[c["id"]] = W / 2 + z * (x - 960 - cam["x"]), H / 2 + z * (y - HEAD_Y * s - 540 - cam["y"]), HEAD_R * s * z
                    if who["id"] not in heads:
                        continue
                    hx, hy, r = heads[who["id"]]
                    bx = min(W - 330 * size, max(330 * size, hx + side * (r + 300 * size)))
                    by = min(H * 0.5, max(250 * size, hy - r * 0.7))
                    for i, (x, y, q) in heads.items():
                        wide = max(0.0, min(bx + 295 * size, x + q) - max(bx - 295 * size, x - q)) / (2 * q)
                        n += wide * max(0.0, min(by + 215 * size, y + q) - max(by - 215 * size, y - q)) / (2 * q)
                return n
            x0 = W / 2 + camera_at(scene, t["enter_frame"])[0]["zoom"] * (pose_at(who, t["enter_frame"])[0] - 960 - camera_at(scene, t["enter_frame"])[0]["x"])
            home = -1 if x0 > W / 2 else 1
            t["x"], t["y"] = min(((d, k) for k in (1.25, 1.0, 0.8, 0.62) for d in (home, -home)), key=lambda q: round(covered(*q), 1))
        if t.get("graphic") not in boxes:
            continue
        hits = [0, 0]
        for f in range(t["enter_frame"] + 8, t["exit_frame"], 12):
            cam, _ = camera_at(scene, f)
            for c in chars:
                if not (c.get("enter_frame") or sf) <= f < (c.get("exit_frame") or ef):
                    continue
                x, y, s, _ = pose_at(c, f)
                z = cam["zoom"]
                hx, hy, r = W / 2 + z * (x - 960 - cam["x"]), H / 2 + z * (y - HEAD_Y * s - 540 - cam["y"]), 1.15 * HEAD_R * s * z
                for k, (l, tp, rt, b) in enumerate(boxes[t["graphic"]]):
                    hits[k] += l - r < hx < rt + r and tp - r < hy < b + r
        taken = any(u is not t and u.get("graphic") in boxes and u["graphic"] != t["graphic"] and u["enter_frame"] < t["exit_frame"] and u["exit_frame"] > t["enter_frame"] for u in texts)
        if hits[1] < hits[0] and not taken:
            t["x"] = 1


def must_show(lines: list[dict], said: list[dict], sid: str, chars: list, props: list, script_props: list) -> list[dict]:
    """Per line, who and what the audience must see while it is heard: the speaker and whoever acts (not someone
    who has left), else the first person named; and the props it acts on or brings on. qa.py checks the framing."""
    ids, out, gone = {c["id"] for c in chars} | {p["id"] for p in props}, [], set()
    pid = {sp["id"]: f"{sid}-p{j}-{sp['art']}" for j, sp in enumerate(script_props)}  # script prop id -> manifest id
    for ln in lines:
        off = {SS.cue(e)[0] for e in ln.get("exit") or []}
        gone -= {SS.cue(e)[0] for e in ln.get("enter") or []}
        ws = said[ln["w0"]:ln["w1"] + 1]
        if not ws:
            gone |= off
            continue
        who = [a for a in [*ln["actors"], *(off - set(ln["actors"]))] if a not in gone and f"{sid}-{a}" in ids]
        gone |= off
        acted = [a for a in who if a in ln["action"] or a == ln["by"] or a in off] or who[:1]
        things = {t for st in SS.steps(ln["action"]) for t in (st.arg, st.whom) if t} | {SS.cue(e)[0] for e in ln.get("enter") or []}
        sky = {sp["id"] for sp in script_props if sp["art"] in SKY_OBJECTS}
        show = [f"{sid}-{a}" for a in acted] + [pid[t] for t in sorted(things - sky) if pid.get(t) in ids and t not in ln["actors"]]
        a, b = F(ws[0]["start"]), max(F(ws[0]["start"]) + 1, F(ws[-1]["end"]))
        words = [norm(w["word"]) for w in ws]
        for p in props:  # a thing the words name, while it is there, is seen (the first of its kind: "the lamps" frames one)
            rx, off = PROP_WORDS.get(p["asset"]), set(ln.get("offscreen") or ())
            if rx and p["asset"] not in SKY_OBJECTS | SETTING | off and not any(pid.get(o) == p["id"] for o in off) and p["id"] not in show \
                    and (p.get("enter_frame") or 0) < b - 8 and (p.get("exit_frame") is None or p["exit_frame"] > a + 8) \
                    and any(re.fullmatch(rx, w) for w in words) and not any(q.startswith(f"{sid}-p") and q.endswith(f"-{p['asset']}") for q in show):
                show.append(p["id"])
        out.append({"start_frame": a, "end_frame": b, "show": show, "say": ln["say"][:60]})
    return out


# Set dressing: what furnishes each place (the reference's sets are full: ~77% of the frame holds detail), by period.
# Back row, behind the people, clear of the cast and the story's own props; plants sway and lamps flicker.
DRESS = {"town": ["jar", "basket", "lamp", "crate"], "city": ["jar", "basket", "lamp", "crate"], "hills": ["rock", "bush", "thorns", "stones"],
         "desert": ["rock", "thorns", "stones", "bush"], "mountain": ["rock", "stones", "bush"], "room": ["jar", "lamp", "table", "basket"],
         "hall": ["lamp", "jar", "table"], "palace": ["lamp", "jar", "drum"], "garden": ["bush", "plant", "lily"],
         "field": ["stalk", "bush", "rock", "plant"], "river": ["rock", "lily", "plant"], "cave": ["rock", "stones", "torch"],
         "forest": ["bush", "plant", "rock"], "zen": ["lotus", "bamboo", "cushion", "bell"], "lab": ["computer", "case", "crate"],
         "metro": ["lamp", "crate"], "downtown": ["lamp", "crate"]}
DRESS_MODERN = {"city": ["crate", "lamp", "car", "plant"], "room": ["lamp", "table", "plant"], "town": ["crate", "lamp", "car", "plant"],
                "hall": ["lamp", "table", "plant"], "metro": ["car", "lamp", "crate", "plant"], "downtown": ["car", "lamp", "plant", "crate"],
                "lab": ["computer", "case", "crate"]}  # lore is today: no clay jars in a superhero's city (the home's TV is in the set)
DRESS_ZEN = {"room": ["cushion", "lamp", "bamboo", "bowl"], "mountain": ["rock", "bamboo", "stones"], "hills": ["rock", "bamboo", "bush"]}
DRESS_H = {"rock": 70, "stones": 45, "bush": 90, "thorns": 70, "jar": 62, "basket": 52, "lamp": 74, "crate": 72, "table": 86,
           "drum": 70, "torch": 120, "plant": 95, "lily": 40, "stalk": 110, "palm": 330, "chest": 60, "book": 30, "lotus": 50,
           "bamboo": 260, "cushion": 30, "bell": 90, "computer": 70, "case": 50, "car": 120, "tv": 80, "bowl": 30}
HERO = {"town": "house", "city": "house", "desert": "palm", "cave": "torch", "mountain": "stones", "hills": "tree", "sea": "boat",
        "river": "bridge", "garden": "tree", "field": "stalk", "isle": "palm", "forest": "tree", "lab": "reactor", "zen": "pagoda", "room": "table",
        "hall": "table", "palace": "throne", "metro": "lamp", "downtown": "lamp"}  # a cutaway's centrepiece
HERO_H = {"house": 330, "palm": 380, "tree": 360, "boat": 190, "bridge": 170, "reactor": 260, "pagoda": 380, "throne": 200,
          "stalk": 160, "stones": 70, "torch": 150, "table": 100, "lamp": 140}
SLOTS = (-140, 130, 400, 1520, 1790, 2060, 700, 1220)  # the backdrop's edges (it spans -240..2160) first, then mid-set where no one stands
INDOOR = {"room", "hall", "palace", "lab", "cave", "zen", "redroom", "command", "skyfort", "tower", "schoolroom", "railcar",
          "lecturehall", "bombayflat", "diner", "courtroom", "samadhi", "sanhedrin", "upperroom", "throneroom", "nicaea",
          "studyroom", "catacomb", "capernaum", "rink", "indhome", "jailcell", "kitchen", "bathroom"}  # under a roof: no weather


def dress(beat: dict, theme: str, chars: list, props: list, sid: str) -> list[dict]:
    """Furniture for the scene's set: up to four props from DRESS in the back row, never where someone stands."""
    kit = (DRESS_MODERN if theme == "lore" else DRESS_ZEN if theme == "zen" else {}).get(beat["place"]) or DRESS.get(beat["place"], [])
    taken = [(c.get("mark") or [c["rig"]["transform"]["x"]])[0] for c in chars] + [(p.get("mark") or [p["transform"]["x"]])[0] for p in props]
    have = {p["asset"] for p in props}
    kit = [a for a in kit if a not in have and (ASSETS / "props" / f"{a}.svg").is_file()]
    out, k = [], sum(map(ord, sid))  # which slot takes which prop varies by scene, the same on every render
    for n, x in enumerate(SLOTS):
        if not kit or len(out) >= 5 or any(abs(x - t) < 220 for t in taken):
            continue
        art = kit[(k + n) % len(kit)]
        s = round(DRESS_H.get(art, 80) / prop_box(art)[1], 3)
        out.append({"id": f"{sid}-dress{n}-{art}", "asset": art, "flip": bool((k + n) % 2), "z": GF - 30, "rest": "floor",  # behind the cast, on the floor
                    "transform": {"x": x, "y": GF, "scale": s}, "beats": [], "animation": "none",
                    "idle": "flicker" if art in FLICKER | {"torch"} else "sway" if art in SWAYERS | {"stalk", "palm", "bush"} else None})
    return out


# Places a narrator's line can name (word-boundary patterns on the line's text: "space" only as a place, "into space").
PLACE_WORDS = {"cave": r"\bcaves?\b|\bcaverns?\b", "mountain": r"\bmountains?\b|\bmountainside\b|\bsummit\b",
               "hills": r"\bhills?\b|\bhillsides?\b", "city": r"\bcity\b|\bcities\b|\bstreets?\b", "sea": r"\bseas?\b|\boceans?\b",
               "river": r"\brivers?\b|\briverbank\b", "desert": r"\bdeserts?\b|\bwilderness\b", "town": r"\btowns?\b|\bvillages?\b",
               "palace": r"\bpalaces?\b", "garden": r"\bgardens?\b|\borchards?\b", "field": r"\bfields?\b|\bfarms?\b",
               "forest": r"\bforests?\b|\bwoods\b", "lab": r"\blab\b|\blaboratory\b", "isle": r"\bislands?\b", "metro": r"\bsubway\b|\bmetro\b",
               "cosmos": r"\b(?:into|in|from|through|outer|deep) space\b|\bgalax(?:y|ies)\b|\bplanets?\b"}
SAME_PLACE = [{"town", "city", "metro", "downtown"}, {"hills", "mountain"}, {"field", "garden"}, {"sea", "isle"}]  # close enough: no cutaway
DET = {"the", "a", "an", "his", "her", "their", "its", "my", "your", "our", "this", "that", "two", "three", "old", "gold",
       "golden", "silver", "wooden", "small", "little", "great", "big", "one", "of"}
AMBIG = {"well", "case", "ring", "key", "palm", "palms", "staff", "chest", "rock", "plant", "plants", "cross", "pot", "money",
         "silver", "letter", "letters", "screen", "screens", "blade", "branch", "treasure", "child", "court", "table", "stone",
         "fire", "net", "tea", "rod", "seed", "seeds", "news"}  # a prop only after a determiner ("the well", not "made well")
BODY, OWNER = {"chest", "palm", "palms", "heart", "hand", "hands"}, {"his", "her", "their", "my", "your", "our", "its", "own"}
NO_AUTO = {"child", "wine", "dust", "list", "words", "name", "light", "law", "board", "secrets", "burned", "burnt", "spirit", "bar", "bars"}
# "like a child", wine (in the jar the scene already shows), words with a wider sense: never a cutaway on their own
GESTURES = {"nod", "look", "listen", "raise", "point", "shake", "bow", "wave", "laugh", "read", "eat", "work", "pray", "bless",
            "weep", "power", "meditate", "touch", "pour"}  # small acting a cutaway may cover; a move, a hand-over, a fall or a blow it may not
CUT_MIN, CUT_LEN, CUT_GAP = 33, 54, 4 * FPS  # a cutaway lasts 1.1-1.8 s, at most one every 4 s
CUTTABLE = {"full", "medium", "pan", "drift-in", "close", "reaction"}  # shots a cutaway may interrupt (not a walk, push or reveal)


def named_place(text: str, here: str, own: list[str] | None = None) -> tuple[str, int] | None:
    """(background, word index) of the first other place a line names; None if it names none (or a near-same one).
    own: the story's own places (standard 2) — "the village" then never cuts to another country's village."""
    hits = sorted((m.start(), p) for p, rx in PLACE_WORDS.items() for m in [re.search(rx, text, re.I)] if m and p != here and (own is None or p in own))
    for at, p in hits:
        if not any(p in g and here in g for g in SAME_PLACE) and (ASSETS / "backgrounds" / p).is_dir():
            return p, len(text[:at].split())
    return None


def named_props(ws: list[dict], have: set, off: set, indoor: bool = True, own: list[str] | None = None) -> list[tuple[str, int]]:
    """[(prop art, word index)] the words name that the scene does not show (at most two); a set (a TV, a computer)
    or a bed only pops in under a roof. own: the story's own props (standard 2): a cutaway recalls one of them, never a stray word."""
    plain, out = [norm(w["word"]) for w in ws], []
    for k, w in enumerate(plain):
        if w in NO_AUTO or w in AMBIG and (k == 0 or plain[k - 1] not in DET) \
                or w in BODY and any(x in OWNER for x in plain[max(0, k - 2):k]) or w == "car" and plain[k + 1:k + 2] == ["battery"]:
            continue  # "his chest", "her palms": the body, not a treasure chest or a palm tree
        art = next((a for a, rx in PROP_WORDS.items() if (own is None or a in own) and re.fullmatch(rx, w)), None)
        same = {a.rstrip("s") for a in have | off} | {o.rstrip("s") for o, _ in out}  # coin and coins are one thing
        if art and art not in SKY_OBJECTS and art not in SETTING and art.rstrip("s") not in same and (ASSETS / "props" / f"{art}.svg").is_file() \
                and (indoor or art not in {"tv", "computer", "bed"}):
            out.append((art, k))
    return out[:2]


def setting(place: str, theme: str, era: str | None = None) -> str:  # a genre's own version of a place (zen: an Eastern palace)
    return f"{place}_{theme}" if era != "levant" and (ASSETS / "backgrounds" / f"{place}_{theme}").is_dir() else place


def cutaways(beat: dict, said: list[dict], shots: list[dict], notes: list[dict], chars: list, props: list, sid: str,
             sf: int, ef: int, theme: str, i: int, texts: list[dict], last: dict) -> list[dict]:
    """Explainer B-roll: a narrated line that names another place (the sea, a cave, space) or a thing the scene does
    not show cuts away to it for a moment, the thing popping in, the camera moving, then cuts back to the people
    (their shot resumes its move where it was). A line's `cut` ("sea", "sea/night") asks for one; "-" waives it.
    Never over a scripted action, a name label or a chapter card. Returns the scene's cutaway sets."""
    W, H = FR["W"], FR["H"]
    long_ = theme in LONG_TAKE  # b-roll in a long-take film: one unhurried insert a scene, never a flash
    cut_len, cut_min = (round(3.5 * FPS), round(2.5 * FPS)) if long_ else (CUT_LEN, CUT_MIN)
    have = {p["asset"] for p in props} | {c["asset"] for c in chars}
    acted = [f for id_, act, _, f in ACTED if id_.startswith(f"{sid}-") and act.partition(":")[0] not in GESTURES]
    blocked = [(t["enter_frame"], t["exit_frame"]) for t in texts if t["style"] == "label" or t.get("card")]
    out = []
    for ln in beat["lines"]:
        if long_ and out:
            break
        ws = said[ln["w0"]:ln["w1"] + 1]
        cut = ln.get("cut")
        if beat.get("places") and not cut:  # standard 2: every line has its own picture, the engine guesses none
            continue
        if not ws or cut == "-" or ln["by"] != "narrator" and not cut:
            continue
        text = " ".join(w["word"] for w in ws)
        if cut:
            place, _, sky = cut.partition("/")
            k = 0
        else:
            place, k = named_place(text, beat["place"], beat.get("places")) or (None, None)
        things = named_props(ws, have, set(ln.get("offscreen") or ()), beat["place"] in INDOOR, beat.get("arts"))
        if place is None and not things:
            continue
        k = k if place is not None else things[0][1]
        a = max(sf, F(ws[min(k, len(ws) - 1)]["start"]) - 3)
        b = min(a + cut_len, max(F(ws[-1]["end"]) + 6, a + cut_min), ef - 6)
        j = max(n for n, sh in enumerate(shots) if sh["start_frame"] <= a)
        s0, s1 = shots[j]["start_frame"], shots[j + 1]["start_frame"] if j + 1 < len(shots) else ef
        a = s0 if a - s0 < 15 else a
        if b > s1 and j + 1 < len(shots) and shots[j + 1]["shot"] in CUTTABLE and shots[j + 1].get("cutaway") is None \
                and (shots[j + 2]["start_frame"] if j + 2 < len(shots) else ef) - b >= 24:
            shots[j + 1]["start_frame"] = notes[j + 1]["start"] = b  # the next shot gives up its head: the place is named late
            notes[j + 1]["start"] = round(b / FPS, 2)
            s1 = b
        b = s1 if s1 - b < 15 else min(b, s1)
        if b - a < CUT_MIN and b - CUT_MIN >= max(s0, a - 30):  # named at a shot's tail: start up to 1 s before the word
            a = b - CUT_MIN
        if (b - a < CUT_MIN or a - last.get("f", -CUT_GAP) < CUT_GAP or shots[j]["shot"] not in CUTTABLE
                or any(a - 24 <= f <= b + 6 for f in acted) or any(x < b and y > a for x, y in blocked)):
            continue
        place = place or beat["place"]
        sky = (cut and sky) or ("night" if place == "cosmos" else beat["sky"])
        items, x = [], 960 - 170 * (len(things) - 1)
        if not things:  # a place: its centrepiece rises into view, the set furnished round it
            hero = HERO.get(place)
            if hero and (ASSETS / "props" / f"{hero}.svg").is_file():
                items.append({"id": f"{sid}-cut{len(out)}-hero-{hero}", "asset": hero, "flip": False, "z": GF - 1,
                              "transform": {"x": 960 + (140 if (i + len(out)) % 2 else -140), "y": GF, "scale": round(HERO_H.get(hero, 300) / prop_box(hero)[1], 3)},
                              "beats": [], "enter_frame": a + 2, "exit_frame": b, "animation": "slide_up",
                              "idle": "sway" if hero in SWAYERS | {"palm", "stalk"} else "bob" if hero == "boat" else None})
            for d in dress({"place": place}, theme, [], items, f"{sid}-cut{len(out)}"):
                items.append({**d, "enter_frame": a, "exit_frame": b})
        for n, (art, _) in enumerate(things):
            pw, ph = prop_box(art)
            s = min(2.2, max(0.5, 300 / ph))
            idle = "flicker" if art in FLICKER else "sway" if art in SWAYERS else "graze" if art in GRAZERS else None
            items.append({"id": f"{sid}-cut{len(out)}-{art}", "asset": art, "flip": False, "z": GF + n,
                          "transform": {"x": x + 340 * n, "y": GF, "scale": round(s, 3)}, "beats": [],
                          "enter_frame": a + 3 + 5 * n, "exit_frame": b, "animation": "pop", "idle": idle})
        if things:  # a thing: framed like an insert, the set softened behind it
            top = max(prop_box(it["asset"])[1] * it["transform"]["scale"] for it in items)
            wide = 340 * (len(items) - 1) + max(prop_box(it["asset"])[0] * it["transform"]["scale"] for it in items)
            z = max(ZMIN, min(H * 0.55 / top, W * 0.6 / wide, 3.0))
            c0, c1 = drift(z, 960, GF - top * 0.5, (b - a) / FPS, i + len(out), theme)
            why = f"the words name the {', '.join(t for t, _ in things)}: show it"
        else:  # a place: travel across it
            z = ZMIN * 1.15
            span = (1 if (i + len(out)) % 2 else -1) * 0.05 * W / z
            c0, c1 = cam(z, 960 - span, GF - 0.28 * H / z), {**cam(z, 960 + span, GF - 0.28 * H / z), "easing": "linear"}
            why = f"the words name the {place}: go there"
        resume = shots[j].get("camera_frames") or [s0, s1]  # the interrupted shot picks up its move where it was
        new = [{**shots[j], "camera_frames": resume}] if a > s0 else []
        new.append({"start_frame": a, "shot": "cutaway", "camera": c0, "camera_end": c1, "cutaway": len(out), "focus": bool(things)})
        if b < s1:
            new.append({**shots[j], "start_frame": b, "camera_frames": resume})
        nn = [{**notes[j], "end": round(a / FPS, 2)}] if a > s0 else []
        nn.append({**notes[j], "shot": "cutaway", "why": why, "subject": None, "start": round(a / FPS, 2), "end": round(b / FPS, 2)})
        if b < s1:
            nn.append({**notes[j], "start": round(b / FPS, 2)})
        shots[j:j + 1], notes[j:j + 1] = new, nn
        out.append({"background": setting(place, theme, beat.get("era")), "sky": sky, "props": items})
        last["f"] = a
    return out


def main() -> int:
    if len(sys.argv) != 2 or not re.fullmatch(r"[a-z0-9-]+", sys.argv[1]):
        print("usage: python engine/adapt.py <video_id>", file=sys.stderr)
        return 2
    manifest, storyboard = build(sys.argv[1])
    out = SS.video_dir(sys.argv[1], ROOT) / "manifest.json"
    out.write_text(json.dumps(manifest, indent=1) + "\n", encoding="utf-8")
    (out.parent / "storyboard.json").write_text(json.dumps({"title": manifest["title"], "theme": manifest["theme"], "shots": storyboard},
                                                           indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    sc = manifest["scenes"]
    print(f"{out.relative_to(ROOT)}: {len(sc)} scenes, {sc[-1]['end_frame']} frames ({sc[-1]['end_frame'] / FPS / 60:.1f} min)")
    late = [f - cue for *_, cue, f in ACTED]
    print(f"cue timing: {len(late)} scripted actions, {sum(d > FPS // 2 for d in late)} land over 0.5 s after their cue"
          f" (busy figure), worst {max(late, default=0) / FPS:.1f} s; poses land a median {sorted(LANDED)[len(LANDED) // 2] if LANDED else 0:+d} f"
          f" from their word, {sum(-6 <= d <= 3 for d in LANDED)}/{len(LANDED)} within -6..+3 f")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
