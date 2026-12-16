"""The script format: <genre>/videos/<id>/script.json, one per video, the only file a writer authors.

Each genre has its own format (gospel/1, zen/1, lore/1): a character bible (who everyone is, how they look, move and
sound) and the story as chapters -> scenes -> lines. A line is one sentence (or one spoken utterance) and says who
speaks it (`by`), who acts it out (`actors`), how each of them feels (`emotion`, with `intensity` 1-3) and what they
do (`action`). narrate.py voices the lines, adapt.py stages them; nothing is guessed from the wording.

python schemas/script_schema.py <video_id>...   validate and print each script's size and running time
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Literal, NamedTuple

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
WPM = 170  # narration pace incl. gaps (Kokoro x0.95 measured 161-174 words a minute on 3 videos, 2026-12-04)

# Feelings a face and body can show. stage.html FACE and adapt.EMOTION_BODY draw each one (a test keeps them in step).
EMOTIONS = ("neutral", "calm", "serene", "happy", "joy", "love", "hope", "awe", "curious", "amused", "surprise",
            "shocked", "fear", "worried", "sad", "grief", "shame", "weary", "despair", "angry", "rage", "contempt",
            "pride", "cunning", "determined", "menace")
Emotion = Literal[EMOTIONS]  # type: ignore[valid-type]
# What a character does on a line ("walk:900" = to that x; steps() below: targets, exact words, several in a row)
ACTIONS = ("pray", "kneel", "bow", "sit", "stand", "raise", "reach", "point", "bless", "embrace", "nod", "shake", "look",
           "listen", "jump", "strike", "work", "read", "fall", "cower", "scream", "sleep", "eat", "carry", "wave", "walk",
           "run", "appear", "vanish", "lie", "laugh", "weep", "meditate",
           "hold", "shoulder", "give", "drop", "ride", "sweep", "dance", "hug", "fly", "land", "dash", "blast", "punch", "power",
           "hang", "throw", "swim", "sink", "rise", "wear", "tear", "ears", "touch", "pour")
PROP_ACTIONS = {"hold", "shoulder", "give", "drop", "ride", "throw", "wear"}  # need a prop: "hold:coin" (give hands it to the line's `to`)
# How someone or something comes on and goes off on a line's cue ("id" or "id:how"; first listed how is the default)
ENTERS = {"person": ("walk", "run", "appear", "fly", "lower"), "prop": ("pop", "fade", "walk", "run", "fly", "land", "lower")}
EXITS = {"person": ("walk", "run", "vanish", "fly", "fall"), "prop": ("vanish", "walk", "run", "fly", "fall", "takeoff")}
# Things the words name that must be on screen (a prop of one of these arts), or listed in the line's `offscreen`
DEMANDS = {r"sheep|lambs?|flocks?|ewes?": {"sheep", "flock", "lamb"}, r"coins?|silver|purse|denarii|drachmas?": {"coin", "coins", "purse"},
           r"lamps?|lanterns?": {"lamp"}, r"candles?": {"candle"}, r"fires?|flames?|bonfire": {"fire", "bonfire", "firecoals", "burningbush", "torch"},
           r"bread|loaf|loaves": {"bread"}, r"cups?|chalice|wine": {"cup", "jar", "teacup", "teacup_full"}, r"boats?|ships?": {"boat", "hull"}, r"rafts?": {"raft"}, r"elephants?": {"elephant"}, r"lutes?": {"lute"},
           r"nets?": {"net"}, r"crowns?": {"crown", "crown_gold"}, r"scrolls?|letters?|deeds?": {"scroll", "creed", "codex", "letter"}, r"pigs?|swine|pods": {"pig", "pods"},
           r"donkeys?": {"donkey"}, r"ox|oxen|calf": {"oxen", "calf", "oxcart", "beef"}, r"tables?|feast": {"table", "desk", "lowtable"}, r"bells?": {"bell"},
           r"drums?": {"drum"}, r"mirrors?": {"mirror", "mirror_tall"}, r"ropes?|thread": {"rope", "tether"}, r"tombs?": {"tomb"}, r"buses": {"bus"}, r"fish": {"fish"},
           r"brooms?|sweeps?": {"broom"}, r"robes?": {"robe"}, r"rings?": {"ring"}, r"teapot|tea": {"teapot", "cup", "teacup", "teacup_full"},
           r"lotus": {"lotus"}, r"swords?": {"sword", "katana", "bokken"}, r"bowls?": {"bowl", "teacup"}, r"knife|knives": {"knife", "sword"},
           r"beds?": {"bed", "mat", "bunkbed", "pallet"}, r"thrones?": {"throne"}, r"crates?": {"crate", "chest"}, r"cars?": {"car", "rolls", "cabrio", "policecar"}, r"trucks?": {"truck"},
           r"jets?|fighter planes?": {"jet", "quinjet", "jetliner"}, r"helicopters?": {"helicopter"}, r"tanks?": {"tank"}, r"television|tv": {"tv"},
           r"computers?": {"computer"}, r"cameras?": {"camera"}, r"phones?": {"phone"}, r"torch(es)?": {"torch", "lamp"},
           r"(glass|display) case": {"case"}}
# How the words name a thing whose art has another name (engine/adapt.py frames what the words name; `unacted` asks that
# every prop is used or named)
SAID = {"katana": r"swords?", "bokken": r"swords?|sticks?", "teacup": r"cups?|tea|bowl", "teacup_full": r"cups?|tea|overfull|pour\w*", "dharmawheel": r"wheel", "hull": r"boats?", "townsign": r"signs?|name", "saladbar": r"salads?|bars?", "bonfire": r"fire|bonfire|burns?|burned|burnt", "jetliner": r"jets?|planes?", "propplane": r"planes?",
        "quinjet": r"jets?|planes?", "armchair": r"chairs?", "rolls": r"rolls-royces?|rolls|cars?", "oxcart": r"cart|ox", "woolcap": r"caps?|hats?", "mirror_tall": r"mirrors?",
        "sandalpair": r"sandals|shoes", "bunkbed": r"beds?", "burningbush": r"bush", "gravestone": r"graves?|gravestones?|headstones?", "soulstone": r"stone", "vialcase": r"vials?|case",
        "photostrip": r"photos?|photographs?|pictures?", "crown_gold": r"crowns?", "signboard": r"signs?|board", "stonepile": r"stones", "lightfigure": r"angels?|light", "dovelight": r"dove|spirit",
        "firecoals": r"fire|coals", "podium": r"podium|lectern|pulpit", "newspaper": r"newspapers?|papers|press|headlines?", "garland": r"garlands?|flowers", "mala": r"beads|mala",
        "tape": r"tapes?|wiretaps?|recordings?", "passport": r"passports?|visas?", "gavel": r"gavel", "chains": r"chains|handcuffs", "linen": r"linens?|cloths?", "codex": r"books?|codex",
        "creed": r"creed|words", "pallet": r"mat|bed|stretcher", "nails": r"nails", "ladder": r"ladder", "tablets": r"tablets|law", "scales": r"scales", "quill": r"pen|quill", "seal": r"seal",
        "swing": r"swing", "bike": r"bike|bicycle", "vest": r"vest", "parachute": r"parachute", "bomb": r"bombs?", "drive": r"drive|list", "vial": r"vials?|dust", "desk": r"desk",
        "dossier": r"files?|folder|secrets?", "suitcase": r"suitcase|bags?", "batons": r"batons|sticks", "bow": r"bow|arrow", "books": r"books", "slate": r"slate", "flask": r"flask|bottle",
        "grave": r"graves?|riddle|marble", "earth": r"earth|planet|world", "exam": r"exams?", "letter": r"letters?|complaints", "bus": r"bus|buses", "ballotbox": r"votes?|voted|elections?", "syringe": r"injections?|syringe",
        "statue": r"statues?|emperor|caesar", "idol_spring": r"spring", "idol_goat": r"goats?", "fridge": r"fridge", "skullflag": r"hydra", "shield": r"shield", "arrow": r"arrows?", "arrowin": r"arrows?|shot|hit", "lowtable": r"tables?", "water": r"river|water|waves|sea", "stream": r"streams?|river|water|fish\w*", "irongate": r"gates?|padlock", "tether": r"ropes?|peg|tied", "beef": r"ox|meat|cuts?", "mound": r"graves?|buried|tomb", "cellbars": r"jails?|prison|cell|serves",
        "house": r"home|house", "cabrio": r"cars?", "policecar": r"police", "sandwich": r"sandwich", "chip": r"chip|tracker", "pistols": r"pistols?|guns?", "revolver": r"guns?|pistols?|revolver", "rifle": r"guns?|rifles?", "glow": r"light|lit|glow\w*", "reddust": r"dust", "crossking": r"cross|wood", "microphone": r"microphones?", "umbrella": r"umbrella", "lamb": r"lamb"}
# Words that handle a thing: a line that says one and names a scene prop must stage it (hold/give/drop/shoulder,
# enter/exit/move), or the prop must already be in the hands of someone in the line
HANDLE = re.compile(r"\b(took|takes?|taking|picked|picks?|grab\w*|seiz\w*|snatch\w*|pull(?:ed|s)? out|lift\w*|carr(?:y|ied|ies|ying)|"
                    r"held|holds?|holding|handed|gave|gives?|pass(?:ed|es)|offer(?:ed|s)|threw|throws?|toss\w*|drop(?:ped|s)?|"
                    r"clicked|counted out|swap\w*|wrap\w*|unroll\w*|lowered|smash\w*|pour\w*|filled)\b", re.I)
# Body verbs: when the words give one to someone in the scene (by name, or he/she/they with one actor), they act it out
ACTED = {r"kneel\w*|knelt": {"kneel", "pray", "bow"}, r"embrac\w*|hugg?(?:ed|s|ing)?": {"embrace", "hug"},
         r"bow(?:s|ed|ing)?": {"bow", "kneel", "pray"}, r"wept|weep\w*|sobb?(?:ed|s|ing)?": {"weep"},
         r"fell|falls?|falling|collaps\w*": {"fall", "kneel", "lie", "sleep"}, r"jump\w*|leap\w*|leapt|sprang": {"jump", "fly", "stand", "appear"},
         r"ran|runs?|running|rush(?:ed|es)|raced|fled": {"run", "dash", "fly", "ride"}, r"pray(?:s|ed|ing)?": {"pray", "kneel", "bow", "meditate"},
         r"slept|sleeps?|sleeping|asleep": {"sleep", "lie"}, r"ate|eats?|eating": {"eat"}, r"danc(?:e|ed|es|ing)": {"dance"},
         r"laugh(?:s|ed|ing)?": {"laugh"}, r"sat|sits down": {"sit", "meditate"}, r"wav(?:ed|es|ing)": {"wave"},
         r"point(?:ed|s|ing)": {"point"}, r"struck|strikes?|hit|punch(?:ed|es)?|smash(?:ed|es)?": {"strike", "punch", "blast", "drop"}}
NOT_DONE = re.compile(r"\b(not|no|never|nor|without|if|would|could|should|might|unless|to|cannot|can't|didn't|don't|won't|"
                      r"a|an|the|his|her|their|its|was|were|been|be|is|are)\s+(?:\w+\s+)?$", re.I)  # negated, wished, or a noun/passive


def acted_by(say: str, cast: dict[str, list[str]], actors: list[str], by: str) -> list[tuple[str, str, set]]:
    """(who, verb, actions that show it) for each body verb the words give to someone in the scene."""
    out = []
    for rx, ok in ACTED.items():
        for m in re.finditer(rf"\b({rx})\b", say, re.I):
            pre = say[:m.start()].split(",")[-1].split(";")[-1]  # the verb's own clause
            if NOT_DONE.search(pre):
                continue
            hits = [(n.start(), cid) for cid, words in cast.items() for w in words for n in re.finditer(rf"\b{re.escape(w)}\b", pre)]
            pro = [n.start() for n in re.finditer(r"\b(he|she|they)\b", pre, re.I)]
            who = max(hits)[1] if hits else None
            if pro and len(actors) == 1 and (not hits or pro[-1] > max(hits)[0]):
                who = actors[0]
            if who is None and by in cast and re.search(r"\b(I|we)\b", pre):
                who = by
            if who:
                out.append((who, m.group(1), ok))
                break
    return out


# Timed staging moves on a cast member, `at` seconds into the scene
MOVES = ("walk", "run", "climb", "fly", "drift", "glide", "roll", "raise", "reach", "bless", "lower", "stand", "kneel",
         "bow", "sit", "lie", "collapse", "rock", "dance", "whirl", "sink", "grow", "appear", "vanish", "breathe", "flicker")
SKIES = ("dawn", "day", "dusk", "night", "storm")
FX = ("rays", "sparkle", "rain", "lightning", "dove", "mist", "fog", "ripples", "fireflies", "petals")
CHANNELS = {"jesus": "gospel", "osho": "zen", "lore": "lore"}  # channel -> genre (= stage.html theme)
STYLES = {"gospel": "gilded illumination animation", "zen": "philosophical ink and paper animation", "lore": "motion comic animation"}
QUOTES = re.compile(r"[\"“”]")


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")


# ---------------------------------------------------------------- characters
class Character(Strict):
    name: str  # as the story names them
    art: str  # assets/characters/<genre>/<art>.svg
    role: str  # one line: who they are in this story
    description: str  # who they are, what the story needs of them
    look: str  # costume, colours, silhouette, what sets them apart
    personality: str
    acting: str  # how they move and gesture: size, tempo, habits
    aliases: list[str] = Field(default_factory=list)  # other names the narration uses for them
    voice: str | None = None  # Kokoro voice for their lines (default: by art, narrate.VOICES)
    speed: float | None = Field(default=None, gt=0.5, lt=1.5)
    default_emotion: Emotion = "neutral"  # how they look when no line says otherwise
    fx: Literal["red", "blue", "gold", "green", "purple", "white", "bolt"] | None = None  # colour of blast/power/dash
    beam_from: Literal["eyes", "hands"] = "hands"  # where a blast comes from (heat vision: eyes)

    @field_validator("art")
    @classmethod
    def art_exists(cls, v: str) -> str:
        if not (ASSETS / "characters" / "lore" / f"{v}.svg").exists():
            raise ValueError(f"no art assets/characters/lore/{v}.svg (draw it in assets/build_cutout.py)")
        return v


class GospelCharacter(Character):
    scripture: str  # where they appear, e.g. "Luke 15:11-32"
    era: str  # time and place, e.g. "Galilee, c. AD 30"


class ZenCharacter(Character):
    archetype: Literal["master", "seeker", "fool", "monk", "skeptic", "everyman", "child", "lover", "king", "other"]
    teaching: str  # what this figure embodies or learns


class Balloon(Strict):  # how this character's speech is lettered in the motion comic
    shape: Literal["speech", "shout", "whisper", "thought"] = "speech"
    fill: str = "#FFFFFF"
    border: str = "#111111"
    color: str = "#141414"


class LoreCharacter(Character):
    universe: str  # e.g. "Earth-616", "folklore, Prague 1580"
    first_appearance: str  # first published appearance or earliest account
    powers: list[str] = Field(default_factory=list)
    balloon: Balloon = Field(default_factory=Balloon)


# ---------------------------------------------------------------- scenes and lines
class Move(Strict):
    do: Literal[MOVES]  # type: ignore[valid-type]
    at: float = Field(default=0, ge=0)  # seconds into the scene
    to: float | None = None  # walk/run/fly...: target x; climb: target height
    toy: float | None = None
    dur: float | None = Field(default=None, gt=0)


class CastMember(Strict):
    who: str  # a character id, or "crowd"
    art: str | None = None  # wear other art in this scene (the son in rags), default the character's own; a crowd's: crowd_modern...
    x: float = Field(ge=-200, le=2120)
    y: float | None = None  # feet (ground is 850)
    s: float | None = Field(default=None, gt=0)
    flip: bool = False  # face left
    n: int | None = Field(default=None, ge=1, le=40)  # crowd size
    acts: list[Move] = Field(default_factory=list)

    @field_validator("art")
    @classmethod
    def costume_exists(cls, v: str | None) -> str | None:
        if v and not any((ASSETS / "characters" / "lore" / f"{a}.svg").exists() for a in (v, f"{v}_1")):
            raise ValueError(f"no art assets/characters/lore/{v}.svg")
        return v


class Prop(Strict):
    id: str | None = None  # how lines refer to it (enter/exit/move/hold); default the art (art2, art3... for repeats)
    art: str  # assets/props/<art>.svg
    x: float
    y: float | None = None
    s: float | None = Field(default=None, gt=0)
    flip: bool = False
    text: str | None = Field(default=None, max_length=24)  # the words on it, for art that has some (townsign, gravestone, bomb)
    acts: list[Move] = Field(default_factory=list)

    @model_validator(mode="after")
    def worded(self) -> "Prop":
        if self.text and 'id="label"' not in (ASSETS / "props" / f"{self.art}.svg").read_text(encoding="utf-8"):
            raise ValueError(f"{self.art} has no words to change (text {self.text!r})")
        return self

    @field_validator("art")
    @classmethod
    def art_exists(cls, v: str) -> str:
        if not (ASSETS / "props" / f"{v}.svg").exists():
            raise ValueError(f"no prop art assets/props/{v}.svg")
        return v


STEP_RX = re.compile(rf"({'|'.join(ACTIONS)})(:-?\d+|(:[a-z][a-z0-9_]*){{1,2}})?(@[a-z]+)?")
CUE_RX = re.compile(r"[a-z][a-z0-9_]*(:[a-z]+)?(@[a-z]+)?")


class Step(NamedTuple):
    who: str
    verb: str
    arg: str  # a prop ("hold:coin"), an x ("walk:900") or ""
    whom: str  # who it is aimed at ("strike:jesus", "run:father", "give:coin:beggar") or ""
    word: str  # the word it lands on ("fall@ground") or "": on its verb if the line has it, else the first word

    @property
    def act(self) -> str:
        return f"{self.verb}:{self.arg}" if self.arg else self.verb


def steps(action: dict[str, str] | None) -> list[Step]:
    """A line's actions, in order. One person may do several: "hold:vial@vial+run:900@ran"."""
    out = []
    for who, a in (action or {}).items():
        for one in a.split("+"):
            body, _, word = one.partition("@")
            verb, arg, whom = (body.split(":") + ["", ""])[:3]
            if arg and verb not in PROP_ACTIONS and not re.fullmatch(r"-?\d+(\.\d+)?", arg):
                arg, whom = "", arg
            out.append(Step(who, verb, arg, whom, word))
    return out


