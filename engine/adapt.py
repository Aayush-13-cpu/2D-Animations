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
ASSETS = ROOT / "assets"  # the art always comes from this checkout (tests point ROOT at temporary videos)
FPS, GF = 30, 850  # frame rate, world ground line
# paper engine frames: output size, its ground line, default figure scale, crowd y offset/scale; K maps it to the world
FRAMES = {"long": dict(W=1920, H=1080, GF=850, S0=1.5, CY=-20, CS=0.8, K=1.0, cc_y=968, cc_words=7, title_y=400),
          "short": dict(W=1080, H=1920, GF=1390, S0=1.6, CY=-40, CS=0.9, K=1080 / 1920, cc_words=4, cc_y=1580, title_y=560)}
PEOPLE = {"jesus", "mary", "man", "woman", "elder", "child", "shepherd", "angel", "master", "monk", "seeker",
          "samurai", "nun", "nasruddin", "farmer", "dancer", "widow", "rabbi", "golem", "jack", "herojack", "jane"}
PERIOD = {"victorian": {"gent", "workman", "lady", "maid", "constable", "soldier", "mayor", "duke", "urchin"},
          "prague": {"townsman", "townswoman", "emperor"}}  # the legends' period dress (lore_source sets a beat's era)
PEOPLE |= PERIOD["victorian"] | PERIOD["prague"]
DOOMS = ("doom", "doombot", "doom_ultimate", "doom_1602", "doom_god", "doom_iron", "doom_2099", "doom_6160")
MARVEL = set(DOOMS) | {"victor", "reed", "sue", "ben", "johnny", "cynthia", "werner", "mephisto", "strange"}
PEOPLE |= MARVEL | {"householder", "servant", "king", "pharisee", "beggar", "blind"}
# one person drawn several ways: "Doom" in a shot means whichever Doom (or young Victor) is in it
ROLES = {"householder", "servant", "king", "pharisee", "beggar", "blind"}  # the parables' roles
FAMILY = {"doom": DOOMS + ("victor",), "victor": ("victor",) + DOOMS + ("child",), "reed": ("reed", "doom_6160")}  # child: Victor as a boy
DRESS = {"victorian": {"man": "gent", "woman": "lady", "child": "urchin", "servant": "maid"},
         "prague": {"man": "townsman", "woman": "townswoman", "servant": "townsman"}}
UNIQUE = {"jesus", "master", "angel", "jack", "herojack", "jane", "golem", "rabbi", "nasruddin"} | MARVEL  # never stand-ins
SIZES = {"child": 0.62, "urchin": 0.7, "master": 1.06, "jesus": 1.06, "golem": 2.0, "jack": 1.15, "duke": 1.02,
         "ben": 1.12, "mephisto": 1.1, "doom_god": 1.1, "king": 1.04, **{d: 1.04 for d in DOOMS if d != "doom_god"}}  # the golem: twice a man's height
