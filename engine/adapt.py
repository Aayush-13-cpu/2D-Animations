"""Turn a content-repo video (videos/<id>/source.json) plus its narration timing into videos/<id>/manifest.json.

python engine/adapt.py <video_id>

source.json beats describe each shot (sky, land, fx, cast with x/y/s/flip/acts); beats.json says when each beat is
spoken; timestamps.json gives word timings for captions. The world is the paper engine's longform frame
(1920x1080, ground y=850, figures ~190 units at s=1), which the cutout assets share. Shorts (1080x1920, ground 1390)
are mapped into that world at K=0.5625 and filmed by a camera zoomed 1/K, so the art renders at its native size.
"""
from __future__ import annotations

import difflib
import json
import math
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FPS, GF = 30, 850  # frame rate, world ground line
# paper engine frames: output size, its ground line, default figure scale, crowd y offset/scale; K maps it to the world
FRAMES = {"long": dict(W=1920, H=1080, GF=850, S0=1.5, CY=-20, CS=0.8, K=1.0, cc_y=1010, cc_words=7, title_y=400),
          "short": dict(W=1080, H=1920, GF=1390, S0=1.6, CY=-40, CS=0.9, K=1080 / 1920, cc_words=4, cc_y=1580, title_y=560)}
PEOPLE = {"jesus", "mary", "man", "woman", "elder", "child", "shepherd", "angel", "master", "monk", "seeker",
          "samurai", "nun", "nasruddin", "farmer", "dancer", "widow", "rabbi", "golem", "jack", "herojack", "jane"}
SIZES = {"child": 0.62, "master": 1.06, "jesus": 1.06, "golem": 1.7, "jack": 1.15}
# performance: (gesture size, tempo) per character. Holy figures and elders move less and slower, a child bigger and
# quicker; every instance also gets a seeded +-8% so two figures of one kind never gesture identically.
PROFILE = {"jesus": (0.85, 1.5), "master": (0.75, 1.6), "angel": (0.9, 1.3), "elder": (0.85, 1.3), "monk": (0.8, 1.4),
           "nun": (0.85, 1.3), "widow": (0.85, 1.3), "child": (1.15, 0.75), "nasruddin": (1.15, 0.9), "dancer": (1.1, 0.8),
           "golem": (1.2, 1.7), "rabbi": (0.85, 1.3), "jack": (1.25, 0.65), "herojack": (1.15, 0.75)}  # golem: big and heavy