GRAPHICS = {"year": 1, "map": 1, "count": 1, "tv": 1, "headline": 3, "carve": 3, "many": 3, "list": 5, "route": 2, "stamp": 1, "think": 2, "whistle": 1, "sing": 1}  # kind -> parts


def graphics(g: str | None) -> list[tuple[str, list[str], str]]:
    """A line's explainer graphics: "year:1984+stamp:DENIED~refused" -> [(kind, parts, the word it lands on)].
    year:1984 | map:Jericho | count:5000 fed | tv:Breaking news | headline:BIG WORDS/a deck/@character | carve:LINE/LINE |
    many:art/93/label | list:art=label~word/art=label (two to five, each on its word) | route:A>B>C/vehicle art |
    stamp:DENIED | think:who/art (what is on their mind: a prop, or @character) | whistle:who (two notes, heard) | sing:who"""
    out = []
    for one in (g or "").split("+"):
        kind, _, text = one.partition(":")
        if not one:
            continue
        word = ""
        if kind != "list" and "~" in text:
            text, word = text.rsplit("~", 1)
        out.append((kind, text.split("/") if kind not in ("year", "map", "count", "tv", "stamp") else [text], word))
    return out


def graphic_arts(g: str | None) -> list[str]:
    """The art a line's graphics show: prop names, and "@character" for a portrait."""
    out = []
    for kind, parts, _ in graphics(g):
        out += parts[2:3] if kind == "headline" else parts[:1] if kind == "many" else [q.split("=")[0] for q in parts] if kind == "list" \
            else parts[1:2] if kind in ("route", "think") else []
    return out