# performance: (gesture size, tempo) per character. Holy figures and elders move less and slower, a child bigger and
# quicker; every instance also gets a seeded +-8% so two figures of one kind never gesture identically.
PROFILE = {"jesus": (0.85, 1.5), "master": (0.75, 1.6), "angel": (0.9, 1.3), "elder": (0.85, 1.3), "monk": (0.8, 1.4),
           "nun": (0.85, 1.3), "widow": (0.85, 1.3), "child": (1.15, 0.75), "nasruddin": (1.15, 0.9), "dancer": (1.1, 0.8),
           "golem": (1.2, 1.7), "rabbi": (0.85, 1.3), "jack": (1.25, 0.65), "herojack": (1.15, 0.75),
           "mayor": (0.8, 1.4), "duke": (0.8, 1.3), "emperor": (0.8, 1.5), "urchin": (1.15, 0.75), "soldier": (1.0, 0.85),
           "king": (0.8, 1.4), "householder": (0.95, 1.1), "pharisee": (0.85, 1.3), "beggar": (0.9, 1.2), "blind": (0.8, 1.3),
           "mephisto": (1.1, 0.9), "ben": (1.15, 1.2), "johnny": (1.15, 0.8), "strange": (0.9, 1.1), "cynthia": (0.95, 1.1),
           **{d: (0.85, 1.3) for d in DOOMS}}  # Doom: regal, measured  # golem: big and heavy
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
    "read": {"arm_left": -30, "forearm_left": -95, "arm_right": 30, "forearm_right": 95, "head": 12},
    "carry": {"arm_left": -20, "forearm_left": -75, "arm_right": 20, "forearm_right": 75, "head": 4},
    "eat": {"arm_left": 0, "forearm_left": 0, "arm_right": 20, "forearm_right": 150, "head": -3},
    "knead_a": {"arm_left": -30, "forearm_left": -40, "arm_right": 30, "forearm_right": 40, "head": 12},
    "knead_b": {"arm_left": -15, "forearm_left": -70, "arm_right": 15, "forearm_right": 70, "head": 10},
    "wave": {"arm_left": 0, "forearm_left": 0, "arm_right": -155, "forearm_right": -20, "head": -3},
}
LEAP = {"jack": 300, "herojack": 220}  # how high a leap goes (x figure scale); others hop ~30
LEGS_STAND = {"leg_left": 0, "leg_right": 0}
LEGS_SIT = {"leg_left": -75, "leg_right": 75}  # folded inward: reads as cross-legged in front view
LEGS_KNEEL = {"leg_left": -40, "leg_right": 40}
SINK = {"stand": 0, "sit": 28, "kneel": 14}  # how far the hips drop (x figure scale)
# narration word -> cast kind it names (pronouns are resolved to the last named man/woman)
NAMES = {
    "jesus": "jesus", "christ": "jesus", "mary": "mary", "angel": "angel", "angels": "angel", "gabriel": "angel",
    "shepherd": "shepherd", "shepherds": "shepherd", "master": "master", "buddha": "master", "hakuin": "master",
    "teacher": "master", "osho": "master", "monk": "monk", "monks": "monk", "nun": "nun", "seeker": "seeker", "disciple": "seeker",
    "disciples": "seeker", "student": "seeker", "samurai": "samurai", "warrior": "samurai", "nasruddin": "nasruddin",
    "mulla": "nasruddin", "farmer": "farmer", "dancer": "dancer", "widow": "widow", "woman": "woman", "girl": "woman",
    "mother": "woman", "wife": "woman", "daughter": "woman", "sister": "woman", "man": "man", "father": "man",
    "son": "man", "king": "man", "soldier": "soldier", "soldiers": "soldier", "brother": "man", "thief": "man", "professor": "man",
    "fisherman": "man", "fishermen": "man", "child": "child", "boy": "child", "children": "child", "elder": "elder",
    "priest": "elder", "pharisee": "elder", "crowd": "crowd", "crowds": "crowd", "people": "crowd", "everyone": "crowd",
    "villagers": "crowd", "rabbi": "rabbi", "maharal": "rabbi", "loew": "rabbi", "golem": "golem", "yossele": "golem",
    "giant": "golem", "jack": "jack", "jane": "jane", "mob": "crowd", "townspeople": "crowd",
    # people of the gospels, drawn as the generic man / woman of the shot
    "peter": "man", "simon": "man", "andrew": "man", "john": "man", "james": "man", "thomas": "man", "judas": "man",
    "zacchaeus": "man", "lazarus": "man", "leper": "man", "pilate": "man", "herod": "man", "centurion": "man",
    "joseph": "man", "nicodemus": "man", "magdalene": "woman", "martha": "woman",
    "mayor": "mayor", "constable": "constable", "policeman": "constable", "police": "constable", "sentry": "soldier",
    "sentries": "soldier", "guard": "soldier", "guards": "soldier", "duke": "duke", "wellington": "duke", "emperor": "emperor",
    "rudolf": "emperor", "servant": "maid", "maid": "maid", "aristocrat": "gent", "aristocrats": "gent", "gentleman": "gent",
    "gentlemen": "gent", "marquess": "gent", "lucy": "woman", "sisters": "woman", "boys": "child",
    "elisabeth": "elder", "elizabeth": "elder", "simeon": "elder", "anna": "elder",  # the content repos draw the old as elder
    # the banquet parables
    "servants": "servant", "householder": "householder", "host": "householder", "kings": "king", "pharisees": "pharisee",
    "lawyers": "pharisee", "beggar": "beggar", "beggars": "beggar", "lame": "beggar", "maimed": "beggar", "crippled": "beggar",
    "poor": "beggar", "blind": "blind",
    # Doctor Doom's multiverse ("strange" and "thing" are everyday words: Stephen and Grimm name them)
    "doom": "doom", "doombot": "doombot", "doombots": "doombot", "victor": "victor", "von": "victor", "reed": "reed",
    "richards": "reed", "sue": "sue", "susan": "sue", "ben": "ben", "grimm": "ben", "johnny": "johnny", "cynthia": "cynthia",
    "werner": "werner", "mephisto": "mephisto", "stephen": "strange", "valeria": "child", "kristoff": "child",
    "latverians": "crowd", "villagers": "crowd", "baron": "emperor",
}
NAMES["servant"], NAMES["king"] = "servant", "king"  # gospel dress (a Victorian servant is still a maid: DRESS)
FEMALE = {"mary", "woman", "nun", "widow", "dancer", "jane", "lady", "maid", "townswoman", "sue", "cynthia"}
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
    (r"said|says|asked|asks|replied|replies|answered|answers|told|tells|called|calls|whispered|spoke|speaks|"
     r"commanded|ordered|warned|begged|pleaded|chanted|recited|declared|promised", "speak"),
    # dramatic actions: acted only when the words just before name who does them ("night fell" moves no one)
    (r"leapt|leaped|leap|leaps|jumped|jump|jumps|sprang|springs|bounded|vaulted", "jump"),
    (r"struck|strikes|hit|hits|attacked|attacks|seized|seizes|grabbed|grabs|clawed|claws|tore|slashed|smashed|smashes|"
     r"hurled|threw|pushed|punched|lunged|knocked|banged|fired|shot|shoots|aimed", "strike"),
    (r"shaped|shapes|moulded|molded|moulds|molds|sculpted|kneaded|carved|formed", "work"),
    (r"read|reads|reading|wrote|writes|write|written|inscribed|studied|studies", "read"),
    (r"fell|falls|collapsed|collapses|crumbled|crumbles|toppled|fainted|died|dies", "fall"),
    (r"hid|hides|hide|cowered|cowers|crouched|shrank|retreated|backed", "cower"),
    (r"screamed|screams|shrieked|shrieks|yelled|yells|howled|roared|roars", "scream"),
    (r"slept|sleeps|sleeping|asleep", "sleep"), (r"ate|eats|eating|drank|drinks|drinking|tasted", "eat"),
    (r"carried|carries|carry|carrying|bore|hauled|dragged", "carry"), (r"waved|waves|beckoned|beckons", "wave"),
    (r"turned|turns|turning|faced", "look"), (r"opened|opens", "reach"), (r"smiled|smiles|smiling|grinned|grins", "joy"),
]
MUTE = {"golem"}  # cannot speak: its lines (if any) stay with the narrator
DRAMATIC = {"jump", "strike", "fall", "cower", "scream", "sleep", "work", "read", "eat", "carry", "wave"}
VERBS = [(re.compile(rf"^({rx})$"), act) for rx, act in VERBS]
MOUTH = {"a": "D", "e": "C", "i": "C", "o": "E", "u": "F", "y": "C", "m": "A", "b": "A", "p": "A", "f": "G", "v": "G", "l": "H", "w": "F"}


def F(t: float) -> int:
    return max(0, round(t * FPS))


def norm(w: str) -> str:
    return re.sub(r"[^a-z]", "", w.lower())


SPEECH = re.compile(r"^(said|says|say|asked|asks|replied|replies|answered|answers|told|tells|cried|cries|called|calls|"
                    r"whispered|shouted|spoke|speaks|declared|commanded|ordered|warned|begged|pleaded|prayed|wrote|"
                    r"writes|read|reads|sang|sings|chanted|recited|announced|thundered|roared|added|saying|taught|teaches|"
                    r"preached|preaches|saith|spake|answering)$")
OFFSCREEN = {"voice", "voices", "tempter", "satan", "devil", "spirit"}  # speakers never drawn: the narrator reads them
ARCHAIC = re.compile(r"^(thou|thee|thy|thine|ye)$")  # King James second person: someone in the story is speaking