GESTURE_JOINTS = {"arm_left", "forearm_left", "arm_right", "forearm_right", "head"}
SKY_OBJECTS = {"star", "moon", "cloud", "dove", "birds", "eagle"}  # never framed by the camera
FLICKER = {"lamp", "candle", "fire"}
THEMES = {"life-of-jesus-video": "gospel", "osho-video": "zen", "lore-engine": "lore"}  # content repo -> stage.html theme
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
}
LEGS_STAND = {"leg_left": 0, "leg_right": 0}
LEGS_SIT = {"leg_left": -75, "leg_right": 75}  # folded inward: reads as cross-legged in front view
LEGS_KNEEL = {"leg_left": -40, "leg_right": 40}
SINK = {"stand": 0, "sit": 28, "kneel": 14}  # how far the hips drop (x figure scale)
# narration word -> cast kind it names (pronouns are resolved to the last named man/woman)
NAMES = {
    "jesus": "jesus", "christ": "jesus", "mary": "mary", "angel": "angel", "angels": "angel", "gabriel": "angel",
    "shepherd": "shepherd", "shepherds": "shepherd", "master": "master", "buddha": "master", "hakuin": "master",
    "teacher": "master", "monk": "monk", "monks": "monk", "nun": "nun", "seeker": "seeker", "disciple": "seeker",
    "disciples": "seeker", "student": "seeker", "samurai": "samurai", "warrior": "samurai", "nasruddin": "nasruddin",
    "mulla": "nasruddin", "farmer": "farmer", "dancer": "dancer", "widow": "widow", "woman": "woman", "girl": "woman",
    "mother": "woman", "wife": "woman", "daughter": "woman", "sister": "woman", "man": "man", "father": "man",
    "son": "man", "king": "man", "soldier": "man", "brother": "man", "thief": "man", "professor": "man",
    "fisherman": "man", "fishermen": "man", "child": "child", "boy": "child", "children": "child", "elder": "elder",
    "priest": "elder", "pharisee": "elder", "crowd": "crowd", "crowds": "crowd", "people": "crowd", "everyone": "crowd",
    "villagers": "crowd", "rabbi": "rabbi", "maharal": "rabbi", "loew": "rabbi", "golem": "golem", "yossele": "golem",
    "giant": "golem", "jack": "jack", "jane": "jane", "mob": "crowd", "townspeople": "crowd",
}
FEMALE = {"mary", "woman", "nun", "widow", "dancer", "jane"}
HOLY = {"jesus", "master", "angel"}  # stay serene unless a sentence is about them
VERBS = [  # spoken word (whole, lower case) -> what the character the sentence is about does at that moment
    (r"pray|prays|prayed|praying", "pray"), (r"knelt|kneel|kneels|kneeling", "kneel"), (r"bow|bows|bowed|bowing", "bow"),
    (r"sat|sit|sits|sitting|seated", "sit"), (r"stood|stand|stands|rose|arose|risen", "stand"),
    (r"raised|raise|raises|lifted|lift|lifts", "raise"), (r"pointed|points|showed|shows|behold", "reach"),
    (r"blessed|bless|blesses|touched|touch|touches|healed|heals|heal", "bless"),
    (r"gave|give|gives|offered|offers|handed|shared|broke|took|takes|reached|poured", "reach"),
    (r"embraced|embrace|embraces|hugged|held", "embrace"), (r"wept|weep|weeps|cried|cries|mourned|tears|sobbed|grieved", "sad"),
    (r"laughed|laughs|laughing|smiled|smiles|rejoiced|rejoice|danced|dances|celebrated|sang|sings|joy", "joy"),
    (r"afraid|feared|fear|trembled|terrified|frightened|scared", "fear"), (r"angry|furious|shouted|insulted|cursed", "anger"),
    (r"amazed|astonished|suddenly|stunned|shocked", "surprise"), (r"listened|listens|listen|heard|hears", "listen"),
    (r"nodded|nods|agreed", "nod"), (r"shook|refused|refuses", "shake"),
    (r"looked|looks|watched|watches|gazed|stared|saw|sees", "look"),
    (r"walked|walks|went|goes|came|comes|followed|follows|travelled|traveled|returned|journeyed|entered|left", "step"),
    (r"ran|runs|hurried|rushed|fled", "run"), (r"closed|meditate|meditated|meditating|silent|silence", "calm"),
    (r"said|says|asked|asks|replied|replies|answered|answers|told|tells|called|calls|whispered|spoke|speaks", "speak"),
]
VERBS = [(re.compile(rf"^({rx})$"), act) for rx, act in VERBS]
MOUTH = {"a": "D", "e": "C", "i": "C", "o": "E", "u": "F", "y": "C", "m": "A", "b": "A", "p": "A", "f": "G", "v": "G", "l": "H", "w": "F"}


def F(t: float) -> int:
    return max(0, round(t * FPS))


def act_beats(c: dict, kind: str, t0: float, t1: float, x: float, y: float, s: float, to_world) -> tuple[list, dict]:
    """Paper acts -> engine beats. Returns (beats, overrides) where overrides may set enter/exit/scale/idle.
    to_world(x, y) maps a paper-frame point (an act's to/toy) into world units."""
    beats, extra = [], {}
    for a in c.get("acts", []):
        do, at = a["do"], t0 + a.get("at", 0)
        dur = a.get("dur", 1.5 if do == "run" else 3.0)
        f = F(at)
        if do in ("walk", "run", "climb", "fly", "drift", "glide", "roll"):
            tx, ty = to_world(None, a["to"]) if do == "climb" and "to" in a else to_world(a.get("to"), a.get("toy"))  # climb's "to" is a height
            tx, ty = x if tx is None else tx, y if ty is None else ty
            tr = {"y": ty} if do == "climb" else {"x": tx, "y": ty}
            if do == "roll":
                tr["rotation"] = -math.degrees((tx - x) / (60 * s))
            gait = {"gait": do} if do in ("walk", "run") and kind in PEOPLE else {}  # stage.html cycles the legs
            beats.append({"frame": f, "ease": F(dur), "transform": tr, **gait})
            if do == "climb" and kind in PEOPLE:
                k = 0
                for g in range(f, F(at + dur), 8):  # waddle: legs and arms swing, body bobs, every 8 frames
                    sw = 18 if k % 2 else -18
                    b = {"frame": g, "pose": {"leg_left": sw, "leg_right": -sw, "arm_left": -sw / 2, "arm_right": -sw / 2, "head": sw / 6}}
                    if do != "climb":
                        b["transform"] = {"y": y - (4 * s if k % 2 else 0)}
                    beats.append(b)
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
            amp, period = a.get("amp", 4 if do == "rock" else 8), a.get("period", 1.2)
            end, k, g = F(min(t1, at + a.get("dur", t1 - at))), 0, f
            while g < end:
                sw = amp if k % 2 else -amp
                b = {"frame": g, "ease": max(2, F(period / 2)), "transform": {"rotation": sw}}
                if do != "rock" and kind in PEOPLE:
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
        # "open", "tint" and unknown verbs: no motion (the shot still reads)
    return beats, extra