def cue(e: str) -> tuple[str, str, str]:
    """An entrance, an exit or a move: "void:appear@darkness" -> (who, how, the word it happens on)."""
    body, _, word = e.partition("@")
    who, _, how = body.partition(":")
    return who, how, word


def norm(w: str) -> str:
    return re.sub(r"[^a-z]", "", w.lower())


class Line(Strict):
    say: str  # one sentence or utterance, without quote marks
    by: str = "narrator"  # who speaks it: "narrator" or a character in the scene
    to: str | None = None  # who it is said to (they listen; the speaker faces them)
    actors: list[str] = Field(default_factory=list)  # who acts it out on screen
    emotion: dict[str, Emotion] = Field(default_factory=dict)  # character -> feeling from this line on
    intensity: int = Field(default=2, ge=1, le=3)  # 1 face only, 2 face and body, 3 a full reaction
    action: dict[str, str] = Field(default_factory=dict)  # character -> what they do: steps() reads it
    delivery: Literal["normal", "soft", "whisper", "shout", "slow", "fast"] = "normal"
    offscreen: list[str] = Field(default_factory=list)  # characters (or prop arts) named here but rightly not drawn
    enter: list[str] = Field(default_factory=list)  # who/what comes on: "id" or "id:how", at the first word or "@word"
    exit: list[str] = Field(default_factory=list)  # who/what goes off: "id" or "id:how" (+ "@word")
    move: dict[str, str] = Field(default_factory=dict)  # prop/person -> "walk:x" | "run:x" | "fly:x" | "lift:x" (carried) | "hop" | "flip" (+ "@word")
    # an explainer graphic over the shot: "year:30 AD", "map:Jericho", "count:5000 fed", "tv:Breaking news".
    # Years, big numbers and "on the news" are found in the narration without one (engine/adapt.py graphics)
    # The other devices (headline, carve, many, list, route, stamp, think) and several at once: graphics() above.
    graphic: str | None = Field(default=None, max_length=240)
    # B-roll: cut away to another set for a moment: "sea", "cave/night"; "-" waives the one the engine would make
    # (a narrated line naming another place or a thing the scene lacks cuts away to it by itself: adapt.cutaways)
    cut: str | None = Field(default=None, pattern=r"^(-|[a-z]+(/(dawn|day|dusk|night|storm))?)$")
    # a prompt to the viewer after this line: "ask:Which son are you more like?" (a comment question card) or
    # "pause:Where is your boat still full?" (the frame dims: pause and think). Every video also ends on a question.
    prompt: str | None = Field(default=None, pattern=r"^(ask|pause):.{3,110}$")

    @field_validator("say")
    @classmethod
    def plain(cls, v: str) -> str:
        v = " ".join(v.split())
        if not v or QUOTES.search(v):
            raise ValueError(f"line must be plain text without quote marks (speech is its own line): {v[:60]!r}")
        return v

    @field_validator("graphic")
    @classmethod
    def graphic_ok(cls, v: str | None) -> str | None:
        for kind, parts, _ in graphics(v):
            if kind not in GRAPHICS or not all(parts) or len(parts) > GRAPHICS[kind] or kind in ("many", "think") and len(parts) < 2 or kind == "many" and not parts[1].isdigit():
                raise ValueError(f"graphic {kind}:{'/'.join(parts)}: {graphics.__doc__}")
        for a in graphic_arts(v):
            if not (ASSETS / ("characters/lore" if a.startswith("@") else "props") / f"{a.lstrip('@')}.svg").exists():
                raise ValueError(f"graphic: no art {a!r}")
        return v

    @field_validator("cut")
    @classmethod
    def cut_set(cls, v: str | None) -> str | None:
        if v and v != "-" and not (ASSETS / "backgrounds" / v.split("/")[0] / "bg_far.svg").exists():
            raise ValueError(f"cut: no backdrop assets/backgrounds/{v.split('/')[0]}")
        return v

    @field_validator("action")
    @classmethod
    def actions(cls, v: dict[str, str]) -> dict[str, str]:
        bad = [a for a in v.values() if not all(STEP_RX.fullmatch(one) for one in a.split("+"))]
        if bad:
            raise ValueError(f"unknown action {bad}; use one of {', '.join(ACTIONS)} (walk:x, strike:person, hold:prop, act@word, act+act)")
        return v

    def people(self) -> set[str]:
        return ({self.by} - {"narrator"}) | ({self.to} - {None}) | set(self.actors) | set(self.emotion) | set(self.action)

    def staged(self) -> set[str]:  # ids this line brings on, takes off, moves or hands around
        return {cue(e)[0] for e in self.enter + self.exit} | set(self.move) | {st.arg for st in steps(self.action) if st.verb in PROP_ACTIONS} | {st.whom for st in steps(self.action) if st.whom}