def quote_spans(words: list[str]) -> list[tuple[int, int]]:
    """Quoted speech as (first, last) word indices: a quote mark runs to its pair; a colon after a speech verb
    ("Jesus said: Blessed are ...") to the sentence end. Any other colon ("had made a bet:") is not speech."""
    spans, quote, qmark = [], False, False
    for i, raw in enumerate(words):
        if not quote and raw.endswith(":") and raw[:1] not in "\"“" and not any(SPEECH.match(norm(w)) for w in words[max(0, i - 4):i + 1]):
            continue
        if not quote and raw.endswith(":") and raw[:1] not in "\"“" and words[i + 1:i + 2] and words[i + 1][:1] in "\"“":
            continue  # 'said: "...' - the quote mark on the next word opens it and its pair closes it
        if not quote and (raw[:1] in "\"“" or raw.endswith(":")):
            quote, qmark = True, raw[:1] in "\"“"
            spans.append([i if qmark else i + 1, None])
            if not qmark:
                continue
        if quote and ((qmark and raw.rstrip(".,!?;").endswith(("\"", "”"))) or (not qmark and raw.rstrip("\"”'").endswith((".", "?", "!")))):
            quote, spans[-1][1] = False, i
    if quote:
        spans[-1][1] = len(words) - 1
    taken = {k for a, b in spans if b is not None for k in range(a, b + 1)}
    s0 = 0  # unmarked scripture: a sentence that says thou/thee/ye is speech (after "he said unto her," if any)
    for i, raw in enumerate(words):
        if raw.rstrip("\"”'").endswith((".", "?", "!")) or i == len(words) - 1:
            idx = range(s0, i + 1)
            if any(ARCHAIC.match(norm(words[k])) for k in idx) and not taken & set(idx):
                first = next(k for k in idx if ARCHAIC.match(norm(words[k])))
                colon = [k for k in idx if k < first and words[k].endswith(":")]
                v = next((k for k in idx if SPEECH.match(norm(words[k]))), None)
                c = next((k for k in idx if v is not None and k > v and words[k].endswith(",")), None) if v is not None else None
                a = colon[-1] + 1 if colon else c + 1 if c is not None else s0
                if a <= i:
                    spans.append([a, i])
                    taken |= set(range(a, i + 1))
            s0 = i + 1
    s0 = 0  # unmarked speech with the speaker after it: "I am a policeman, he says." (first person, then "<who> says")
    for i, raw in enumerate(words):
        if raw.rstrip("\"”'").endswith((".", "?", "!")):
            sent = words[s0:i + 1]
            if len(sent) >= 4 and sent[-3].endswith(",") and SPEECH.match(norm(sent[-1])) and norm(sent[-2]) in NAMES.keys() | {"he", "she", "they"} \
                    and any(norm(w) in ("i", "me", "my", "we", "us", "our", "you", "your") for w in sent[:-2]) and not taken & set(range(s0, i + 1)):
                spans.append([s0, i - 2])
            s0 = i + 1
    return sorted((a, b) for a, b in spans if a <= b)


def resolve(kind: str, cast: list[str]) -> str | None:
    """A kind the narration names -> the cast kind it means in this shot (as script_motion's find())."""
    if kind == "crowd":
        return "crowd" if "crowd" in cast else None
    people = [k for k in cast if k in PEOPLE]
    if kind in FAMILY:
        return next((k for k in FAMILY[kind] if k in people), None)
    if kind in people:
        return kind
    if kind in ("man", "woman") or (kind in PEOPLE and kind not in UNIQUE | FEMALE | {"child", "urchin"}):
        # "a man", "the soldier": any adult figure of that sex in the shot plays it (never a child)
        female, role = kind == "woman", kind not in ("man", "woman")  # Jack may be "a man", never "the soldier"
        return next((k for k in people if (k in FEMALE) == female and k not in HOLY and k not in ("child", "urchin")
                     and not (role and k in UNIQUE)), None)
    if kind in HOLY:
        return next((k for k in people if k in HOLY), None)
    if kind in FEMALE:  # Mary drawn as the shot's woman
        return next((k for k in people if k in FEMALE and k not in HOLY), None)
    return None


def quote_speakers(words: list[str], cast: list[str], carry: list[str] = (), dialogue: dict | None = None) -> list[str | None]:
    """Who says each quote (quote_spans order): the person named before it in its sentence, else right after it;
    with `dialogue` (state kept across beats): a line that runs on from the previous beat keeps its speaker, and an
    unattributed line soon after someone else spoke is the other person's reply; else the sentence subject, else
    whoever the story was last about, else the shot's main figure."""
    spans = quote_spans(words)
    if not spans and dialogue is None:
        return []
    people = [k for k in cast if k in PEOPLE]
    main = next((k for k in people if k not in HOLY), people[0] if people else None)
    # a role remembered from earlier ("took the place of a servant") counts only if that role is drawn here
    first = next((h for k in reversed(carry) if (h := (k if k in cast else None) if k in ROLES else resolve(k, cast)) and h != "crowd"), None)
    last = {"m": None, "f": None}
    if first:
        last["f" if first in FEMALE else "m"] = first
    named, sentence_of, sid_ = [], [], 0  # "?" = someone not in the shot (the tempter, a voice from heaven)
    for raw in words:
        lw = norm(raw)
        hit = resolve(NAMES[lw], cast) if lw in NAMES else None
        if hit and hit != "crowd":
            if hit != "child":  # "it", not "he": a child named does not take over the pronoun
                last["f" if hit in FEMALE else "m"] = hit
        elif lw in OFFSCREEN or (lw in NAMES and NAMES[lw] in PEOPLE and raw.lstrip("\"“'(")[:1].isupper()):  # a name not in this shot
            hit = "?"
            last["f" if NAMES.get(lw) in FEMALE else "m"] = "?"
        elif lw in ("he", "him", "his", "himself"):
            hit = last["m"]
        elif lw in ("she", "her", "herself"):
            hit = last["f"]
        named.append(hit)
        sentence_of.append(sid_)
        if raw.rstrip("\"”'").endswith((".", "?", "!")):
            sid_ += 1
    subject_of = {}
    for k, who in enumerate(named):
        if who not in (None, "?") and sentence_of[k] not in subject_of:
            subject_of[sentence_of[k]] = who
    out, d, end = [], dialogue if dialogue is not None else {}, -2
    for q0, q1 in spans:
        if out and q0 == end + 1:  # straight on from the line before (the Lord's Prayer, sentence after sentence)
            out.append(out[-1])
            end = q1
            continue
        end = q1
        before = [named[k] for k in range(q0) if sentence_of[k] == sentence_of[q0] and named[k] not in (None, "crowd")]
        tail = sentence_of[q1] + (1 if words[q1 + 1:q1 + 2] and words[q1 + 1][:1].islower() else 0)  # '"Who?" asked Jesus.'
        after = [named[k] for k in range(q1 + 1, min(len(words), q1 + 6))
                 if named[k] not in (None, "crowd") and sentence_of[q1] <= sentence_of[k] <= tail]
        prev = resolve(d["last"], cast) if d.get("last") else None
        if before or after:
            who = before[-1] if before else after[0]
            who = None if who == "?" else who
        elif prev and q0 == 0 and d.get("open"):  # the same speech carries on into this beat
            who = prev
        elif prev and d.get("age", 9) <= 2 and len(people) >= 2:  # a reply: the other person in the shot
            who = next((k for k in people if k != prev), prev)
        else:  # this sentence's subject, else who the last beat ended on ("When Elisabeth heard ...")
            who = subject_of.get(sentence_of[q0]) or (resolve(d["subject"], cast) if d.get("subject") else None) or first or main
        out.append(who)
        d.update(last=who if who not in ("crowd", None) else d.get("last"), age=0)
    if dialogue is not None:
        dialogue["open"] = bool(spans) and spans[-1][1] == len(words) - 1
        tail = [NAMES[norm(w)] for w, s in zip(words, sentence_of) if s == sentence_of[-1] and NAMES.get(norm(w)) in PEOPLE] if words else []
        if tail:  # who this beat's last sentence is about (as written: they may enter only in the next shot)
            dialogue["subject"] = tail[0]
        if not spans:
            dialogue["age"] = dialogue.get("age", 9) + 1
    return out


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