def posture(beats: list[dict], f: int) -> str:
    """stand / sit / kneel at frame f, read from the last leg pose so far."""
    p = "stand"
    for b in sorted(beats, key=lambda b: b["frame"]):
        if b["frame"] > f:
            break
        leg = (b.get("pose") or {}).get("leg_left")
        if leg is not None and abs(leg) != 18:  # 18 = a walking swing, not a posture
            p = "sit" if abs(leg) >= 70 else "kneel" if abs(leg) >= 30 else "stand"
    return p


def rest_arms(p: str) -> dict:
    return {"stand": POSES["rest"], "sit": POSES["sit_arms"], "kneel": POSES["pray"]}[p]


def script_motion(people: list[dict], crowd: list[dict], words: list[dict], start_f: int, end_f: int, carry: list[str] = ()) -> None:
    """Add gestures, expressions and lip movement driven by the narration, timed to the spoken words.

    people: dicts with item (manifest character), kind, x, y (standing feet), s. Adds beats in place.
    carry: characters named in earlier beats, most recent last; "he"/"she" or an unattributed quote at the start of
    this beat means the most recent of them who is in the shot."""
    if not people and not crowd:
        return
    main = next((p for p in people if p["kind"] not in HOLY), people[0] if people else None)
    last = {"m": None, "f": None}

    def find(kind: str):
        if kind == "crowd":
            return "crowd" if crowd else None
        hit = next((p for p in people if p["kind"] == kind), None)
        if not hit and kind in ("man", "woman", "child"):  # "a man" may be any figure of that sex in the shot
            hit = next((p for p in people if (p["kind"] in FEMALE) == (kind == "woman") and p["kind"] not in HOLY), None)
        if not hit and kind in HOLY:  # "the Master" / "the Lord" in a Jesus story is the holy figure in the shot
            hit = next((p for p in people if p["kind"] in HOLY), None)
        return hit

    def add(p, f, **b):
        if start_f <= f <= end_f:
            p["item"]["beats"].append({"frame": f, **b})

    def near(p, f, gap=18):  # the source already animates this character around f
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
        add(p, f, ease=12, pose={**legs, **rest_arms(new)}, transform={"y": p["y"] + SINK[new] * p["s"]})

    first = next((h for k in reversed(carry) if (h := find(k)) and h != "crowd"), None)
    if first and first != "crowd":
        last["f" if first["kind"] in FEMALE else "m"] = first
    # who each word names (names and he/she), then the sentence subject = the first character a sentence names
    named = []
    for w in words:
        lw = re.sub(r"[^a-z]", "", w["word"].lower())
        hit = find(NAMES[lw]) if lw in NAMES else None
        if hit and hit != "crowd":
            last["f" if hit["kind"] in FEMALE else "m"] = hit
        elif lw in ("he", "him", "his", "himself"):
            hit = last["m"]
        elif lw in ("she", "her", "herself"):
            hit = last["f"]
        named.append(hit)
    sentence_of, sid_ = [], 0
    for w in words:
        sentence_of.append(sid_)
        if w["word"].rstrip("\"”'").endswith((".", "?", "!")):
            sid_ += 1
    subject_of = {}
    for k, who in enumerate(named):
        if who is not None and sentence_of[k] not in subject_of:
            subject_of[sentence_of[k]] = who

    def speaker_for(q0: int, q1: int):
        q0 = min(q0, len(words) - 1)  # a beat may end on "said:" with the quote in the next beat
        before = [named[k] for k in range(q0) if sentence_of[k] == sentence_of[q0] and named[k] not in (None, "crowd")]
        after = [named[k] for k in range(q1 + 1, min(len(words), q1 + 6)) if named[k] not in (None, "crowd")]
        return (before[-1] if before else after[0] if after else subject_of.get(sentence_of[q0])) or \
            first or main

    quote, spoken, stepped, q0, subject = False, [], set(), 0, main
    for i, w in enumerate(words):
        raw, f = w["word"], F(w["start"])
        lw = re.sub(r"[^a-z]", "", raw.lower())
        subject = subject_of.get(sentence_of[i], subject)
        if not quote and (raw[:1] in "\"“" or raw.endswith(":")):
            quote, qmark, q0 = True, raw[:1] in "\"“", i + (0 if raw[:1] in "\"“" else 1)  # a quote mark closes at its pair; a colon at the sentence end
            spoken.append([None, [], q0])
            if raw.endswith(":"):
                continue
        if quote:
            spoken[-1][1].append(w)
            if (qmark and raw.rstrip(".,!?;").endswith(("\"", "”"))) or (not qmark and raw.endswith((".", "?", "!"))):
                quote = False
                spoken[-1][0] = speaker_for(spoken[-1][2], i)
        act = next((a for rx, a in VERBS if rx.match(lw)), None)
        who = subject if subject is not None else main
        if not act or who is None:
            continue
        if who == "crowd":
            if act in ("joy", "raise", "fear", "surprise"):
                for k, c in enumerate(crowd):
                    c["beats"] += [b for b in ({"frame": f + k % 5, "pose": POSES["raise" if act in ("joy", "raise") else "fear"]},
                                               {"frame": f + 36 + k % 5, "pose": POSES["rest"]}) if start_f <= b["frame"] <= end_f]
            continue
        if act in ("pray", "raise", "reach", "bless", "embrace"):
            transient(who, f, POSES[act], 70 if act == "pray" else 42)
        elif act in ("kneel", "sit", "stand"):
            set_posture(who, f, act)
        elif act == "bow":
            transient(who, f, {**POSES["pray"], "head": 12}, 36)
        elif act in ("sad", "fear", "anger", "surprise", "joy", "calm"):
            add(who, f, expression={"sad": "worried", "fear": "shocked", "anger": "angry", "surprise": "shocked",
                                    "joy": "neutral", "calm": "calm"}[act])
            if act == "sad":
                transient(who, f, POSES["sad"], 60)
            elif act == "fear":
                transient(who, f, POSES["fear"], 45)
            elif act == "joy":
                transient(who, f, POSES["raise"], 30)
                if posture(who["item"]["beats"], f) == "stand" and not near(who, f, 6):
                    add(who, f + 2, ease=5, transform={"y": who["y"] - 12 * who["s"]})
                    add(who, f + 9, ease=6, transform={"y": who["y"]})
        elif act == "listen":
            transient(who, f, {"head": 9}, 45)
        elif act in ("nod", "shake"):
            a = 7 if act == "nod" else -7
            for k, d in enumerate((a, -a if act == "shake" else -1, a, 0)):
                add(who, f + k * 6, ease=5, pose={"head": d})
        elif act == "look":
            other = next((p for p in people if p is not who), None)
            if other:
                transient(who, f, {"head": -6 if other["x"] > who["x"] else 6}, 50)
        elif act in ("step", "run") and id(who) not in stepped and posture(who["item"]["beats"], f) == "stand":
            if any("x" in (b.get("transform") or {}) for b in who["item"]["beats"]):
                continue  # the source already walks this character
            stepped.add(id(who))
            dur = 40 if act == "step" else 24
            dx = (100 if act == "step" else 200) * who["s"] * (1 if who["x"] < 960 else -1)
            add(who, f, ease=dur, transform={"x": who["x"] + dx}, gait="walk" if act == "step" else "run")
        elif act == "speak":
            transient(who, f, POSES["open"], 30)

    if quote and spoken:  # a quote still open at the end of the beat
        spoken[-1][0] = speaker_for(spoken[-1][2], len(words) - 1)
    for speaker, ws, _ in spoken:  # lip movement on quoted words, hands talking along
        if not speaker or speaker == "crowd" or not ws:
            continue
        for k, w in enumerate(ws):
            f0, f1 = F(w["start"]), F(w["end"])
            letters = re.sub(r"[^a-z]", "", w["word"].lower()) or "a"
            n = max(1, round((f1 - f0) / 3))
            for m in range(n):
                add(speaker, f0 + m * 3, mouth=MOUTH.get(letters[min(len(letters) - 1, m * len(letters) // n)], "B"))
            nxt = F(ws[k + 1]["start"]) if k + 1 < len(ws) else f1 + 99
            if nxt - f1 > 4:
                add(speaker, f1, mouth="X")
        g0, g1 = F(ws[0]["start"]), F(ws[-1]["end"])
        for k, g in enumerate(range(g0, g1, 45)):
            if not near(speaker, g, 10):
                add(speaker, g, ease=10, pose=POSES["explain" if k % 2 else "open"])
        add(speaker, g1 + 6, ease=10, pose=rest_arms(posture(speaker["item"]["beats"], g1)))

    for k, p in enumerate(people):  # small life between bigger moves: head tilts and weight shifts
        for n, g in enumerate(range(start_f + 20 + 11 * k, end_f - 20, 80)):
            if not near(p, g, 26):
                add(p, g, ease=20, pose={"head": 3 if n % 2 else -3, "torso": 1.2 if n % 2 else -1.2})
    for k, c in enumerate(crowd):
        for n, g in enumerate(range(start_f + (k * 17) % 90, end_f - 10, 90)):  # stays inside the scene
            c["beats"].append({"frame": g, "ease": 20, "pose": {"head": 4 if (n + k) % 2 else -4}})


def build_cast(beat: dict, t0: float, t1: float, start_f: int, end_f: int, words: list[dict], sid: str, fr: dict,
               carry: list[str] = ()):
    cast, characters, props, focus = beat.get("cast", []), [], [], []
    people, crowd = [], []
    K = fr["K"]
    wx = lambda v: None if v is None else 960 + (v - fr["W"] / 2) * K
    wy = lambda v: None if v is None else GF + (v - fr["GF"]) * K
    placed = {}  # index -> (x, y, s, z) in absolute stage units, for nested ("in") children
    order = sorted(range(len(cast)), key=lambda j: "in" in cast[j])  # parents before children
    for j in order:
        c = cast[j]
        kind = c["k"]
        x, y, s = wx(c.get("x", fr["W"] / 2)), wy(c.get("y", fr["GF"])), c.get("s", fr["S0"]) * K
        z = y + j * 0.01
        to_world = lambda ax, ay: (wx(ax), wy(ay))
        if "in" in c:  # child coords are in the parent's local units
            px, py, ps, pz = placed[c["in"]]
            x, y, s, z = px + c.get("x", 0) * ps, py + c.get("y", 0) * ps, ps * c.get("s", fr["S0"]), pz + 0.5 + j * 0.01
            # shortcut: a nested child's walk target is read as parent-local offset; none of the libraries walk a nested child
            to_world = lambda ax, ay, px=px, py=py, ps=ps: (None if ax is None else px + ax * ps, None if ay is None else py + ay * ps)
        placed[j] = (x, y, s, z)
        if kind == "crowd":
            n, cs, cy = c.get("n", 12), c.get("s", fr["CS"]) * K, wy(c.get("y", fr["GF"] + fr["CY"]))
            for i in range(n):
                h = (i * 7919 + len(sid) * 31) % 97 / 97  # deterministic jitter
                fx = x + (i - (n - 1) / 2) * 62 * cs + (h - 0.5) * 20
                characters.append({"id": f"{sid}-crowd{j}-{i}", "asset": f"crowd_{1 + (i + j) % 6}", "z": cy + h * 14 - 30,
                                   "rig": {"transform": {"x": fx, "y": cy + h * 14, "scale": cs * (0.85 + 0.25 * h)}},
                                   "animation": "none", "beats": []})
                crowd.append(characters[-1])
            focus.append(x)
            continue
        if kind in PEOPLE:
            s *= SIZES.get(kind, 1.0)
            if y < GF - 60 and "in" not in c:  # perched up high (in a tree, on a roof): in front of the props
                z += 2000
        beats, extra = act_beats(c, kind, t0, t1, x, y, s, to_world)
        item = {"id": f"{sid}-c{j}-{kind}", "asset": kind, "flip": bool(c.get("flip")), "z": z}
        if kind == "angel" or z >= 2000:  # flying or perched: no shadow on the ground
            item["shadow"] = False
        if "enter_frame" in extra:
            item["enter_frame"] = min(max(extra["enter_frame"], start_f), end_f)
            item["animation"] = "fade"
        if "exit_frame" in extra:
            item["exit_frame"] = min(max(extra["exit_frame"], start_f), end_f)
        beats = [b for b in beats if start_f <= b["frame"] <= end_f]
        scale0 = extra.get("scale0", s)
        if kind in PEOPLE:
            item.update(rig={"transform": {"x": x, "y": y, "scale": scale0}}, beats=beats)
            people.append({"item": item, "kind": kind, "x": x, "y": y, "s": s})
            if "enter_frame" not in item:
                item["animation"] = "none"
            characters.append(item)
        else:
            item.update(transform={"x": x, "y": y, "scale": scale0}, beats=beats,
                        animation=item.get("animation", "none"), idle=extra.get("idle", "flicker" if kind in FLICKER else None))
            props.append(item)
        if kind not in SKY_OBJECTS:
            focus += [x] + [b["transform"]["x"] for b in beats if "x" in b.get("transform", {})]
    script_motion(people, crowd, words, start_f, end_f, carry)
    for c in characters:
        c["beats"].sort(key=lambda b: b["frame"])
        if c["asset"] in PEOPLE:
            amp, tempo = PROFILE.get(c["asset"], (1.0, 1.0))
            amp *= 0.92 + 0.16 * (sum(map(ord, c["id"])) % 101) / 100
            for b in c["beats"]:
                if b.get("pose") and not b.get("gait"):
                    b["pose"] = {j: round(v * amp, 1) if j in GESTURE_JOINTS else v for j, v in b["pose"].items()}
                    b.setdefault("ease", max(4, round(8 * tempo)))
    focus += [b["transform"]["x"] for p in people for b in p["item"]["beats"] if "x" in b.get("transform", {})]
    return characters, props, focus


EMOTION = {"sad", "fear", "anger", "surprise", "joy"}


def plan_shot(chars: list, props: list, focus: list[float], said: list[dict], new_place: bool, prev: dict | None,
              i: int, sf: int, ef: int, fr: dict) -> tuple[dict, dict, list | None, dict]:
    """Pick a shot for the beat from what the narration does, and a camera move only when something motivates it.

    establishing  new place: wide on everything, a slow pull-back reveal
    tracking      someone walks: follow them for the length of the walk
    push          an emotional/reveal word: push from full to medium on the subject, starting on that word
    medium        quoted speech: hold on the speaker (and listener), a barely moving hold
    full          otherwise: the people framed full-figure, static (stillness is a choice)
    Returns camera, camera_end, camera_frames ([from, to] or None = whole shot) and storyboard notes."""
    W, H, K = fr["W"], fr["H"], fr["K"]
    base, zmax = 1 / K, (2.2 if K < 1 else 1.9) / K
    people = [c for c in chars if c["asset"] in PEOPLE]
    at = lambda c: (c["rig"]["transform"]["x"], c["rig"]["transform"]["y"], c["rig"]["transform"]["scale"])

    def fit(group: list[tuple], fill: float, xs_extra=()) -> tuple[float, float, float]:
        """zoom and centre so the group fills `fill` of the frame height and fits its width, feet ~78% down."""
        xs = [g[0] for g in group] + list(xs_extra)
        smax = max([g[2] for g in group] or [K * 1.5])
        width = max(xs) - min(xs) + 220 * smax if xs else 2400
        z = max(base, min(zmax, W * 0.85 / width, fill * H / (200 * smax)))
        feet = max([g[1] for g in group] or [GF])
        return z, (max(xs) + min(xs)) / 2 if xs else 960, feet - 0.28 * H / z

    def cam(z: float, cx: float, cy: float) -> dict:  # keep the 2400x1080 backdrop covering the frame
        mx, my = max(0.0, 1200 - W / (2 * z) - 0.5), max(0.0, 540 - H / (2 * z) - 0.5)
        return {"x": round(max(-mx, min(mx, cx - 960)), 1), "y": round(max(-my, min(my, cy - 540)), 1),
                "zoom": round(z, 3), "easing": "easeInOutCubic"}

    lw = [re.sub(r"[^a-z]", "", w["word"].lower()) for w in said]
    named = [NAMES[w] for w in lw if w in NAMES]
    subject = next((c for k in named for c in people if c["asset"] == k), None) or \
        next((c for c in people if c["asset"] not in HOLY), None) or \
        next(iter(people), None)
    emotion = next((F(w["start"]) for w, x in zip(said, lw) for rx, a in VERBS if a in EMOTION and rx.match(x)), None)
    quoted = any(w["word"][:1] in "\"“" or w["word"].endswith(":") for w in said)
    walk = next(((b["frame"], b["frame"] + (b.get("ease") or 8), c, b["transform"]["x"])
                 for c in people for b in c["beats"] if b.get("gait") and "x" in (b.get("transform") or {})), None)
    leads = [at(c) for c in people]
    kind, frames, why = "full", None, "the people in the scene, held still"
    if new_place and (not prev or prev["shot"] != "establishing"):
        kind, why = "establishing", "new place: show where we are"
    elif walk and walk[1] - walk[0] >= 12:
        kind, why = "tracking", f"{walk[2]['asset']} walks: follow the move"
    elif emotion is not None and subject and (not prev or prev["shot"] != "push") and ef - emotion > 20:
        kind, why = "push", f"emotional beat on {subject['asset']}: move in on the word"
    elif quoted and subject:
        # the speaker is whoever script_motion lip-synced the quote onto
        subject = max(people, key=lambda c: sum("mouth" in b for b in c["beats"]))
        kind, why = "medium", f"{subject['asset']} speaks: hold on the speaker"

    if kind == "establishing":
        z, cx, cy = fit(leads, 0.3, focus)
        c0, c1, frames = cam(z * 1.12, cx, cy), cam(z, cx, cy), [sf, min(ef, sf + 120)]
    elif kind == "tracking":
        f0, f1, mover, x1 = walk  # keep everyone in the shot; the frame follows the mover half way
        moved = [(x1, p[1], p[2]) if c is mover else p for c, p in ((c, at(c)) for c in people)]
        z, cx, cy = fit(leads + moved, 0.42)  # one zoom that holds everyone at both ends of the move
        c0, c1, frames = cam(z, *fit(leads, 0.42)[1:]), cam(z, *fit(moved, 0.42)[1:]), [f0, f1]
    elif kind == "push":
        sx, sy, ss = at(subject)
        z0, cx0, cy0 = fit(leads, 0.42)
        z1, _, cy1 = fit([(sx, sy, ss)], 0.62)
        c0, c1, frames = cam(z0, cx0, cy0), cam(max(z1, z0 * 1.15), sx, cy1), [max(sf, emotion - 6), min(ef, emotion + 75)]
    elif kind == "medium":
        sx, sy, ss = at(subject)
        partner = min((at(c) for c in people if c is not subject),
                      key=lambda p: abs(p[0] - sx), default=None)
        z, cx, cy = fit([(sx, sy, ss)] + ([partner] if partner and abs(partner[0] - sx) < 500 * K else []), 0.55)
        drift = (1 if i % 2 else -1) * 0.015 * W / z  # moving hold: alive, never a "move"
        c0, c1 = cam(z, cx - drift, cy), cam(z * 1.02, cx + drift, cy)
    elif leads:
        z, cx, cy = fit(leads, 0.42)
        c0 = c1 = cam(z, cx, cy)
    else:  # scenery or objects only: move across them so the shot is not a still picture; alternate pan / push
        z, cx, cy = fit([], 0.3, focus or [960])
        z = max(z, base * 1.15)  # room to move inside the backdrop
        if prev and prev["shot"] == "pan":
            kind, why = "drift-in", "no one in shot, after a pan: ease in on the scenery"
            c0, c1 = cam(z, cx, cy), cam(z * 1.12, cx, cy)
        else:
            kind, why = "pan", "no one in shot: travel across the scenery"
            span = (1 if i % 2 else -1) * 0.06 * W / z
            c0, c1 = cam(z, cx - span, cy), cam(z, cx + span, cy)
            if c0 == c1:  # pinned at the edge of the backdrop: ease in instead
                kind, c1 = "drift-in", cam(z * 1.12, cx, cy)
    note = {"shot": kind, "why": why, "subject": subject["asset"] if subject else None}
    return c0, c1, frames, note


def align(say: str, heard: list[dict], t0: float, t1: float) -> list[dict]:
    """Script words with times borrowed from Whisper (which misspells names, e.g. "O Show" for Osho)."""
    norm = lambda w: re.sub(r"[^a-z0-9]", "", w.lower())
    words = say.split()
    times: list = [None] * len(words)
    sm = difflib.SequenceMatcher(None, [norm(w) for w in words], [norm(h["word"]) for h in heard], autojunk=False)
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


def captions(words: list[dict], t0: float, t1: float, fr: dict) -> list[dict]:
    blocks, cur = [], []
    for w in (w for w in words if t0 <= w["start"] < t1):
        if cur and (len(cur) >= fr["cc_words"] or w["start"] - cur[-1]["end"] > 0.6 or (len(cur) >= 3 and cur[-1]["word"][-1:] in ".,?!;:")):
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
        out.append({"text": " ".join(x["word"] for x in b), "x": fr["W"] / 2, "y": fr["cc_y"], "enter_frame": enter,
                    "exit_frame": exit_, "style": "cc", "animation": "none",
                    "words": [max(F(x["start"]) for x in b[:k + 1]) for k in range(len(b))]})  # never step backwards
    return out


def build(video: str) -> tuple[dict, list[dict]]:
    """(manifest, storyboard): the storyboard is one reviewable line of intent per shot."""
    vdir = ROOT / "videos" / video
    src = json.loads((vdir / "source.json").read_text(encoding="utf-8"))
    timing = json.loads((vdir / "beats.json").read_text(encoding="utf-8"))
    words = json.loads((vdir / "timestamps.json").read_text(encoding="utf-8"))["words"]
    spoken = timing["beats"]
    fr = FRAMES[src.get("frame", "long")]
    flat = [(ci, bi, b) for ci, ch in enumerate(src["chapters"]) for bi, b in enumerate(ch["beats"])]
    if [(ci, bi) for ci, bi, _ in flat] != [(t["chapter"], t["beat"]) for t in spoken]:
        raise SystemExit(f"{video}: beats.json does not match source.json; re-run workflow 1")
    # a scene starts at its chapter start (holding the title card) or at its beat; ends where the next begins
    starts = []
    prev_end = 0.0
    for (ci, bi, _), t in zip(flat, spoken):
        starts.append(prev_end if bi == 0 else t["start"])
        prev_end = t["end"]
    starts[0] = 0.0
    scenes, notes, carry = [], [], []
    for i, ((ci, bi, beat), t) in enumerate(zip(flat, spoken)):
        s0 = starts[i]
        s1 = starts[i + 1] if i + 1 < len(flat) else timing["duration"]
        sf, ef = F(s0), F(s1)
        sid = f"c{ci + 1:02d}b{bi + 1:02d}"
        heard = [w for w in words if t["start"] - 0.3 <= w["start"] < t["end"] + 0.3]
        said = align(beat["say"], heard, t["start"], t["end"])
        chars, props, focus = build_cast(beat, t["start"], s1, sf, ef, said, sid, fr, carry)
        for x in (NAMES.get(re.sub(r"[^a-z]", "", w["word"].lower())) for w in said):
            if x in PEOPLE:
                carry = [k for k in carry if k != x] + [x]
        new_place = i == 0 or bi == 0 or beat["land"] != flat[i - 1][2]["land"]
        cam0, cam1, cam_frames, note = plan_shot(chars, props, focus, said, new_place, notes[-1] if notes else None, i, sf, ef, fr)
        note.update(id=sid, start=round(s0, 2), end=round(s1, 2), say=beat["say"], place=f"{beat['land']}/{beat.get('sky') or '-'}",
                    cast=[c["asset"] for c in chars if not c["asset"].startswith("crowd")], props=[p["asset"] for p in props],
                    transition="dip" if bi == 0 and ci > 0 else "cut")
        notes.append(note)
        texts = captions(said, s0, s1, fr)
        if bi == 0:
            ch = src["chapters"][ci]
            title, sub = (src["title"], ch["title"] if ch["title"] != src["title"] else ch.get("ref", "")) if ci == 0 \
                else (ch["title"], ch.get("ref", ""))
            card_end = min(F(t["start"] + 0.8), ef)
            texts.insert(0, {"text": title, "x": fr["W"] / 2, "y": fr["title_y"], "enter_frame": sf, "exit_frame": card_end, "style": "title", "animation": "slam" if sf else "none"})
            if sub:
                texts.insert(1, {"text": sub, "x": fr["W"] / 2, "y": fr["title_y"] + 100, "enter_frame": sf, "exit_frame": card_end, "style": "subtitle", "animation": "fade" if sf else "none"})
        if fr["K"] < 1:  # Shorts: keep the story title in the empty sky above the action (after the opening card)
            hs = min(F(t["start"] + 0.8), ef) if ci == 0 and bi == 0 else sf
            if hs < ef:
                texts.append({"text": src["title"], "x": fr["W"] / 2, "y": 330, "enter_frame": hs, "exit_frame": ef,
                              "style": "subtitle", "animation": "fade" if hs > sf else "none"})
        scenes.append({"id": sid, "start_frame": sf, "end_frame": ef, "background": beat["land"], "sky": beat.get("sky"),
                       "fx": beat.get("fx", []), "transition": "dip" if bi == 0 and ci > 0 else "cut", "shot": note["shot"], "camera": cam0, "camera_end": cam1,
                       **({"camera_frames": cam_frames} if cam_frames else {}), "characters": chars,
                       "props": props, "text": texts})
    theme = src.get("theme") or THEMES.get(src.get("channel", "").split("/")[-1], "gospel")
    return {"title": src["title"], "theme": theme, "fps": FPS, "width": fr["W"], "height": fr["H"], "lipsync": None, "scenes": scenes}, notes


def main() -> int:
    if len(sys.argv) != 2 or not re.fullmatch(r"[a-z0-9-]+", sys.argv[1]):
        print("usage: python engine/adapt.py <video_id>", file=sys.stderr)
        return 2
    manifest, storyboard = build(sys.argv[1])
    unknown = sorted({c["asset"] for s in manifest["scenes"] for c in s["characters"] if not (ROOT / f"assets/characters/{c['asset']}.svg").exists()}
                     | {p["asset"] for s in manifest["scenes"] for p in s["props"] if not (ROOT / f"assets/props/{p['asset']}.svg").exists()}
                     | {s["background"] for s in manifest["scenes"] if not (ROOT / f"assets/backgrounds/{s['background']}").is_dir()})
    if unknown:
        print(f"art missing for: {', '.join(unknown)} (add them to assets/build_cutout.py)", file=sys.stderr)
        return 1
    out = ROOT / "videos" / sys.argv[1] / "manifest.json"
    out.write_text(json.dumps(manifest, indent=1) + "\n", encoding="utf-8")
    (out.parent / "storyboard.json").write_text(json.dumps({"title": manifest["title"], "theme": manifest["theme"], "shots": storyboard},
                                                           indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    sc = manifest["scenes"]
    print(f"{out.relative_to(ROOT)}: {len(sc)} scenes, {sc[-1]['end_frame']} frames ({sc[-1]['end_frame'] / FPS / 60:.1f} min)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