class GospelLine(Line):
    verse: str | None = None  # the scripture this line tells or quotes, e.g. "Luke 15:20"


class ZenLine(Line):
    pause: float = Field(default=0, ge=0, le=4)  # silence after the line, to let it land (seconds)
    teaching: bool = False  # a saying to hold on screen as a quote card


class LoreLine(Line):
    balloon: Literal["speech", "shout", "whisper", "thought"] | None = None  # default: the speaker's own, or by delivery
    sfx: str | None = Field(default=None, max_length=14)  # a sound effect lettered into the panel ("KRAKOOM!")
    focus: bool = False  # comic focus lines behind a moment of shock


class Scene(Strict):
    place: str  # assets/backgrounds/<place>
    sky: Literal[SKIES] = "day"  # type: ignore[valid-type]
    fx: list[Literal[FX]] = Field(default_factory=list)  # type: ignore[valid-type]
    era: Literal["levant"] | None = None  # levant: the Near-Eastern sets (palace, hall, room), not the genre's own Eastern ones
    cast: list[CastMember] = Field(default_factory=list)
    props: list[Prop] = Field(default_factory=list)
    lines: list[Line] = Field(min_length=1)

    def prop_ids(self) -> list[str]:
        seen: dict[str, int] = {}
        out = []
        for p in self.props:
            seen[p.art] = seen.get(p.art, 0) + 1
            out.append(p.id or (p.art if seen[p.art] == 1 else f"{p.art}{seen[p.art]}"))
        return out

    @field_validator("place")
    @classmethod
    def place_exists(cls, v: str) -> str:
        if not (ASSETS / "backgrounds" / v / "bg_far.svg").exists():
            raise ValueError(f"no backdrop assets/backgrounds/{v}")
        return v