def script_motion(people: list[dict], crowd: list[dict], words: list[dict], start_f: int, end_f: int, carry: list[str] = (),
                  voiced: list | None = None) -> list[tuple]:
    """Add gestures, expressions and lip movement driven by the narration, timed to the spoken words.

    people: dicts with item (manifest character), kind, x, y (standing feet), s. Adds beats in place.
    carry: characters named in earlier beats, most recent last; "he"/"she" or an unattributed quote at the start of
    this beat means the most recent of them who is in the shot.
    voiced: who narrate.py voiced each quote as (beats.json "quotes"), so the mouth that moves is the voice we hear.
    Returns the spoken lines as (speaker, first frame, last frame) for the shot planner."""
    if not people and not crowd:
        return []
    main = next((p for p in people if p["kind"] not in HOLY), people[0] if people else None)
    last = {"m": None, "f": None}

    def find(kind: str):
        if kind == "crowd":
            return "crowd" if crowd else None
        k = resolve(kind, [p["kind"] for p in people])
        return next((p for p in people if p["kind"] == k), None)

    def add(p, f, **b):
        if start_f <= f <= end_f:
            p["item"]["beats"].append({"frame": f, **b})

    def near(p, f, gap=18):  # the source already animates this character around f
        return any(abs(b["frame"] - f) <= gap and ("pose" in b or "transform" in b) for b in p["item"]["beats"])

    def transient(p, f, pose, hold=40):
        if near(p, f):
            return False
        add(p, f, pose=pose)
        add(p, f + hold, pose=rest_arms(posture(p["item"]["beats"], f)))
        return True

    def set_posture(p, f, new):
        if posture(p["item"]["beats"], f) == new or near(p, f, 30):
            return
        legs = {"stand": LEGS_STAND, "sit": LEGS_SIT, "kneel": LEGS_KNEEL}[new]
        add(p, f, ease=12, pose={**legs, **rest_arms(new)}, transform={"y": p["y"] + SINK[new] * p["s"]})

    def other(p):  # the nearest figure to `p`: who an action is aimed at
        return min((q for q in people if q is not p), key=lambda q: abs(q["x"] - p["x"]), default=None)

    first = next((h for k in reversed(carry) if (h := find(k)) and h != "crowd"), None)
    if first and first != "crowd":
        last["f" if first["kind"] in FEMALE else "m"] = first
    # who each word names (names and he/she), then the sentence subject = the first character a sentence names
    named = []
    for w in words:
        lw = norm(w["word"])
        hit = find(NAMES[lw]) if lw in NAMES else None
        if hit and hit != "crowd" and hit["kind"] != "child":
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

    raw_words = [w["word"] for w in words]
    spans = quote_spans(raw_words)
    kinds = [v.get("speaker") for v in voiced] if voiced and len(voiced) == len(spans) else \
        quote_speakers(raw_words, [p["kind"] for p in people] + (["crowd"] if crowd else []), carry)
    spoken = [(find(k) if k else None, words[q0:q1 + 1]) for k, (q0, q1) in zip(kinds, spans)]
    in_quote = {k for q0, q1 in spans for k in range(q0, q1 + 1)}

    subject, stepped = main, set()
    for i, w in enumerate(words):
        raw, f = w["word"], F(w["start"])
        lw = norm(raw)
        subject = subject_of.get(sentence_of[i], subject)
        if raw.endswith(":") and i + 1 in in_quote and i not in in_quote:
            continue  # "said:" introduces the quote; the lip movement is the gesture
        act = next((a for rx, a in VERBS if rx.match(lw)), None)
        who = subject if subject is not None else main
        if not act or who is None:
            continue
        if act in DRAMATIC:  # only when the words just before name who does it
            who = next((named[k] for k in range(i - 1, max(-1, i - 4), -1) if named[k] is not None), None)
            if who is None or i in in_quote:
                continue
        if who == "crowd":
            if act in ("joy", "raise", "fear", "surprise", "scream", "cower"):
                for k, c in enumerate(crowd):
                    c["beats"] += [b for b in ({"frame": f + k % 5, "pose": POSES["raise" if act in ("joy", "raise") else "fear"]},
                                               {"frame": f + 36 + k % 5, "pose": POSES["rest"]}) if start_f <= b["frame"] <= end_f]
            continue
        s, standing = who["s"], posture(who["item"]["beats"], f) == "stand"
        if act in ("pray", "raise", "reach", "bless", "embrace", "read", "carry", "eat"):
            transient(who, f, POSES[act], {"pray": 70, "read": 70, "carry": 70}.get(act, 42))
        elif act in ("kneel", "sit", "stand"):
            set_posture(who, f, act)
        elif act == "bow":
            transient(who, f, {**POSES["pray"], "head": 12}, 36)
        elif act in ("sad", "fear", "anger", "surprise", "joy", "calm"):
            add(who, f, expression={"sad": "worried", "fear": "shocked", "anger": "angry", "surprise": "shocked",
                                    "joy": "happy", "calm": "calm"}[act])
            if act == "sad":
                transient(who, f, POSES["sad"], 60)
            elif act == "fear":
                transient(who, f, POSES["fear"], 45)
            elif act == "joy":
                transient(who, f, POSES["raise"], 30)
                if standing and not near(who, f, 6):
                    add(who, f + 2, ease=5, transform={"y": who["y"] - 12 * s})
                    add(who, f + 9, ease=6, transform={"y": who["y"]})
            add(who, f + 75, expression="neutral")  # a feeling passes; the next one can land
        elif act == "listen":
            transient(who, f, {"head": 9}, 45)
        elif act in ("nod", "shake"):
            a = 7 if act == "nod" else -7
            for k, d in enumerate((a, -a if act == "shake" else -1, a, 0)):
                add(who, f + k * 6, ease=5, pose={"head": d})
        elif act == "look":
            o = other(who)
            if o:
                transient(who, f, {"head": -6 if o["x"] > who["x"] else 6}, 50)
        elif act == "jump" and standing and not near(who, f, 24):
            up = LEAP.get(who["kind"], 30) * s
            add(who, f, ease=4, pose={"leg_left": 12, "leg_right": -12, **POSES["fear"]}, transform={"y": who["y"] + 6 * s})
            add(who, f + 4, ease=10, pose={"leg_left": -25, "leg_right": 25, **POSES["raise"]}, transform={"y": who["y"] - up})
            add(who, f + 22, ease=9, transform={"y": who["y"]})
            add(who, f + 31, ease=6, pose={**LEGS_STAND, **POSES["rest"]})
        elif act == "strike" and standing and not near(who, f, 20):
            o = other(who)
            d = 1 if (o["x"] if o else 1920) > who["x"] else -1
            arm = {"arm_right": -95, "forearm_right": -10} if d > 0 else {"arm_left": 95, "forearm_left": 10}
            add(who, f - 4, ease=4, pose={"arm_right": 20, "arm_left": -20, "head": -4})  # wind-up
            add(who, f, ease=3, pose=arm, transform={"x": who["x"] + 24 * s * d})
            add(who, f + 16, ease=10, pose=POSES["rest"], transform={"x": who["x"]})
            if o and not near(o, f + 3, 10):
                add(o, f + 3, ease=4, expression="shocked", pose=POSES["fear"], transform={"x": o["x"] + 18 * o["s"] * d})
                add(o, f + 30, ease=12, pose=rest_arms(posture(o["item"]["beats"], f)), transform={"x": o["x"]})
                add(o, f + 90, expression="neutral")
        elif act == "work" and not near(who, f, 30):
            for k in range(6):
                add(who, f + k * 10, ease=8, pose=POSES["knead_a" if k % 2 else "knead_b"])
            add(who, f + 62, ease=10, pose=rest_arms(posture(who["item"]["beats"], f)))
        elif act == "fall" and not near(who, f, 20):
            d = -1 if who["x"] >= 960 else 1
            add(who, f, ease=4, expression="shocked", pose=POSES["fear"])
            add(who, f + 6, ease=12, transform={"rotation": 82 * d, "y": who["y"] - 30 * s}, pose=POSES["rest"])
            add(who, f + 20, expression="calm")
        elif act == "cower" and not near(who, f, 20):
            o = other(who)
            d = -1 if o and o["x"] > who["x"] else 1
            add(who, f, ease=6, expression="shocked", pose={**POSES["fear"], "head": 8}, transform={"x": who["x"] + 22 * s * d, "y": who["y"] + 8 * s})
            add(who, f + 60, ease=14, pose=rest_arms(posture(who["item"]["beats"], f)), transform={"x": who["x"], "y": who["y"]})
            add(who, f + 90, expression="neutral")
        elif act == "scream":
            add(who, f, expression="shocked", mouth="D")
            add(who, f + 20, mouth="X")
            transient(who, f, POSES["fear"], 40)
        elif act == "sleep" and not near(who, f, 20):
            add(who, f, ease=14, expression="calm", transform={"rotation": -90, "y": who["y"] - 40 * s})
        elif act == "wave" and not near(who, f, 20):
            for k in range(4):
                add(who, f + k * 7, ease=6, pose={**POSES["wave"], "forearm_right": -35 if k % 2 else -5})
            add(who, f + 34, ease=10, pose=rest_arms(posture(who["item"]["beats"], f)))
        elif act in ("step", "run") and id(who) not in stepped and standing:
            if any("x" in (b.get("transform") or {}) for b in who["item"]["beats"]):
                continue  # the source already walks this character
            stepped.add(id(who))
            dur = 40 if act == "step" else 24
            dx = (100 if act == "step" else 200) * s * (1 if who["x"] < 960 else -1)
            add(who, f, ease=dur, transform={"x": who["x"] + dx}, gait="walk" if act == "step" else "run")
        elif act == "speak":
            transient(who, f, POSES["open"], 30)

    talk = []
    for speaker, ws in spoken:  # lip movement on quoted words, hands talking along; listeners turn and react
        if not speaker or speaker == "crowd" or not ws or speaker["kind"] in MUTE:
            continue
        for k, w in enumerate(ws):
            f0, f1 = F(w["start"]), F(w["end"])
            letters = norm(w["word"]) or "a"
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
        end_mark = ws[-1]["word"].rstrip("\"”'")[-1:]
        for n_, q in enumerate(p for p in people if p is not speaker and p["kind"] not in MUTE):
            toward = -6 if speaker["x"] > q["x"] else 6  # head tips toward the speaker while listening
            if not near(q, g0 + 4 + 3 * n_, 12):
                add(q, g0 + 4 + 3 * n_, ease=14, pose={"head": toward})
            if end_mark in "!?" and not near(q, g1 + 4, 12):
                add(q, g1 + 4, expression="shocked")
                add(q, g1 + 60, expression="neutral")
            elif not near(q, g1 + 6, 12):  # a small nod: heard
                for k, d in enumerate((5, -1, 4, 0)):
                    add(q, g1 + 6 + 3 * n_ + k * 6, ease=5, pose={"head": d})
        talk.append((speaker["item"], g0, g1))

    for k, p in enumerate(people):  # small life between bigger moves: head tilts and weight shifts
        for n, g in enumerate(range(start_f + 20 + 11 * k, end_f - 20, 80)):
            if not near(p, g, 26):
                add(p, g, ease=20, pose={"head": 3 if n % 2 else -3, "torso": 1.2 if n % 2 else -1.2})
    for k, c in enumerate(crowd):
        for n, g in enumerate(range(start_f + (k * 17) % 90, end_f - 10, 90)):  # stays inside the scene
            c["beats"].append({"frame": g, "ease": 20, "pose": {"head": 4 if (n + k) % 2 else -4}})
    return talk