class Chapter(Strict):
    title: str
    ref: str = ""  # subtitle under the chapter title (a scripture reference, a source)
    scenes: list[Scene] = Field(min_length=1)


class Script(Strict):
    format: str
    id: str = Field(pattern=r"^[a-z0-9-]+$")
    title: str
    channel: Literal["jesus", "osho", "lore"]
    order: int = 0  # place in the channel's queue (generate.py)
    logline: str  # the video in one or two sentences
    style: str  # the genre's animation style (fixed per format)
    standard: Literal[1, 2] = 1  # 2: every line is acted out (unacted() below must find nothing); all new scripts are 2
    characters: dict[str, Character]
    chapters: list[Chapter] = Field(min_length=1)

    @model_validator(mode="after")
    def consistent(self) -> "Script":
        genre = CHANNELS[self.channel]
        if self.format != f"{genre}/1":
            raise ValueError(f"channel {self.channel} uses format {genre}/1, not {self.format}")
        if self.style != STYLES[genre]:
            raise ValueError(f"style must be {STYLES[genre]!r}")
        errs = []
        names = {cid: [c.name.split()[0]] + c.aliases for cid, c in self.characters.items()}
        for ci, ch in enumerate(self.chapters, 1):
            for si, sc in enumerate(ch.scenes, 1):
                here = {m.who for m in sc.cast}
                where = f"chapter {ci} scene {si}"
                errs += [f"{where}: cast '{w}' is not in characters" for w in here - set(self.characters) - {"crowd"}]
                pids = sc.prop_ids()
                arts = {p.art for p in sc.props}
                errs += [f"{where}: two props are called {d!r}" for d in {i for i in pids if pids.count(i) > 1}]
                used = set().union(*(ln.people() | ln.staged() for ln in sc.lines))
                errs += [f"{where}: {w} is in the cast but no line uses them (they would stand idle)"
                         for w in here - used - {"crowd"}]
                art_of = dict(zip(pids, (p.art for p in sc.props)))
                cast = {cid: names[cid] for cid in here - {"crowd"}}
                holder: dict[str, str | None] = {}  # prop id -> who has it in hand, line by line
                for li, ln in enumerate(sc.lines, 1):
                    handled = ln.staged()
                    for st in steps(ln.action):
                        if st.verb in PROP_ACTIONS:
                            holder[st.arg] = None if st.verb in ("drop", "throw") else st.whom or ln.to if st.verb == "give" else st.who
                    said = {norm(w) for w in ln.say.split()}
                    cues = [cue(e)[2] for e in ln.enter + ln.exit + list(ln.move.values())] + [st.word for st in steps(ln.action)]
                    errs += [f"{where} line {li}: cue word @{w} is not in the line ({ln.say[:50]!r})" for w in cues if w and w not in said]
                    if HANDLE.search(ln.say):  # the words handle a thing in the scene: the staging must too
                        for rx, need in DEMANDS.items():
                            ids = [p for p in pids if art_of[p] in need]
                            if not ids or need & set(ln.offscreen) or not re.search(rf"\b({rx})\b", ln.say, re.I) or handled & set(ids):
                                continue
                            hands = {holder[p] for p in ids if holder.get(p)}
                            if not hands & ln.people():
                                errs.append(f"{where} line {li}: the words handle the {rx.split('|')[0]} but no action does "
                                            f"(hold/give/drop/shoulder it{', it is in ' + '/'.join(sorted(hands)) + ' hands' if hands else ''}; "
                                            f"or list it in offscreen) ({ln.say[:50]!r})")
                    verbs: dict[str, list] = {}
                    for who, verb, ok in acted_by(ln.say, cast, ln.actors, ln.by):
                        verbs.setdefault(who, []).append((verb.lower(), ok))
                    for who, vs in verbs.items():  # one action a line: any one of the verbs they are given will do
                        did = {st.verb for st in steps(ln.action) if st.who == who} | {ln.move.get(who, "").split(":")[0]}  # actions or a move
                        if who not in ln.offscreen and not any(did & ok for _, ok in vs):
                            errs.append(f"{where} line {li}: the words say {who} {'/'.join(v for v, _ in vs)} but their action is "
                                        f"{ln.action.get(who) or 'none'} (use one of {'/'.join(sorted(set().union(*(ok for _, ok in vs))))}) "
                                        f"({ln.say[:50]!r})")
                    for e, kind in [(e, "enter") for e in ln.enter] + [(e, "exit") for e in ln.exit]:
                        who, how, _ = cue(e)
                        sort = "person" if who in here else "prop" if who in pids else None
                        table = ENTERS if kind == "enter" else EXITS
                        if not CUE_RX.fullmatch(e) or sort is None or (how and how not in table[sort]):
                            errs.append(f"{where} line {li}: {kind} {e!r} (not in the scene, or not one of {table.get(sort, ())})")
                    for who, m in ln.move.items():
                        if who not in here | set(pids) or not re.fullmatch(r"((walk|run|fly|lift):-?\d+|hop|flip)(@[a-z]+)?", m):
                            errs.append(f"{where} line {li}: move {who}={m!r} (scene id + walk:x / run:x / fly:x / lift:x / hop)")
                    for st in steps(ln.action):
                        if st.verb in PROP_ACTIONS and st.arg not in pids:
                            errs.append(f"{where} line {li}: {st.who} {st.verb} needs a prop of this scene ({st.act!r})")
                        if st.verb == "give" and not (st.whom or ln.to):
                            errs.append(f"{where} line {li}: give needs someone to give it to (give:{st.arg}:person, or the line's `to`)")
                        if st.whom and (st.whom not in (here - {"crowd", st.who}) | set(pids) or st.verb in PROP_ACTIONS - {"give", "throw"}):
                            errs.append(f"{where} line {li}: {st.who} {st.verb} at {st.whom!r}: no such person or thing in this scene")
                    errs += [f"{where} line {li}: think: {parts[0]} is not in the scene" for kind, parts, _ in graphics(ln.graphic) if kind in ("think", "whistle", "sing") and parts[0] not in here]
                    spoken = [w for _, _, w in graphics(ln.graphic)] + [q.partition("~")[2] for kind, parts, _ in graphics(ln.graphic) if kind == "list" for q in parts]
                    errs += [f"{where} line {li}: graphic word ~{w} is not in the line ({ln.say[:50]!r})" for w in spoken if w and w not in said]
                    for rx, need in DEMANDS.items():  # the words name a thing: it must be in the scene, or on a card
                        if re.search(rf"\b({rx})\b", ln.say, re.I) and not (need & (arts | set(graphic_arts(ln.graphic)))) and not (need & set(ln.offscreen)):
                            errs.append(f"{where} line {li}: names {rx.split('|')[0]} but no {'/'.join(sorted(need))} prop "
                                        f"(add it, or list it in offscreen) ({ln.say[:50]!r})")
                    missing = ln.people() - here
                    if missing:
                        errs.append(f"{where} line {li}: {sorted(missing)} not in the scene's cast ({ln.say[:50]!r})")
                    if ln.by == "narrator":  # someone the narration names must be on screen (or marked offscreen)
                        for cid, words in names.items():
                            if cid not in here and cid not in ln.offscreen and any(re.search(rf"\b{re.escape(w)}\b", ln.say) for w in words):
                                errs.append(f"{where} line {li}: names {cid} who is not drawn (add to cast or offscreen)")
        if self.standard == 2:
            errs += unacted(self)
        if errs:
            raise ValueError("\n" + "\n".join(errs))
        return self


SMALL = {"nod", "shake", "look", "listen", "stand", "point", "raise"}  # gestures: they colour a line, they do not act it out
BETWEEN = {"give", "embrace", "hug", "reach", "bless", "strike", "punch", "blast", "bow", "kneel", "wave", "point", "dance", "weep", "cower"}
AIMED = {"strike", "punch", "embrace", "hug", "blast"}  # done to someone: with two or more to choose from, the script says whom


def unacted(s: "Script") -> list[str]:
    """Standard 2, the rules a script is written to so that nothing said is left unseen and nothing seen is idle:
    every line has something happen (an act, an entrance, an exit, a move, a cut, a graphic); small gestures never carry
    two lines running; nobody repeats an act on the next line; people who share a scene deal with each other; every prop
    is used or named; people stand apart; a set is never shown twice running and never more than three times; a line is
    short enough for its one act."""
    out, sets = [], []
    for ci, ch in enumerate(s.chapters, 1):
        for si, sc in enumerate(ch.scenes, 1):
            where, quiet, last, dealt = f"chapter {ci} scene {si}", 0, {}, 0
            if sets and sets[-1] == (sc.place, sc.sky):
                out.append(f"{where}: the same set and sky as the scene before ({sc.place} {sc.sky})")
            sets.append((sc.place, sc.sky))
            used = set().union(*(ln.staged() for ln in sc.lines))
            for li, ln in enumerate(sc.lines, 1):
                at = f"{where} line {li}"
                did = steps(ln.action)
                acts = {st.who: st.verb for st in did}
                events = [st.act for st in did if st.verb not in SMALL] + ln.enter + ln.exit + list(ln.move.values()) + [x for x in (ln.graphic, ln.prompt) if x] \
                    + ([ln.cut] if ln.cut not in (None, "-") else [])
                if not events and not acts:
                    out.append(f"{at}: nothing happens ({ln.say[:50]!r})")
                quiet = 0 if events else quiet + 1
                if quiet == 2:
                    out.append(f"{at}: second line running with only a small gesture ({ln.say[:50]!r})")
                for w, a in ln.action.items():
                    if last.get(w) == a and a not in ("ride", "meditate", "sleep", "lie"):
                        out.append(f"{at}: {w} does {a!r} again ({ln.say[:50]!r})")
                last = dict(ln.action)
                dealt += ln.to is not None or any(st.whom or st.verb in BETWEEN for st in did) or len(ln.action) >= 2
                others = {w for w in ln.actors if w in {m.who for m in sc.cast}} - {"crowd"}
                out += [f"{at}: {st.who} does {st.verb!r}, but to whom? ({st.verb}:person) ({ln.say[:50]!r})" for st in did
                        if st.verb in AIMED and st.who != "crowd" and not (st.whom or ln.to) and len(others - {st.who}) > 1]
                if len(ln.say.split()) > 24:
                    out.append(f"{at}: {len(ln.say.split())} words, split it: one line, one act ({ln.say[:50]!r})")
                busy = [m.x for m in sc.cast if any(st.who == m.who and st.verb not in SMALL - {"stand", "raise", "point"} for st in did)]
                used |= {p for p, pr in zip(sc.prop_ids(), sc.props) if any(abs(x - pr.x) <= 170 for x in busy)  # someone acts at it: sits in the chair, speaks at the stand
                         or re.search(rf"\b(?:{re.escape(pr.art.rstrip('s'))}|(?:{SAID.get(pr.art, '-')}|{re.escape(p)})\b)", ln.say, re.I)}
            used |= {p for p, pr in zip(sc.prop_ids(), sc.props) if any(abs(m.x - pr.x) <= 260 and any(a.do in ("lie", "sit") for a in m.acts) for m in sc.cast)}  # what they lie or sit on
            used |= {p for p, pr in zip(sc.prop_ids(), sc.props) if any(q is not pr and (q.y or 850) < (pr.y or 850) - 20 and abs(q.x - pr.x) <= 130 for q in sc.props)}  # what a thing is set on
            people = [m for m in sc.cast if m.who != "crowd"]
            if len(people) >= 2 and dealt * 3 < len(sc.lines):
                out.append(f"{where}: {len(people)} people but only {dealt} of {len(sc.lines)} lines have them deal with each other")
            for pid in set(sc.prop_ids()) - used:
                out.append(f"{where}: prop {pid} is never used or named")
            xs = sorted((m.x, m.who) for m in people if 0 <= m.x <= 1920)
            swap = [{cue(e)[0] for e in ln.enter} | {cue(e)[0] for e in ln.exit} for ln in sc.lines if ln.enter and ln.exit]  # one takes the other's place
            out += [f"{where}: {a[1]} and {b[1]} stand {b[0] - a[0]:.0f} apart (200 or more, or the rig's shoulders overlap)"
                    for a, b in zip(xs, xs[1:]) if b[0] - a[0] < 200 and a[1] != b[1] and not any({a[1], b[1]} <= w for w in swap)]
    for place in {p for p, _ in sets}:
        n = sum(p == place for p, _ in sets)
        if n > 3:
            out.append(f"{place} is the set of {n} scenes (3 at most: give each scene its own place)")
    return out