def script_cast(beat: dict, fr: dict | None = None) -> list[dict]:
    """What the script demands that the staging lacks: a person the narration makes do something ("the soldiers fired",
    "Lucy screamed") or an object it names ("she lit a candle"), as extra cast entries placed in free spots. Lore
    beats dress them in their era. "_mention" is the word index; adapt brings them in on that word (narrate.py uses
    the kinds only, so voices and figures agree)."""
    fr = fr or FRAMES["long"]
    words, era, W = beat["say"].split(), beat.get("era"), fr["W"]
    cast = beat.get("cast", [])
    kinds = [c["k"] for c in cast]
    taken = [c.get("x", W / 2) for c in cast if c["k"] in PEOPLE or c["k"] == "crowd"]
    inq = {k for a, b in quote_spans(words) for k in range(a, b + 1)}
    out = []

    def slot():
        x = next((W * f for f in (0.27, 0.73, 0.16, 0.84, 0.5) if all(abs(W * f - t) >= 0.12 * W for t in taken)), None)
        if x is not None:
            taken.append(x)
        return x

    for k, w in enumerate(words):
        kind = NAMES.get(norm(w))
        if k in inq or kind not in PEOPLE or kind in HOLY or resolve(kind, kinds) or len(out) >= 2:
            continue
        if kind in MARVEL and not w[:1].isupper():
            continue  # "a sense of doom" is not Doctor Doom
        if not any(rx.match(norm(v)) and a not in ("speak", "listen") for v in words[k + 1:k + 5] for rx, a in VERBS):
            continue  # only someone the sentence makes act
        if {norm(v) for v in words[max(0, k - 3):k]} & {"like", "way", "as", "than", "if"}:
            continue  # a simile ("the way a child runs"), not someone in the scene
        if kind in PERIOD["victorian"] | PERIOD["prague"] and kind not in PERIOD.get(era, ()):
            kind = "woman" if kind in FEMALE else "man"  # no redcoats in Galilee
        kind = DRESS.get(era, {}).get(kind, kind)
        x = slot()
        if x is not None and kind not in kinds:
            out.append({"k": kind, "x": round(x), "_mention": k, **({"flip": True} if x > W / 2 else {})})
            kinds.append(kind)
    props = 0
    for k, w in enumerate(words):
        if k in inq or props >= 2:
            continue
        hit = next((a for a, rx in PROP_WORDS.items() if a not in ("blue_fire", "stone", "fire") and re.fullmatch(rx, norm(w))), None)
        if hit and hit not in kinds and (ASSETS / f"props/{hit}.svg").exists():
            x = slot()
            if x is not None:
                out.append({"k": hit, "x": round(x), "s": 1.2, "_mention": k})
                kinds.append(hit)
                props += 1
    return out