def _genre(base: str, line: type, char: type) -> type:
    """A genre's Script: its own character and line fields throughout."""
    scene = type(f"{base}Scene", (Scene,), {"__annotations__": {"lines": list[line]}, "lines": Field(min_length=1)})
    chapter = type(f"{base}Chapter", (Chapter,), {"__annotations__": {"scenes": list[scene]}, "scenes": Field(min_length=1)})
    return type(f"{base}Script", (Script,), {"__annotations__": {"characters": dict[str, char], "chapters": list[chapter]},
                                             "chapters": Field(min_length=1)})


FORMATS = {"gospel/1": _genre("Gospel", GospelLine, GospelCharacter), "zen/1": _genre("Zen", ZenLine, ZenCharacter),
           "lore/1": _genre("Lore", LoreLine, LoreCharacter)}


GENRES = ("gospel", "zen", "lore")  # each a folder: <genre>/videos/<id>/ and <genre>/reference/


def video_dir(video: str, root: Path = ROOT) -> Path:
    """<genre>/videos/<video>: every video lives under its genre's folder."""
    hits = [root / g / "videos" / video for g in GENRES if (root / g / "videos" / video).is_dir()]
    if len(hits) != 1:
        raise FileNotFoundError(f"{video}: {'no' if not hits else 'more than one'} <genre>/videos/{video}")
    return hits[0]


def load(video: str, root: Path = ROOT) -> Script:
    """<genre>/videos/<video>/script.json, validated against its genre's format."""
    data = json.loads((video_dir(video, root) / "script.json").read_text(encoding="utf-8"))
    model = FORMATS.get(data.get("format"))
    if model is None:
        raise ValueError(f"{video}: format must be one of {', '.join(FORMATS)}")
    s = model.model_validate(data)
    if s.id != video:
        raise ValueError(f"{video}: script id is {s.id!r}")
    return s


def beats(s: Script) -> list[dict]:
    """The script flattened: one beat per scene, with each line's word range in the joined narration ("say", where
    spoken lines are quoted for the captions)."""
    out = []
    own = sorted({sc.place for ch in s.chapters for sc in ch.scenes}) if s.standard == 2 else None
    arts = sorted({p.art for ch in s.chapters for sc in ch.scenes for p in sc.props}) if s.standard == 2 else None
    for ci, ch in enumerate(s.chapters):
        for si, sc in enumerate(ch.scenes):
            lines, words = [], 0
            for ln in sc.lines:
                n = len(ln.say.split())
                lines.append({**ln.model_dump(), "w0": words, "w1": words + n - 1,
                              "art": s.characters[ln.by].art if ln.by != "narrator" else None})
                words += n
            say = " ".join(ln.say if ln.by == "narrator" else f'"{ln.say}"' for ln in sc.lines)
            out.append({"chapter": ci, "beat": si, "say": say, "lines": lines, "place": sc.place, "sky": sc.sky, "places": own, "arts": arts,
                        "fx": list(sc.fx), "era": sc.era, "cast": [m.model_dump() for m in sc.cast],
                        "props": [{**p.model_dump(), "id": pid} for p, pid in zip(sc.props, sc.prop_ids())]})
    return out


def minutes(s: Script) -> float:
    lines = [ln for ch in s.chapters for sc in ch.scenes for ln in sc.lines]
    words = sum(len(ln.say.split()) for ln in lines)
    pauses = sum(getattr(ln, "pause", 0) for ln in lines) + 0.12 * len(lines) + 0.45 * sum(len(ch.scenes) for ch in s.chapters) + 1.6 * len(s.chapters)
    return words / WPM + pauses / 60


def main(argv: list[str]) -> int:
    bad = 0
    for video in argv:
        try:
            s = load(video)
        except (ValueError, OSError) as e:
            print(f"{video}: INVALID {e}")
            bad += 1
            continue
        n = sum(len(sc.lines) for ch in s.chapters for sc in ch.scenes)
        words = sum(len(ln.say.split()) for ch in s.chapters for sc in ch.scenes for ln in sc.lines)
        print(f"{video}: {s.format}, {len(s.characters)} characters, {len(s.chapters)} chapters, "
              f"{sum(len(ch.scenes) for ch in s.chapters)} scenes, {n} lines, {words} words, ~{minutes(s):.1f} min")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