def build_cast(beat: dict, t0: float, t1: float, start_f: int, end_f: int, words: list[dict], sid: str, fr: dict,
               carry: list[str] = (), voiced: list | None = None):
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
            prefix = {"victorian": "crowd_v", "prague": "crowd_p"}.get(c.get("era"), "crowd_")  # period dress
            for i in range(n):
                h = (i * 7919 + len(sid) * 31) % 97 / 97  # deterministic jitter
                fx = x + (i - (n - 1) / 2) * 62 * cs + (h - 0.5) * 20
                characters.append({"id": f"{sid}-crowd{j}-{i}", "asset": f"{prefix}{1 + (i + j) % 6}", "z": cy + h * 14 - 30,
                                   "rig": {"transform": {"x": fx, "y": cy + h * 14, "scale": cs * (0.85 + 0.25 * h)}},
                                   "animation": "none", "beats": []})
                crowd.append(characters[-1])
            focus.append(x)
            continue
        if kind in PEOPLE:
            s *= SIZES.get(kind, 1.0)
            if y < GF - 60 and "in" not in c:  # perched up high (in a tree, on a roof): in front of the props
                z += 2000
        if "_mention" in c and words[c["_mention"]:]:  # brought in by the script: enters on the word that calls for it
            at = words[c["_mention"]]["start"] - t0 - 0.4
            c = {**c, "acts": [{"do": "appear", "at": at}] if at > 1.5 else []}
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
    talk = script_motion(people, crowd, words, start_f, end_f, carry, voiced)
    for p_ in (p_ for p_ in people if p_["kind"] == "jack"):  # Spring-heeled Jack breathes blue and white fire
        fired = set()
        for k, w in enumerate(words):
            f = F(w["start"])
            if re.fullmatch(r"fire|flames?|flamed|flame", norm(w["word"])) and start_f <= f < end_f - 10 and f // 90 not in fired:
                fired.add(f // 90)
                o = min((q for q in people if q is not p_), key=lambda q: abs(q["x"] - p_["x"]), default=None)
                d = 1 if (o["x"] if o else 1920) > p_["x"] else -1
                props.append({"id": f"{p_['item']['id']}-fire{k}", "asset": "blue_fire", "flip": d < 0, "z": p_["item"]["z"] + 1,
                              "transform": {"x": p_["x"] + 16 * p_["s"] * d, "y": p_["y"] - 114 * p_["s"], "scale": p_["s"]},
                              "enter_frame": f, "exit_frame": min(end_f, f + 45), "animation": "pop", "idle": "flicker", "beats": []})
                p_["item"]["beats"].append({"frame": f, "expression": "angry", "pose": {"head": -8 * d}})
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
    return characters, props, focus, talk


EMOTION = {"sad", "fear", "anger", "surprise", "joy"}


PACE = {"lore": (1.8, 4.5), "gospel": (2.3, 5.5), "zen": (3.2, 7.5), "war": (2.2, 5.5)}  # seconds per shot: min, max
# long videos cut faster: a 16:9 frame holds smaller figures, so it has to keep moving (Shorts keep PACE)
PACE_LONG = {"lore": (1.6, 3.6), "gospel": (2.0, 4.2), "zen": (2.4, 5.0), "war": (2.0, 4.5)}
EST_MAX = 3.0  # seconds an establishing shot holds before cutting in to the people
JOIN = {"and", "but", "then", "when", "while", "so", "until", "because", "as", "who", "which"}
PROP_WORDS = {"lamp": r"lamps?|lanterns?", "candle": r"candles?", "scroll": r"scrolls?|parchment|shem|letters?|books?",
              "fire": r"fires?|flames?|bonfire", "bread": r"bread|loaf|loaves", "cup": r"cup|chalice|wine",
              "cross": r"cross", "net": r"nets?", "boat": r"boats?", "bell": r"bells?", "drum": r"drums?",
              "mirror": r"mirror", "bucket": r"bucket", "stone": r"stone|boulder", "lotus": r"lotus|flower",
              "sheep": r"sheep|lambs?|flock", "donkey": r"donkey", "manger": r"manger", "tomb": r"tomb|grave",
              "table": r"table|desk", "blue_fire": r"fire|flames?"}
_VB = {}


def prop_box(asset: str) -> tuple[float, float]:
    """(width, height) of a prop's art, from its SVG viewBox."""
    if asset not in _VB:
        m = re.search(r'viewBox="[-\d.]+ [-\d.]+ ([\d.]+) ([\d.]+)"', (ASSETS / f"props/{asset}.svg").read_text())
        _VB[asset] = (float(m.group(1)), float(m.group(2))) if m else (120.0, 120.0)
    return _VB[asset]


def segments(said: list[dict], sf: int, ef: int, theme: str, pace: dict = PACE) -> list[tuple[int, int, int, int]]:
    """Cut points inside one narrated beat: at sentence ends, where quoted speech starts or stops, and in long
    sentences at the comma nearest the middle. Returns (first word, last word, start frame, end frame) per shot;
    shots shorter than the theme's minimum join their neighbour."""
    lo, hi = pace.get(theme, pace["gospel"])
    if not said:
        return [(0, -1, sf, ef)]
    inq = {k for q0, q1 in quote_spans([w["word"] for w in said]) for k in range(q0, q1 + 1)}
    cuts = [0]
    for k in range(1, len(said)):
        prev = said[k - 1]["word"]
        if prev.rstrip("\"”'").endswith((".", "?", "!", ";")) or (k in inq) != (k - 1 in inq):
            cuts.append(k)
    groups = [list(range(a, b)) for a, b in zip(cuts, cuts[1:] + [len(said)])]
    def cut(g):  # a long sentence splits at the comma (else the "and"/"but"...) nearest its middle, until it fits
        dur = said[g[-1]]["end"] - said[g[0]]["start"]
        if dur <= hi or len(g) < 6:
            return [g]
        inner = [k for k in g[2:-2] if (k in inq) == (g[0] in inq)]
        at = [k for k in inner if said[k]["word"].endswith((",", ";"))] or [k - 1 for k in inner if norm(said[k]["word"]) in JOIN]
        if not at:
            return [g]
        t0, t1 = said[g[0]]["start"], said[g[-1]]["end"]
        at = [k for k in at if said[k]["end"] - t0 >= lo and t1 - said[k + 1]["start"] >= lo]  # both halves a real shot
        if not at:
            return [g]
        mid = t0 + dur / 2
        c = min(at, key=lambda k: abs(said[k]["end"] - mid))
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


def plan_coverage(chars: list, props: list, focus: list[float], said: list[dict], talk: list, new_place: bool,
                  prev: dict | None, i: int, sf: int, ef: int, fr: dict, theme: str) -> tuple[list[dict], list[dict]]:
    """Cover one beat like a film editor: cut it into shots at its sentences and quotes, and pick each shot from what
    those words do.

    establishing  first shot in a new place: wide on everything, a slow pull-back reveal
    tracking      someone walks: follow them for the length of the walk
    close         quoted speech: the speaker, head and shoulders (a long quote cuts to the listener and back)
    reaction      the listener, while a long quote runs on
    insert        the words name an object in the shot: cut in on it
    push          an emotional word: move in from medium to close on the subject, on that word
    medium        an action or a named person: the subject (and who they face), knees up
    full          otherwise: the people framed full-figure, held still
    pan/drift-in  no one in the shot: travel across or ease into the scenery
    Two shots in a row never have the same size on the same subject (no jump cuts).
    Returns the shots (start_frame, kind, camera, camera_end, camera_frames) and one storyboard note per shot."""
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

    def close(c) -> tuple[float, float, float]:  # head and shoulders: the top ~70% of the figure fills the frame
        x, y, s = at(c)
        z = max(base, min(1.45 * H / (200 * s), W / (150 * s), 4.2 / K))
        top = y - 195 * s
        return z, x, top + 0.42 * H / z

    def cam(z: float, cx: float, cy: float) -> dict:  # keep the 2400x1080 backdrop covering the frame
        mx, my = max(0.0, 1200 - W / (2 * z) - 0.5), max(0.0, 540 - H / (2 * z) - 0.5)
        return {"x": round(max(-mx, min(mx, cx - 960)), 1), "y": round(max(-my, min(my, cy - 540)), 1),
                "zoom": round(z, 3), "easing": "easeInOutCubic"}

    leads = [at(c) for c in people]
    lw = [norm(w["word"]) for w in said]
    named_all = [resolve(NAMES[w], [c["asset"] for c in people]) for w in lw if w in NAMES]
    main = next((c for k in named_all for c in people if c["asset"] == k), None) or \
        next((c for c in people if c["asset"] not in HOLY), None) or next(iter(people), None)
    walk = next(((b["frame"], b["frame"] + (b.get("ease") or 8), c, b["transform"]["x"])
                 for c in people for b in c["beats"] if b.get("gait") and "x" in (b.get("transform") or {})), None)
    shots, notes, last = [], [], (prev["shot"], prev["subject"]) if prev else (None, None)
    pace = PACE if K < 1 else PACE_LONG
    if not people:  # an empty set: fewer, longer moves (pan, drift in, drift out), never one long still
        pace = {k: (max(lo, 3.0), max(hi, 6.0)) for k, (lo, hi) in pace.items()}
    segs = segments(said, sf, ef, theme, pace)
    if people and new_place and (not prev or prev["shot"] != "establishing") and segs[0][3] - segs[0][2] > (EST_MAX + 2) * FPS:
        w0, w1, a, b = segs[0]  # hold the wide shot ~3 s, then cut in to the people for the rest of the line
        k = next((k for k in range(w0 + 1, w1 + 1) if F(said[k]["start"]) >= a + EST_MAX * FPS), None)
        if k is not None:
            segs = [(w0, k - 1, a, F(said[k]["start"]) - 3), (k, w1, F(said[k]["start"]) - 3, b)] + list(segs[1:])
    for n, (w0, w1, s0, s1) in enumerate(segs):
        words = said[w0:w1 + 1] if w1 >= w0 else []
        wl = lw[w0:w1 + 1] if w1 >= w0 else []
        kinds_here = [c["asset"] for c in people]
        named = [c for k in (resolve(NAMES[w], kinds_here) for w in wl if w in NAMES) if k for c in people if c["asset"] == k][:1]
        subject = named[0] if named else main
        speaker = next((it for it, g0, g1 in talk if g0 < s1 - 6 and g1 > s0 + 6), None)
        emotion = next((F(w["start"]) for w, x in zip(words, wl) for rx, a in VERBS if a in EMOTION and rx.match(x)), None)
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
        elif emotion is not None and subject is not None and s1 - emotion > 20 and last[0] != "push":
            kind, why = "push", f"emotional beat on {subject['asset']}: move in on the word"
            frames = [max(s0, emotion - 6), min(s1, emotion + 75)]
        elif (acting or named) and subject is not None:
            subj = acting if acting is not None and not named else subject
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
            z = max(base, min(H * 0.5 / (ph * s), W * 0.5 / (pw * s), 4.0 / K))
            c0, c1 = cam(z, x, y - ph * s * 0.45), cam(z * 1.08, x, y - ph * s * 0.45)
        elif kind == "push":
            z0, cx0, cy0 = fit([at(subject)], 0.62)
            z1, cx1, cy1 = close(subject)
            c0, c1 = cam(z0, at(subject)[0], cy0), cam(max(z1, z0 * 1.15), cx1, cy1)
        elif kind == "medium":
            sx, sy, ss = at(subj)
            partner = min((at(c) for c in people if c is not subj), key=lambda p: abs(p[0] - sx), default=None)
            z, cx, cy = fit([(sx, sy, ss)] + ([partner] if partner and abs(partner[0] - sx) < 500 * K else []), 0.62 if K < 1 else 0.7)
            drift = (1 if (i + n) % 2 else -1) * 0.015 * W / z  # moving hold: alive, never a "move"
            c0, c1 = cam(z, cx - drift, cy), cam(z * 1.02, cx + drift, cy)
        elif leads:
            z, cx, cy = fit(leads, 0.42 if K < 1 else 0.52)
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
                      "say": " ".join(w["word"] for w in words)})
        last = (kind, sub_name)
    return shots, notes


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
    theme = src.get("theme") or THEMES.get(src.get("channel", "").split("/")[-1], "gospel")
    scenes, notes, carry = [], [], []
    for i, ((ci, bi, beat), t) in enumerate(zip(flat, spoken)):
        s0 = starts[i]
        s1 = starts[i + 1] if i + 1 < len(flat) else timing["duration"]
        sf, ef = F(s0), F(s1)
        sid = f"c{ci + 1:02d}b{bi + 1:02d}"
        heard = [w for w in words if t["start"] - 0.3 <= w["start"] < t["end"] + 0.3]
        said = align(beat["say"], heard, t["start"], t["end"])
        beat = {**beat, "cast": beat.get("cast", []) + script_cast(beat, fr)}
        chars, props, focus, talk = build_cast(beat, t["start"], s1, sf, ef, said, sid, fr, carry, t.get("quotes"))
        for x in (NAMES.get(re.sub(r"[^a-z]", "", w["word"].lower())) for w in said):
            if x in PEOPLE:
                carry = [k for k in carry if k != x] + [x]
        new_place = i == 0 or bi == 0 or beat["land"] != flat[i - 1][2]["land"]
        shots, shot_notes = plan_coverage(chars, props, focus, said, talk, new_place, notes[-1] if notes else None,
                                          i, sf, ef, fr, theme)
        for k, note in enumerate(shot_notes):
            note.update(id=sid if k == 0 else f"{sid}.{k + 1}", place=f"{beat['land']}/{beat.get('sky') or '-'}",
                        cast=[c["asset"] for c in chars if not c["asset"].startswith("crowd")], props=[p["asset"] for p in props],
                        transition=("dip" if bi == 0 and ci > 0 else "cut") if k == 0 else "cut")
        notes += shot_notes
        texts = captions(said, s0, s1, fr)
        if bi == 0:
            ch = src["chapters"][ci]
            title, sub = (src["title"], ch["title"] if ch["title"] != src["title"] else ch.get("ref", "")) if ci == 0 \
                else (ch["title"], ch.get("ref", ""))
            card_end = min(F(t["start"] + 0.8), ef)
            card = {"card": True} if fr["K"] == 1 else {}  # long videos: a full-frame chapter card, never over a face
            texts.insert(0, {"text": title, "x": fr["W"] / 2, "y": fr["title_y"] + (140 if card else 0), "enter_frame": sf, "exit_frame": card_end, "style": "title", "animation": ("slam" if theme in ("lore", "war") else "fade") if sf else "none", **card})
            if sub:
                texts.insert(1, {"text": sub, "x": fr["W"] / 2, "y": fr["title_y"] + 100 + (140 if card else 0), "enter_frame": sf, "exit_frame": card_end, "style": "subtitle", "animation": "fade" if sf else "none"})
        if fr["K"] < 1:  # Shorts: keep the story title in the empty sky above the action (after the opening card)
            hs = min(F(t["start"] + 0.8), ef) if ci == 0 and bi == 0 else sf
            if hs < ef:
                texts.append({"text": src["title"], "x": fr["W"] / 2, "y": 330, "enter_frame": hs, "exit_frame": ef,
                              "style": "subtitle", "animation": "fade" if hs > sf else "none"})
        scenes.append({"id": sid, "start_frame": sf, "end_frame": ef, "background": beat["land"], "sky": beat.get("sky"),
                       "fx": beat.get("fx", []), "transition": "dip" if bi == 0 and ci > 0 else "cut", "shot": shots[0]["shot"],
                       "camera": shots[0]["camera"], "camera_end": shots[0]["camera_end"],
                       **({"camera_frames": shots[0]["camera_frames"]} if "camera_frames" in shots[0] else {}),
                       **({"shots": shots} if len(shots) > 1 or shots[0].get("focus") else {}), "characters": chars,
                       "props": props, "text": texts})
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
