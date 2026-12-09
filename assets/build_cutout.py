"""Generate the cutout-style asset library (characters, props, landscapes) as committed SVGs.

python assets/build_cutout.py

Units match the content repos' paper engine (longform frame): figures are ~190 units tall with feet at (0, 0),
horizon y=760, ground y=850, so their cast x/y/s values place our art directly. Original designs in a flat
construction-paper cutout style: big round heads, touching eyes, stubby bodies, mitten hands.
"""
from __future__ import annotations

import hashlib
import json
import math
import re
from pathlib import Path

ASSETS = Path(__file__).resolve().parent
INK = "#2b2118"
SW = 2.6  # character outline (x1.5 stage scale = ~4 px)
BG_SW = 4
WHITE = "#fffdf6"
PAL = {
    "ink": INK, "white": WHITE, "mouth": "#5a2320", "tongue": "#e0706a", "gold": "#f4c542", "glow": "#fff1b8",
    "wood": "#9a6a3c", "wood_dark": "#6e4a28", "stone": "#b9ad99", "stone_dark": "#8c816f", "hay": "#e8c85a",
    "leaf": "#6aa84f", "leaf_dark": "#4f8a3a", "water": "#4f9ccf", "water_dark": "#3a7fb0", "sand": "#e3c08a",
}
# kind: (robe, sleeve/shade, accent, skin, robe_length)  robe colours follow the content repos' ROBES table
PEOPLE = {
    "jesus": ("#f6f1e6", "#ddd5c4", "#b83a3a", "#c68a5a", "long"),
    "mary": ("#2f6fc0", "#2456a0", "#9cc3ef", "#c68a5a", "long"),
    "man": ("#4f7fc0", "#3a62a0", "#f2d6a8", "#e0ac7e", "short"),
    "woman": ("#d6587e", "#b0405f", "#f4b942", "#d29a6e", "long"),
    "elder": ("#8a77b8", "#6c5a98", "#fbf7ee", "#e6b48a", "long"),
    "child": ("#f2c14e", "#d9a52e", "#4caf50", "#f0c090", "short"),
    "shepherd": ("#a0703a", "#7d5528", "#e8d8b0", "#b97a4f", "short"),
    "angel": ("#fbf7ee", "#e8e0cc", "#f4c542", "#f3d2b0", "long"),
    "master": ("#e8772e", "#c95f1f", "#f4c542", "#c98a5e", "long"),
    "monk": ("#a33b3b", "#7f2a2a", "#e8772e", "#d9a070", "long"),
    "seeker": ("#2f9e9a", "#237a77", "#f2d6a8", "#e2b088", "short"),
    "samurai": ("#2c3e78", "#1f2d5c", "#c0c4cc", "#e8b88e", "short"),
    "nun": ("#4f5678", "#3c4260", "#fbf7ee", "#f0c8a0", "long"),
    "nasruddin": ("#7b3fa0", "#5e2e80", "#fbf7ee", "#c98a5e", "long"),
    "farmer": ("#6aa84f", "#4f8a3a", "#e8c068", "#d9a070", "short"),
    "dancer": ("#c8408c", "#a02e6e", "#f4c542", "#e2b088", "long"),
    "widow": ("#4a3a5a", "#382a46", "#6a5a7a", "#d29a6e", "long"),
    # lore-engine legends (Prague, Victorian London)
    # designs follow lore-engine's Characters tab ("look"), which follows the period accounts
    "rabbi": ("#1f1f26", "#18181e", "#f2efe8", "#e2b48a", "long"),  # black robe, white collar band, tall brimmed hat
    "golem": ("#6b4a2e", "#8b7b68", "#a08560", "#8b7b68", "short"),  # brown servant's tunic over bare grey-brown clay
    "jack": ("#e9e6dc", "#c9c5b8", "#15151b", "#cfc8bd", "short"),  # white oilskin suit, black cloak, helmet, red eyes
    "herojack": ("#a81c24", "#18181e", "#18181e", "#e8c0a0", "short"),  # scarlet and black devil costume, bat-wing cape
    "jane": ("#8d8f94", "#75777c", "#f2efe8", "#f0c8a0", "long"),  # plain grey cotton day dress, white collar
    # the legends' period cast: London 1837-1904 (the Spring-heeled Jack years) and Prague c. 1580 (the golem)
    "gent": ("#2a2d38", "#1e2028", "#f2efe8", "#f0c8a0", "short"),  # frock coat, top hat, cravat, side-whiskers
    "workman": ("#6b5a45", "#4a4f5a", "#d8c9a8", "#e0ac7e", "short"),  # waistcoat, rolled shirt sleeves, flat cap
    "lady": ("#5a4a6e", "#4a3c5c", "#e8dcc4", "#f0c8a0", "long"),  # long day dress, shawl, bonnet tied under the chin
    "maid": ("#3c4a5c", "#323e4e", "#f6f3ec", "#f0c8a0", "long"),  # dark servant's dress, white cap and apron
    "constable": ("#1f2a4a", "#1a1f30", "#c9cfd8", "#e8b88e", "short"),  # Metropolitan Police: blue tailcoat, tall hat
    "soldier": ("#b22222", "#9a1c1c", "#f6f3ec", "#e8b88e", "short"),  # British redcoat: shako, white cross-belts
    "legionary": ("#a3261c", "#86201a", "#c9a24a", "#d9a272", "short"),  # Roman legionary: bronze galea, red crest, banded armour
    "mayor": ("#1d1d24", "#16161c", "#e0b040", "#ecc0a0", "long"),  # Lord Mayor: black gown, fur trim, gold chain
    "duke": ("#202838", "#1a2030", "#c9a640", "#ecc0a0", "short"),  # Wellington: dark coat, high collar, white hair, the nose
    "urchin": ("#7a5a3a", "#4a4f5a", "#d8c9a8", "#f0c090", "short"),  # Victorian boy: short jacket, flat cap
    "townsman": ("#3a3530", "#2c2824", "#c9b89a", "#e0ac7e", "long"),  # Prague Jewish quarter: long dark coat, flat hat, beard
    "townswoman": ("#5a3a3a", "#47302f", "#d8cfc0", "#e8b88e", "long"),  # dark dress, shawl, headscarf
    "emperor": ("#7a1f2a", "#5a1820", "#e0b040", "#ecc0a0", "long"),  # Rudolf II: crimson robe, white ruff, crown, beard
    # the gospels' banquet parables (Luke 14, Matthew 22)
    "householder": ("#6e2a4a", "#56203a", "#e0b040", "#d29a6e", "long"),  # rich host: wine-dark robe, gold sash, turban
    "servant": ("#c9b48e", "#a8946e", "#7a5a3a", "#c98a5e", "short"),  # plain linen tunic, rope belt, head cloth
    "king": ("#a8242c", "#861c24", "#e0b040", "#d9a070", "long"),  # scarlet royal robe, gold crown, beard
    "pharisee": ("#3a4a6e", "#2e3c5a", "#f2efe8", "#e0ac7e", "long"),  # blue robe, striped prayer shawl, phylactery
    "beggar": ("#8a7a5a", "#6e6046", "#a8946e", "#c98a5e", "short"),  # patched rags, crutch (the lame and the poor)
    "blind": ("#9a8a6a", "#7a6c50", "#e8dcc4", "#d29a6e", "long"),  # worn robe, a cloth over the eyes, a staff
    # Doctor Doom across the Marvel multiverse (lore): robe = tunic, shade = armour, acc = cloak and hood, skin = mask
    "doom": ("#2f6b3a", "#8f979f", "#2a5e34", "#a7afb6", "short"),  # Earth-616: green tunic and hooded cloak, steel
    "doombot": ("#3a6a42", "#7f878f", "#2f5a36", "#9aa2aa", "short"),  # a robot double: the same, with red eyes
    "doom_ultimate": ("#2a3a2e", "#5a6068", "#1f4a2a", "#6e767e", "short"),  # Victor Van Damme: metal skin, hooves
    "doom_1602": ("#2f4a32", "#3a3a40", "#18181c", "#a7afb6", "short"),  # Count Otto von Doom: doublet, ruff, iron mask
    "doom_god": ("#efe9da", "#b8bfc6", "#c9a640", "#c3cad1", "long"),  # God Emperor of Battleworld: white and gold
    "doom_iron": ("#c3c8cf", "#2c3038", "#2c3038", "#c3c8cf", "short"),  # Infamous Iron Man: silver and black armour
    "doom_2099": ("#3a4a3f", "#6e7880", "#2d3b33", "#8d969e", "short"),  # 2099: darker steel, green visor glow
    "doom_6160": ("#2a4f9a", "#22427f", "#2f6b3a", "#a7afb6", "short"),  # Ultimates: Reed Richards in the mask
    "victor": ("#2a2a34", "#22222a", "#f2efe8", "#e8c0a0", "short"),  # young Victor at university: dark suit
    "reed": ("#2a5db0", "#22488a", "#f2efe8", "#f0c8a0", "short"),  # blue uniform, grey temples
    "sue": ("#2a5db0", "#22488a", "#f2efe8", "#f3d2b0", "short"),  # blue uniform, blonde hair
    "ben": ("#d9783a", "#c0652c", "#2a5db0", "#d9783a", "short"),  # orange rock hide, blue shorts
    "johnny": ("#ff8a1f", "#ff6a10", "#ffd23f", "#ffb347", "short"),  # flame on
    "cynthia": ("#2f7a4a", "#a8242c", "#c0282c", "#c98a5e", "long"),  # Romani sorceress: red headscarf, green skirt
    "werner": ("#5a4030", "#4a3426", "#c9a640", "#c98a5e", "short"),  # Romani healer: brown coat, dark beard
    "mephisto": ("#1a0f12", "#8a1a1e", "#c0282c", "#c4302c", "long"),  # red skin, black and crimson, high collar
    "strange": ("#24357a", "#1d2a62", "#b8242c", "#f0c8a0", "short"),  # blue tunic, red cloak, the gold amulet
    # the new gospel stories (Luke 10, 19; Mark 4; John 11)
    "priest": ("#f2efe8", "#d8d2c4", "#2f6fc0", "#e0ac7e", "long"),  # temple priest: white linen, blue sash, turban with a gold plate
    "levite": ("#b89a6a", "#9a7e50", "#3a62a0", "#d29a6e", "long"),  # temple Levite: tan robe banded in blue, small cap
    "samaritan": ("#2f8a7a", "#236a5e", "#e8a33a", "#c98a5e", "long"),  # Samaritan trader: teal robe, striped orange head cloth
    "robber": ("#4a3e32", "#352c24", "#1e1e22", "#c98a5e", "short"),  # bandit of the Jericho road: black head wrap, stubble, scar
    # superhero lore (original stylised designs after the costumes' well-known silhouettes)
    "tony": ("#6b7078", "#585d64", "#8fe0ff", "#e2b48c", "short"),  # Tony Stark: grey tee, goatee, the arc reactor glowing in his chest
    "yinsen": ("#8a7a5e", "#76684f", "#3a3a3a", "#c98a5e", "short"),  # Ho Yinsen: worn shirt, round glasses, short grey beard
    "mk1": ("#8a9098", "#6e747c", "#9fe6ff", "#8a9098", "short"),  # Mark I: riveted scrap-iron armour, bucket helmet with slits
    "ironman": ("#b3202a", "#8e1a22", "#e8b23a", "#b3202a", "short"),  # Mark III: red and gold, gold faceplate, white eye slits
    "monger": ("#6f747c", "#565a61", "#9fe6ff", "#6f747c", "short"),  # Iron Monger: a hulking gunmetal suit, glowing visor
    "obadiah": ("#34343c", "#28282f", "#f2efe8", "#e8b890", "short"),  # Obadiah Stane: bald, grey beard, dark suit
    "pepper": ("#d9c7a8", "#c5b393", "#2f2a28", "#f3d2b0", "long"),  # Pepper Potts: strawberry-blonde hair, cream office dress
    "rhodey": ("#3f5f8f", "#33507a", "#e0b040", "#7a4e32", "short"),  # James Rhodes: Air Force blues, ribbons, short hair
    "omniman": ("#f2efe8", "#d9d5cb", "#c0282c", "#e8b890", "short"),  # Omni-Man: white suit, red cape, black hair, big moustache
    "mark": ("#f2c21b", "#2a4fa0", "#1a2a5a", "#f0c8a0", "short"),  # Invincible: yellow chest, blue arms and legs, dark goggle mask
    "debbie": ("#7a9a6a", "#66855a", "#f2efe8", "#f3d2b0", "long"),  # Debbie Grayson: auburn bob, green cardigan
    "immortal": ("#1f2c4a", "#18233b", "#e0b040", "#e8b890", "short"),  # the Immortal: navy suit, gold emblem, widow's peak
    "darkwing": ("#1e1e24", "#16161b", "#f2c21b", "#e8b890", "short"),  # Darkwing: black bat cowl and cape, yellow lenses
    "redrush": ("#c0282c", "#9e1f24", "#f2c21b", "#f0c8a0", "short"),  # Red Rush: red speedster suit, yellow bolt, cowl
    "warwoman": ("#b8862a", "#8e6820", "#c0282c", "#c98a5e", "short"),  # War Woman: bronze armour, winged helmet, a mace
    "innkeeper": ("#a85a2a", "#86461f", "#f2e6c8", "#e0ac7e", "short"),  # innkeeper: bald with a fringe, moustache, white apron
    "peter": ("#b0562e", "#8e4424", "#e8d8b0", "#c98a5e", "short"),  # Simon Peter: rust fisherman's tunic, curly greying hair and beard
    "john": ("#c0504d", "#9e3e3c", "#f2d6a8", "#e8b88e", "long"),  # John: the youngest disciple, beardless, wavy hair
    "zacchaeus": ("#7a2a6e", "#5e1f55", "#e0b040", "#e0ac7e", "long"),  # chief tax collector: rich purple, gold purse, balding
    "martha": ("#b8613a", "#964d2c", "#f2e6c8", "#d29a6e", "long"),  # Martha of Bethany: orange robe, white head cloth, apron
    "lazarus": ("#f2efe8", "#d8d2c4", "#e8dcc4", "#d8b090", "long"),  # Lazarus: grave linen wound in strips, dark hair
    # zen parables
    "professor": ("#3a3a4a", "#2c2c3a", "#8a8a9a", "#e8b88e", "long"),  # Meiji professor: dark kimono and hakama, round spectacles
    "buddha": ("#d9822b", "#b86a1f", "#f4c542", "#d9a070", "long"),  # the Buddha: saffron robe, hair in curls and a topknot
    "lion": ("#d9a040", "#b8862e", "#8a4a1f", "#e0b060", "short"),  # the young lion raised by sheep: golden coat, brown mane
    "old_lion": ("#c09040", "#9a7430", "#d8d0c0", "#d8b070", "short"),  # the old lion: greying coat, white mane
    "lioness": ("#d9a848", "#c0903a", "#c0903a", "#e0b868", "short"),  # the cub's mother: sleek golden coat, no mane
    "shadow": ("#2e2b28", "#221f1c", "#1a1816", "#3a3632", "short"),  # a man's own shadow come to life: all dark but the eyes
    # lore: Beowulf (Heorot, Denmark, 6th century)
    "beowulf": ("#7a5a3a", "#9aa2aa", "#b22222", "#e8b88e", "short"),  # Geat hero: leather over mail, red cloak, blond braids
    "grendel": ("#4a5a3a", "#3a4a2e", "#2a3020", "#7a8a5a", "short"),  # the fen-stalker: green-grey hide, heavy brow, claws
    "hrothgar": ("#2f4a8a", "#243a6e", "#e0b040", "#e8c0a0", "long"),  # old Danish king: blue robe, gold circlet, white beard
    "wealhtheow": ("#8a2a4a", "#6e203a", "#e0b040", "#f0c8a0", "long"),  # the queen: wine-red gown, gold circlet, blonde braids
    "unferth": ("#4a4a3a", "#3a3a2e", "#8a6a3a", "#e0ac7e", "short"),  # Hrothgar's sneering spokesman: dark hair, thin moustache
    "grendel_mother": ("#2e4a4a", "#22383a", "#1a2a2a", "#5a7a72", "long"),  # the mere-wife: dark teal, weed hair, claws
    "thane": ("#6b5a45", "#9aa2aa", "#4a3a2e", "#e0ac7e", "short"),  # a Danish warrior: conical helmet, brown beard
    # lore: the sword in the stone (Malory, Le Morte d'Arthur)
    "arthur": ("#3a5a9a", "#2e4a80", "#e0b040", "#f0c8a0", "short"),  # young Arthur: blue squire's tunic, fair hair
    "merlin": ("#3a2a6e", "#2e2058", "#c0c4cc", "#e6b48a", "long"),  # Merlin: purple starred robe, pointed hat, long white beard
    "kay": ("#8a2a2a", "#9aa2aa", "#e0b040", "#e8b88e", "short"),  # Sir Kay: red surcoat over mail, dark hair, moustache
    "ector": ("#4a6a3a", "#3a5a2e", "#c9a640", "#e6b48a", "long"),  # Sir Ector: green robe, grey hair and beard
    "knight": ("#e8e4da", "#9aa2aa", "#b22222", "#e8b88e", "short"),  # a knight: white surcoat with a red cross, steel helm
    "lady_lake": ("#7ab8de", "#5a9ac0", "#f2efe8", "#f0dcc8", "long"),  # the Lady of the Lake: pale blue, long silver hair
    # lore: Perseus and Medusa
    "perseus": ("#f2efe8", "#c98a4a", "#b22222", "#d9a070", "short"),  # white chiton, bronze arms, red cloak, winged cap
    "medusa": ("#4a7a4a", "#3a6a3a", "#c9a640", "#8ab07a", "long"),  # the gorgon: green skin, hair of snakes
    "athena": ("#f2efe8", "#d8d2c4", "#c9a640", "#f0c8a0", "long"),  # Athena: white peplos, crested bronze helmet
    "polydectes": ("#6e2a6e", "#561f56", "#e0b040", "#e0ac7e", "long"),  # king of Seriphos: purple, gold wreath, black beard
    "danae": ("#d8a8b8", "#b88a9a", "#f2efe8", "#f0c8a0", "long"),  # Danae: rose dress, dark hair in a bun
    "andromeda": ("#f2e6c8", "#d8ccae", "#c9a640", "#9a6a46", "long"),  # Aethiopian princess: cream, gold, dark curls
    # lore: Theseus and the Minotaur
    "theseus": ("#f2efe8", "#c98a4a", "#2f6fc0", "#e0ac7e", "short"),  # white chiton, blue cloak, headband
    "minotaur": ("#5a3a2a", "#46301f", "#8a6a3a", "#7a5a3e", "short"),  # bull head on a man's body: horns, nose ring
    "ariadne": ("#2f8a9a", "#236e7a", "#e0b040", "#f0c8a0", "long"),  # Cretan princess: teal dress, long auburn hair
    "minos": ("#4a2a5a", "#3a2048", "#e0b040", "#d9a070", "long"),  # king of Crete: dark purple, horned gold crown
    "aegeus": ("#3a6a8a", "#2e5670", "#f2efe8", "#e6b48a", "long"),  # king of Athens: sea-blue robe, white beard
    # lore: the Pied Piper of Hamelin (1284)
    "piper": ("#c8402c", "#e8c040", "#2f8a4a", "#f0c090", "short"),  # the pied piper: red and yellow motley, feathered cap
    "lame_boy": ("#7a6a5a", "#5e5040", "#c9b89a", "#f0c090", "short"),  # the lame boy left behind: patched jacket, crutch
}
DOOMS = ("doom", "doombot", "doom_ultimate", "doom_1602", "doom_god", "doom_iron", "doom_2099", "doom_6160")
DOOM_EYES = {"doombot": "#ff3b1f", "doom_ultimate": "#ff3b1f", "doom_god": "#ffe9a8", "doom_2099": "#7dff9a"}  # else pale steel
CROWD_V = [("gent", "#2a2d38", "#1e2028"), ("lady", "#5a4a6e", "#4a3c5c"), ("workman", "#6b5a45", "#4a4f5a"),
           ("lady", "#3f5a4a", "#324a3c"), ("gent", "#4a3a2e", "#2e2620"), ("maid", "#3c4a5c", "#323e4e")]  # London
CROWD_P = [("townsman", "#3a3530", "#2c2824"), ("townswoman", "#5a3a3a", "#47302f"), ("townsman", "#2e3440", "#242a34"),
           ("townswoman", "#4a4a3a", "#3a3a2e"), ("townsman", "#4a3a2e", "#3a2e24"), ("townswoman", "#3a3a4a", "#2e2e3a")]  # Prague
CROWD = [("man", "#4f7fc0", "#3a62a0"), ("woman", "#d6587e", "#b0405f"), ("man", "#6aa84f", "#4f8a3a"),
         ("woman", "#e8a33a", "#c9862a"), ("man", "#8a77b8", "#6c5a98"), ("woman", "#a0703a", "#7d5528")]
HAIR = {"brown": "#5a3a24", "dark": "#2f2420", "grey": "#b8b2a8", "white": "#f2efe8"}


def svg(view_box: str, body: str, anchor: str | None = None, extra: str = "") -> str:
    a = f' data-anchor="{anchor}"' if anchor else ""
    x, y, w, h = view_box.split()
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{view_box}" width="{w}" height="{h}"{a}{extra}>\n'
            f'{body}\n</svg>\n')


# ---------------------------------------------------------------- characters
def darken(hex_: str, k: float) -> str:
    return "#" + "".join(f"{round(int(hex_[i:i + 2], 16) * (1 - k)):02x}" for i in (1, 3, 5))


def pupil(px: float, py: float, pr: float, fill: str = INK) -> str:  # class="pupil": stage.html shifts these for eye direction
    return (f'<g class="pupil"><circle cx="{px}" cy="{py}" r="{pr}" fill="{fill}" stroke="none"/>'
            f'<circle cx="{px + pr * 0.35:.1f}" cy="{py - pr * 0.4:.1f}" r="{max(1.0, pr * 0.38):.1f}" fill="{WHITE}" stroke="none"/></g>')


def face_groups(white: str = WHITE, ink: str = INK) -> str:
    eye = lambda cx, rx, ry, px, pr: f'<ellipse cx="{cx}" cy="-142" rx="{rx}" ry="{ry}" fill="{white}"/>' + pupil(px, -141, pr, ink)
    eyes = {
        "neutral": eye(-12, 12, 14, -9, 5) + eye(12, 12, 14, 9, 5),
        "shocked": eye(-13, 13.5, 17, -12, 2.6) + eye(13, 13.5, 17, 12, 2.6),
        "angry": (f'<path d="M-24 -150 L0 -142 Q0 -128 -12 -128 Q-24 -128 -24 -140 Z" fill="{white}"/>'
                  f'<path d="M24 -150 L0 -142 Q0 -128 12 -128 Q24 -128 24 -140 Z" fill="{white}"/>'
                  + pupil(-9, -137, 4, ink) + pupil(9, -137, 4, ink)),
        "happy": '<path d="M-22 -138 Q-12 -152 -2 -138" fill="none" stroke-width="3.4"/><path d="M2 -138 Q12 -152 22 -138" fill="none" stroke-width="3.4"/>',
        "closed": '<path d="M-22 -141 Q-12 -134 -2 -141" fill="none"/><path d="M2 -141 Q12 -134 22 -141" fill="none"/>',
        # sad: lids droop at the outer corners, looking down; narrow: level half-closed lids (sly, scornful, resolved)
        "sad": (f'<path d="M-24 -139 L-1 -149 Q1 -128 -12 -128 Q-25 -128 -24 -139 Z" fill="{white}"/>'
                f'<path d="M24 -139 L1 -149 Q-1 -128 12 -128 Q25 -128 24 -139 Z" fill="{white}"/>'
                + pupil(-11, -134, 4.2, ink) + pupil(11, -134, 4.2, ink)),
        "narrow": (f'<path d="M-24 -142 L0 -142 Q0 -130 -12 -130 Q-24 -130 -24 -142 Z" fill="{white}"/>'
                   f'<path d="M24 -142 L0 -142 Q0 -130 12 -130 Q24 -130 24 -142 Z" fill="{white}"/>'
                   + pupil(-10, -136, 4, ink) + pupil(10, -136, 4, ink)),
    }
    brows = {
        "neutral": '<path d="M-22 -161 Q-12 -165 -4 -161" fill="none"/><path d="M4 -161 Q12 -165 22 -161" fill="none"/>',
        "angry": '<path d="M-23 -166 L-3 -157" fill="none"/><path d="M23 -166 L3 -157" fill="none"/>',
        "worried": '<path d="M-22 -158 L-4 -166" fill="none"/><path d="M22 -158 L4 -166" fill="none"/>',
        "raised": '<path d="M-23 -165 Q-13 -176 -3 -168" fill="none"/><path d="M3 -168 Q13 -176 23 -165" fill="none"/>',
    }
    mouths = {  # Rhubarb shapes: A=MBP B=most consonants C=EH D=AA E=AO F=UW G=F/V H=L X=rest
        "A": '<path d="M-9 -114 L9 -114" fill="none"/>',
        "B": f'<path d="M-10 -116 Q0 -118 10 -116 Q8 -108 0 -108 Q-8 -108 -10 -116 Z" fill="{PAL["mouth"]}"/>'
             f'<path d="M-8 -116 L8 -116 L7 -113 L-7 -113 Z" fill="{WHITE}" stroke="none"/>',
        "C": f'<path d="M-11 -117 Q0 -119 11 -117 Q9 -104 0 -104 Q-9 -104 -11 -117 Z" fill="{PAL["mouth"]}"/>',
        "D": f'<path d="M-12 -119 Q0 -121 12 -119 Q11 -100 0 -100 Q-11 -100 -12 -119 Z" fill="{PAL["mouth"]}"/>'
             f'<path d="M-7 -104 Q0 -110 7 -104 Q0 -101 -7 -104 Z" fill="{PAL["tongue"]}" stroke="none"/>',
        "E": f'<ellipse cx="0" cy="-112" rx="7" ry="8" fill="{PAL["mouth"]}"/>',
        "F": f'<ellipse cx="0" cy="-112" rx="4" ry="5" fill="{PAL["mouth"]}"/>',
        "G": f'<path d="M-9 -116 Q0 -118 9 -116 Q7 -108 0 -108 Q-7 -108 -9 -116 Z" fill="{PAL["mouth"]}"/>'
             f'<path d="M-6 -117 L6 -117 L6 -113 L-6 -113 Z" fill="{WHITE}" stroke="none"/>',
        "H": f'<path d="M-11 -117 Q0 -119 11 -117 Q9 -104 0 -104 Q-9 -104 -11 -117 Z" fill="{PAL["mouth"]}"/>'
             f'<path d="M-5 -110 Q0 -117 5 -110 Z" fill="{PAL["tongue"]}" stroke="none"/>',
        "X": '<path d="M-8 -115 Q0 -110 8 -115" fill="none"/>',
        "S": f'<path d="M-13 -118 Q0 -116 13 -118 Q8 -105 0 -105 Q-8 -105 -13 -118 Z" fill="{PAL["mouth"]}"/>',  # smile (happy, at rest)
        # resting mouths for emotions (stage.html picks them when the character is not speaking)
        "frown": '<path d="M-9 -109 Q0 -117 9 -109" fill="none"/>',
        "smirk": '<path d="M-8 -114 Q3 -112 11 -119" fill="none"/>',
        "grit": f'<path d="M-11 -118 L11 -118 L10 -108 L-10 -108 Z" fill="{WHITE}"/><path d="M-10 -113 L10 -113 M-4 -118 L-4 -108 M4 -118 L4 -108" fill="none" stroke-width="1.4"/>',
    }
    out = [f'<g id="eyes_{k}"{"" if k == "neutral" else " display=\"none\""}>{v}</g>' for k, v in eyes.items()]
    out += [f'<g id="eyebrows_{k}" stroke-width="3.4"{"" if k == "neutral" else " display=\"none\""}>{v}</g>' for k, v in brows.items()]
    out += [f'<g id="mouth_{k}"{"" if k == "X" else " display=\"none\""}>{v}</g>' for k, v in mouths.items()]
    return "".join(out)


def character(kind: str, robe: str, shade: str, acc: str, skin: str, length: str) -> str:
    hair = HAIR["brown"] if kind in ("jesus", "shepherd") else HAIR["dark"]
    back, top, beard, held, waist, behind = [], [], "", "", "", ""  # behind: drawn first inside the torso (capes)
    front, hand_r, claws, wide, eyes, rest, pants = "", 8, False, 1.0, (WHITE, INK), None, shade
    hooves, blush_off = False, kind in DOOMS or kind in ("golem", "jack", "ben", "johnny", "mephisto", "grendel", "grendel_mother", "medusa", "minotaur", "lion", "old_lion", "lioness", "shadow", "mk1", "ironman", "monger")
    if kind in ("jesus", "master", "angel", "doom_god", "buddha"):  # sunburst aureole behind the head
        rays = "".join(f'<path d="M0 -138 L{70 * math.cos(a - .1):.1f} {-138 + 70 * math.sin(a - .1):.1f} '
                       f'L{70 * math.cos(a + .1):.1f} {-138 + 70 * math.sin(a + .1):.1f} Z"/>'
                       for a in (i * math.pi / 8 for i in range(16)))
        back.append(f'<g fill="{PAL["glow"]}" stroke="none" opacity="0.8">{rays}</g>'
                    f'<circle cx="0" cy="-138" r="56" fill="{PAL["gold"]}" opacity="0.35" stroke="none"/>')
    if kind == "jesus":
        back.append(f'<path d="M-46 -150 Q-50 -92 -40 -84 L40 -84 Q50 -92 46 -150 Z" fill="{hair}"/>')
        top.append(f'<path d="M-46 -146 Q-44 -186 0 -184 Q44 -186 46 -146 Q30 -168 0 -164 Q-30 -168 -46 -146 Z" fill="{hair}"/>')
        beard = f'<path d="M-40 -128 Q-40 -92 0 -86 Q40 -92 40 -128 Q22 -108 0 -108 Q-22 -108 -40 -128 Z" fill="{hair}"/>'
    if kind in ("mary", "woman", "shepherd"):
        back.append(f'<path d="M-54 -150 Q-56 -192 0 -192 Q56 -192 54 -150 L56 -92 Q0 -82 -56 -92 Z" fill="{acc if kind != "mary" else robe}"/>')
        top.append(f'<path d="M-48 -158 Q-40 -192 0 -192 Q40 -192 48 -158 Q24 -176 0 -176 Q-24 -176 -48 -158 Z" '
                   f'fill="{acc if kind != "mary" else robe}"/>')
    if kind == "widow":
        back.append(f'<path d="M-54 -150 Q-56 -192 0 -192 Q56 -192 54 -150 L56 -92 Q0 -82 -56 -92 Z" fill="{shade}"/>')
        top.append(f'<path d="M-48 -158 Q-40 -192 0 -192 Q40 -192 48 -158 Q24 -176 0 -176 Q-24 -176 -48 -158 Z" fill="{shade}"/>')
    if kind == "nasruddin":
        top.append(f'<ellipse cx="0" cy="-182" rx="50" ry="22" fill="{acc}"/><path d="M-40 -186 Q0 -170 40 -186" fill="none" stroke-width="2"/>')
        beard = f'<path d="M-36 -126 Q-30 -82 0 -74 Q30 -82 36 -126 Q20 -108 0 -108 Q-20 -108 -36 -126 Z" fill="{HAIR["grey"]}"/>'
    if kind == "farmer":
        top.append(f'<path d="M-46 -146 Q-46 -186 0 -186 Q46 -186 46 -146 Q24 -160 0 -158 Q-24 -160 -46 -146 Z" fill="{hair}"/>'
                   f'<path d="M-76 -170 Q0 -232 76 -170 Q0 -184 -76 -170 Z" fill="{acc}"/>')
    if kind == "dancer":
        top.append(f'<path d="M-46 -146 Q-46 -186 0 -186 Q46 -186 46 -146 Q24 -164 0 -160 Q-24 -164 -46 -146 Z" fill="{hair}"/><circle cx="0" cy="-192" r="12" fill="{hair}"/>')
    if kind == "nun":
        back.append(f'<path d="M-56 -150 Q-58 -194 0 -194 Q58 -194 56 -150 L60 -86 Q0 -76 -60 -86 Z" fill="{robe}"/>')
        top.append(f'<path d="M-46 -160 Q-38 -190 0 -190 Q38 -190 46 -160 Q24 -172 0 -172 Q-24 -172 -46 -160 Z" fill="{acc}"/>')
    if kind in ("man", "child", "seeker"):
        top.append(f'<path d="M-46 -146 Q-46 -186 0 -186 Q46 -186 46 -146 Q36 -164 12 -160 Q0 -170 -16 -160 Q-36 -164 -46 -146 Z" fill="{hair}"/>')
    if kind == "elder":
        top.append(f'<path d="M-44 -156 Q-40 -194 0 -194 Q40 -194 44 -156 Q0 -168 -44 -156 Z" fill="{acc}"/>')
        beard = f'<path d="M-40 -126 Q-38 -76 0 -64 Q38 -76 40 -126 Q22 -106 0 -106 Q-22 -106 -40 -126 Z" fill="{HAIR["white"]}"/>'
    if kind == "master":
        beard = f'<path d="M-38 -126 Q-34 -70 0 -58 Q34 -70 38 -126 Q20 -106 0 -106 Q-20 -106 -38 -126 Z" fill="{HAIR["grey"]}"/>'
        top.append(f'<path d="M-30 -168 Q-14 -176 -4 -170" fill="none" stroke="{HAIR["grey"]}" stroke-width="5"/>'
                   f'<path d="M30 -168 Q14 -176 4 -170" fill="none" stroke="{HAIR["grey"]}" stroke-width="5"/>')
    if kind == "shepherd":
        beard = f'<path d="M-38 -126 Q-36 -98 0 -92 Q36 -98 38 -126 Q20 -108 0 -108 Q-20 -108 -38 -126 Z" fill="{hair}"/>'
        held = f'<path d="M5 -40 L5 -210 Q5 -232 24 -226" fill="none" stroke="{PAL["wood"]}" stroke-width="7"/>'
    if kind == "samurai":
        top.append(f'<path d="M-46 -146 Q-46 -186 0 -186 Q46 -186 46 -146 Q24 -160 0 -158 Q-24 -160 -46 -146 Z" fill="{hair}"/>'
                   f'<path d="M-6 -186 Q0 -204 6 -186 Z" fill="{hair}"/><circle cx="0" cy="-200" r="7" fill="{hair}"/>')
        waist = f'<path d="M-40 -40 L44 -64" stroke="{acc}" stroke-width="7"/><path d="M-40 -40 L-30 -43" stroke="{INK}" stroke-width="8"/>'
    if kind == "rabbi":  # the Maharal: tall dark brimmed hat over a skullcap, long full white beard, white collar band
        top.append(f'<path d="M-30 -178 L-26 -228 Q0 -234 26 -228 L30 -178 Z" fill="#23232b"/>'
                   f'<ellipse cx="0" cy="-177" rx="56" ry="9" fill="#23232b"/>'
                   f'<path d="M-15 -166 Q0 -170 15 -166 M-11 -160 Q0 -163 11 -160" fill="none" stroke-width="1.4" stroke="{darken(skin, 0.3)}"/>')
        beard = (f'<path d="M-42 -128 Q-42 -66 0 -50 Q42 -66 42 -128 Q24 -104 0 -104 Q-24 -104 -42 -128 Z" fill="{HAIR["white"]}"/>'
                 f'<path d="M-8 -96 Q-6 -76 -2 -62 M8 -96 Q6 -78 3 -64" fill="none" stroke="#cfc8bb" stroke-width="2"/>')
        waist = f'<path d="M-30 -99 L-16 -98 L-18 -86 L-31 -88 Z M30 -99 L16 -98 L18 -86 L31 -88 Z" fill="{acc}"/>'
    if kind == "golem":  # river clay giant: heavy brow, deep-set eyes, cracks, the shem rolled between its lips, rope belt
        top.append(f'<path d="M-38 -158 Q0 -174 38 -158 L36 -148 Q0 -160 -36 -148 Z" fill="{darken(skin, 0.22)}"/>'
                   f'<path d="M-28 -176 L-18 -164 L-22 -154 M30 -122 L20 -114 L24 -104 M-34 -126 L-26 -120" fill="none" stroke="{darken(skin, 0.4)}" stroke-width="2.2"/>')
        waist = (f'<path d="M-46 -40 L46 -40" stroke="{acc}" stroke-width="6"/><path d="M14 -40 L18 -20 M20 -40 L28 -22" stroke="{acc}" stroke-width="4"/>'
                 f'<path d="M-20 -90 L-12 -76 L-16 -66 M22 -70 L14 -60" fill="none" stroke="{darken(robe, 0.35)}" stroke-width="2"/>')
        front = (f'<rect x="-11" y="-118" width="22" height="7" rx="3.5" fill="#efe3c2"/>'
                 f'<path d="M-4 -118 L-4 -111 M4 -118 L4 -111" stroke="#b8a070" stroke-width="1.4"/>')
        hand_r, wide, eyes, rest = 12, 1.28, (darken(skin, 0.55), "#120d09"), '<path d="M-10 -114 L10 -114" fill="none"/>'
    if kind == "jack":  # Spring-heeled Jack (Jane Alsop, 1838): black cloak thrown back over a white oilskin suit,
        # dark round helmet, long pointed ears, burning red eyes, metal-tipped claws, a cruel thin grin
        behind = (f'<path d="M-34 -104 Q-84 -40 -80 0 L-44 -6 L-30 -96 Z M34 -104 Q84 -40 80 0 L44 -6 L30 -96 Z" fill="{acc}"/>'
                  f'<path d="M-32 -100 Q-70 -40 -68 -4 L-46 -8 Z M32 -100 Q70 -40 68 -4 L46 -8 Z" fill="#5a1418" stroke="none"/>')
        back.insert(0, f'<path d="M-40 -98 L-70 -150 L-30 -118 Z M40 -98 L70 -150 L30 -118 Z" fill="{acc}"/>')
        top.append(f'<path d="M-42 -142 L-80 -184 L-38 -158 Z M42 -142 L80 -184 L38 -158 Z" fill="{skin}"/>'
                   f'<path d="M-48 -146 Q-50 -198 0 -200 Q50 -198 48 -146 Q30 -162 0 -162 Q-30 -162 -48 -146 Z" fill="#23232b"/>'
                   f'<path d="M-44 -156 Q0 -170 44 -156" fill="none" stroke="#4a4a56" stroke-width="2"/>')
        back.append('<circle cx="-12" cy="-142" r="19" fill="#ff3b1f" opacity="0.35" stroke="none"/>'
                    '<circle cx="12" cy="-142" r="19" fill="#ff3b1f" opacity="0.35" stroke="none"/>')
        claws, eyes, rest = True, ("#ff3b1f", "#ffe9a8"), '<path d="M-17 -119 Q-8 -112 0 -113 Q8 -112 17 -119" fill="none" stroke-width="2"/>'
    if kind == "herojack":  # the penny-dreadful avenger: black horned cowl, half mask, scarlet-lined bat-wing cape
        behind = (f'<path d="M-34 -102 L-84 -60 L-68 -42 L-78 -14 L-56 -20 L-48 0 L48 0 L56 -20 L78 -14 L68 -42 L84 -60 L34 -102 Z" fill="{acc}"/>'
                  f'<path d="M-30 -96 L-70 -58 L-58 -44 L-64 -20 L-48 -24 L-42 -6 L42 -6 L48 -24 L64 -20 L58 -44 L70 -58 L30 -96 Z" fill="{robe}" stroke="none"/>')
        back.append(f'<path d="M-50 -136 Q-54 -192 0 -194 Q54 -192 50 -136 L46 -104 L-46 -104 Z" fill="{acc}"/>')
        top.append(f'<path d="M-30 -180 L-40 -210 L-18 -186 Z M30 -180 L40 -210 L18 -186 Z" fill="{acc}"/>'
                   f'<path d="M-46 -146 Q-46 -188 0 -188 Q46 -188 46 -146 Q30 -166 0 -162 Q-30 -166 -46 -146 Z" fill="{acc}"/>'
                   f'<path d="M-44 -158 Q0 -164 44 -158 L42 -126 Q0 -120 -42 -126 Z" fill="{acc}"/>')
    if kind == "jane":  # Jane Alsop, 18: dark brown hair parted in the middle into a low bun, white collar
        back.append(f'<ellipse cx="0" cy="-104" rx="22" ry="12" fill="{HAIR["brown"]}"/>'
                    f'<path d="M-48 -136 Q-52 -178 0 -186 Q52 -178 48 -136 L44 -112 L-44 -112 Z" fill="{HAIR["brown"]}"/>')
        top.append(f'<path d="M-46 -146 Q-40 -182 0 -184 Q40 -182 46 -146 Q24 -168 0 -170 Q-24 -168 -46 -146 Z" fill="{HAIR["brown"]}"/>'
                   f'<path d="M0 -184 L0 -170" stroke="{darken(HAIR["brown"], 0.4)}" stroke-width="2"/>')
        waist = f'<path d="M-18 -101 L0 -88 L18 -101 L10 -103 L0 -96 L-10 -103 Z" fill="{acc}"/>'
    hat = lambda w, h, col, brim: (f'<path d="M-{w} -172 L-{w - 3} -{172 + h} Q0 -{176 + h} {w - 3} -{172 + h} L{w} -172 Z" fill="{col}"/>'
                                   f'<ellipse cx="0" cy="-172" rx="{brim}" ry="8" fill="{col}"/>')
    whiskers = lambda col: f'<path d="M-46 -150 Q-50 -120 -36 -110 L-34 -140 Z M46 -150 Q50 -120 36 -110 L34 -140 Z" fill="{col}"/>'
    if kind == "gent":
        top.append(whiskers(HAIR["brown"]) + hat(26, 52, "#1a1a20", 42))
        waist = f'<path d="M-12 -101 L0 -84 L12 -101 Z" fill="{acc}"/><path d="M-7 -99 L7 -99 L4 -90 L-4 -90 Z" fill="#7a2030"/>'
        pants = "#3a3a44"
    if kind in ("workman", "urchin"):
        top.append(f'<path d="M-46 -150 Q-46 -186 0 -186 Q46 -186 46 -150 Q24 -164 0 -160 Q-24 -164 -46 -150 Z" fill="{HAIR["brown"]}"/>'
                   f'<path d="M-44 -166 Q-40 -196 4 -194 Q44 -190 46 -166 Q10 -172 -44 -166 Z" fill="#5a5048"/><path d="M-44 -166 Q-20 -160 22 -168 L40 -160 Q0 -150 -46 -160 Z" fill="#4a4038"/>')
        waist = f'<path d="M-6 -100 L6 -100 L6 -40 L-6 -40 Z" fill="{acc}" stroke="none"/>'
    if kind == "lady":
        back.append(f'<path d="M-58 -132 Q-66 -204 0 -206 Q66 -204 58 -132 Q50 -112 40 -116 Q46 -180 0 -182 Q-46 -180 -40 -116 Q-50 -112 -58 -132 Z" fill="{acc}"/>')
        top.append(f'<path d="M-44 -150 Q-38 -176 0 -178 Q38 -176 44 -150 Q22 -166 0 -168 Q-22 -166 -44 -150 Z" fill="{HAIR["brown"]}"/>'
                   f'<path d="M-40 -116 Q-20 -104 -6 -100 M40 -116 Q20 -104 6 -100" fill="none" stroke="{acc}" stroke-width="4"/>'
                   f'<path d="M-6 -100 L-16 -92 L-6 -94 Z M6 -100 L16 -92 L6 -94 Z" fill="{acc}"/>')
        waist = f'<path d="M-30 -99 Q0 -60 30 -99 L36 -82 Q0 -46 -36 -82 Z" fill="#8a6a4a"/>'  # shawl
    if kind == "maid":
        top.append(f'<path d="M-44 -150 Q-38 -176 0 -178 Q38 -176 44 -150 Q22 -166 0 -168 Q-22 -166 -44 -150 Z" fill="{HAIR["brown"]}"/>'
                   f'<path d="M-40 -168 Q-30 -196 0 -196 Q30 -196 40 -168 Q20 -176 0 -176 Q-20 -176 -40 -168 Z" fill="{acc}"/>')
        waist = f'<path d="M-22 -80 L22 -80 L28 -12 L-28 -12 Z" fill="{acc}"/><path d="M-30 -82 L30 -82" stroke="{acc}" stroke-width="4"/>'
    if kind == "constable":
        top.append(whiskers(HAIR["dark"]) + hat(24, 40, "#14141a", 36))
        waist = "".join(f'<circle cx="0" cy="{y}" r="2.6" fill="{acc}"/>' for y in (-92, -78, -64, -50))
        held = '<path d="M5 -40 L5 -86" stroke="#2a2018" stroke-width="6"/>'
        pants = "#1a1f30"
    if kind == "soldier":
        top.append(f'<path d="M-34 -172 L-30 -214 L30 -214 L34 -172 Z" fill="#16161c"/><path d="M-36 -172 Q0 -162 36 -172 L30 -164 Q0 -156 -30 -164 Z" fill="#16161c"/>'
                   f'<circle cx="0" cy="-196" r="7" fill="{PAL["gold"]}"/><path d="M0 -214 Q-6 -236 4 -246" fill="none" stroke="{WHITE}" stroke-width="6"/>')
        waist = f'<path d="M-28 -98 L30 -30 M28 -98 L-30 -30" stroke="{acc}" stroke-width="6"/>'
        pants = "#1e2230"
    if kind == "legionary":
        bronze, iron, leather = "#b8873a", "#8d8f96", "#5a3a20"
        top.append(f'<path d="M-30 -186 Q0 -236 30 -186 Q0 -208 -30 -186 Z" fill="{robe}"/>'  # crest
                   f'<path d="M-48 -146 Q-50 -194 0 -194 Q50 -194 48 -146 Z" fill="{bronze}"/>'  # bowl
                   f'<path d="M-52 -146 L52 -146 L56 -136 L-56 -136 Z" fill="{darken(bronze, 0.2)}"/>'  # brim and neck guard
                   f'<path d="M-46 -142 L-42 -110 L-32 -114 L-34 -142 Z M46 -142 L42 -110 L32 -114 L34 -142 Z" fill="{bronze}"/>')  # cheek guards
        waist = (f'<path d="M-30 -94 L30 -94 M-31 -82 L31 -82 M-32 -70 L32 -70 M-33 -58 L33 -58" stroke="{iron}" stroke-width="8"/>'
                 f'<path d="M-36 -44 L36 -44" stroke="{leather}" stroke-width="7"/>'
                 f'<path d="M-14 -42 L-14 -16 M0 -42 L0 -14 M14 -42 L14 -16" stroke="{leather}" stroke-width="5"/>')
        pants = darken(skin, 0.05)
    if kind == "mayor":
        top.append(f'<path d="M-46 -146 Q-46 -184 0 -184 Q46 -184 46 -146 Q30 -160 0 -160 Q-30 -160 -46 -146 Z" fill="{HAIR["grey"]}"/>')
        waist = (f'<path d="M-30 -98 L-34 -10 M30 -98 L34 -10" stroke="#f2efe8" stroke-width="9"/>'
                 f'<path d="M-24 -100 Q0 -60 24 -100" fill="none" stroke="{acc}" stroke-width="5" stroke-dasharray="5 3"/><circle cx="0" cy="-70" r="8" fill="{acc}"/>')
    if kind == "duke":
        top.append(f'<path d="M-46 -146 Q-48 -186 0 -186 Q48 -186 46 -146 Q36 -170 10 -168 Q-20 -176 -46 -146 Z" fill="{HAIR["white"]}"/>')
        front = f'<path d="M-2 -146 Q12 -136 6 -124 Q2 -120 -4 -124" fill="{darken(skin, 0.1)}"/>'  # the famous nose
        back.insert(0, f'<path d="M-40 -104 L-44 -126 L-20 -110 Z M40 -104 L44 -126 L20 -110 Z" fill="{robe}"/>')
        waist = f'<path d="M-34 -100 L-20 -96 L-22 -90 L-36 -92 Z M34 -100 L20 -96 L22 -90 L36 -92 Z" fill="{acc}"/>'
        pants = "#e8e4da"
    if kind == "townsman":
        top.append(f'<ellipse cx="0" cy="-174" rx="50" ry="9" fill="#1e1c1a"/><path d="M-30 -176 Q-28 -200 0 -200 Q28 -200 30 -176 Z" fill="#1e1c1a"/>')
        beard = f'<path d="M-40 -128 Q-38 -84 0 -76 Q38 -84 40 -128 Q22 -108 0 -108 Q-22 -108 -40 -128 Z" fill="{HAIR["brown"]}"/>'
        waist = f'<path d="M-16 -100 L16 -100 L12 -92 L-12 -92 Z" fill="{acc}"/>'
    if kind == "townswoman":
        back.append(f'<path d="M-52 -140 Q-56 -194 0 -196 Q56 -194 52 -140 L50 -104 L-50 -104 Z" fill="{acc}"/>')
        top.append(f'<path d="M-46 -150 Q-42 -190 0 -192 Q42 -190 46 -150 Q24 -170 0 -170 Q-24 -170 -46 -150 Z" fill="{acc}"/>')
        waist = f'<path d="M-30 -99 Q0 -64 30 -99 L34 -84 Q0 -52 -34 -84 Z" fill="#6a5a4a"/>'
    if kind == "emperor":  # Rudolf II after his portraits: crown, white ruff, dark beard
        top.append(f'<path d="M-30 -172 L-34 -204 L-16 -186 L0 -212 L16 -186 L34 -204 L30 -172 Z" fill="{acc}"/><circle cx="0" cy="-196" r="4" fill="#c0392b"/>')
        beard = f'<path d="M-36 -126 Q-30 -82 0 -70 Q30 -82 36 -126 Q20 -110 0 -110 Q-20 -110 -36 -126 Z" fill="{HAIR["brown"]}"/>'
        waist = (f'<ellipse cx="0" cy="-98" rx="38" ry="10" fill="{WHITE}"/><path d="M-34 -98 Q0 -90 34 -98" fill="none" stroke="#d8d2c4" stroke-width="2"/>'
                 f'<path d="M-4 -88 L4 -88 L4 -10 L-4 -10 Z" fill="{acc}" stroke="none"/>')
    if kind in DOOMS:  # the steel mask (brow ridge, cheek plates, rivets, slotted grille), green hooded cloak, belt
        metal, plate = darken(skin, 0.35), darken(skin, 0.12)
        if kind != "doom_iron":
            behind = (f'<path d="M-34 -104 Q-82 -50 -76 -4 L76 -4 Q82 -50 34 -104 Z" fill="{acc}"/>'
                      f'<path d="M-30 -98 Q-66 -50 -62 -8 L62 -8 Q66 -50 30 -98 Z" fill="{darken(acc, 0.3)}" stroke="none"/>')
        if kind in ("doom", "doombot", "doom_god", "doom_2099", "doom_6160"):
            back.append(f'<path d="M-58 -146 Q-60 -202 0 -204 Q60 -202 58 -146 L62 -94 Q0 -84 -62 -94 Z" fill="{acc}"/>')
            top.append(f'<path d="M-50 -148 Q-48 -200 0 -202 Q48 -200 50 -148 Q44 -174 0 -180 Q-44 -174 -50 -148 Z" fill="{acc}"/>')
        if kind == "doom_ultimate":  # long black hair over the cloak
            back.append(f'<path d="M-50 -150 Q-56 -198 0 -198 Q56 -198 50 -150 L56 -84 L-56 -84 Z" fill="{HAIR["dark"]}"/>')
        if kind == "doom_1602":  # a velvet cap with a feather; a white ruff at the throat
            top.append(f'<path d="M-46 -166 Q-40 -196 0 -196 Q40 -196 46 -166 Q0 -176 -46 -166 Z" fill="{acc}"/>'
                       f'<path d="M24 -192 Q56 -214 70 -196 Q48 -200 30 -186 Z" fill="{WHITE}"/>')
        if kind == "doom_iron":  # a sleek helmet crown, faceplate seams, the chest reactor
            top.append(f'<path d="M-47 -146 Q-48 -190 0 -192 Q48 -190 47 -146 Q30 -168 0 -170 Q-30 -168 -47 -146 Z" fill="{shade}"/>')
        front = (f'<path d="M-31 -164 L31 -164 L31 -147 Q0 -143 -31 -147 Z M-31 -137 Q0 -133 31 -137 L31 -122 L-31 -122 Z" fill="{skin}" stroke="none"/>'  # narrow eye slits
                 f'<path d="M-31 -147 Q0 -143 31 -147 M-31 -137 Q0 -133 31 -137" fill="none" stroke="{metal}" stroke-width="2"/>'
                 f'<path d="M-42 -156 Q-22 -162 -2 -154 M42 -156 Q22 -162 2 -154" fill="none" stroke="{metal}" stroke-width="3"/>'
                 f'<path d="M0 -176 L0 -152 M-34 -128 Q-36 -106 -18 -98 M34 -128 Q36 -106 18 -98" fill="none" stroke="{metal}" stroke-width="2"/>'
                 f'<g fill="{plate}" stroke-width="1.4"><circle cx="-38" cy="-142" r="3"/><circle cx="38" cy="-142" r="3"/>'
                 f'<circle cx="-30" cy="-104" r="2.4"/><circle cx="30" cy="-104" r="2.4"/></g>')
        if kind == "doom_god":
            front += f'<path d="M-42 -156 Q0 -168 42 -156" fill="none" stroke="{PAL["gold"]}" stroke-width="3"/>'
        if kind == "doom_2099":
            front += '<path d="M-40 -150 L-28 -150 L-24 -156 M40 -150 L28 -150 L24 -156" fill="none" stroke="#7dff9a" stroke-width="2"/>'
        rest = '<path d="M-13 -115 L13 -115 M-7 -120 L-7 -108 M0 -121 L0 -107 M7 -120 L7 -108" fill="none" stroke-width="2.2"/>'
        eyes, wide, hooves = ("#202328", DOOM_EYES.get(kind, "#dfe6ee")), 1.08, kind == "doom_ultimate"
        waist = {"doom_iron": f'<circle cx="0" cy="-78" r="11" fill="#e8f6ff" opacity="0.5" stroke="none"/><circle cx="0" cy="-78" r="7" fill="#e8f6ff"/>'
                              f'<path d="M-30 -98 L-12 -60 L12 -60 L30 -98" fill="none" stroke="{shade}" stroke-width="3"/>',
                 "doom_1602": f'<ellipse cx="0" cy="-98" rx="38" ry="10" fill="{WHITE}"/><path d="M-34 -98 Q0 -90 34 -98" fill="none" stroke="#d8d2c4" stroke-width="2"/>',
                 "doom_god": f'<path d="M-36 -42 L36 -42 L36 -34 L-36 -34 Z" fill="{PAL["gold"]}"/><path d="M-6 -98 L6 -98 L6 -42 L-6 -42 Z" fill="{PAL["gold"]}" stroke="none"/>',
                 }.get(kind, f'<path d="M-40 -44 L40 -44 L40 -35 L-40 -35 Z" fill="#3a2a1e"/><circle cx="0" cy="-39.5" r="6" fill="{PAL["gold"]}"/>'
                             f'<path d="M22 -35 L34 -35 L32 -20 L24 -20 Z" fill="#3a2a1e"/>')
    if kind == "victor":  # young Victor von Doom at university: black hair swept back, dark suit, green tie
        top.append(f'<path d="M-46 -146 Q-48 -192 0 -192 Q48 -192 46 -146 Q40 -174 6 -172 Q-30 -180 -46 -146 Z" fill="{HAIR["dark"]}"/>')
        waist = f'<path d="M-12 -101 L0 -84 L12 -101 Z" fill="{acc}"/><path d="M-3 -99 L3 -99 L5 -70 L0 -64 L-5 -70 Z" fill="#2a5e34"/>'
    if kind in ("reed", "sue", "ben"):  # the Fantastic Four's blue uniform: a white "4" roundel, black belt
        waist = (f'<circle cx="0" cy="-76" r="10" fill="{WHITE}"/><path d="M2 -70 L2 -83 L-5 -73 L5 -73" fill="none" stroke="#22488a" stroke-width="2.4"/>'
                 f'<path d="M-40 -42 L40 -42" stroke="#1a1a20" stroke-width="6"/>') if kind != "ben" else ""
    if kind == "reed":  # brown hair, grey temples
        top.append(f'<path d="M-46 -146 Q-46 -188 0 -188 Q46 -188 46 -146 Q36 -168 10 -164 Q-20 -172 -46 -146 Z" fill="{HAIR["brown"]}"/>'
                   f'<path d="M-46 -146 Q-46 -160 -40 -168 L-34 -150 Z M46 -146 Q46 -160 40 -168 L34 -150 Z" fill="{HAIR["grey"]}"/>')
    if kind == "sue":  # blonde, shoulder length
        back.append(f'<path d="M-52 -140 Q-56 -192 0 -194 Q56 -192 52 -140 L56 -96 Q0 -88 -56 -96 Z" fill="#ecc860"/>')
        top.append(f'<path d="M-46 -146 Q-40 -188 0 -190 Q40 -188 46 -146 Q30 -170 4 -166 Q-24 -172 -46 -146 Z" fill="#ecc860"/>')
    if kind == "ben":  # the Thing: craggy orange rock, heavy brow, no hair, blue shorts
        rock = darken(skin, 0.28)
        top.append(f'<path d="M-44 -160 Q0 -178 44 -160 L42 -150 Q0 -164 -42 -150 Z" fill="{darken(skin, 0.12)}"/>')
        front = (f'<path d="M-40 -166 L-24 -176 L-6 -170 M8 -174 L26 -172 L38 -160 M-38 -126 L-28 -118 L-30 -104 '
                 f'M38 -126 L28 -116 L30 -104 M-16 -104 L0 -98 L16 -104" fill="none" stroke="{rock}" stroke-width="2.2"/>')
        waist = (f'<path d="M-50 -46 L50 -46 L46 -26 L-46 -26 Z" fill="{acc}"/><path d="M-50 -46 L50 -46" stroke="#1a1a20" stroke-width="5"/>'
                 f'<path d="M-30 -92 L-16 -84 L-20 -70 M18 -94 L30 -80 L22 -66 M-8 -66 L6 -60 L2 -50" fill="none" stroke="{rock}" stroke-width="2.2"/>')
        hand_r, wide, pants = 13, 1.35, skin
    if kind == "johnny":  # the Human Torch: a body of fire, flame for hair
        flames = lambda col, k: "".join(f'<path d="M{x} {y} Q{x - 14 * k} {y - 40 * k} {x + 4} {y - 70 * k} Q{x + 18 * k} {y - 34 * k} {x + 16} {y} Z"/>'
                                         for x, y in ((-56, -130), (-30, -170), (0, -182), (28, -170), (52, -130)))
        back.insert(0, f'<g fill="#ff6a10" stroke="none" opacity="0.85">{flames("#ff6a10", 1.2)}</g><circle cx="0" cy="-130" r="78" fill="#ffd23f" opacity="0.25" stroke="none"/>')
        top.append(f'<g fill="{acc}">{flames(acc, 0.7)}</g>')
        behind = f'<path d="M-44 -100 Q-70 -40 -40 -6 L40 -6 Q70 -40 44 -100 Z" fill="#ffd23f" opacity="0.45" stroke="none"/>'
        pants = robe
    if kind == "cynthia":  # Romani sorceress: red headscarf hung with gold coins
        back.append(f'<path d="M-54 -150 Q-56 -194 0 -194 Q56 -194 54 -150 L58 -92 Q0 -82 -58 -92 Z" fill="{acc}"/>')
        top.append(f'<path d="M-48 -158 Q-40 -194 0 -194 Q40 -194 48 -158 Q24 -176 0 -176 Q-24 -176 -48 -158 Z" fill="{acc}"/>'
                   + "".join(f'<circle cx="{x}" cy="{-162 + abs(x) * 0.12:.0f}" r="3.4" fill="{PAL["gold"]}" stroke-width="1.2"/>' for x in range(-40, 41, 10)))
        waist = f'<path d="M-30 -99 Q0 -66 30 -99 L34 -86 Q0 -54 -34 -86 Z" fill="{PAL["gold"]}"/>'
    if kind == "werner":  # Romani healer: dark hair and beard, waistcoat
        top.append(f'<path d="M-46 -146 Q-46 -188 0 -188 Q46 -188 46 -146 Q24 -164 0 -160 Q-24 -164 -46 -146 Z" fill="{HAIR["dark"]}"/>')
        beard = f'<path d="M-40 -128 Q-38 -86 0 -78 Q38 -86 40 -128 Q22 -108 0 -108 Q-22 -108 -40 -128 Z" fill="{HAIR["dark"]}"/>'
        waist = f'<path d="M-30 -98 L-6 -98 L0 -40 L-34 -40 Z M30 -98 L6 -98 L0 -40 L34 -40 Z" fill="#3a2a1e"/>' + "".join(
            f'<circle cx="-6" cy="{y}" r="2.4" fill="{acc}"/>' for y in (-88, -72, -56))
    if kind == "mephisto":  # lord of a hell: red skin, black hair swept into horns, a towering collar, yellow eyes
        behind = (f'<path d="M-34 -104 Q-90 -50 -84 -4 L84 -4 Q90 -50 34 -104 Z" fill="{robe}"/>'
                  f'<path d="M-30 -98 Q-72 -50 -68 -8 L68 -8 Q72 -50 30 -98 Z" fill="{acc}" stroke="none"/>')
        back.insert(0, f'<path d="M-34 -98 L-86 -200 L-60 -150 L-46 -214 L-20 -110 Z M34 -98 L86 -200 L60 -150 L46 -214 L20 -110 Z" fill="{robe}"/>')
        top.append(f'<path d="M-42 -142 L-70 -170 L-38 -156 Z M42 -142 L70 -170 L38 -156 Z" fill="{skin}"/>'
                   f'<path d="M-46 -150 Q-50 -188 -30 -196 L-40 -232 L-8 -190 Q0 -192 8 -190 L40 -232 L30 -196 Q50 -188 46 -150 Q24 -172 0 -164 Q-24 -172 -46 -150 Z" fill="#14100f"/>')
        eyes, rest = ("#ffe14a", "#1a0f12"), '<path d="M-14 -118 Q-4 -110 0 -112 Q8 -110 16 -120" fill="none" stroke-width="2"/>'
    if kind == "strange":  # Doctor Strange: dark hair with white temples, moustache and goatee, red cloak, the amulet
        behind = (f'<path d="M-34 -104 Q-84 -50 -78 -4 L78 -4 Q84 -50 34 -104 Z" fill="{acc}"/>'
                  f'<path d="M-30 -98 Q-68 -50 -64 -8 L64 -8 Q68 -50 30 -98 Z" fill="{darken(acc, 0.35)}" stroke="none"/>')
        back.insert(0, f'<path d="M-40 -98 L-70 -160 L-30 -118 Z M40 -98 L70 -160 L30 -118 Z" fill="{acc}"/>')
        top.append(f'<path d="M-46 -146 Q-46 -190 0 -190 Q46 -190 46 -146 Q36 -170 10 -166 Q-20 -174 -46 -146 Z" fill="{HAIR["dark"]}"/>'
                   f'<path d="M-46 -146 Q-46 -162 -40 -170 L-33 -150 Z M46 -146 Q46 -162 40 -170 L33 -150 Z" fill="{HAIR["white"]}"/>')
        beard = (f'<path d="M-16 -122 Q0 -128 16 -122 L14 -118 Q0 -122 -14 -118 Z" fill="{HAIR["dark"]}"/>'
                 f'<path d="M-8 -106 Q0 -104 8 -106 L4 -94 L-4 -94 Z" fill="{HAIR["dark"]}"/>')
        waist = (f'<path d="M-40 -42 L40 -42" stroke="{PAL["gold"]}" stroke-width="6"/><circle cx="0" cy="-90" r="9" fill="{PAL["gold"]}"/>'
                 f'<ellipse cx="0" cy="-90" rx="5" ry="3" fill="#4fbf6a" stroke-width="1.2"/>')
        pants = "#1a1f40"
    if kind == "householder":  # a rich host: white turban banded in gold, full dark beard, gold sash
        top.append(f'<path d="M-50 -156 Q-48 -204 0 -206 Q48 -204 50 -156 Q24 -170 0 -168 Q-24 -170 -50 -156 Z" fill="#f2e6c8"/>'
                   f'<path d="M-46 -176 Q0 -192 46 -176 M-40 -192 Q0 -170 44 -196" fill="none" stroke="{acc}" stroke-width="3"/>')
        beard = f'<path d="M-40 -128 Q-38 -84 0 -74 Q38 -84 40 -128 Q22 -108 0 -108 Q-22 -108 -40 -128 Z" fill="{HAIR["dark"]}"/>'
        waist = f'<path d="M-30 -96 L34 -40 L26 -34 L-36 -88 Z" fill="{acc}"/>'
    if kind == "servant":  # a household servant: head cloth tied with a cord, rope belt
        top.append(f'<path d="M-48 -150 Q-46 -194 0 -194 Q46 -194 48 -150 Q24 -166 0 -164 Q-24 -166 -48 -150 Z" fill="#e8dcc4"/>'
                   f'<path d="M-48 -158 Q0 -172 48 -158" fill="none" stroke="{acc}" stroke-width="4"/>')
        waist = f'<path d="M-38 -40 L38 -40" stroke="{acc}" stroke-width="5"/><path d="M-10 -40 L-14 -20 M-4 -40 L-4 -22" stroke="{acc}" stroke-width="3"/>'
    if kind == "king":  # a king of the parables: gold crown, full brown beard, gold collar
        top.append(f'<path d="M-46 -146 Q-46 -184 0 -184 Q46 -184 46 -146 Q24 -162 0 -160 Q-24 -162 -46 -146 Z" fill="{HAIR["brown"]}"/>'
                   f'<path d="M-32 -174 L-36 -208 L-18 -190 L0 -214 L18 -190 L36 -208 L32 -174 Z" fill="{acc}"/><circle cx="0" cy="-194" r="4" fill="#2f6fc0"/>')
        beard = f'<path d="M-40 -128 Q-38 -80 0 -70 Q38 -80 40 -128 Q22 -108 0 -108 Q-22 -108 -40 -128 Z" fill="{HAIR["brown"]}"/>'
        waist = f'<path d="M-30 -99 Q0 -80 30 -99 L32 -92 Q0 -70 -32 -92 Z" fill="{acc}"/>'
    if kind == "pharisee":  # a Pharisee: dark cap with the phylactery box, long beard, striped prayer shawl
        top.append(f'<path d="M-44 -158 Q-40 -194 0 -194 Q40 -194 44 -158 Q0 -170 -44 -158 Z" fill="#1e1c1a"/>'
                   f'<rect x="-9" y="-182" width="18" height="16" rx="2" fill="#1e1c1a"/>')
        beard = f'<path d="M-40 -126 Q-38 -70 0 -58 Q38 -70 40 -126 Q22 -106 0 -106 Q-22 -106 -40 -126 Z" fill="{HAIR["grey"]}"/>'
        waist = (f'<path d="M-34 -100 L-42 -14 L-26 -14 L-20 -96 Z M34 -100 L42 -14 L26 -14 L20 -96 Z" fill="{acc}"/>'
                 f'<path d="M-40 -30 L-27 -30 M-39 -24 L-26 -24 M40 -30 L27 -30 M39 -24 L26 -24" stroke="#2e3c5a" stroke-width="2.4"/>')
    if kind == "beggar":  # the poor and the lame: unkempt hair, patched rags, a crutch
        top.append(f'<path d="M-48 -144 Q-50 -190 0 -190 Q50 -190 48 -144 L40 -160 L30 -150 L16 -164 L0 -156 L-18 -166 L-30 -150 L-40 -162 Z" fill="{HAIR["brown"]}"/>')
        beard = f'<path d="M-38 -126 Q-36 -96 0 -90 Q36 -96 38 -126 Q20 -108 0 -108 Q-20 -108 -38 -126 Z" fill="{HAIR["brown"]}"/>'
        waist = (f'<path d="M-24 -80 L-8 -80 L-8 -64 L-24 -64 Z M10 -56 L26 -56 L26 -42 L10 -42 Z" fill="#6e5a3a" stroke-width="1.6" stroke-dasharray="3 2"/>'
                 f'<path d="M-36 -28 L-30 -20 L-22 -28 L-14 -20 L-6 -28 L2 -20 L10 -28 L18 -20 L26 -28 L34 -20" fill="none" stroke="{shade}" stroke-width="2.4"/>')
        held = f'<path d="M39 -2 L39 -118 M26 -118 L52 -118" fill="none" stroke="{PAL["wood_dark"]}" stroke-width="6"/>'
    if kind == "blind":  # a blind man: grey hair, a cloth bound over the eyes, a staff
        top.append(f'<path d="M-46 -146 Q-46 -186 0 -186 Q46 -186 46 -146 Q24 -160 0 -158 Q-24 -160 -46 -146 Z" fill="{HAIR["grey"]}"/>')
        beard = f'<path d="M-38 -126 Q-36 -90 0 -82 Q36 -90 38 -126 Q20 -108 0 -108 Q-20 -108 -38 -126 Z" fill="{HAIR["grey"]}"/>'
        front = f'<path d="M-47 -156 Q0 -164 47 -156 L47 -132 Q0 -140 -47 -132 Z" fill="{acc}"/><path d="M44 -150 L58 -128 L50 -126 Z" fill="{acc}"/>'
        held = f'<path d="M39 -2 L39 -160" fill="none" stroke="{PAL["wood"]}" stroke-width="6"/>'
    SH = lambda col: f'<path d="M-46 -146 Q-46 -186 0 -186 Q46 -186 46 -146 Q24 -164 0 -160 Q-24 -164 -46 -146 Z" fill="{col}"/>'
    BEARD = lambda col, low=-76: f'<path d="M-40 -128 Q-38 {low - 8} 0 {low} Q38 {low - 8} 40 -128 Q22 -108 0 -108 Q-22 -108 -40 -128 Z" fill="{col}"/>'
    LONG = lambda col: f'<path d="M-50 -150 Q-56 -198 0 -198 Q56 -198 50 -150 L56 -84 L-56 -84 Z" fill="{col}"/>'
    CLOTH = lambda col, band: (f'<path d="M-50 -150 Q-48 -196 0 -196 Q48 -196 50 -150 Q24 -166 0 -164 Q-24 -166 -50 -150 Z" fill="{col}"/>'
                               f'<path d="M-50 -158 Q0 -174 50 -158" fill="none" stroke="{band}" stroke-width="4"/>')
    CIRCLET = lambda col: f'<path d="M-44 -160 Q0 -176 44 -160" fill="none" stroke="{col}" stroke-width="6"/>'
    BLOND, AUBURN, SILVER = "#e0b850", "#9a4a24", "#d8dce4"
    if kind == "priest":
        top.append(f'<path d="M-46 -152 Q-50 -204 0 -206 Q50 -204 46 -152 Q24 -164 0 -164 Q-24 -164 -46 -152 Z" fill="{WHITE}"/>'
                   f'<path d="M-46 -164 Q0 -150 46 -164 M-42 -184 Q0 -170 42 -184" fill="none" stroke="#d8d2c4" stroke-width="3"/>'
                   f'<rect x="-12" y="-176" width="24" height="10" rx="2" fill="{PAL["gold"]}"/>')
        beard = BEARD(HAIR["grey"], -70)
        waist = f'<path d="M-34 -50 L34 -50 L34 -40 L-34 -40 Z" fill="{acc}"/><path d="M14 -40 L18 -8 M22 -40 L28 -10" stroke="{acc}" stroke-width="5"/>'
    if kind == "levite":
        top.append(f'<path d="M-44 -156 Q-40 -192 0 -192 Q40 -192 44 -156 Q0 -168 -44 -156 Z" fill="{WHITE}"/>')
        beard = BEARD(HAIR["dark"], -80)
        waist = f'<path d="M-36 -60 L36 -60 M-38 -48 L38 -48" stroke="{acc}" stroke-width="5"/>'
    if kind == "samaritan":
        top.append(CLOTH(acc, "#b0402c") + f'<path d="M-50 -166 Q0 -182 50 -166 M-48 -178 Q0 -194 48 -178" fill="none" stroke="#b0402c" stroke-width="3"/>')
        back.append(f'<path d="M-52 -150 L-56 -96 L-40 -100 Z M52 -150 L56 -96 L40 -100 Z" fill="{acc}"/>')
        beard = BEARD(HAIR["dark"], -90)
        waist = f'<path d="M-36 -48 L36 -48" stroke="{acc}" stroke-width="7"/><circle cx="26" cy="-38" r="9" fill="#8a5a34"/>'
    if kind == "robber":
        top.append(f'<path d="M-48 -146 Q-48 -192 0 -192 Q48 -192 48 -146 Q24 -166 0 -164 Q-24 -166 -48 -146 Z" fill="{acc}"/>'
                   f'<path d="M44 -160 L66 -140 L58 -136 L46 -150 Z" fill="{acc}"/><path d="M22 -152 L32 -128" stroke="#8a3a2a" stroke-width="2.4"/>')
        beard = f'<path d="M-38 -126 Q-36 -102 0 -98 Q36 -102 38 -126 Q20 -110 0 -110 Q-20 -110 -38 -126 Z" fill="#4a3a30" opacity="0.75"/>'
        held = f'<path d="M5 -40 L5 -120" stroke="#c8ccd2" stroke-width="5"/><path d="M-3 -44 L13 -44" stroke="{PAL["wood_dark"]}" stroke-width="6"/>'
        waist = f'<path d="M-36 -40 L36 -40" stroke="#2a2018" stroke-width="6"/>'
    if kind == "innkeeper":
        top.append(f'<path d="M-46 -146 Q-48 -166 -40 -170 L-36 -150 Z M46 -146 Q48 -166 40 -170 L36 -150 Z" fill="{HAIR["dark"]}"/>')
        beard = f'<path d="M-20 -122 Q0 -130 20 -122 L18 -114 Q0 -120 -18 -114 Z" fill="{HAIR["dark"]}"/>'
        waist = f'<path d="M-26 -84 L26 -84 L32 -20 L-32 -20 Z" fill="{acc}"/><path d="M-30 -86 L30 -86" stroke="{acc}" stroke-width="4"/>'
    if kind == "peter":
        top.append(f'<path d="M-48 -146 Q-52 -190 0 -190 Q52 -190 48 -146 L40 -158 L30 -150 L18 -162 L4 -154 L-10 -164 L-24 -152 L-36 -162 Z" fill="#6a5a4a"/>')
        beard = BEARD("#6a5a4a", -78)
        waist = f'<path d="M-38 -40 L38 -40" stroke="{acc}" stroke-width="5"/><path d="M-10 -40 L-14 -18 M-4 -40 L-4 -20" stroke="{acc}" stroke-width="3"/>'
    if kind == "john":
        back.append(f'<path d="M-50 -150 Q-54 -192 0 -192 Q54 -192 50 -150 L52 -110 L-52 -110 Z" fill="{HAIR["brown"]}"/>')
        top.append(f'<path d="M-46 -146 Q-44 -188 0 -188 Q44 -188 46 -146 Q30 -168 6 -162 Q-24 -172 -46 -146 Z" fill="{HAIR["brown"]}"/>')
        waist = f'<path d="M-18 -100 L-6 -104 L30 -14 L18 -8 Z" fill="{acc}"/>'
    if kind == "zacchaeus":
        top.append(f'<path d="M-46 -146 Q-48 -168 -40 -174 L-34 -150 Z M46 -146 Q48 -168 40 -174 L34 -150 Z" fill="{HAIR["dark"]}"/>'
                   f'<path d="M-44 -156 Q0 -168 44 -156" fill="none" stroke="{acc}" stroke-width="4"/>')
        beard = f'<path d="M-22 -116 Q0 -88 22 -116 Q10 -108 0 -108 Q-10 -108 -22 -116 Z" fill="{HAIR["dark"]}"/>'
        waist = f'<path d="M-34 -52 L34 -52" stroke="{acc}" stroke-width="6"/><path d="M14 -50 Q30 -50 30 -32 Q30 -20 14 -22 Q2 -24 4 -38 Z" fill="{acc}"/>'
    if kind == "martha":
        top.append(CLOTH(acc, "#c9a640"))
        back.append(f'<path d="M-52 -150 L-56 -96 L-40 -100 Z M52 -150 L56 -96 L40 -100 Z" fill="{acc}"/>')
        waist = f'<path d="M-24 -80 L24 -80 L30 -12 L-30 -12 Z" fill="#efe6d0"/>'
    if kind == "lazarus":
        top.append(SH(HAIR["dark"]))
        beard = BEARD(HAIR["dark"], -88)
        waist = "".join(f'<path d="M-34 {y} Q0 {y + 8} 34 {y - 6}" fill="none" stroke="#c9c0ae" stroke-width="2.4"/>' for y in range(-90, -10, 14))
    if kind == "professor":
        top.append(f'<path d="M-46 -146 Q-46 -188 0 -188 Q46 -188 46 -146 Q30 -174 -10 -172 Q-34 -168 -46 -146 Z" fill="{HAIR["dark"]}"/>')
        front = (f'<g fill="none" stroke="{INK}" stroke-width="2.4"><circle cx="-18" cy="-140" r="13"/><circle cx="18" cy="-140" r="13"/>'
                 f'<path d="M-5 -141 L5 -141 M-31 -142 L-44 -146 M31 -142 L44 -146"/></g>')
        beard = f'<path d="M-18 -122 Q0 -128 18 -122 L16 -116 Q0 -120 -16 -116 Z" fill="{HAIR["dark"]}"/>'
        waist = f'<path d="M-20 -100 L0 -76 L20 -100" fill="none" stroke="{acc}" stroke-width="5"/><path d="M-36 -50 L36 -50" stroke="#1e1e28" stroke-width="7"/>'
    if kind == "buddha":
        top.append("".join(f'<circle cx="{x}" cy="{y}" r="8" fill="#2a2a34"/>' for x, y in
                           ((-36, -160), (-24, -172), (-10, -178), (6, -179), (20, -174), (34, -162), (-40, -148), (40, -150)))
                   + f'<ellipse cx="0" cy="-188" rx="18" ry="14" fill="#2a2a34"/><circle cx="0" cy="-150" r="3" fill="{PAL["gold"]}"/>')
        front = f'<path d="M-46 -140 Q-54 -126 -48 -106 L-44 -108 M46 -140 Q54 -126 48 -106 L44 -108" fill="{skin}" stroke-width="2"/>'
        waist = f'<path d="M-30 -98 L36 -98 L44 -6 L20 -6 Z" fill="{darken(robe, 0.1)}"/><path d="M-30 -98 L40 -20" stroke="{acc}" stroke-width="3"/>'
    if kind in ("lion", "old_lion", "lioness"):  # an upright storybook lion: a ruff of mane round the face, round ears, a muzzle
        mane = acc
        back.append("" if kind == "lioness" else "".join(f'<circle cx="{58 * math.cos(a):.1f}" cy="{-138 + 54 * math.sin(a):.1f}" r="24" fill="{mane}"/>' for a in (i * math.pi / 7 for i in range(14))))
        top.append(f'<circle cx="-34" cy="-170" r="11" fill="{skin}"/><circle cx="34" cy="-170" r="11" fill="{skin}"/>'
                   f'<circle cx="-34" cy="-170" r="5" fill="{darken(skin, 0.3)}" stroke="none"/><circle cx="34" cy="-170" r="5" fill="{darken(skin, 0.3)}" stroke="none"/>')
        front = (f'<ellipse cx="0" cy="-116" rx="20" ry="13" fill="{WHITE if kind == "old_lion" else "#f2dca8"}" stroke-width="2"/>'
                 f'<path d="M-7 -126 L7 -126 L0 -118 Z" fill="#5a3020" stroke-width="2"/>')
        waist = f'<path d="M-16 -98 L0 -82 L16 -98 Z" fill="{mane}"/>'
        behind = f'<path d="M20 -40 Q70 -40 74 -90 Q76 -106 88 -104" fill="none" stroke="{robe}" stroke-width="8"/><circle cx="90" cy="-104" r="9" fill="{mane}"/>'
    if kind == "beowulf":
        back.append(f'<path d="M-50 -150 Q-56 -196 0 -196 Q56 -196 50 -150 L54 -100 L-54 -100 Z" fill="{BLOND}"/>')
        top.append(SH(BLOND) + f'<path d="M-50 -132 L-54 -86 M50 -132 L54 -86" stroke="{darken(BLOND, 0.25)}" stroke-width="9"/>')
        beard = BEARD(BLOND, -82)
        behind = f'<path d="M-36 -100 L-60 -4 L60 -4 L36 -100 Z" fill="{acc}"/>'
        waist = f'<path d="M-36 -44 L36 -44" stroke="#3a2a1e" stroke-width="8"/><rect x="-7" y="-50" width="14" height="12" fill="{PAL["gold"]}"/>'
    if kind == "grendel":
        top.append(f'<path d="M-42 -156 Q0 -176 42 -156 L40 -144 Q0 -160 -40 -144 Z" fill="{darken(skin, 0.25)}"/>'
                   f'<path d="M-30 -176 L-36 -194 M-10 -180 L-12 -200 M12 -180 L14 -198 M30 -176 L38 -192" stroke="{darken(skin, 0.4)}" stroke-width="5"/>')
        claws, wide, eyes = True, 1.14, ("#f0e070", "#3a0a0a")
        rest = ('<path d="M-14 -112 Q0 -106 14 -112" fill="none"/><path d="M-9 -111 L-7 -102 L-5 -110 M5 -110 L7 -102 L9 -111" '
                f'fill="{WHITE}" stroke-width="1.4"/>')
        waist = f'<path d="M-40 -40 L40 -40 L34 -28 L-34 -28 Z" fill="{acc}"/>'
    if kind == "hrothgar":
        top.append(SH(HAIR["white"]) + CIRCLET(acc))
        beard = BEARD(HAIR["white"], -60)
        waist = f'<path d="M-30 -99 Q0 -80 30 -99 L32 -92 Q0 -70 -32 -92 Z" fill="#7a5a3a"/>'
    if kind == "wealhtheow":
        back.append(LONG(BLOND))
        top.append(SH(BLOND) + CIRCLET(acc) + f'<path d="M-48 -130 L-52 -60 M48 -130 L52 -60" stroke="{darken(BLOND, 0.2)}" stroke-width="10"/>')
        waist = f'<path d="M-30 -60 L30 -60" stroke="{acc}" stroke-width="5"/><circle cx="0" cy="-92" r="6" fill="{acc}"/>'
    if kind == "unferth":
        top.append(f'<path d="M-46 -146 Q-46 -190 0 -190 Q46 -190 46 -146 L40 -168 Q0 -178 -40 -168 Z" fill="{HAIR["dark"]}"/>')
        beard = f'<path d="M-22 -120 Q-14 -126 0 -122 Q14 -126 22 -120 L26 -104 L18 -116 Q0 -116 -18 -116 L-26 -104 Z" fill="{HAIR["dark"]}"/>'
        waist = f'<path d="M-36 -44 L36 -44" stroke="{acc}" stroke-width="6"/>'
    if kind == "grendel_mother":
        back.append(f'<path d="M-52 -150 Q-60 -200 0 -200 Q60 -200 52 -150 L60 -40 L44 -60 L40 -30 L24 -70 L-24 -70 L-40 -30 L-44 -60 L-60 -40 Z" fill="#1f3330"/>')
        top.append(f'<path d="M-48 -146 Q-46 -192 0 -192 Q46 -192 48 -146 L36 -160 L24 -146 L10 -164 L-6 -148 L-20 -164 L-34 -148 Z" fill="#1f3330"/>')
        claws, eyes = True, ("#d8f0a0", "#1a1a10")
        rest = '<path d="M-14 -110 Q0 -116 14 -110" fill="none"/>'
    if kind == "thane":
        top.append(f'<path d="M-44 -150 Q-44 -206 0 -214 Q44 -206 44 -150 Z" fill="#9aa2aa"/><path d="M-46 -150 L46 -150" stroke="#6e767e" stroke-width="7"/>'
                   f'<path d="M-4 -150 L4 -150 L3 -126 L-3 -126 Z" fill="#9aa2aa"/>')
        beard = BEARD(HAIR["brown"], -80)
        waist = f'<path d="M-36 -44 L36 -44" stroke="#3a2a1e" stroke-width="7"/>'
        held = f'<path d="M5 -40 L5 -230" stroke="{PAL["wood_dark"]}" stroke-width="5"/><path d="M5 -230 L-3 -250 L5 -264 L13 -250 Z" fill="#c8ccd2"/>'
    if kind == "arthur":
        top.append(f'<path d="M-46 -146 Q-46 -190 0 -190 Q46 -190 46 -146 Q34 -170 8 -164 Q-22 -174 -46 -146 Z" fill="{BLOND}"/>')
        waist = f'<path d="M-38 -44 L38 -44" stroke="#5a3a24" stroke-width="6"/><path d="M-30 -98 L30 -98" stroke="{acc}" stroke-width="4"/>'
    if kind == "merlin":
        top.append(f'<path d="M-52 -162 L0 -290 L56 -164 Q0 -176 -52 -162 Z" fill="{robe}"/><ellipse cx="0" cy="-163" rx="58" ry="10" fill="{robe}"/>'
                   + "".join(f'<path d="{star_path(x, y, 7, 3, 5)}" fill="{acc}" stroke="none"/>' for x, y in ((-10, -200), (12, -232), (-2, -256))))
        beard = BEARD(HAIR["white"], -40) + f'<path d="M-34 -132 Q-20 -138 0 -130 Q20 -138 34 -132" fill="none" stroke="{HAIR["white"]}" stroke-width="7"/>'
        held = f'<path d="M5 -40 L5 -240" stroke="{PAL["wood"]}" stroke-width="7"/><circle cx="5" cy="-248" r="12" fill="#9fd8ff"/>'
    if kind == "kay":
        top.append(f'<path d="M-46 -146 Q-46 -190 0 -190 Q46 -190 46 -146 Q30 -174 0 -170 Q-30 -174 -46 -146 Z" fill="{HAIR["dark"]}"/>')
        beard = f'<path d="M-22 -120 Q0 -128 22 -120 L20 -112 Q0 -118 -20 -112 Z" fill="{HAIR["dark"]}"/>'
        waist = f'<path d="M-38 -44 L38 -44" stroke="#2a2018" stroke-width="6"/><path d="M-12 -88 L12 -88 M0 -96 L0 -60" stroke="{acc}" stroke-width="5"/>'
    if kind == "ector":
        top.append(SH(HAIR["grey"]))
        beard = BEARD(HAIR["grey"], -72)
        waist = f'<path d="M-34 -50 L34 -50" stroke="{acc}" stroke-width="6"/>'
    if kind == "knight":
        top.append(f'<path d="M-48 -140 Q-50 -200 0 -202 Q50 -200 48 -140 L40 -142 Q40 -184 0 -186 Q-40 -184 -40 -142 Z" fill="#9aa2aa"/>'
                   f'<path d="M-4 -186 L4 -186 L3 -128 L-3 -128 Z" fill="#9aa2aa"/>')
        waist = f'<path d="M-12 -86 L12 -86 M0 -96 L0 -50" stroke="{acc}" stroke-width="7"/><path d="M-38 -40 L38 -40" stroke="#2a2018" stroke-width="6"/>'
        held = f'<path d="M5 -40 L5 -150" stroke="#c8ccd2" stroke-width="6"/><path d="M-9 -46 L19 -46" stroke="{PAL["gold"]}" stroke-width="5"/>'
    if kind == "lady_lake":
        back.append(LONG(SILVER) + f'<path d="M-56 -84 Q-60 -20 -44 10 M56 -84 Q60 -20 44 10" stroke="{SILVER}" stroke-width="14" fill="none"/>')
        top.append(SH(SILVER) + f'<circle cx="0" cy="-176" r="6" fill="#9fd8ff"/>')
        waist = f'<path d="M-30 -60 Q0 -50 30 -60" fill="none" stroke="{acc}" stroke-width="4"/>'
    if kind == "perseus":
        top.append(f'<path d="M-48 -146 Q-50 -196 0 -196 Q50 -196 48 -146 Q30 -170 0 -168 Q-30 -170 -48 -146 Z" fill="#c98a4a"/>'
                   f'<path d="M-46 -170 Q-80 -190 -74 -160 Q-66 -168 -46 -160 Z M46 -170 Q80 -190 74 -160 Q66 -168 46 -160 Z" fill="{WHITE}"/>')
        behind = f'<path d="M-32 -100 L-56 -6 L56 -6 L32 -100 Z" fill="{acc}"/>'
        waist = f'<path d="M-36 -44 L36 -44" stroke="#8a5a2a" stroke-width="6"/>'
        held = f'<path d="M5 -40 L5 -140" stroke="#c8ccd2" stroke-width="6"/><path d="M-5 -46 L15 -46" stroke="#8a5a2a" stroke-width="5"/>'
    if kind == "medusa":
        snakes = "".join(f'<path d="M{x} -170 q{d * 12} -20 {d * 4} -34 q{-d * 10} -14 {d * 6} -26" fill="none" stroke="#3f7a3a" stroke-width="7"/>'
                         f'<circle cx="{x + d * 10}" cy="-230" r="6" fill="#3f7a3a"/>' for x, d in ((-40, -1), (-22, 1), (0, -1), (22, 1), (40, -1)))
        back.append(snakes + f'<path d="M-50 -150 Q-70 -120 -60 -90 M50 -150 Q70 -120 60 -90" stroke="#3f7a3a" stroke-width="8" fill="none"/>')
        top.append(f'<path d="M-46 -150 Q-44 -186 0 -186 Q44 -186 46 -150 Q24 -166 0 -164 Q-24 -166 -46 -150 Z" fill="#3f7a3a"/>')
        eyes, rest = ("#f4e04a", "#1a1a10"), ('<path d="M-12 -112 Q0 -106 12 -112" fill="none"/><path d="M-6 -111 L-4 -104 L-2 -110 M2 -110 L4 -104 L6 -111" '
                                                f'fill="{WHITE}" stroke-width="1.4"/>')
        claws = True
        waist = f'<path d="M-30 -96 L30 -96" stroke="{acc}" stroke-width="5"/>'
    if kind == "athena":
        top.append(f'<path d="M-48 -146 Q-50 -204 0 -206 Q50 -204 48 -146 L36 -146 L36 -170 L-36 -170 L-36 -146 Z" fill="#c9a640"/>'
                   f'<path d="M-30 -206 Q0 -270 40 -232 Q10 -230 0 -206 Z" fill="#b22222"/>')
        back.append(LONG(HAIR["dark"]))
        waist = f'<path d="M-28 -96 Q0 -70 28 -96 L30 -82 Q0 -56 -30 -82 Z" fill="{acc}"/><circle cx="0" cy="-80" r="7" fill="#3f7a3a"/>'
        held = f'<path d="M5 -10 L5 -250" stroke="{PAL["wood"]}" stroke-width="6"/><path d="M5 -250 L-4 -270 L5 -292 L14 -270 Z" fill="#c9a640"/>'
    if kind == "polydectes":
        top.append(SH(HAIR["dark"]) + "".join(f'<ellipse cx="{x}" cy="{y}" rx="9" ry="5" fill="{acc}" transform="rotate({r} {x} {y})"/>'
                                               for x, y, r in ((-38, -166, -40), (-22, -178, -20), (0, -182, 0), (22, -178, 20), (38, -166, 40))))
        beard = BEARD(HAIR["dark"], -78)
        waist = f'<path d="M-30 -96 L34 -40 L26 -34 L-36 -88 Z" fill="{acc}"/>'
    if kind == "danae":
        top.append(SH(HAIR["dark"]) + f'<circle cx="0" cy="-192" r="16" fill="{HAIR["dark"]}"/>')
        waist = f'<path d="M-30 -60 Q0 -50 30 -60" fill="none" stroke="{acc}" stroke-width="5"/>'
    if kind == "andromeda":
        back.append("".join(f'<circle cx="{x}" cy="{y}" r="16" fill="#2a2020"/>' for x, y in
                            ((-48, -150), (-50, -122), (-46, -96), (48, -150), (50, -122), (46, -96), (-30, -184), (0, -192), (30, -184))))
        top.append(SH("#2a2020") + CIRCLET(acc))
        waist = f'<path d="M-30 -60 Q0 -50 30 -60" fill="none" stroke="{acc}" stroke-width="5"/>'
    if kind == "theseus":
        top.append(f'<path d="M-46 -146 Q-48 -192 0 -192 Q48 -192 46 -146 L38 -160 L26 -150 L12 -164 L-4 -152 L-20 -164 L-34 -150 Z" fill="{HAIR["dark"]}"/>'
                   f'<path d="M-46 -158 Q0 -172 46 -158" fill="none" stroke="{acc}" stroke-width="5"/>')
        behind = f'<path d="M-32 -100 L-56 -6 L56 -6 L32 -100 Z" fill="{acc}"/>'
        waist = f'<path d="M-36 -44 L36 -44" stroke="#8a5a2a" stroke-width="6"/>'
        held = f'<path d="M5 -40 L5 -130" stroke="#c8ccd2" stroke-width="6"/><path d="M-5 -46 L15 -46" stroke="#8a5a2a" stroke-width="5"/>'
    if kind == "minotaur":
        top.append(f'<path d="M-40 -168 Q-90 -176 -96 -224 Q-74 -196 -36 -186 Z M40 -168 Q90 -176 96 -224 Q74 -196 36 -186 Z" fill="#efe6d0"/>'
                   f'<ellipse cx="-50" cy="-150" rx="14" ry="8" fill="{skin}" transform="rotate(-20 -50 -150)"/>'
                   f'<ellipse cx="50" cy="-150" rx="14" ry="8" fill="{skin}" transform="rotate(20 50 -150)"/>'
                   f'<path d="M-30 -180 Q0 -196 30 -180 Q0 -170 -30 -180 Z" fill="{darken(skin, 0.3)}"/>')
        front = (f'<ellipse cx="0" cy="-114" rx="26" ry="16" fill="#b08a6a" stroke-width="2.4"/><circle cx="-9" cy="-114" r="3" fill="{INK}"/>'
                 f'<circle cx="9" cy="-114" r="3" fill="{INK}"/><circle cx="0" cy="-100" r="7" fill="none" stroke="{PAL["gold"]}" stroke-width="3"/>')
        wide, eyes = 1.12, ("#f0d0a0", "#2a0a0a")
        waist = f'<path d="M-40 -40 L40 -40 L34 -26 L-34 -26 Z" fill="{acc}"/>'
    if kind == "ariadne":
        back.append(LONG(AUBURN))
        top.append(SH(AUBURN))
        waist = f'<path d="M-30 -60 Q0 -50 30 -60" fill="none" stroke="{acc}" stroke-width="5"/>'
        held = f'<circle cx="5" cy="-36" r="11" fill="#c0282c"/><path d="M-2 -40 Q5 -30 12 -40 M-3 -34 Q5 -26 13 -34" fill="none" stroke="#8a1a1e" stroke-width="1.6"/>'
    if kind == "minos":
        top.append(SH(HAIR["dark"]) + f'<path d="M-32 -172 L-36 -202 L-16 -186 L0 -206 L16 -186 L36 -202 L32 -172 Z" fill="{acc}"/>'
                   f'<path d="M-34 -196 Q-56 -206 -52 -230 Q-44 -210 -30 -204 Z M34 -196 Q56 -206 52 -230 Q44 -210 30 -204 Z" fill="{acc}"/>')
        beard = BEARD(HAIR["dark"], -70)
        waist = f'<path d="M-30 -99 Q0 -80 30 -99 L32 -92 Q0 -70 -32 -92 Z" fill="{acc}"/>'
    if kind == "aegeus":
        top.append(SH(HAIR["white"]) + CIRCLET(PAL["gold"]))
        beard = BEARD(HAIR["white"], -66)
        waist = f'<path d="M-30 -99 Q0 -80 30 -99 L32 -92 Q0 -70 -32 -92 Z" fill="{acc}"/>'
    if kind == "piper":
        top.append(SH(AUBURN) + f'<path d="M-50 -164 Q-40 -206 10 -204 Q52 -200 50 -164 Q0 -178 -50 -164 Z" fill="{acc}"/>'
                   f'<path d="M30 -196 Q70 -250 96 -236 Q60 -226 38 -190 Z" fill="#c8402c"/>')
        beard = f'<path d="M-20 -114 Q0 -86 20 -114 Q10 -106 0 -106 Q-10 -106 -20 -114 Z" fill="{AUBURN}"/>'
        waist = (f'<path d="M0 -102 L-30 -98 L-44 -26 L0 -18 Z" fill="{shade}" stroke-width="2"/>'
                 f'<path d="M-38 -40 L38 -40" stroke="#5a3a24" stroke-width="5"/>')
        held = f'<path d="M-30 -50 L40 -36" stroke="#8a5a2a" stroke-width="7"/>' + "".join(f'<circle cx="{x}" cy="{-48 + (x + 30) * 0.2:.0f}" r="1.6" fill="{INK}"/>' for x in (-14, -2, 10, 22))
    if kind == "lame_boy":
        top.append(SH(HAIR["brown"]))
        waist = (f'<path d="M-24 -80 L-8 -80 L-8 -64 L-24 -64 Z" fill="#6e5a3a" stroke-width="1.6" stroke-dasharray="3 2"/>'
                 f'<path d="M-38 -40 L38 -40" stroke="{acc}" stroke-width="4"/>')
        held = f'<path d="M39 -2 L39 -118 M26 -118 L52 -118" fill="none" stroke="{PAL["wood_dark"]}" stroke-width="6"/>'
    if kind == "angel":
        back.insert(0, f'<g fill="{WHITE}"><path d="M-20 -90 C-110 -170 -150 -80 -120 -20 C-90 -60 -50 -70 -20 -60 Z"/>'
                       f'<path d="M20 -90 C110 -170 150 -80 120 -20 C90 -60 50 -70 20 -60 Z"/></g>')
        top.append(f'<ellipse cx="0" cy="-196" rx="26" ry="7" fill="none" stroke="{PAL["gold"]}" stroke-width="5"/>'
                   f'<path d="M-46 -146 Q-46 -186 0 -186 Q46 -186 46 -146 Q30 -166 0 -162 Q-30 -166 -46 -146 Z" fill="#e8c060"/>')
    REACTOR = lambda r=10: (f'<circle cx="0" cy="-84" r="{r + 5}" fill="#9fe6ff" opacity="0.45" stroke="none"/>'
                            f'<circle cx="0" cy="-84" r="{r}" fill="#e8fbff" stroke-width="2"/>')
    HELM = lambda col: f'<path d="M-48 -100 L-48 -170 Q-48 -194 0 -194 Q48 -194 48 -170 L48 -100 Q0 -92 -48 -100 Z" fill="{col}"/>'
    if kind == "tony":
        top.append(f'<path d="M-46 -146 Q-48 -190 -4 -194 Q44 -196 46 -146 Q36 -176 10 -170 Q-22 -180 -46 -146 Z" fill="{HAIR["dark"]}"/>')
        beard = (f'<path d="M-18 -121 Q0 -127 18 -121 L16 -116 Q0 -120 -16 -116 Z M-9 -105 Q0 -102 9 -105 L5 -92 L-5 -92 Z" fill="{HAIR["dark"]}"/>'
                 f'<path d="M-16 -116 L-11 -103 M16 -116 L11 -103" stroke="{HAIR["dark"]}" stroke-width="3"/>')
        waist, pants = REACTOR(), "#2e3440"
    if kind == "yinsen":
        top.append(SH(HAIR["grey"]))
        beard = BEARD(HAIR["grey"], -94)
        front = (f'<g fill="none" stroke-width="2.6"><circle cx="-13" cy="-142" r="15"/><circle cx="13" cy="-142" r="15"/>'
                 f'<path d="M-2 -144 L2 -144 M-28 -144 L-44 -148 M28 -144 L44 -148"/></g>')
    if kind == "mk1":  # bolted plates, a bucket helmet: the face only shows through two slits
        dk = darken(skin, 0.3)
        front = (HELM(skin) + f'<path d="M-30 -147 L-8 -147 L-8 -138 L-30 -138 Z M8 -147 L30 -147 L30 -138 L8 -138 Z M-14 -119 L14 -119 L14 -112 L-14 -112 Z" fill="#141518"/>'
                 f'<path d="M0 -194 L0 -150 M-48 -128 L-30 -128 M48 -128 L30 -128" fill="none" stroke="{dk}" stroke-width="2.4"/>'
                 + "".join(f'<circle cx="{x}" cy="{y}" r="2.6" fill="{dk}" stroke-width="1"/>' for x, y in ((-40, -176), (40, -176), (-40, -108), (40, -108), (-20, -186), (20, -186))))
        waist = (REACTOR(12) + f'<path d="M-34 -64 L34 -64 M-36 -46 L36 -46" stroke="{dk}" stroke-width="2.4"/>'
                 + "".join(f'<circle cx="{x}" cy="-56" r="2.4" fill="{dk}" stroke-width="1"/>' for x in (-26, -9, 9, 26)))
        wide, hand_r, pants = 1.25, 11, robe
    if kind == "ironman":  # red shell, gold faceplate, white eye slits, the reactor
        gold = acc
        front = (HELM(skin) + f'<path d="M-34 -172 L34 -172 L37 -128 Q30 -104 0 -100 Q-30 -104 -37 -128 Z" fill="{gold}"/>'
                 f'<path d="M-27 -147 L-7 -143 L-7 -138 L-25 -140 Z M27 -147 L7 -143 L7 -138 L25 -140 Z" fill="#eefaff" stroke-width="1.6"/>'
                 f'<path d="M-12 -116 L12 -116 M-34 -160 Q0 -166 34 -160" fill="none" stroke="{darken(gold, 0.3)}" stroke-width="2"/>')
        waist = REACTOR() + f'<path d="M-36 -48 L36 -48 L34 -36 L-34 -36 Z" fill="{gold}"/><path d="M-30 -98 L-14 -70 M30 -98 L14 -70" stroke="{gold}" stroke-width="5"/>'
        wide, hand_r, pants = 1.1, 10, robe
    if kind == "monger":  # twice a man's bulk: domed helmet, slit visor, shoulder plates
        dk = darken(skin, 0.3)
        back.insert(0, f'<path d="M-50 -104 L-96 -96 L-90 -64 L-46 -70 Z M50 -104 L96 -96 L90 -64 L46 -70 Z" fill="{skin}"/>')
        front = (f'<path d="M-50 -98 L-50 -166 Q-50 -200 0 -200 Q50 -200 50 -166 L50 -98 Q0 -88 -50 -98 Z" fill="{skin}"/>'
                 f'<path d="M-34 -150 L34 -150 L28 -138 L-28 -138 Z" fill="#bff2ff" stroke-width="2"/>'
                 f'<path d="M-30 -122 L30 -122 M-24 -112 L24 -112 M0 -200 L0 -156" fill="none" stroke="{dk}" stroke-width="2.6"/>')
        waist = REACTOR(14) + f'<path d="M-40 -60 L40 -60 M-40 -44 L40 -44" stroke="{dk}" stroke-width="3"/>'
        wide, hand_r, pants = 1.5, 15, robe
    if kind == "obadiah":
        top.append(f'<path d="M-46 -138 Q-48 -160 -40 -168 L-34 -146 Z M46 -138 Q48 -160 40 -168 L34 -146 Z" fill="{HAIR["grey"]}"/>'
                   f'<ellipse cx="-14" cy="-168" rx="12" ry="5" fill="{WHITE}" opacity="0.35" stroke="none"/>')
        beard = BEARD(HAIR["grey"], -86)
        waist = f'<path d="M-12 -101 L0 -82 L12 -101 Z" fill="{acc}"/><path d="M-3 -99 L3 -99 L5 -68 L0 -62 L-5 -68 Z" fill="#7a1f2a"/>'
    if kind == "pepper":
        back.append(LONG("#d08850"))
        top.append(SH("#d08850"))
        waist = f'<path d="M-34 -58 L34 -58" stroke="{acc}" stroke-width="4"/>'
    if kind == "rhodey":
        top.append(f'<path d="M-46 -148 Q-46 -184 0 -184 Q46 -184 46 -148 Q24 -160 0 -158 Q-24 -160 -46 -148 Z" fill="{HAIR["dark"]}"/>')
        waist = (f'<path d="M-24 -84 L-8 -84 L-8 -78 L-24 -78 Z" fill="#c0282c" stroke-width="1.4"/><path d="M-24 -78 L-8 -78 L-8 -72 L-24 -72 Z" fill="#2a8a4a" stroke-width="1.4"/>'
                 + "".join(f'<circle cx="0" cy="{y}" r="2.6" fill="{acc}" stroke-width="1"/>' for y in (-90, -74, -58)))
    if kind == "omniman":  # white suit, red cape, swept-back black hair, a heavy moustache
        behind = (f'<path d="M-34 -104 Q-86 -50 -80 -4 L80 -4 Q86 -50 34 -104 Z" fill="{acc}"/>'
                  f'<path d="M-30 -98 Q-70 -50 -66 -8 L66 -8 Q70 -50 30 -98 Z" fill="{darken(acc, 0.3)}" stroke="none"/>')
        top.append(f'<path d="M-46 -146 Q-50 -196 0 -196 Q50 -196 46 -146 Q40 -180 0 -178 Q-40 -180 -46 -146 Z" fill="{HAIR["dark"]}"/>'
                   f'<path d="M-46 -146 L-44 -128 L-40 -146 Z M46 -146 L44 -128 L40 -146 Z" fill="{HAIR["dark"]}"/>')
        beard = (f'<path d="M-28 -114 Q-16 -128 0 -121 Q16 -128 28 -114 Q24 -106 14 -112 Q6 -114 0 -116 Q-6 -114 -14 -112 Q-24 -106 -28 -114 Z" fill="{HAIR["dark"]}"/>')
        waist, pants, wide = f'<path d="M-40 -44 L40 -44" stroke="{acc}" stroke-width="7"/>', robe, 1.1
    if kind == "mark":  # Invincible: yellow front, blue sides and limbs, a dark mask round white lenses
        top.append(f'<path d="M-46 -150 L-40 -180 L-26 -170 L-16 -192 L-2 -176 L12 -194 L22 -174 L38 -186 L46 -150 Q0 -170 -46 -150 Z" fill="{HAIR["dark"]}"/>'
                   f'<path d="M-44 -158 Q0 -170 44 -158 L44 -128 Q20 -122 0 -130 Q-20 -122 -44 -128 Z" fill="{acc}"/>')
        eyes = (WHITE, "#1a2a5a")
        waist = (f'<path d="M-30 -98 L-24 -98 L-38 -26 L-44 -26 Z M30 -98 L24 -98 L38 -26 L44 -26 Z" fill="{shade}" stroke="none"/>'
                 f'<path d="M-40 -34 L40 -34" stroke="{shade}" stroke-width="8"/>')
        pants = shade
    if kind == "debbie":
        back.append(f'<path d="M-50 -150 Q-56 -198 0 -198 Q56 -198 50 -150 L54 -110 L-54 -110 Z" fill="{AUBURN}"/>')
        top.append(SH(AUBURN))
        waist = "".join(f'<circle cx="0" cy="{y}" r="2.4" fill="{acc}" stroke-width="1"/>' for y in (-88, -72, -56))
    if kind == "immortal":
        top.append(f'<path d="M-46 -146 Q-48 -192 0 -192 Q48 -192 46 -146 Q30 -166 6 -168 L0 -156 L-6 -168 Q-30 -166 -46 -146 Z" fill="{HAIR["dark"]}"/>')
        beard = f'<path d="M-36 -124 Q-30 -96 0 -92 Q30 -96 36 -124 Q20 -110 0 -110 Q-20 -110 -36 -124 Z" fill="{HAIR["dark"]}" opacity="0.45" stroke="none"/>'
        waist = (f'<path d="M0 -94 L14 -80 L0 -66 L-14 -80 Z" fill="{acc}"/><path d="M-40 -42 L40 -42" stroke="{acc}" stroke-width="6"/>')
        behind = f'<path d="M-34 -104 Q-80 -50 -74 -4 L74 -4 Q80 -50 34 -104 Z" fill="#6a1a24"/>'
        pants = robe
    if kind == "darkwing":  # a pointed-eared black cowl and a scalloped cape
        top.append(f'<path d="M-48 -126 L-48 -172 L-38 -210 L-24 -184 L24 -184 L38 -210 L48 -172 L48 -126 Q24 -134 0 -132 Q-24 -134 -48 -126 Z" fill="{robe}"/>')
        eyes = (acc, "#1a1a1a")
        behind = f'<path d="M-34 -104 Q-92 -50 -86 -4 L-60 -16 L-40 -4 L-20 -16 L0 -4 L20 -16 L40 -4 L60 -16 L86 -4 Q92 -50 34 -104 Z" fill="{robe}"/>'
        waist, pants = f'<path d="M-40 -42 L40 -42" stroke="{acc}" stroke-width="6"/>', robe
    if kind == "redrush":  # a red cowl, yellow lightning on the chest
        top.append(f'<path d="M-48 -126 Q-50 -194 0 -194 Q50 -194 48 -126 Q40 -150 24 -158 Q0 -150 -24 -158 Q-40 -150 -48 -126 Z" fill="{robe}"/>'
                   f'<path d="M-44 -170 L-62 -176 L-46 -160 Z M44 -170 L62 -176 L46 -160 Z" fill="{acc}"/>')
        waist, pants = f'<path d="M6 -98 L-10 -74 L4 -74 L-8 -50 L16 -80 L2 -80 L12 -98 Z" fill="{acc}"/><path d="M-40 -42 L40 -42" stroke="{acc}" stroke-width="5"/>', robe
    if kind == "warwoman":  # bronze cuirass, winged helmet, long dark hair, a spiked mace
        back.append(LONG(HAIR["dark"]))
        top.append(f'<path d="M-48 -146 Q-48 -196 0 -196 Q48 -196 48 -146 Q24 -160 0 -158 Q-24 -160 -48 -146 Z" fill="{robe}"/>'
                   f'<path d="M-46 -168 Q-82 -192 -88 -226 Q-64 -204 -44 -188 Z M46 -168 Q82 -192 88 -226 Q64 -204 44 -188 Z" fill="{WHITE}"/>')
        waist = f'<path d="M-30 -98 Q0 -84 30 -98 L32 -88 Q0 -72 -32 -88 Z" fill="{acc}"/><path d="M-40 -40 L40 -40" stroke="{acc}" stroke-width="6"/>'
        held = (f'<path d="M39 -36 L39 -112" stroke="{PAL["wood_dark"]}" stroke-width="6"/>'
                f'<path d="M39 -146 Q55 -146 55 -130 Q55 -114 39 -114 Q23 -114 23 -130 Q23 -146 39 -146 Z" fill="#8a9098"/>'
                f'<path d="M39 -156 L39 -146 M59 -130 L55 -130 M19 -130 L23 -130" stroke="#8a9098" stroke-width="5"/>')
    hem = "-6" if length == "long" else "-26"
    hx = 44 if length == "long" else 38
    outline = f'M-30 -98 Q0 -106 30 -98 L{hx} {hem} Q0 {int(hem) + 8} -{hx} {hem} Z'
    body = (f'<g transform="scale({wide} 1)"><path d="{outline}" fill="{robe}"/>'
            f'<path d="M12 -101 Q22 -101 30 -98 L{hx} {hem} Q{hx - 12} {int(hem) + 4} {hx - 20} {int(hem) + 5} Z" fill="{darken(robe, 0.14)}" stroke="none"/>'
            f'<path d="{outline}" fill="none"/></g>')
    if kind in ("jesus", "master", "monk", "dancer"):
        body += f'<path d="M-18 -100 L-6 -104 L30 -14 L18 -8 Z" fill="{acc}"/>'
    elif kind in ("man", "child", "seeker", "samurai", "shepherd"):
        body += f'<path d="M-38 -34 L38 -34 L38 -26 L-38 -26 Z" fill="{shade}"/>'
    arm = lambda s: (f'<g id="arm_{"left" if s < 0 else "right"}" data-pivot="{30 * s} -92">'
                     f'<path d="M{37 * s} -97 L{25 * s} -94 L{30 * s} -64 L{42 * s} -66 Z" fill="{shade}"/>'
                     f'<g id="forearm_{"left" if s < 0 else "right"}" data-pivot="{36 * s} -65">'
                     f'<path d="M{42 * s} -67 L{30 * s} -64 L{33 * s} -44 L{44 * s} -46 Z" fill="{shade}"/>'
                     f'{held if s > 0 else ""}{talons(39 * s) if claws else ""}<circle cx="{39 * s}" cy="-40" r="{hand_r}" fill="{skin if kind != "herojack" else INK}"/></g></g>')
    talons = lambda x: (f'<path d="M{x - 7} -36 L{x - 10} -22 M{x} -34 L{x} -19 M{x + 7} -36 L{x + 10} -22" '
                        f'stroke="#9aa0a8" stroke-width="2.6"/>')
    held = held.replace("M5 ", "M39 ").replace("L5 ", "L39 ").replace("Q5 ", "Q39 ").replace(" 24 -226", " 58 -226") if held else ""
    foot = (lambda cx: f'<path d="M{cx - 10} -2 L{cx - 7} -13 L{cx + 7} -13 L{cx + 10} -2 Z" fill="{INK}"/><path d="M{cx} -2 L{cx} -11" stroke="#555" stroke-width="1.6"/>') if hooves \
        else (lambda cx: f'<ellipse cx="{cx}" cy="-4" rx="11" ry="5" fill="{INK}"/>')
    legs = (f'<g id="legs"><g id="leg_left" data-pivot="-11 -34"><path d="M-17 -36 L-5 -36 L-5 -6 L-17 -6 Z" fill="{pants}"/>'
            f'{foot(-13)}</g>'
            f'<g id="leg_right" data-pivot="11 -34"><path d="M5 -36 L17 -36 L17 -6 L5 -6 Z" fill="{pants}"/>'
            f'{foot(13)}</g></g>')
    torso = (f'<g id="torso" data-pivot="0 -30">{behind}<path d="M-8 -104 L8 -104 L8 -90 L-8 -90 Z" fill="{darken(skin, 0.18)}"/>{body}{waist}'
             f'{arm(-1)}{arm(1)}</g>')
    face = face_groups(*eyes)
    if rest:  # a character's own resting mouth (the golem cannot speak; Jack grins)
        face = re.sub(r'(<g id="mouth_X"[^>]*>).*?</g>', lambda m: m.group(1) + rest + "</g>", face)
    blush = '' if blush_off else '<g fill="#e8806e" opacity="0.4" stroke="none"><ellipse cx="-29" cy="-121" rx="8" ry="5"/><ellipse cx="29" cy="-121" rx="8" ry="5"/></g>'
    head = (f'<g id="head" data-pivot="0 -96">{"".join(back)}'
            f'<ellipse cx="0" cy="-138" rx="46" ry="42" fill="{darken(skin, 0.13)}"/>'
            f'<ellipse cx="-2.5" cy="-139.5" rx="42" ry="38" fill="{skin}" stroke="none"/>'
            f'{blush}{beard}{"".join(top)}{face}{front}</g>')
    return svg("-130 -240 260 250",
               f'<g id="char_root" data-pivot="0 0" stroke="{INK}" stroke-width="{SW}" stroke-linecap="round" stroke-linejoin="round">'
               f'{legs}{torso}{head}</g>')


# ---------------------------------------------------------------- props (base at 0,0 unless sky objects)
def g(body: str, sw: float = SW) -> str:
    return f'<g stroke="{INK}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round">{body}</g>'


def star_path(cx, cy, r1, r2, n=8):
    pts = []
    for i in range(n * 2):
        a = -math.pi / 2 + i * math.pi / n
        r = r1 if i % 2 == 0 else r2
        pts.append(f"{cx + r * math.cos(a):.1f} {cy + r * math.sin(a):.1f}")
    return "M" + " L".join(pts) + " Z"


P = PAL
PROPS: dict[str, tuple[str, str, str]] = {  # name: (viewBox, body, anchor)
    "star": ("-110 -110 220 220", f'<circle r="100" fill="{P["glow"]}" opacity="0.4"/>' + g(f'<path d="{star_path(0, 0, 70, 24)}" fill="{P["gold"]}"/>'), "0 0"),
    "moon": ("-70 -70 140 140", f'<circle r="64" fill="{P["glow"]}" opacity="0.3"/>' + g(f'<circle r="46" fill="#f6efd2"/><circle cx="-14" cy="-10" r="8" fill="#e4dbb8" stroke="none"/><circle cx="12" cy="14" r="6" fill="#e4dbb8" stroke="none"/>'), "0 0"),
    "cloud": ("-110 -50 220 90", g(f'<path d="M-90 30 Q-104 0 -70 -6 Q-66 -40 -26 -32 Q-6 -56 26 -36 Q66 -44 70 -6 Q104 0 90 30 Z" fill="{WHITE}"/>'), "0 0"),
    "dove": ("-40 -30 80 50", g(f'<path d="M-30 4 Q-10 -18 16 -6 L32 -12 L26 0 Q10 18 -18 12 Z" fill="{WHITE}"/><path d="M-6 -4 Q4 -30 18 -22 Q8 -10 4 2 Z" fill="#eeeae0"/><circle cx="20" cy="-8" r="1.8" fill="{INK}" stroke="none"/>'), "0 0"),
    "manger": ("-80 -80 160 84", g(f'<path d="M-60 -10 L-40 -56 M60 -10 L40 -56 M-60 -56 L-40 -10 M60 -56 L40 -10" stroke="{P["wood_dark"]}" stroke-width="7"/><path d="M-64 -64 L64 -64 L50 -36 L-50 -36 Z" fill="{P["wood"]}"/><path d="M-60 -64 Q-40 -80 -20 -66 Q0 -82 20 -66 Q40 -80 60 -64 Z" fill="{P["hay"]}"/>'), "0 0"),
    "sheep": ("-60 -70 120 72", g(f'<path d="M-26 -10 L-26 0 M-8 -10 L-8 0 M12 -10 L12 0 M28 -10 L28 0" stroke="{INK}" stroke-width="5"/><path d="M-44 -30 Q-50 -54 -26 -56 Q-14 -70 6 -60 Q26 -68 36 -50 Q50 -40 40 -22 Q30 -8 0 -10 Q-40 -8 -44 -30 Z" fill="{WHITE}"/><ellipse cx="44" cy="-44" rx="12" ry="15" fill="#3a3330"/>'), "0 0"),
    "scroll": ("-50 -44 100 46", g(f'<path d="M-30 -36 L30 -36 L30 -6 L-30 -6 Z" fill="#f2e2b8"/><rect x="-40" y="-42" width="10" height="40" rx="5" fill="{P["wood"]}"/><rect x="30" y="-42" width="10" height="40" rx="5" fill="{P["wood"]}"/><path d="M-22 -26 L22 -26 M-22 -18 L18 -18" stroke="#b8a070" stroke-width="2"/>'), "0 0"),
    "lamp": ("-34 -52 68 54", g(f'<path d="M-26 -12 Q-24 -2 0 -2 Q20 -2 28 -16 L14 -16 Q0 -22 -26 -12 Z" fill="#c98a4a"/>') + f'<path id="flame" d="M20 -18 Q14 -30 22 -46 Q30 -30 24 -18 Z" fill="{P["gold"]}" stroke="#e8772e" stroke-width="2"/>', "0 0"),
    "stones": ("-56 -40 112 42", g(f'<ellipse cx="-24" cy="-12" rx="24" ry="14" fill="{P["stone"]}"/><ellipse cx="22" cy="-12" rx="22" ry="13" fill="{P["stone_dark"]}"/><ellipse cx="0" cy="-26" rx="18" ry="12" fill="{P["stone"]}"/>'), "0 0"),
    "stone": ("-70 -136 140 138", g(f'<circle cx="0" cy="-66" r="64" fill="{P["stone"]}"/><path d="M-30 -96 Q-10 -110 14 -100 M-40 -50 Q-20 -40 0 -46" fill="none" stroke="{P["stone_dark"]}" stroke-width="3"/>'), "0 0"),
    "rock": ("-90 -96 180 98", g(f'<path d="M-82 0 Q-90 -50 -50 -74 Q-10 -96 40 -80 Q84 -60 84 0 Z" fill="{P["stone"]}"/><path d="M-40 -50 Q-10 -64 20 -56" fill="none" stroke="{P["stone_dark"]}" stroke-width="3"/>'), "0 0"),
    "boat": ("-170 -190 340 194", g(f'<path d="M-6 -60 L-6 -180" stroke="{P["wood_dark"]}" stroke-width="7"/><path d="M0 -176 L80 -72 L0 -72 Z" fill="#f2e8d0"/><path d="M-160 -60 L160 -60 Q130 0 0 0 Q-130 0 -160 -60 Z" fill="{P["wood"]}"/><path d="M-150 -44 L150 -44" stroke="{P["wood_dark"]}" stroke-width="4"/>'), "0 0"),
    "hull": ("-170 -56 340 60", g(f'<path d="M-160 -48 L160 -48 L138 -6 Q0 2 -138 -6 Z" fill="{P["wood"]}"/><path d="M-150 -32 L150 -32 M-120 -16 L120 -16" stroke="{P["wood_dark"]}" stroke-width="3"/>'
                                  f'<path d="M-160 -48 L160 -48" stroke="{P["wood_dark"]}" stroke-width="6"/>'), "0 0"),  # a boat with people in it: no mast to hide their faces
    "net": ("-66 -56 132 58", g(f'<path d="M-60 0 Q-40 -54 0 -50 Q40 -54 60 0 Z" fill="#d9c79a" fill-opacity="0.6"/>' + "".join(f'<path d="M{x} 0 L{x // 2} -50" stroke="#8c7a55" stroke-width="2"/>' for x in range(-50, 60, 20)) + "".join(f'<path d="M-{56 - y} -{y} L{56 - y} -{y}" stroke="#8c7a55" stroke-width="2"/>' for y in range(10, 50, 12))), "0 0"),
    "tree": ("-192 -416 384 422", '<g transform="scale(1.6)">' + g(f'<path d="M-14 0 L-10 -110 Q-30 -140 -50 -150 M14 0 L10 -110 Q30 -130 46 -150 M-10 -110 L10 -110" stroke="{P["wood_dark"]}" stroke-width="3" fill="none"/><path d="M-16 0 L-10 -120 L10 -120 L16 0 Z" fill="{P["wood"]}"/><path d="M-100 -150 Q-110 -210 -50 -226 Q0 -262 56 -226 Q114 -210 100 -150 Q60 -110 0 -124 Q-60 -110 -100 -150 Z" fill="{P["leaf"]}"/><path d="M-60 -180 Q-30 -196 0 -184 M20 -200 Q46 -206 62 -186" fill="none" stroke="{P["leaf_dark"]}" stroke-width="3"/>') + "</g>", "0 0"),
    "house": ("-140 -214 280 216", g(f'<path d="M-124 0 L-124 -170 L124 -170 L124 0 Z" fill="#e4cfa6"/><path d="M-134 -170 L134 -170 L134 -190 L-134 -190 Z" fill="#c9b08a"/><path d="M-30 0 L-30 -80 Q0 -104 30 -80 L30 0 Z" fill="#6e4a28"/><path d="M60 -130 L96 -130 L96 -100 L60 -100 Z M-96 -130 L-60 -130 L-60 -100 L-96 -100 Z" fill="#4a3526"/>'), "0 0"),
    "hut": ("-120 -194 240 196", g(f'<path d="M-90 0 L-90 -90 L90 -90 L90 0 Z" fill="#d9b98a"/><path d="M-116 -86 L0 -186 L116 -86 Z" fill="{P["hay"]}"/><path d="M-80 -110 L80 -110 M-50 -140 L50 -140" stroke="#c9a640" stroke-width="3"/><path d="M-22 0 L-22 -60 L22 -60 L22 0 Z" fill="#6e4a28"/>'), "0 0"),
    "table": ("-110 -64 220 66", g(f'<path d="M-90 -50 L-84 0 M90 -50 L84 0" stroke="{P["wood_dark"]}" stroke-width="8"/><path d="M-104 -60 L104 -60 L104 -46 L-104 -46 Z" fill="{P["wood"]}"/>'), "0 0"),
    "cup": ("-20 -44 40 46", g(f'<path d="M-14 -40 L14 -40 Q14 -20 0 -18 Q-14 -20 -14 -40 Z M-3 -18 L3 -18 L4 -6 L-4 -6 Z M-12 -2 Q0 -8 12 -2 Z" fill="{P["gold"]}"/>'), "0 0"),
    "bread": ("-34 -28 68 30", g(f'<path d="M-30 -2 Q-34 -24 0 -24 Q34 -24 30 -2 Z" fill="#d9a05a"/><path d="M-14 -18 L-8 -8 M0 -20 L6 -10 M14 -18 L20 -8" stroke="#a8743a" stroke-width="2.5"/>'), "0 0"),
    "cross": ("-80 -330 160 334", g(f'<path d="M-14 0 L-14 -320 L14 -320 L14 0 Z" fill="{P["wood"]}"/><path d="M-74 -250 L74 -250 L74 -224 L-74 -224 Z" fill="{P["wood"]}"/><path d="M-6 -300 L-4 -40 M-60 -238 L60 -238" stroke="{P["wood_dark"]}" stroke-width="2"/>'), "0 0"),
    "thorns": ("-40 -26 80 28", g(f'<ellipse cx="0" cy="-12" rx="32" ry="10" fill="none" stroke="#6e5a3a" stroke-width="5"/>' + "".join(f'<path d="M{x} -12 l-4 -10 M{x} -12 l5 9" stroke="#6e5a3a" stroke-width="2.5"/>' for x in range(-26, 30, 9))), "0 0"),
    "tomb": ("-190 -244 380 246", g(f'<path d="M-180 0 Q-190 -150 -90 -220 Q0 -250 90 -220 Q190 -150 180 0 Z" fill="{P["stone"]}"/><path d="M-60 0 L-60 -90 Q0 -150 60 -90 L60 0 Z" fill="#2b2118"/><path d="M-120 -160 Q-80 -190 -30 -180 M60 -190 Q110 -170 140 -120" fill="none" stroke="{P["stone_dark"]}" stroke-width="4"/>'), "0 0"),
    "lotus": ("-50 -40 100 42", g(f'<ellipse cx="0" cy="-4" rx="44" ry="8" fill="{P["leaf"]}"/><path d="M0 -8 Q-30 -20 -24 -36 Q-8 -30 0 -8 Q8 -30 24 -36 Q30 -20 0 -8 Z" fill="#f2a6c0"/><path d="M0 -8 Q-12 -30 0 -40 Q12 -30 0 -8 Z" fill="#f7c6d6"/>'), "0 0"),
    "mirror": ("-40 -116 80 118", g(f'<path d="M-6 0 L-6 -50 L6 -50 L6 0 Z M-24 0 L24 0" fill="{P["wood"]}" stroke-width="3"/><circle cx="0" cy="-80" r="32" fill="#c9a640"/><circle cx="0" cy="-80" r="24" fill="#e8eef2"/><path d="M-12 -92 L4 -98" stroke="{WHITE}" stroke-width="4"/>'), "0 0"),
    "gate": ("-150 -264 300 266", g(f'<path d="M-100 0 L-100 -200 L-80 -200 L-80 0 Z M80 0 L80 -200 L100 -200 L100 0 Z" fill="#c0392b"/><path d="M-140 -210 Q0 -230 140 -210 L146 -238 Q0 -256 -146 -238 Z" fill="#2b2118"/><path d="M-120 -176 L120 -176 L120 -160 L-120 -160 Z" fill="#c0392b"/>'), "0 0"),
    "pagoda": ("-120 -344 240 346", g("".join(f'<path d="M-{70 - i * 14} -{i * 100} L-{70 - i * 14} -{i * 100 + 70} L{70 - i * 14} -{i * 100 + 70} L{70 - i * 14} -{i * 100} Z" fill="#e4cfa6"/><path d="M-{110 - i * 16} -{i * 100 + 66} Q0 -{i * 100 + 92} {110 - i * 16} -{i * 100 + 66} L{80 - i * 14} -{i * 100 + 96} L-{80 - i * 14} -{i * 100 + 96} Z" fill="#8a2c2c"/>' for i in range(3)) + '<path d="M0 -296 L0 -336" stroke-width="5"/><path d="M-14 0 L-14 -40 L14 -40 L14 0 Z" fill="#6e4a28"/>'), "0 0"),
    "donkey": ("-90 -134 196 136", g(f'<path d="M-50 -40 L-50 0 M-30 -40 L-30 0 M30 -40 L30 0 M48 -40 L48 0" stroke="#6e6258" stroke-width="8"/><path d="M-66 -44 Q-70 -86 -20 -84 L40 -84 Q70 -84 64 -44 Q30 -30 -66 -44 Z" fill="#9a8e82"/><path d="M50 -80 L76 -116 L92 -100 L72 -66 Z" fill="#9a8e82"/><path d="M72 -112 L68 -128 M80 -108 L84 -126" stroke="#6e6258" stroke-width="5"/><circle cx="82" cy="-102" r="2.2" fill="{INK}" stroke="none"/>'), "0 0"),
    "drum": ("-60 -110 120 112", g(f'<path d="M-40 0 L-30 -30 M40 0 L30 -30" stroke="{P["wood_dark"]}" stroke-width="7"/><ellipse cx="0" cy="-64" rx="44" ry="40" fill="#a33b3b"/><ellipse cx="0" cy="-64" rx="30" ry="34" fill="#f2e2b8"/>'), "0 0"),
    "well": ("-80 -184 160 186", g(f'<path d="M-50 -60 L-50 -150 M50 -60 L50 -150" stroke="{P["wood_dark"]}" stroke-width="7"/><path d="M-70 -146 L0 -180 L70 -146 Z" fill="#8a2c2c"/><path d="M-60 0 L-60 -60 L60 -60 L60 0 Z" fill="{P["stone"]}"/><path d="M-60 -30 L60 -30 M-20 -60 L-20 -30 M20 -30 L20 0" stroke="{P["stone_dark"]}" stroke-width="3"/>'), "0 0"),
    "bucket": ("-26 -42 52 44", g(f'<path d="M-18 -30 L18 -30 L14 0 L-14 0 Z" fill="{P["wood"]}"/><path d="M-18 -30 Q0 -52 18 -30" fill="none" stroke-width="3"/><path d="M-16 -16 L16 -16" stroke="{P["wood_dark"]}" stroke-width="3"/>'), "0 0"),
    "blue_fire": ("-10 -60 200 120", '<path d="M0 0 Q40 -40 120 -34 Q190 -10 150 0 Q190 12 120 34 Q40 40 0 0 Z" fill="#4f8cff" opacity="0.85"/>'
                  '<path id="flame" d="M4 0 Q40 -22 100 -18 Q140 0 100 18 Q40 22 4 0 Z" fill="#dff0ff"/>', "0 0"),  # Spring-heeled Jack's breath
    "bell": ("-80 -210 160 212", g(f'<path d="M-60 0 L-60 -190 M60 0 L60 -190" stroke="{P["wood_dark"]}" stroke-width="9"/><path d="M-74 -190 L74 -190 L74 -204 L-74 -204 Z" fill="{P["wood"]}"/><path d="M0 -190 L0 -176" stroke-width="4"/><path d="M-34 -80 Q-32 -176 0 -176 Q32 -176 34 -80 Z" fill="#b08d3a"/><path d="M-30 -110 L30 -110 M-32 -92 L32 -92" stroke="#7a6024" stroke-width="3"/>'), "0 0"),
}


# ---------------------------------------------------------------- landscapes: 2400 x 1080, transparent sky
def rng(seed: int):
    s = seed & 0x7FFFFFFF

    def r() -> float:
        nonlocal s
        s = (s * 1103515245 + 12345) & 0x7FFFFFFF
        return s / 0x7FFFFFFF
    return r


def ridge(y: float, amp: float, n: int, seed: int, fill: str, stroke: bool = False, bottom: int = 1080) -> str:
    """A rolling band from x=0..2400 whose top undulates around y, filled down to bottom."""
    r = rng(seed)
    pts = [(i * 2400 / n, y - amp * r()) for i in range(n + 1)]
    d = f"M0 {bottom} L{pts[0][0]:.0f} {pts[0][1]:.0f}"
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        d += f" Q{(x0 + x1) / 2:.0f} {min(y0, y1) - amp * 0.4:.0f} {x1:.0f} {y1:.0f}"
    d += f" L2400 {bottom} Z"
    st = f' stroke="{INK}" stroke-width="{BG_SW}" stroke-linejoin="round"' if stroke else ""
    return f'<path d="{d}" fill="{fill}"{st}/>'


def tufts(y0: float, y1: float, n: int, seed: int, color: str) -> str:
    r = rng(seed)
    out = []
    for _ in range(n):
        x, y = r() * 2400, y0 + r() * (y1 - y0)
        out.append(f'<path d="M{x:.0f} {y:.0f} l6 -16 l4 14 l6 -12 l3 14" fill="none"/>')
    return f'<g stroke="{color}" stroke-width="3" stroke-linecap="round">{"".join(out)}</g>'


def scatter(prop: str, xs, y: float, s: float) -> str:
    vb, body, _ = PROPS[prop]
    return "".join(f'<g transform="translate({x} {y}) scale({s})">{body}</g>' for x in xs)


def olive_tree(x, y, s):
    return scatter("tree", [x], y, s / 1.6)  # backdrop trees keep their size; the prop tree grew 1.6x


def houses(xs, y, s, seed):
    r = rng(seed)
    return "".join(f'<g transform="translate({x} {y}) scale({s * (0.8 + 0.4 * r()):.2f})">{PROPS["house"][1]}</g>' for x in xs)


def bamboo(xs, y):
    return "".join(f'<g class="sway" data-p="{x} {y}" stroke="{INK}" stroke-width="3"><path d="M{x} {y} L{x} {y - 420}" stroke="#7da55a" stroke-width="16"/>'
                   + "".join(f'<path d="M{x - 9} {y - k} L{x + 9} {y - k}"/>' for k in range(60, 420, 70))
                   + f'<path d="M{x} {y - 300} q40 -10 60 10 q-30 6 -60 -10 Z" fill="{PAL["leaf"]}"/></g>' for x in xs)


LANDS: dict[str, tuple[str, str, str]] = {  # land: (far, mid, near)
    "hills": (ridge(700, 90, 6, 1, "#a8c9a0"),
              ridge(790, 70, 5, 2, "#86b56c", True) + olive_tree(500, 800, 0.7) + olive_tree(1700, 790, 0.8),
              ridge(860, 20, 8, 3, "#6f9e57", True) + tufts(880, 1060, 60, 4, "#4f7a3c")),
    "field": (ridge(720, 60, 6, 5, "#b7c99a"),
              ridge(800, 30, 6, 6, "#e8c85a", True) + "".join(f'<path d="M0 {y} L2400 {y}" stroke="#c9a640" stroke-width="3"/>' for y in range(820, 860, 14)),
              ridge(860, 16, 8, 7, "#c9a95a", True) + tufts(880, 1060, 70, 8, "#a8862e")),
    "desert": (ridge(720, 70, 5, 9, "#ecd0a0"),
               ridge(800, 60, 4, 10, "#e0b678", True) + scatter("rock", [300, 1900], 815, 0.8),
               ridge(860, 18, 6, 11, "#e3c08a", True) + "".join(f'<path d="M{x} {y} q40 -8 80 0" fill="none" stroke="#c99f62" stroke-width="3"/>' for x, y in ((r * 173 % 2400, 900 + r * 37 % 160) for r in range(1, 40)))),
    "city": (ridge(700, 40, 10, 12, "#d8c4a0") + "".join(f'<circle cx="{x}" cy="690" r="40" fill="#e0cfa8"/>' for x in (600, 1500, 1900)),
             houses(range(80, 2400, 300), 850, 0.95, 13),
             f'<path d="M0 850 L2400 850 L2400 1080 L0 1080 Z" fill="#c9b48e" stroke="{INK}" stroke-width="{BG_SW}"/>' + "".join(f'<path d="M{x} {y} L{x + 120} {y}" stroke="#a8946e" stroke-width="3"/>' for x in range(0, 2400, 160) for y in (900, 960, 1020))),
    "river": (ridge(700, 80, 6, 14, "#a8c9a0"),
              ridge(770, 40, 6, 15, "#86b56c", True) + f'<path d="M0 790 Q600 770 1200 795 T2400 785 L2400 850 L0 850 Z" fill="{PAL["water"]}" stroke="{INK}" stroke-width="{BG_SW}"/>' + "".join(f'<path d="M{x} 815 q24 -8 48 0" fill="none" stroke="#cfe8f6" stroke-width="3"/>' for x in range(60, 2400, 210)),
              f'<path d="M0 845 Q1200 835 2400 848 L2400 1080 L0 1080 Z" fill="#7aa85c" stroke="{INK}" stroke-width="{BG_SW}"/>' + "".join(f'<path d="M{x} 870 l-6 -40 M{x + 8} 870 l4 -46 M{x + 16} 870 l10 -36" stroke="#4f7a3c" stroke-width="4"/>' for x in range(40, 2400, 330)) + tufts(900, 1060, 40, 16, "#4f7a3c")),
    "sea": (f'<path d="M0 700 L2400 700 L2400 1080 L0 1080 Z" fill="#7ab8de"/>' + ridge(705, 50, 4, 17, "#9db8a8", bottom=706),
            f'<path d="M0 760 L2400 760 L2400 1080 L0 1080 Z" fill="{PAL["water"]}"/>' + "".join(f'<path d="M{x} {y} q30 -14 60 0" fill="none" stroke="#d6ecf8" stroke-width="4"/>' for x, y in ((r * 211 % 2400, 780 + r * 29 % 70) for r in range(1, 30))),
            f'<path d="M0 840 L2400 840 L2400 1080 L0 1080 Z" fill="{PAL["water_dark"]}" stroke="{INK}" stroke-width="{BG_SW}"/>' + "".join(f'<path d="M{x} {y} q40 -18 80 0" fill="none" stroke="#e8f6fc" stroke-width="5"/>' for x, y in ((r * 157 % 2400, 880 + r * 41 % 180) for r in range(1, 36)))),
    "mountain": (f'<path d="M0 760 L300 420 L520 600 L900 300 L1250 620 L1600 380 L2000 640 L2400 460 L2400 1080 L0 1080 Z" fill="#9aa8c0"/>'
                 '<path d="M900 300 L980 380 L940 370 L900 400 L860 370 L820 380 Z M1600 380 L1670 450 L1600 440 L1530 450 Z" fill="#fbf7ee"/>',
                 ridge(800, 110, 5, 18, "#a8977a", True),
                 ridge(860, 24, 7, 19, "#8c7d66", True) + scatter("stones", [200, 1100, 2100], 900, 0.9)),
    "garden": (ridge(720, 60, 10, 20, "#6f9a66"),
               olive_tree(300, 830, 0.9) + olive_tree(1050, 820, 0.75) + olive_tree(1800, 830, 0.95) + ridge(840, 14, 8, 21, "#86b56c", True),
               ridge(860, 12, 8, 22, "#7fb069", True) + "".join(f'<circle cx="{r * 197 % 2400}" cy="{900 + r * 53 % 150}" r="6" fill="{c}" stroke="{INK}" stroke-width="2"/>' for r, c in zip(range(1, 40), ["#f2a6c0", "#f4c542", "#fbf7ee"] * 14))),
    "zen": (ridge(650, 120, 4, 23, "#c4cdd4") + ridge(720, 80, 5, 24, "#aebac4"),
            f'<path d="M0 700 L2400 700 L2400 760 L0 760 Z" fill="#e4dccd" stroke="{INK}" stroke-width="{BG_SW}"/><path d="M-20 700 L2420 700 L2400 680 L0 680 Z" fill="#5a4a3a" stroke="{INK}" stroke-width="{BG_SW}"/>' + bamboo([150, 230, 2150, 2240], 850),
            f'<path d="M0 790 L2400 790 L2400 1080 L0 1080 Z" fill="#e6e0d4" stroke="{INK}" stroke-width="{BG_SW}"/>' + "".join(f'<path d="M0 {y} Q600 {y - 6} 1200 {y} T2400 {y}" fill="none" stroke="#cfc6b4" stroke-width="3"/>' for y in range(820, 1080, 24)) + scatter("rock", [500, 1900], 960, 0.6)),
}

PROPS.update({  # the rest of the content repos' cast vocabulary
    "fire": ("-50 -96 100 98", g(f'<path d="M-40 -4 L36 -16 M-36 -16 L40 -4" stroke="{P["wood_dark"]}" stroke-width="9"/>') + f'<path id="flame" d="M-26 -12 Q-34 -50 -6 -70 Q-10 -46 6 -50 Q2 -76 18 -92 Q34 -50 26 -12 Z" fill="#f08a2e" stroke="{INK}" stroke-width="{SW}"/><path d="M-10 -12 Q-14 -34 2 -44 Q14 -30 10 -12 Z" fill="{P["gold"]}"/>', "0 0"),
    "candle": ("-16 -70 32 72", g(f'<path d="M-8 0 L-8 -40 L8 -40 L8 0 Z" fill="{WHITE}"/><path d="M-14 0 L14 0" stroke-width="5"/>') + f'<path id="flame" d="M0 -42 Q-8 -54 0 -68 Q8 -54 0 -42 Z" fill="{P["gold"]}" stroke="#e8772e" stroke-width="2"/>', "0 0"),
    "plant": ("-40 -90 80 92", g(f'<path d="M0 0 L0 -70" stroke="{P["leaf_dark"]}" stroke-width="5"/><path d="M0 -40 Q-30 -52 -34 -72 Q-6 -66 0 -40 Z M0 -54 Q28 -66 32 -86 Q6 -80 0 -54 Z" fill="{P["leaf"]}"/>'), "0 0"),
    "birds": ("-70 -26 140 52", g('<path d="M-60 -6 Q-48 -18 -36 -6 Q-24 -18 -12 -6 M10 4 Q20 -6 30 4 Q40 -6 50 4 M-20 18 Q-12 10 -4 18 Q4 10 12 18" fill="none" stroke-width="3.5"/>'), "0 0"),
    "eagle": ("-90 -40 180 70", g(f'<path d="M-84 -6 Q-40 -38 -8 -6 Q0 -14 8 -6 Q40 -38 84 -6 Q40 -14 10 10 L0 24 L-10 10 Q-40 -14 -84 -6 Z" fill="#6e4a28"/><circle cx="0" cy="-10" r="8" fill="{WHITE}"/><path d="M4 -10 L12 -6 L4 -4 Z" fill="{P["gold"]}"/>'), "0 0"),
    "butterfly": ("-24 -20 48 40", g(f'<path d="M0 0 Q-20 -22 -20 -4 Q-20 14 0 0 Q20 -22 20 -4 Q20 14 0 0 Z" fill="#f2a6c0"/><path d="M0 -10 L0 10" stroke-width="3"/>'), "0 0"),
    "basket": ("-40 -44 80 46", g(f'<path d="M-34 -30 L34 -30 L26 0 L-26 0 Z" fill="#c9a640"/><path d="M-30 -18 L30 -18 M-28 -8 L28 -8" stroke="#a8862e" stroke-width="2.5"/><path d="M-26 -30 Q0 -58 26 -30" fill="none" stroke="#a8862e" stroke-width="4"/>'), "0 0"),
    "mat": ("-90 -16 180 18", g(f'<path d="M-84 0 L-74 -10 L74 -10 L84 0 Z" fill="#c0392b"/><path d="M-60 -5 L60 -5" stroke="{P["gold"]}" stroke-width="2.5"/>'), "0 0"),
    "cushion": ("-44 -48 88 50", g(f'<ellipse cx="0" cy="-22" rx="38" ry="22" fill="#8a2c2c"/><path d="M-34 -22 Q0 -10 34 -22" fill="none" stroke="#5e1e1e" stroke-width="2.5"/>'), "0 0"),
    "jar": ("-30 -76 60 78", g(f'<path d="M-12 -70 L12 -70 L10 -58 Q30 -46 26 -18 Q22 0 0 0 Q-22 0 -26 -18 Q-30 -46 -10 -58 Z" fill="#c26a3a"/><path d="M-22 -34 L22 -34" stroke="#8e4a24" stroke-width="3"/>'), "0 0"),
    "rope": ("-40 -26 80 28", g(f'<ellipse cx="0" cy="-10" rx="34" ry="12" fill="none" stroke="#b08d5a" stroke-width="6"/><ellipse cx="0" cy="-10" rx="20" ry="7" fill="none" stroke="#b08d5a" stroke-width="6"/><path d="M30 -6 Q40 4 34 0" fill="none" stroke="#b08d5a" stroke-width="6"/>'), "0 0"),
    "coin": ("-16 -32 32 34", g(f'<circle cx="0" cy="-15" r="13" fill="{P["gold"]}"/><circle cx="0" cy="-15" r="7" fill="none" stroke="#c9a030" stroke-width="2"/>'), "0 0"),
    "chest": ("-50 -66 100 68", g(f'<path d="M-44 0 L-44 -40 L44 -40 L44 0 Z" fill="{P["wood"]}"/><path d="M-44 -40 Q0 -70 44 -40 Z" fill="{P["wood_dark"]}"/><path d="M-6 -44 L6 -44 L6 -28 L-6 -28 Z" fill="{P["gold"]}"/>'), "0 0"),
    "seed": ("-10 -14 20 16", g('<ellipse cx="0" cy="-6" rx="7" ry="5" fill="#8a6a3a"/>'), "0 0"),
    "lily": ("-24 -84 48 86", g(f'<path d="M0 0 L0 -54" stroke="{P["leaf_dark"]}" stroke-width="4"/><path d="M0 -24 Q-18 -30 -20 -46 Q-4 -40 0 -24 Z" fill="{P["leaf"]}"/><path d="M0 -54 Q-20 -64 -16 -80 Q-4 -72 0 -64 Q4 -72 16 -80 Q20 -64 0 -54 Z" fill="{WHITE}"/>'), "0 0"),
    "cage": ("-40 -116 80 118", g(f'<path d="M-30 0 L-30 -70 Q-30 -100 0 -100 Q30 -100 30 -70 L30 0 Z" fill="none" stroke="#b08d3a" stroke-width="3"/>' + "".join(f'<path d="M{x} 0 L{x} -{int(70 + 28 * (1 - (x / 30) ** 2))}" stroke="#b08d3a" stroke-width="2.5"/>' for x in (-15, 0, 15)) + '<path d="M-34 0 L34 0" stroke-width="5"/><path d="M0 -100 L0 -112" stroke-width="3"/>'), "0 0"),
    "vine": ("-70 -170 140 172", g(f'<path d="M0 0 Q-20 -60 10 -100 Q40 -140 0 -164" fill="none" stroke="#6e4a28" stroke-width="7"/><path d="M-8 -70 Q-50 -80 -56 -110 Q-20 -104 -8 -70 Z M14 -110 Q56 -120 62 -150 Q24 -146 14 -110 Z" fill="{P["leaf"]}"/>' + "".join(f'<circle cx="{x}" cy="{y}" r="7" fill="#6a3a8a"/>' for x, y in ((24, -86), (32, -80), (26, -72), (34, -70), (30, -62)))), "0 0"),
    "teapot": ("-44 -50 88 52", g(f'<path d="M-24 0 Q-34 -36 0 -38 Q34 -36 24 0 Z" fill="#5a7a6a"/><path d="M24 -20 Q40 -26 40 -40" fill="none" stroke-width="5"/><path d="M-24 -22 Q-40 -20 -34 -6" fill="none" stroke-width="5"/><ellipse cx="0" cy="-40" rx="10" ry="4" fill="#5a7a6a"/>'), "0 0"),
    "hen": ("-34 -54 68 56", g(f'<path d="M-18 0 L-18 -8 M6 0 L6 -8" stroke="#e8a33a" stroke-width="4"/><path d="M-30 -24 Q-30 -46 -4 -44 Q14 -60 22 -40 Q26 -18 0 -10 Q-26 -8 -30 -24 Z" fill="#c26a3a"/><path d="M16 -56 L20 -62 L24 -56 Z" fill="#c0392b"/><path d="M26 -46 L34 -42 L26 -40 Z" fill="#e8a33a"/><circle cx="20" cy="-48" r="2" fill="{INK}" stroke="none"/>'), "0 0"),
    "frog": ("-30 -34 60 36", g(f'<path d="M-24 0 Q-30 -26 0 -26 Q30 -26 24 0 Z" fill="{P["leaf"]}"/><circle cx="-10" cy="-26" r="7" fill="{WHITE}"/><circle cx="10" cy="-26" r="7" fill="{WHITE}"/><circle cx="-10" cy="-26" r="2.5" fill="{INK}" stroke="none"/><circle cx="10" cy="-26" r="2.5" fill="{INK}" stroke="none"/>'), "0 0"),
    "fish": ("-36 -30 72 32", g(f'<path d="M-30 -14 Q0 -32 22 -14 L34 -24 L34 -4 L22 -14 Q0 4 -30 -14 Z" fill="#7aa6c8"/><circle cx="-18" cy="-16" r="2.5" fill="{INK}" stroke="none"/>'), "0 0"),
    "pig": ("-56 -64 112 66", g(f'<path d="M-30 0 L-30 -12 M-10 0 L-10 -12 M14 0 L14 -12 M32 0 L32 -12" stroke="#d98a9a" stroke-width="7"/><ellipse cx="0" cy="-30" rx="44" ry="24" fill="#f2b0bc"/><ellipse cx="42" cy="-34" rx="12" ry="10" fill="#f2b0bc"/><path d="M34 -50 L38 -62 L44 -50 Z" fill="#f2b0bc"/>'), "0 0"),
    "wolf": ("-70 -84 140 86", g(f'<path d="M-40 0 L-40 -20 M-20 0 L-20 -20 M24 0 L24 -20 M42 0 L42 -20" stroke="#5a5a5a" stroke-width="7"/><path d="M-56 -28 Q-60 -56 -20 -54 L30 -54 Q56 -54 50 -28 Q20 -14 -56 -28 Z" fill="#8a8a8a"/><path d="M-56 -40 Q-74 -46 -66 -60" fill="none" stroke="#8a8a8a" stroke-width="8"/><path d="M40 -50 L66 -60 L54 -40 Z M42 -54 L46 -76 L54 -58 Z" fill="#8a8a8a"/><circle cx="54" cy="-54" r="2" fill="{INK}" stroke="none"/>'), "0 0"),
    "oxen": ("-90 -126 180 128", g(f'<path d="M-50 0 L-50 -30 M-28 0 L-28 -30 M30 0 L30 -30 M52 0 L52 -30" stroke="#5e3e22" stroke-width="10"/><path d="M-70 -34 Q-74 -86 -20 -84 L40 -84 Q70 -84 66 -34 Q20 -22 -70 -34 Z" fill="#8e5e34"/><path d="M52 -82 Q80 -86 80 -60 Q76 -44 58 -48 Z" fill="#8e5e34"/><path d="M58 -84 Q50 -110 66 -112 M74 -84 Q86 -106 98 -100" fill="none" stroke="#f2efe8" stroke-width="5"/>'), "0 0"),
    "bush": ("-70 -80 140 82", g(f'<path d="M-62 0 Q-74 -40 -40 -50 Q-30 -80 0 -70 Q30 -82 44 -54 Q74 -44 62 0 Z" fill="{P["leaf_dark"]}"/>'), "0 0"),
    "fold": ("-140 -56 280 58", g(f'<path d="M-130 0 L-130 -40 L130 -40 L130 0 Z" fill="{P["stone"]}"/><path d="M-20 0 L-20 -40 L20 -40 L20 0 Z" fill="#6e4a28"/>' + "".join(f'<path d="M{x} -40 L{x} 0" stroke="{P["stone_dark"]}" stroke-width="2.5"/>' for x in (-90, -50, 60, 100)) + f'<path d="M-130 -20 L-20 -20 M20 -20 L130 -20" stroke="{P["stone_dark"]}" stroke-width="2.5"/>'), "0 0"),
    "bamboo": ("-40 -420 80 422", g("".join(f'<path d="M{x} 0 L{x} -{h}" stroke="#7da55a" stroke-width="14"/>' + "".join(f'<path d="M{x - 8} -{k} L{x + 8} -{k}"/>' for k in range(60, h, 70)) for x, h in ((-14, 400), (14, 340))) + f'<path d="M-14 -300 q-40 -10 -56 8 q30 6 56 -8 Z M14 -260 q40 -12 56 6 q-30 6 -56 -6 Z" fill="{P["leaf"]}"/>'), "0 0"),
    "bridge": ("-210 -110 420 112", g(f'<path d="M-200 0 Q0 -150 200 0 L200 -14 Q0 -164 -200 -14 Z" fill="{P["wood"]}"/><path d="M-170 -40 Q0 -170 170 -40" fill="none" stroke="#c0392b" stroke-width="7"/>' + "".join(f'<path d="M{x} {-int(150 * (1 - (x / 200) ** 2)) + 10} L{x} {-int(150 * (1 - (x / 200) ** 2)) - 26}" stroke="#c0392b" stroke-width="5"/>' for x in range(-150, 160, 50))), "0 0"),
})
PROPS["bodhi"] = ("-272 -528 544 534", PROPS["tree"][1].replace(P["leaf"], "#4f8a3a").replace(P["leaf_dark"], "#2f6a2a").replace('Q-110 -210', 'Q-130 -250').replace('Q114 -210', 'Q134 -250').replace(' -262 ', ' -310 '), "0 0")

def gothic_houses(xs, y: float, seed: int) -> str:
    r, out = rng(seed), []
    for x in xs:
        w, h, roof = 150 + 70 * r(), 170 + 90 * r(), 90 + 70 * r()
        wall = ["#b8a68a", "#a8977c", "#c4b293", "#9c8a70"][int(r() * 4)]
        out.append(f'<path d="M{x - w / 2:.0f} {y} L{x - w / 2:.0f} {y - h:.0f} L{x:.0f} {y - h - roof:.0f} L{x + w / 2:.0f} {y - h:.0f} L{x + w / 2:.0f} {y} Z" fill="{wall}"/>'
                   f'<path d="M{x - w / 2 - 10:.0f} {y - h + 6:.0f} L{x:.0f} {y - h - roof - 8:.0f} L{x + w / 2 + 10:.0f} {y - h + 6:.0f}" fill="none" stroke="#5a3a2e" stroke-width="12"/>'
                   f'<path d="M{x + w / 4:.0f} {y - h - roof * 0.3:.0f} l0 -50 l18 0 l0 40" fill="#7a5a4a"/>'
                   + "".join(f'<rect x="{x + dx - 14:.0f}" y="{y - h + 40 + k * 70:.0f}" width="28" height="40" rx="12" fill="{"#f4c95d" if r() > 0.4 else "#3a3030"}"/>'
                             for dx in (-w / 4, w / 4) for k in range(int(h // 90))))
    return f'<g stroke="{INK}" stroke-width="3" stroke-linejoin="round">{"".join(out)}</g>'


LANDS["town"] = (
    ridge(720, 40, 10, 28, "#7d8aa8") + "".join(
        f'<path d="M{x - 30} 720 L{x - 30} {720 - h} L{x} {720 - h - 120} L{x + 30} {720 - h} L{x + 30} 720 Z" fill="#6f7c9c"/>'
        for x, h in ((380, 150), (1250, 220), (1330, 170), (2050, 130))),
    gothic_houses(range(60, 2480, 250), 850, 29),
    f'<path d="M0 850 L2400 850 L2400 1080 L0 1080 Z" fill="#8c8478" stroke="{INK}" stroke-width="{BG_SW}"/>'
    + "".join(f'<path d="M{x + (y // 40 % 2) * 40} {y} q30 -10 60 0" fill="none" stroke="#6e675c" stroke-width="3"/>'
              for y in range(880, 1080, 40) for x in range(0, 2400, 80)),
)

LANDS["forest"] = (
    ridge(700, 60, 12, 25, "#4f7a4a"),
    "".join(f'<g transform="translate({x} 850) scale({s})" stroke="{INK}" stroke-width="3"><path d="M-10 0 L-10 -120 L10 -120 L10 0 Z" fill="{PAL["wood"]}"/><path d="M0 -400 L90 -110 L-90 -110 Z" fill="#3f7a3a"/><path d="M0 -330 L70 -200 L-70 -200 Z" fill="#4f8a44"/></g>' for x, s in ((120, 1.0), (520, 0.8), (980, 1.1), (1500, 0.85), (1950, 1.05), (2300, 0.9))),
    ridge(860, 14, 8, 26, "#5e7a3e", True) + tufts(880, 1060, 70, 27, "#3f5a2a"),
)


def boards(y0: int, fill: str, line: str) -> str:  # a wooden floor from y0 to the bottom of the frame
    return (f'<rect x="0" y="{y0}" width="2400" height="{1080 - y0}" fill="{fill}"/>'
            + "".join(f'<path d="M0 {y} L2400 {y}" stroke="{line}" stroke-width="3"/>' for y in range(y0 + 40, 1080, 55))
            + "".join(f'<path d="M{x} {y0 + 40 + 55 * (k % 4)} l0 55" stroke="{line}" stroke-width="3"/>' for k, x in enumerate(range(90, 2400, 230))))


# interiors (the legends' halls, clubs, offices and the synagogue attic): the back wall hides the sky entirely
LANDS["room"] = (  # a panelled Victorian room at night: tall window, portrait, fireplace, bookcase
    f'<rect width="2400" height="860" fill="#4a3022"/><rect width="2400" height="420" fill="#5e3c2c"/>'
    + "".join(f'<rect x="{x}" y="470" width="190" height="300" rx="6" fill="#553626" stroke="#3a2418" stroke-width="4"/>' for x in range(40, 2400, 240))
    + f'<g stroke="{INK}" stroke-width="4"><rect x="1560" y="120" width="260" height="340" fill="#1d2a4a"/><circle cx="1740" cy="200" r="34" fill="#f6efd2" stroke="none"/>'
      '<path d="M1690 120 L1690 460 M1560 290 L1820 290" stroke="#3a2418" stroke-width="12"/><path d="M1530 110 Q1560 300 1540 470 L1500 470 L1500 110 Z M1850 110 Q1820 300 1840 470 L1880 470 L1880 110 Z" fill="#6e1f24"/>'
      '<rect x="560" y="150" width="200" height="250" fill="#8a6a3a"/><rect x="580" y="170" width="160" height="210" fill="#3a3a44"/><ellipse cx="660" cy="250" rx="40" ry="50" fill="#d8b890"/></g>',
    f'<g stroke="{INK}" stroke-width="4"><rect x="980" y="560" width="440" height="300" fill="{PAL["stone_dark"]}"/><rect x="1060" y="640" width="280" height="220" fill="#1a1410"/>'
    f'<ellipse cx="1200" cy="830" rx="110" ry="40" fill="#e8772e"/><ellipse cx="1200" cy="820" rx="60" ry="26" fill="{PAL["gold"]}" stroke="none"/><rect x="950" y="540" width="500" height="28" fill="#6e4a28"/>'
    f'<rect x="1000" y="500" width="14" height="40" fill="{WHITE}"/><rect x="1386" y="500" width="14" height="40" fill="{WHITE}"/>'
    f'<rect x="180" y="380" width="300" height="480" fill="#3a2418"/>'
    + "".join(f'<rect x="{200 + 22 * k}" y="{400 + 115 * r}" width="18" height="95" fill="{["#7a2a2a", "#2a4a3a", "#6e5a2a", "#2a3a5a"][(k + r) % 4]}" stroke-width="2"/>' for r in range(4) for k in range(12))
    + '</g>',
    boards(850, "#4a3020", "#3a2418") + f'<ellipse cx="1200" cy="960" rx="560" ry="70" fill="#6e2226" stroke="{INK}" stroke-width="4"/>',
)
LANDS["attic"] = (  # under the roof timbers: one round window, a shaft of moonlight, stacks of old books
    f'<rect width="2400" height="860" fill="#2e2219"/>' + "".join(f'<path d="M{x} 0 L{x + 40} 860" stroke="#241a13" stroke-width="10"/>' for x in range(0, 2400, 120))
    + f'<g stroke="{INK}" stroke-width="5"><circle cx="1680" cy="300" r="80" fill="#22345a"/><path d="M1600 300 L1760 300 M1680 220 L1680 380" stroke="#3a2418" stroke-width="10"/></g>'
    + '<path d="M1620 330 L1750 330 L1500 1080 L1000 1080 Z" fill="#dfe8ff" opacity="0.12"/>',
    f'<g stroke="{INK}" stroke-width="4" fill="#5a3e28">' + "".join(f'<rect x="{x}" y="0" width="46" height="860"/>' for x in (300, 1150, 2050))
    + '<path d="M0 260 L2400 60 L2400 110 L0 310 Z"/><path d="M300 120 L1196 700 L1196 760 L300 180 Z"/></g>'
    + f'<g stroke="{INK}" stroke-width="3">' + "".join(f'<rect x="{620 + 4 * (k % 3)}" y="{830 - 26 * (k + 1)}" width="{130 - 6 * (k % 3)}" height="26" fill="{["#6e2a22", "#3a4a3a", "#7a5a2a"][k % 3]}"/>' for k in range(6))
    + '<path d="M1380 860 Q1380 700 1500 690 Q1620 700 1620 860 Z" fill="#8a8478"/><path d="M1420 780 Q1500 740 1580 790" fill="none"/></g>',
    boards(850, "#3e2a1c", "#2a1c12"),
)

# the custom videos' places: a Judean banquet hall; Latveria (Doctor Doom), his throne room, a laboratory, Mephisto's realm,
# the multiverse, New York
def stars(n: int, seed: int, y1: int = 860) -> str:
    r = rng(seed)
    return "".join(f'<circle cx="{r() * 2400:.0f}" cy="{r() * y1:.0f}" r="{1 + 2.4 * r():.1f}" fill="{WHITE}" opacity="{0.4 + 0.6 * r():.2f}"/>' for _ in range(n))


def lamps(xs, y: int) -> str:  # hanging oil lamps on chains, glowing
    return "".join(f'<path d="M{x} 0 L{x} {y - 30}" stroke="#3a2a1e" stroke-width="3"/><circle cx="{x}" cy="{y}" r="60" fill="{PAL["glow"]}" opacity="0.35"/>'
                   f'<g stroke="{INK}" stroke-width="3"><path d="M{x - 30} {y - 10} Q{x} {y + 26} {x + 30} {y - 10} Z" fill="{PAL["wood"]}"/>'
                   f'<path d="M{x + 26} {y - 14} Q{x + 34} {y - 40} {x + 40} {y - 20} Q{x + 36} {y - 10} {x + 26} {y - 14} Z" fill="{PAL["gold"]}"/></g>' for x in xs)


def gothic_window(x: int, y: int, w: int, h: int, glass: str) -> str:
    return (f'<path d="M{x - w / 2} {y + h} L{x - w / 2} {y + w / 2} Q{x - w / 2} {y} {x} {y - w / 3} Q{x + w / 2} {y} {x + w / 2} {y + w / 2} L{x + w / 2} {y + h} Z" fill="{glass}" stroke="{INK}" stroke-width="5"/>'
            f'<path d="M{x} {y - w / 3} L{x} {y + h} M{x - w / 2} {y + h * 0.55} L{x + w / 2} {y + h * 0.55}" stroke="#2a2a30" stroke-width="7"/>')


def banner(x: int, y: int, h: int, col: str) -> str:
    return (f'<g stroke="{INK}" stroke-width="3"><path d="M{x - 60} {y} L{x + 60} {y} L{x + 60} {y + h} L{x} {y + h - 50} L{x - 60} {y + h} Z" fill="{col}"/>'
            f'<circle cx="{x}" cy="{y + h * 0.4:.0f}" r="26" fill="none" stroke="{PAL["gold"]}" stroke-width="5"/>'
            f'<path d="M{x - 66} {y} L{x + 66} {y}" stroke="{PAL["wood_dark"]}" stroke-width="8"/></g>')


def castle(x: int, y: int, s: float) -> str:  # Castle Doom on its crag: a keep, towers with green spires, banners
    t = lambda tx, w, h: (f'<rect x="{tx - w / 2}" y="{-h}" width="{w}" height="{h}" fill="#6e7078"/>'
                          f'<path d="M{tx - w / 2 - 10} {-h} L{tx} {-h - w * 1.3} L{tx + w / 2 + 10} {-h} Z" fill="#2a5e34"/>'
                          + "".join(f'<rect x="{tx - 8}" y="{-h + 30 + 50 * k}" width="16" height="26" rx="8" fill="#f4c95d"/>' for k in range(int(h // 60))))
    return (f'<g transform="translate({x} {y}) scale({s})" stroke="{INK}" stroke-width="4" stroke-linejoin="round">'
            f'<path d="M-330 120 L-250 -10 L-120 20 L0 -20 L150 10 L260 -10 L340 120 Z" fill="#4a4652"/>'
            f'<rect x="-170" y="-210" width="340" height="200" fill="#7a7c84"/>'
            + "".join(f'<rect x="{x0}" y="-232" width="30" height="24" fill="#7a7c84"/>' for x0 in range(-170, 171, 56))
            + t(-200, 80, 300) + t(200, 80, 300) + t(0, 110, 400)
            + '<path d="M-30 -10 L-30 -80 Q0 -110 30 -80 L30 -10 Z" fill="#2a2420"/></g>')


LANDS["hall"] = (  # a Judean banqueting hall at evening: plastered walls, arches onto the dusk, hanging lamps
    f'<rect width="2400" height="860" fill="#d4b080"/><rect y="0" width="2400" height="120" fill="#b8915e"/>'
    + "".join(f'<path d="M{x - 150} 760 L{x - 150} 420 Q{x} 250 {x + 150} 420 L{x + 150} 760 Z" fill="#2e3c66" stroke="{INK}" stroke-width="5"/>'
              f'<circle cx="{x + 60}" cy="440" r="5" fill="{WHITE}"/><circle cx="{x - 70}" cy="520" r="3" fill="{WHITE}"/>' for x in (420, 1200, 1980))
    + "".join(f'<rect x="{x - 40}" y="330" width="80" height="460" fill="#c49e6c" stroke="{INK}" stroke-width="4"/>' for x in (810, 1590))
    + f'<rect y="780" width="2400" height="80" fill="#a8845a" stroke="{INK}" stroke-width="4"/>' + lamps((240, 810, 1590, 2160), 260),
    f'<g stroke="{INK}" stroke-width="4"><rect x="240" y="770" width="1920" height="34" rx="6" fill="#8a5a34"/>'
    f'<path d="M240 776 L2160 776 L2140 830 L260 830 Z" fill="#f2e6c8"/></g>'
    + scatter("bread", range(380, 2100, 340), 778, 0.55) + scatter("cup", range(540, 2100, 340), 778, 0.5) + scatter("jar", (300, 2100), 850, 0.8),
    f'<rect y="850" width="2400" height="230" fill="#b89a72" stroke="{INK}" stroke-width="{BG_SW}"/>'
    + "".join(f'<path d="M0 {y} L2400 {y}" stroke="#9a7e58" stroke-width="3"/>' for y in (900, 960, 1030))
    + "".join(f'<path d="M{x + (k % 2) * 60} {850 + 50 * k + 10} l0 {40 + 10 * k}" stroke="#9a7e58" stroke-width="3"/>' for k in range(4) for x in range(0, 2400, 240)),
)
LANDS["castle"] = (  # Latveria: dark Carpathian peaks, Castle Doom on its crag above the old town
    f'<path d="M0 760 L220 460 L420 620 L760 340 L1000 600 L1300 400 L1560 640 L1900 380 L2400 600 L2400 1080 L0 1080 Z" fill="#5a5a78"/>'
    '<path d="M760 340 L820 400 L760 392 L700 404 Z M1900 380 L1960 436 L1900 430 L1840 440 Z" fill="#e8e6f0"/>'
    + castle(1700, 640, 0.9),
    gothic_houses(range(60, 1500, 230), 850, 41) + "".join(
        f'<g transform="translate({x} 850) scale({sc})" stroke="{INK}" stroke-width="3"><path d="M-8 0 L-8 -60 L8 -60 L8 0 Z" fill="{PAL["wood_dark"]}"/>'
        f'<path d="M0 -300 L70 -60 L-70 -60 Z" fill="#2f4a3a"/></g>' for x, sc in ((1580, 0.9), (1880, 1.1), (2250, 0.95))),
    f'<path d="M0 850 L2400 850 L2400 1080 L0 1080 Z" fill="#7c766c" stroke="{INK}" stroke-width="{BG_SW}"/>'
    + "".join(f'<path d="M{x + (y // 40 % 2) * 40} {y} q30 -10 60 0" fill="none" stroke="#625c52" stroke-width="3"/>' for y in range(880, 1080, 40) for x in range(0, 2400, 80)),
)
LANDS["throne"] = (  # Doom's throne room: dressed stone, tall gothic windows, green banners
    f'<rect width="2400" height="860" fill="#4a4e58"/>'
    + "".join(f'<path d="M0 {y} L2400 {y}" stroke="#3c4048" stroke-width="3"/>' for y in range(60, 860, 70))
    + "".join(f'<path d="M{x + (k % 2) * 70} {60 + 70 * k} l0 70" stroke="#3c4048" stroke-width="3"/>' for k in range(12) for x in range(0, 2400, 140))
    + gothic_window(420, 200, 200, 420, "#26405a") + gothic_window(1980, 200, 200, 420, "#26405a")
    + '<path d="M330 640 L520 640 L760 1080 L120 1080 Z M1890 640 L2080 640 L2280 1080 L1640 1080 Z" fill="#cfe0ff" opacity="0.08"/>'
    + banner(820, 120, 420, "#2a5e34") + banner(1580, 120, 420, "#2a5e34"),
    f'<g stroke="{INK}" stroke-width="4"><path d="M900 850 L940 800 L1460 800 L1500 850 Z" fill="#5c606a"/><path d="M960 800 L990 770 L1410 770 L1440 800 Z" fill="#6a6e78"/>'
    f'<path d="M1110 770 L1110 420 Q1200 330 1290 420 L1290 770 Z" fill="#3a3e46"/><path d="M1140 560 L1260 560 L1260 770 L1140 770 Z" fill="#2a5e34"/>'
    f'<path d="M1090 600 L1140 600 L1140 770 L1090 770 Z M1260 600 L1310 600 L1310 770 L1260 770 Z" fill="#5c606a"/><circle cx="1200" cy="440" r="22" fill="{PAL["gold"]}"/>'
    + "".join(f'<path d="M{x - 30} 850 L{x - 16} 700 L{x + 16} 700 L{x + 30} 850 Z" fill="#3a3e46"/><path d="M{x - 40} 700 L{x + 40} 700 L{x + 30} 670 L{x - 30} 670 Z" fill="#5c606a"/>'
              f'<path d="M{x - 26} 672 Q{x - 20} 610 {x} 580 Q{x + 20} 620 {x + 26} 672 Z" fill="#e8772e"/><path d="M{x - 12} 672 Q{x} 630 {x + 12} 672 Z" fill="{PAL["gold"]}" stroke="none"/>' for x in (640, 1760))
    + '</g>',
    f'<rect y="850" width="2400" height="230" fill="#3a3c44" stroke="{INK}" stroke-width="{BG_SW}"/><path d="M1020 850 L1380 850 L1520 1080 L880 1080 Z" fill="#2a5e34" stroke="{INK}" stroke-width="3"/>'
    + "".join(f'<path d="M{x} {y} L{x + 200} {y}" stroke="#2e3036" stroke-width="3"/>' for y in (910, 980, 1050) for x in range(0, 2400, 260)),
)
LANDS["lab"] = (  # a university laboratory: chalkboards of equations, consoles, the great ring machine
    f'<rect width="2400" height="860" fill="#b8c2cc"/><rect y="640" width="2400" height="220" fill="#9aa6b2"/>'
    + "".join(f'<rect x="{x}" y="180" width="460" height="300" fill="#2f4a3e" stroke="#6e4a28" stroke-width="12"/>'
              + "".join(f'<path d="M{x + 30} {220 + 50 * k} q40 -20 80 0 t80 0 m30 0 l60 0 m20 -10 l20 20 m0 -20 l-20 20" fill="none" stroke="{WHITE}" stroke-width="3" opacity="0.8"/>' for k in range(5))
              for x in (160, 900))
    + f'<circle cx="1560" cy="200" r="60" fill="{WHITE}" stroke="{INK}" stroke-width="5"/><path d="M1560 200 L1560 160 M1560 200 L1590 210" stroke="{INK}" stroke-width="5"/>',
    f'<g stroke="{INK}" stroke-width="4"><rect x="80" y="600" width="520" height="250" fill="#6e7a86"/>'
    + "".join(f'<circle cx="{140 + 80 * k}" cy="660" r="20" fill="{WHITE}"/><path d="M{140 + 80 * k} 660 l10 -12" stroke="{INK}" stroke-width="3"/>' for k in range(6))
    + "".join(f'<rect x="{120 + 60 * k}" y="720" width="34" height="20" fill="{["#ff5a4a", "#7dff9a", "#f4c542"][k % 3]}"/>' for k in range(8))
    + '<path d="M1640 850 L1680 760 L2120 760 L2160 850 Z" fill="#5a6470"/>'
    + f'<ellipse cx="1900" cy="520" rx="210" ry="250" fill="none" stroke="#5a6470" stroke-width="44"/><ellipse cx="1900" cy="520" rx="210" ry="250" fill="none" stroke="{INK}" stroke-width="4"/>'
    + '<ellipse cx="1900" cy="520" rx="166" ry="206" fill="#9fd8ff" opacity="0.35"/>'
    + '<path d="M600 760 Q1100 900 1700 780" fill="none" stroke="#2a2a30" stroke-width="10"/></g>',
    f'<rect y="850" width="2400" height="230" fill="#d4d8dc" stroke="{INK}" stroke-width="{BG_SW}"/>'
    + "".join(f'<rect x="{x}" y="{y}" width="120" height="60" fill="#aeb4ba" stroke="none"/>' for y in (870, 990) for x in range(0, 2400, 240))
    + "".join(f'<rect x="{x}" y="930" width="120" height="60" fill="#aeb4ba" stroke="none"/>' for x in range(120, 2400, 240)),
)
LANDS["inferno"] = (  # Mephisto's realm: a red-black cavern of spires and rivers of fire
    f'<rect width="2400" height="860" fill="#2a0a0a"/><rect y="420" width="2400" height="440" fill="#4a1010"/>'
    + "".join(f'<path d="M{x} 860 L{x + 40} {300 + (x * 37) % 260} L{x + 90} 860 Z" fill="#1a0606"/>' for x in range(0, 2400, 150))
    + '<path d="M0 640 Q600 600 1200 650 T2400 630 L2400 700 L0 700 Z" fill="#ff6a10" opacity="0.45"/>',
    f'<g stroke="{INK}" stroke-width="4">' + "".join(f'<path d="M{x - 90} 860 L{x - 30} {500 + 40 * (k % 3)} L{x} {420 + 30 * (k % 2)} L{x + 40} {520 + 20 * (k % 3)} L{x + 100} 860 Z" fill="#2e1010"/>'
                                                     for k, x in enumerate((200, 760, 1640, 2200)))
    + '<path d="M0 800 Q500 760 1000 810 T2400 790 L2400 850 L0 850 Z" fill="#ff7a1f"/><path d="M0 812 Q500 784 1000 822 T2400 806" fill="none" stroke="#ffd23f" stroke-width="5"/></g>',
    f'<path d="M0 850 L2400 850 L2400 1080 L0 1080 Z" fill="#241414" stroke="{INK}" stroke-width="{BG_SW}"/>'
    + "".join(f'<path d="M{x} {900 + (x * 13) % 150} l40 14 l30 -18 l50 10" fill="none" stroke="#ff6a10" stroke-width="4"/>' for x in range(40, 2400, 190)),
)
LANDS["cosmos"] = (  # the multiverse: endless Earths hanging in the dark, each a different history
    f'<rect width="2400" height="1080" fill="#0b1030"/>' + stars(260, 51, 1080)
    + '<ellipse cx="700" cy="300" rx="600" ry="160" fill="#6a3aa0" opacity="0.25"/><ellipse cx="1800" cy="500" rx="500" ry="140" fill="#2a6ab0" opacity="0.2"/>'
    + "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#2f6fc0" stroke="{INK}" stroke-width="2"/><path d="M{x - r * 0.6:.0f} {y - r * 0.2:.0f} q{r * 0.4:.0f} {-r * 0.5:.0f} {r * 0.8:.0f} {-r * 0.1:.0f} q{-r * 0.1:.0f} {r * 0.5:.0f} {-r * 0.8:.0f} {r * 0.1:.0f} Z" fill="#4f9a4a" stroke="none"/>'
              for x, y, r in ((200, 160, 26), (560, 520, 18), (980, 120, 34), (1400, 420, 22), (1760, 180, 30), (2200, 340, 20), (2050, 640, 16), (380, 680, 14))),
    f'<g stroke="{INK}" stroke-width="4"><circle cx="520" cy="300" r="120" fill="#c0392b"/><path d="M420 260 Q520 220 620 280" fill="none" stroke="#8a2a20" stroke-width="6"/>'
    f'<path d="M1500 760 L1560 700 L1760 690 L1840 740 L1780 790 L1560 800 Z" fill="#4a4458"/><path d="M200 800 L260 760 L420 750 L470 790 L400 820 L240 820 Z" fill="#4a4458"/></g>',
    f'<path d="M0 860 Q400 840 800 852 Q1200 862 1600 846 Q2000 838 2400 856 L2400 960 Q1200 1000 0 960 Z" fill="#4a4458" stroke="{INK}" stroke-width="{BG_SW}"/>'
    + '<path d="M0 960 Q1200 1000 2400 960 L2400 1080 L0 1080 Z" fill="#0b1030"/>',
)
LANDS["metro"] = (  # New York: a skyline of towers, brownstones, a university portico, the sidewalk
    "".join(f'<rect x="{x}" y="{760 - h}" width="{w}" height="{h + 100}" fill="#6a7690"/>' for x, w, h in
            ((0, 160, 300), (180, 120, 420), (320, 200, 260), (540, 140, 520), (700, 180, 340), (900, 120, 600), (1040, 220, 300),
             (1280, 160, 460), (1460, 200, 380), (1680, 140, 560), (1840, 220, 320), (2080, 160, 440), (2260, 140, 300)))
    + '<path d="M960 160 L960 100 L972 40 L984 100 L984 160 Z" fill="#6a7690"/>',
    f'<g stroke="{INK}" stroke-width="4">' + "".join(
        f'<rect x="{x}" y="{850 - h}" width="300" height="{h}" fill="{c}"/>' + "".join(f'<rect x="{x + 30 + 90 * i}" y="{850 - h + 40 + 90 * j}" width="50" height="60" fill="{"#f4c95d" if (i + j + x) % 3 else "#2a3040"}" stroke-width="3"/>'
                                                                                 for i in range(3) for j in range(int((h - 80) // 90)))
        for x, h, c in ((0, 420, "#8a4a3a"), (320, 360, "#7a4436"), (1780, 380, "#8a4a3a"), (2100, 440, "#7a4436")))
    + '<path d="M760 850 L760 540 L1640 540 L1640 850 Z" fill="#d8d0c0"/><path d="M720 540 L1200 400 L1680 540 Z" fill="#c8c0b0"/>'
    + "".join(f'<rect x="{x}" y="560" width="40" height="290" fill="#ece6d8"/>' for x in range(800, 1620, 110))
    + '</g>',
    f'<rect y="850" width="2400" height="230" fill="#9a9ca2" stroke="{INK}" stroke-width="{BG_SW}"/><rect y="990" width="2400" height="90" fill="#4a4c52"/>'
    + "".join(f'<path d="M{x} 850 L{x - 40} 990" stroke="#7e8086" stroke-width="3"/>' for x in range(100, 2400, 200)),
)
PROPS.update({
    "mask": ("-60 -130 120 134", g(f'<path d="M-40 -100 Q-44 -126 0 -128 Q44 -126 40 -100 L36 -30 Q0 -4 -36 -30 Z" fill="#a7afb6"/>'
                                  f'<path d="M-30 -84 L-8 -80 L-8 -72 L-30 -74 Z M30 -84 L8 -80 L8 -72 L30 -74 Z" fill="#202328"/>'
                                  '<path d="M-14 -42 L14 -42 M-7 -48 L-7 -34 M0 -49 L0 -33 M7 -48 L7 -34 M0 -126 L0 -92" fill="none" stroke="#6c7276"/>'), "0 0"),
    "crown": ("-60 -70 120 74", g(f'<path d="M-46 0 L-52 -56 L-24 -28 L0 -64 L24 -28 L52 -56 L46 0 Z" fill="{P["gold"]}"/><circle cx="0" cy="-20" r="7" fill="#c0392b"/>'), "0 0"),
    "portal": ("-170 -360 340 364", f'<ellipse cx="0" cy="-180" rx="150" ry="170" fill="#9fd8ff" opacity="0.3"/>'
               + g(f'<ellipse cx="0" cy="-180" rx="140" ry="160" fill="none" stroke="#5a6470" stroke-width="30"/><ellipse cx="0" cy="-180" rx="140" ry="160" fill="none"/>'
                   '<ellipse cx="0" cy="-180" rx="100" ry="120" fill="#c8f0ff" opacity="0.5"/><path d="M-60 0 L-40 -30 L40 -30 L60 0 Z" fill="#5a6470"/>'), "0 0"),
})


def pillars(xs, y0: int, y1: int, fill: str, cap: str, minoan: bool = False) -> str:  # minoan: wider at the top, red
    out = []
    for x in xs:
        top, bot = (34, 24) if minoan else (28, 28)
        out.append(f'<path d="M{x - top} {y0} L{x + top} {y0} L{x + bot} {y1} L{x - bot} {y1} Z" fill="{fill}" stroke="{INK}" stroke-width="4"/>'
                   f'<rect x="{x - 46}" y="{y0 - 30}" width="92" height="30" rx="6" fill="{cap}" stroke="{INK}" stroke-width="4"/>'
                   f'<rect x="{x - 40}" y="{y1}" width="80" height="16" fill="{cap}" stroke="{INK}" stroke-width="4"/>')
    return "".join(out)


def meander(y: int, col: str) -> str:  # a Greek key band
    return (f'<rect y="{y}" width="2400" height="40" fill="#2a2020"/>'
            + "".join(f'<path d="M{x} {y + 34} L{x} {y + 6} L{x + 28} {y + 6} L{x + 28} {y + 26} L{x + 12} {y + 26} L{x + 12} {y + 16}" '
                      f'fill="none" stroke="{col}" stroke-width="5"/>' for x in range(0, 2400, 40)))


LANDS["meadhall"] = (  # Heorot: a Danish timber hall, carved beams, round shields on the walls, the long hearth
    f'<rect width="2400" height="860" fill="#5a3a24"/>' + "".join(f'<path d="M{x} 0 L{x} 860" stroke="#46301f" stroke-width="10"/>' for x in range(0, 2400, 120))
    + f'<path d="M0 150 L2400 150" stroke="#c9a640" stroke-width="10"/><path d="M0 130 L2400 130 L2400 170 L0 170 Z" fill="none" stroke="{INK}" stroke-width="3"/>'
    + "".join(f'<g transform="translate({x} 420)" stroke="{INK}" stroke-width="4"><circle r="62" fill="{c}"/><circle r="16" fill="#c9a640"/>'
              f'<path d="M0 -62 L0 62 M-62 0 L62 0" stroke="{darken(c, 0.3)}" stroke-width="6"/></g>'
              for x, c in zip(range(160, 2400, 320), ("#b22222", "#2f4a8a", "#e0b040", "#2f6b3a") * 3)),
    "".join(f'<g stroke="{INK}" stroke-width="4"><rect x="{x - 30}" y="120" width="60" height="740" fill="#6e4a28"/>'
            f'<path d="M{x - 30} 300 Q{x} 280 {x + 30} 300 M{x - 30} 600 Q{x} 580 {x + 30} 600" fill="none" stroke="#c9a640" stroke-width="5"/></g>' for x in (420, 1200, 1980))
    + f'<rect x="700" y="800" width="1000" height="60" rx="10" fill="#6a5a4a" stroke="{INK}" stroke-width="4"/>'
    + "".join(f'<path d="M{x} 805 Q{x - 24} 740 {x} 690 Q{x + 24} 740 {x} 805 Z" fill="#f4a63a" stroke="#c0502a" stroke-width="3"/>' for x in range(760, 1680, 90)),
    f'<rect y="850" width="2400" height="230" fill="#6e5a40" stroke="{INK}" stroke-width="{BG_SW}"/>' + tufts(880, 1060, 70, 51, "#a8946e"),
)
LANDS["fen"] = (  # Grendel's moors: mist over dark hills, dead trees, black water
    ridge(660, 90, 5, 52, "#3e4a52") + ridge(720, 60, 6, 53, "#33404a"),
    ridge(800, 40, 6, 54, "#2e3a30", True) + "".join(
        f'<g stroke="{INK}" stroke-width="4" fill="none"><path d="M{x} 820 L{x + 6} 560 M{x + 4} 660 L{x - 50} 600 M{x + 5} 620 L{x + 60} 570 M{x - 30} 612 L{x - 54} 640" stroke="#1e2420" stroke-width="12"/></g>'
        for x in (300, 1150, 1900)) + f'<path d="M500 820 Q900 800 1300 820 Q900 840 500 820 Z" fill="#141c20" stroke="{INK}" stroke-width="3"/>',
    f'<path d="M0 850 L2400 850 L2400 1080 L0 1080 Z" fill="#2a3428" stroke="{INK}" stroke-width="{BG_SW}"/>'
    + f'<path d="M200 930 Q700 900 1200 940 Q1700 980 2200 930 L2200 980 Q1200 1010 200 980 Z" fill="#10181c"/>' + tufts(860, 1060, 80, 55, "#4a5a3a"),
)
LANDS["isle"] = (  # a Greek island: wine-dark sea, a far island, white houses among olives on the rocks
    f'<path d="M0 640 L2400 640 L2400 1080 L0 1080 Z" fill="#2f6fa8"/>' + ridge(650, 70, 3, 56, "#7a9a8a", bottom=652)
    + "".join(f'<path d="M{x} {y} q30 -12 60 0" fill="none" stroke="#a8d0ec" stroke-width="4"/>' for x, y in ((r * 233 % 2400, 690 + r * 41 % 120) for r in range(1, 30))),
    ridge(780, 120, 4, 57, "#c9b48e", True) + "".join(
        f'<g transform="translate({x} {y})" stroke="{INK}" stroke-width="4"><rect x="-60" y="-80" width="120" height="80" fill="{WHITE}"/>'
        f'<rect x="-14" y="-46" width="28" height="46" fill="#2f6fa8"/><path d="M-66 -80 L66 -80 L60 -96 L-60 -96 Z" fill="#e8e0cc"/></g>' for x, y in ((520, 740), (720, 700), (1620, 720)))
    + olive_tree(1000, 760, 0.8) + olive_tree(1900, 770, 0.9),
    f'<path d="M0 850 L2400 850 L2400 1080 L0 1080 Z" fill="#d8c08a" stroke="{INK}" stroke-width="{BG_SW}"/>' + scatter("rock", (240, 2160), 880, 0.9) + tufts(880, 1060, 30, 58, "#a8925a"),
)
LANDS["palace"] = (  # a Greek palace hall (Crete's red pillars serve Seriphos and Athens too): painted walls, key frieze
    f'<rect width="2400" height="860" fill="#e8d4a8"/>' + meander(140, "#e0b040") + meander(700, "#e0b040")
    + "".join(f'<path d="M{x} 420 q40 -60 90 -20 q-20 10 -30 30 q30 10 40 30 q-60 20 -100 -40 Z" fill="#3a7ab8" stroke="{INK}" stroke-width="3"/>' for x in range(200, 2400, 400)),
    pillars(range(200, 2400, 500), 240, 790, "#b22222", "#2a2020", minoan=True) + f'<rect x="1000" y="640" width="400" height="150" fill="#c9a640" stroke="{INK}" stroke-width="4"/>'
    + f'<path d="M1040 640 L1040 520 Q1200 470 1360 520 L1360 640 Z" fill="#b22222" stroke="{INK}" stroke-width="4"/>',
    f'<rect y="850" width="2400" height="230" fill="#d8c8a8" stroke="{INK}" stroke-width="{BG_SW}"/>'
    + "".join(f'<path d="M{x} 850 L{x - 60} 1080" stroke="#b8a888" stroke-width="3"/>' for x in range(0, 2600, 160)) + '<path d="M0 950 L2400 950" stroke="#b8a888" stroke-width="3"/>',
)
LANDS["labyrinth"] = (  # the labyrinth: dark stone walls, passages turning off into black
    f'<rect width="2400" height="860" fill="#1a1612"/>' + "".join(
        f'<path d="M{x} 860 L{x} 200 L{x + 260} 300 L{x + 260} 860 Z" fill="#5a4e40" stroke="{INK}" stroke-width="4"/>' for x in range(0, 2400, 600)),
    "".join(f'<g stroke="{INK}" stroke-width="4"><rect x="{x}" y="160" width="300" height="700" fill="#7a6a54"/>'
            + "".join(f'<path d="M{x} {y} L{x + 300} {y}" stroke="#5a4e40" stroke-width="3"/>' for y in range(220, 860, 70))
            + "".join(f'<path d="M{x + (40 if (y // 70) % 2 else 120)} {y} l0 70" stroke="#5a4e40" stroke-width="3"/>' for y in range(220, 800, 70)) + '</g>'
            for x in (80, 1020, 1960)) + "".join(f'<path d="M{x} 300 l0 30" stroke="#f4a63a" stroke-width="10"/><circle cx="{x}" cy="292" r="12" fill="#f4c542" stroke="none"/>' for x in (230, 1170, 2110)),
    f'<rect y="850" width="2400" height="230" fill="#3e352c" stroke="{INK}" stroke-width="{BG_SW}"/>' + scatter("stones", (500, 1500, 2200), 900, 0.8),
)
LANDS["cave"] = (  # the gorgons' cave: dark rock, hanging stalactites, warriors turned to stone
    f'<rect width="2400" height="860" fill="#2a2a30"/>' + ridge(300, 120, 8, 59, "#38383f", bottom=0),
    "".join(f'<path d="M{x} 0 L{x + 40} {h} L{x + 80} 0 Z" fill="#4a4a52" stroke="{INK}" stroke-width="4"/>' for x, h in ((100, 260), (520, 180), (900, 300), (1400, 220), (1800, 280), (2200, 200)))
    + "".join(f'<g transform="translate({x} 850) scale(0.9)" stroke="{INK}" stroke-width="4" fill="#8c8c90"><rect x="-26" y="-110" width="52" height="110"/>'
              f'<circle cx="0" cy="-150" r="40"/><path d="M26 -100 L70 -150 L60 -158 L22 -116 Z"/></g>' for x in (420, 1700, 2100)),
    f'<path d="M0 850 L2400 850 L2400 1080 L0 1080 Z" fill="#3a3a40" stroke="{INK}" stroke-width="{BG_SW}"/>' + scatter("stones", (300, 1200, 2000), 900, 0.9),
)
PROPS.update({
    "sword_stone": ("-130 -330 260 334", g(f'<path d="M-110 0 Q-120 -80 -70 -110 Q0 -140 70 -110 Q120 -80 110 0 Z" fill="{P["stone"]}"/>'
                                            f'<path d="M-60 -112 L60 -112 L50 -150 L-50 -150 Z" fill="#5a5c62"/>'
                                            f'<path d="M-6 -150 L-6 -280 L0 -296 L6 -280 L6 -150 Z" fill="#dfe3e8"/><path d="M-34 -280 L34 -280" stroke="{P["gold"]}" stroke-width="9"/>'
                                            f'<path d="M0 -284 L0 -320" stroke="#6e4a28" stroke-width="9"/><circle cx="0" cy="-322" r="8" fill="{P["gold"]}"/>'
                                            f'<path d="M-70 -60 Q-40 -50 -20 -70 M30 -40 Q60 -50 80 -30" fill="none" stroke="{P["stone_dark"]}" stroke-width="3"/>'), "0 0"),
    "rats": ("-160 -50 320 54", g("".join(f'<g transform="translate({x} 0) scale({s})"><path d="M-26 -2 Q-30 -26 0 -28 Q20 -28 28 -12 L40 -10 L28 -2 Z" fill="#6e6460"/>'
                                          f'<circle cx="2" cy="-28" r="7" fill="#8a7e78"/><circle cx="24" cy="-14" r="2" fill="{INK}"/>'
                                          f'<path d="M-26 -6 Q-50 -6 -56 -24" fill="none" stroke="#b88a8a" stroke-width="3"/></g>'
                                          for x, s in ((-110, 0.9), (-40, 1.1), (30, 0.8), (100, 1.0))), 2.6), "0 0"),
    "cetus": ("-260 -380 520 384", g(f'<path d="M-240 0 Q-200 -120 -120 -60 Q-60 -10 -40 -120 Q-20 -300 80 -340 Q180 -360 220 -280 Q240 -230 190 -220 '
                                      f'Q150 -210 110 -240 Q60 -200 70 -120 Q90 -20 240 0 Z" fill="#3a6a72"/>'
                                      f'<path d="M120 -300 L150 -330 L140 -296 Z M60 -330 L70 -372 L90 -334 Z M10 -300 L0 -340 L30 -312 Z" fill="#2a4a52"/>'
                                      f'<circle cx="170" cy="-290" r="12" fill="#f4e04a"/><circle cx="172" cy="-290" r="5" fill="{INK}"/>'
                                      f'<path d="M190 -248 L200 -232 L210 -246 L220 -232" fill="none" stroke="{WHITE}" stroke-width="4"/>'
                                      f'<path d="M-40 -100 Q-10 -90 10 -110 M-30 -60 Q0 -50 30 -70" fill="none" stroke="#2a4a52" stroke-width="4"/>'), "0 0"),
})


def registry_entry(art: str, colours: dict) -> dict:
    """Model-sheet facts for one character, read back from its SVG: what every shot must keep the same."""
    return {"version": hashlib.sha1(art.encode()).hexdigest()[:10], **colours,
            "joints": dict(re.findall(r'id="(\w+)" data-pivot="([^"]+)"', art)),
            "expressions": sorted(set(re.findall(r'id="eyes_(\w+)"', art))),
            "mouths": sorted(set(re.findall(r'id="mouth_(\w)"', art)))}


# ---------------------------------------------------------------- story props for acting things out (2026-12-05)
SHEEP_BODY = (f'<path d="M-26 -10 L-26 0 M-8 -10 L-8 0 M12 -10 L12 0 M28 -10 L28 0" stroke="{INK}" stroke-width="5"/>'
              f'<path d="M-44 -30 Q-50 -54 -26 -56 Q-14 -70 6 -60 Q26 -68 36 -50 Q50 -40 40 -22 Q30 -8 0 -10 Q-40 -8 -44 -30 Z" fill="{WHITE}"/>'
              f'<ellipse cx="44" cy="-44" rx="12" ry="15" fill="#3a3330"/>')


def flock() -> str:  # rows of sheep, back rows smaller and higher; each grazes on its own (stage.html .graze)
    out = []
    for row, (y, k, n) in enumerate(((-58, 0.62, 9), (-30, 0.8, 8), (0, 1.0, 7))):
        for i in range(n):
            x = (i - (n - 1) / 2) * 92 * k + (17 * ((i * 7 + row * 3) % 5) - 34) * k
            flip = -1 if (i + row) % 3 == 0 else 1
            out.append(f'<g class="graze" data-c="{x:.0f} {y}"><g transform="translate({x:.0f} {y}) scale({flip * k:.2f} {k:.2f})">{SHEEP_BODY}</g></g>')
    return g("".join(out))


def beam(col: str, core: str) -> str:  # a blast along +x from 0 to 400 (scaled to the distance), soft glow, hot core
    return (f'<path d="M0 -6 Q200 -26 400 -16 Q414 0 400 16 Q200 26 0 6 Z" fill="{col}" opacity="0.45"/>'
            f'<path d="M0 -3 Q200 -12 400 -8 Q408 0 400 8 Q200 12 0 3 Z" fill="{col}"/>'
            f'<path d="M0 -1 L400 -3 Q404 0 400 3 L0 1 Z" fill="{core}"/>')


def aura(col: str) -> str:
    rays = "".join(f'<path d="M0 0 L{150 * math.cos(a - .05):.0f} {170 * math.sin(a - .05):.0f} L{150 * math.cos(a + .05):.0f} {170 * math.sin(a + .05):.0f} Z"/>'
                   for a in (i * math.pi / 9 for i in range(18)))
    return (f'<ellipse cx="0" cy="0" rx="120" ry="150" fill="{col}" opacity="0.22"/><ellipse cx="0" cy="0" rx="92" ry="124" fill="{col}" opacity="0.25"/>'
            f'<g fill="{col}" opacity="0.28">{rays}</g>')


def streak(col: str) -> str:
    return "".join(f'<path d="M{x} {y} L400 {y}" stroke="{col}" stroke-width="{w}" stroke-linecap="round" opacity="{o}"/>'
                   for x, y, w, o in ((60, -40, 5, .5), (0, -18, 9, .8), (30, 4, 7, .7), (90, 24, 5, .5), (140, 44, 4, .4)))


FXC = {"red": ("#ff3b2f", "#fff0c0"), "blue": ("#4fc3ff", "#ffffff"), "gold": ("#ffcf3f", "#fffbe8"), "green": ("#4cdc5a", "#eaffd8"),
       "purple": ("#a45cff", "#f6eaff"), "white": ("#dfefff", "#ffffff")}
PROPS.update({
    "flock": ("-430 -112 860 114", flock(), "0 0"),
    "coins": ("-40 -34 80 36", g("".join(f'<ellipse cx="{x}" cy="{y}" rx="13" ry="6" fill="#d8dde2"/>' for x, y in
                                          ((-22, -4), (0, -4), (22, -4), (-12, -11), (10, -11), (0, -18), (-2, -25)))), "0 0"),
    "purse": ("-34 -64 68 66", g(f'<path d="M-24 -40 Q-36 -4 -16 0 L16 0 Q36 -4 24 -40 Z" fill="#8a5a32"/><path d="M-24 -40 Q0 -48 24 -40 L18 -50 Q0 -56 -18 -50 Z" fill="#a87244"/>'
                                 f'<path d="M-14 -46 Q-20 -62 -6 -58 M14 -46 Q20 -62 6 -58" fill="none" stroke="#c9a640" stroke-width="3"/><circle cx="0" cy="-22" r="5" fill="#d8dde2"/>'), "0 0"),
    "broom": ("-30 -168 60 170", g(f'<path d="M0 -162 L0 -40" stroke="{P["wood"]}" stroke-width="7"/><path d="M-6 -44 L6 -44 L24 0 L-24 0 Z" fill="#d8b86a"/>'
                                   f'<path d="M-12 -24 L-16 0 M0 -30 L0 0 M12 -24 L16 0" stroke="#a8862e" stroke-width="2"/>'), "0 0"),
    "pot": ("-36 -78 72 80", g(f'<path d="M-16 -70 L16 -70 L14 -60 Q34 -50 32 -26 Q28 0 0 0 Q-28 0 -32 -26 Q-34 -50 -14 -60 Z" fill="#c0703a"/>'
                               f'<path d="M-26 -36 Q0 -28 26 -36" fill="none" stroke="#8a4a22" stroke-width="3"/>'), "0 0"),
    "shards": ("-60 -22 120 24", g(f'<path d="M-50 0 L-40 -16 L-26 -4 Z M-14 0 L-6 -18 L10 -8 L4 0 Z M22 0 L30 -14 L46 -4 L40 0 Z M-30 -2 L-24 -10 L-18 -2 Z" fill="#c0703a"/>'), "0 0"),
    "calf": ("-66 -96 132 98", g(f'<path d="M-36 0 L-36 -24 M-18 0 L-18 -24 M22 0 L22 -24 M38 0 L38 -24" stroke="#7a4e2a" stroke-width="8"/>'
                                 f'<path d="M-52 -26 Q-56 -64 -16 -62 L28 -62 Q52 -62 48 -26 Q14 -16 -52 -26 Z" fill="#c8915a"/><path d="M-20 -60 Q-6 -44 10 -60 Z" fill="{WHITE}"/>'
                                 f'<path d="M38 -60 Q60 -64 60 -42 Q56 -30 42 -34 Z" fill="#c8915a"/><circle cx="52" cy="-52" r="2.5" fill="{INK}"/>'), "0 0"),
    "horse": ("-110 -170 220 172", g(f'<path d="M-62 0 L-60 -60 M-38 0 L-40 -60 M48 0 L46 -60 M70 0 L68 -60" stroke="#5a3a22" stroke-width="11"/>'
                                     f'<path d="M-84 -62 Q-88 -112 -30 -112 L44 -112 Q88 -110 84 -62 Q20 -46 -84 -62 Z" fill="#8a5a32"/>'
                                     f'<path d="M56 -108 L78 -160 Q100 -166 104 -146 L86 -110 Z" fill="#8a5a32"/><path d="M60 -112 L78 -158 L70 -160 L52 -114 Z" fill="#3a2414"/>'
                                     f'<path d="M-84 -96 Q-110 -70 -100 -30" fill="none" stroke="#3a2414" stroke-width="9"/><circle cx="92" cy="-148" r="2.6" fill="{INK}"/>'), "0 0"),
    "pods": ("-40 -22 80 24", g("".join(f'<path d="M{x} {y} q14 -12 30 -4 q-14 8 -30 4 Z" fill="#5a3a22"/>' for x, y in ((-34, -4), (-10, -10), (6, -2), (-20, -14)))), "0 0"),
    "robe": ("-50 -40 100 42", g(f'<path d="M-44 0 L-40 -30 Q0 -40 40 -30 L44 0 Z" fill="#b8323a"/><path d="M-40 -18 L40 -18" stroke="{P["gold"]}" stroke-width="5"/>'), "0 0"),
    "ring": ("-12 -24 24 26", g(f'<circle cx="0" cy="-10" r="7" fill="none" stroke="{P["gold"]}" stroke-width="4"/><circle cx="0" cy="-18" r="3" fill="#c0282c"/>', 1.6), "0 0"),
    "pearl": ("-24 -40 48 42", g(f'<path d="M-20 0 Q-22 -14 0 -16 Q22 -14 20 0 Z" fill="#6a3a5a"/><path d="M-20 0 Q-24 -34 0 -38 Q24 -34 20 0" fill="#8a4a72" opacity="0.9"/>'
                                 f'<circle cx="0" cy="-14" r="9" fill="#f6f1ea"/><circle cx="-3" cy="-17" r="3" fill="{WHITE}"/>', 1.4), "0 0"),
    "baby": ("-40 -34 80 36", g(f'<path d="M-36 -10 Q-38 -30 -8 -30 L24 -28 Q38 -20 30 -4 Q20 2 -20 0 Q-34 0 -36 -10 Z" fill="#efe6d6"/>'
                                 f'<path d="M-6 -28 Q4 -14 -4 0" fill="none" stroke="#c9b89c" stroke-width="3"/>'
                                 f'<circle cx="-22" cy="-16" r="12" fill="#f2c9a0"/><path d="M-27 -16 Q-25 -14 -23 -16 M-19 -16 Q-17 -14 -15 -16" stroke="#5a3a22" stroke-width="2" fill="none"/>', 1.2), "0 0"),
    "puddle": ("-70 -14 140 18", g(f'<path d="M-66 -2 Q-60 -12 -30 -10 Q-10 -14 20 -11 Q60 -12 66 -3 Q58 4 20 2 Q-20 5 -50 3 Q-68 3 -66 -2 Z" fill="#b07a3a" opacity="0.85"/>'
                                    f'<ellipse cx="-14" cy="-6" rx="18" ry="2.5" fill="{WHITE}" opacity="0.5"/>'), "0 0"),
    "sandals": ("-40 -14 80 16", g(f'<ellipse cx="-16" cy="-5" rx="14" ry="5" fill="#8a5a32"/><ellipse cx="16" cy="-5" rx="14" ry="5" fill="#8a5a32"/>'
                                    f'<path d="M-24 -6 L-10 -10 M8 -6 L22 -10" stroke="#5a3a22" stroke-width="3"/>'), "0 0"),
    "sandal": ("-22 -14 44 16", g(f'<ellipse cx="0" cy="-5" rx="16" ry="5" fill="#8a5a32"/><path d="M-8 -6 L6 -10" stroke="#5a3a22" stroke-width="3"/>'), "0 0"),
    "sun": ("-130 -130 260 260", g("".join(f'<path d="M{100 * math.cos(t - .12):.1f} {100 * math.sin(t - .12):.1f} L{126 * math.cos(t):.1f} {126 * math.sin(t):.1f} '
                                            f'L{100 * math.cos(t + .12):.1f} {100 * math.sin(t + .12):.1f} Z" fill="#f4a63a"/>' for t in (i * math.pi / 8 for i in range(16)))
                                    + '<circle cx="0" cy="0" r="86" fill="#f4c542"/><circle cx="-22" cy="-24" r="30" fill="#fbe08a" stroke="none"/>'), "0 0"),
    "turtle": ("-80 -64 170 66", g(f'<ellipse cx="-44" cy="-8" rx="12" ry="7" fill="#7fae6a"/><ellipse cx="44" cy="-8" rx="12" ry="7" fill="#7fae6a"/>'
                                     f'<path d="M58 -30 Q84 -40 82 -22 Q78 -10 58 -18 Z" fill="#7fae6a"/><circle cx="72" cy="-28" r="2.6" fill="{INK}"/>'
                                     f'<path d="M-62 -14 Q-60 -62 0 -62 Q60 -62 62 -14 Z" fill="#5f8a4a"/>'
                                     f'<path d="M-30 -14 L-20 -44 L20 -44 L30 -14 M-20 -44 L-40 -28 M20 -44 L40 -28 M-8 -60 L-20 -44 M8 -60 L20 -44" fill="none" stroke="#3e5e30" stroke-width="3"/>'), "0 0"),
    "stalk": ("-110 -40 220 46", g(f'<path d="M-104 -3 L100 -6" stroke="#2b2118" stroke-width="13"/><path d="M-104 -3 L100 -6" stroke="#9cc46e" stroke-width="7"/><path d="M-60 -4 L-56 -8 M0 -5 L4 -9 M60 -6 L64 -10"/>'
                                   f'<path d="M96 -6 Q108 -30 98 -38 M96 -6 Q90 -28 80 -34 M96 -6 Q112 -18 108 -26" fill="none" stroke="#7da55a" stroke-width="4"/>'), "0 0"),
    "missile": ("-150 -34 300 40", g(f'<path d="M-120 -14 L100 -14 Q140 -14 148 -6 Q140 2 100 2 L-120 2 Z" fill="#d8dce4"/>'
        f'<path d="M-120 -14 L-146 -32 L-104 -14 Z M-120 2 L-146 20 L-104 2 Z" fill="#b3202a"/><path d="M60 -14 L60 2 M-40 -14 L-40 2" stroke="#8a9098"/>'
        f'<text x="-10" y="-1" font-family="Oswald, sans-serif" font-size="12" fill="#2b2118" stroke="none" text-anchor="middle">JERICHO</text>'), "0 0"),
    "reactor": ("-36 -72 72 72", g(f'<circle cx="0" cy="-36" r="30" fill="#9fe6ff" opacity="0.45" stroke="none"/><circle cx="0" cy="-36" r="22" fill="#8a9098"/>'
        f'<circle cx="0" cy="-36" r="14" fill="#e8fbff"/>' + "".join(f'<path d="M{14 * math.cos(t):.1f} {-36 + 14 * math.sin(t):.1f} L{22 * math.cos(t):.1f} {-36 + 22 * math.sin(t):.1f}" stroke="#5a6068" stroke-width="2"/>'
        for t in (i * math.pi / 5 for i in range(10)))), "0 0"),
    "impact": ("-90 -90 180 180", g(f'<path d="{star_path(0, 0, 84, 34, 12)}" fill="#ffe14d" stroke="#e8382b" stroke-width="5"/>'
                                    f'<path d="{star_path(0, 0, 44, 18, 9)}" fill="{WHITE}" stroke="none"/>'), "0 0"),
    "bolt": ("0 -40 410 80", f'<path d="M0 -4 L80 -24 L120 6 L200 -26 L250 10 L320 -18 L410 0 L322 -6 L252 22 L196 -12 L122 18 L78 -10 L0 4 Z" fill="#cfe8ff" stroke="#6fb0ff" stroke-width="5"/>'
                                 f'<path d="M0 0 L80 -18 L120 10 L200 -20 L250 14 L320 -12 L410 0" fill="none" stroke="#ffffff" stroke-width="3"/>', "0 0"),
    **{f"beam_{c}": ("0 -30 420 60", beam(*FXC[c]), "0 0") for c in FXC},
    **{f"aura_{c}": ("-160 -180 320 360", aura(FXC[c][0]), "0 0") for c in FXC},
    **{f"streak_{c}": ("0 -60 410 120", streak(FXC[c][0]), "0 0") for c in FXC},
})

METAL, STEEL, OLIVE, GLASS = "#c9ced6", "#8a9098", "#6b7a4a", "#cfe9f7"
two = lambda d, w, col: f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="{w + 5}"/><path d="{d}" fill="none" stroke="{col}" stroke-width="{w}"/>'
wheel = lambda x, r: f'<circle cx="{x}" cy="{-r}" r="{r}" fill="#3a3a40"/><circle cx="{x}" cy="{-r}" r="{r * 0.45}" fill="{STEEL}"/>'
PROPS.update({  # things the narration names (an explainer shows every one): schema DEMANDS makes scripts place them
    "sword": ("-24 -152 48 154", g('<path d="M-6 -44 L-6 -136 L0 -150 L6 -136 L6 -44 Z" fill="#dfe4ea"/><path d="M0 -138 L0 -50" stroke="#aab2bc" stroke-width="2"/>'
                                   '<path d="M-22 -44 L22 -44 L22 -36 L-22 -36 Z" fill="#c9a23a"/><path d="M-4 -36 L-4 -8 L4 -8 L4 -36 Z" fill="#6e4a28"/><circle cx="0" cy="-5" r="6" fill="#c9a23a"/>'), "0 0"),
    "book": ("-50 -26 100 36", g(f'<path d="M-46 0 Q-24 -8 0 4 Q24 -8 46 0 L46 5 Q24 -3 0 9 Q-24 -3 -46 5 Z" fill="#8a2f2a"/>'
                                  f'<path d="M0 -6 Q-24 -22 -46 -14 L-46 0 Q-24 -8 0 4 Z M0 -6 Q24 -22 46 -14 L46 0 Q24 -8 0 4 Z" fill="{WHITE}"/>'
                                  '<path d="M-38 -12 Q-22 -16 -8 -8 M-38 -6 Q-22 -10 -8 -2 M8 -8 Q22 -16 38 -12 M8 -2 Q22 -10 38 -6" fill="none" stroke-width="1.5"/>'), "0 0"),
    "bowl": ("-40 -32 80 34", g('<path d="M-36 -22 L36 -22 Q34 0 0 0 Q-34 0 -36 -22 Z" fill="#c98a4e"/><ellipse cx="0" cy="-22" rx="36" ry="6" fill="#8a5a30"/>'), "0 0"),
    "bag": ("-34 -70 68 72", g('<path d="M-12 -56 Q-30 -40 -30 -16 Q-30 0 0 0 Q30 0 30 -16 Q30 -40 12 -56 Z" fill="#c9a77a"/><path d="M-14 -58 L14 -58 L10 -66 L-10 -66 Z" fill="#c9a77a"/>'
                                '<path d="M-14 -56 L14 -56" stroke="#6e4a28" stroke-width="4"/>'), "0 0"),
    "knife": ("-8 -64 16 66", g('<path d="M-4 -20 L-4 -56 Q0 -64 5 -56 L4 -20 Z" fill="#dfe4ea"/><path d="M-5 -20 L5 -20 L5 0 L-5 0 Z" fill="#6e4a28"/>'), "0 0"),
    "staff": ("-34 -234 48 236", two("M0 0 L0 -200 Q0 -228 -18 -224 Q-30 -220 -24 -206", 7, "#9a6a3c"), "0 0"),
    "palm": ("-64 -160 128 162", two("M0 0 Q4 -70 0 -150", 5, "#5f8a3a") + g("".join(
        f'<path d="M{2 * k:.0f} {-40 - 16 * i} Q{side * 34} {-56 - 16 * i} {side * 58} {-38 - 18 * i} Q{side * 30} {-44 - 16 * i} {2 * k:.0f} {-40 - 16 * i} Z" fill="#6aa84f"/>'
        for i in range(6) for k, side in ((0, -1), (0, 1))), 1.8), "0 0"),
    "key": ("-32 -20 64 22", g(f'<circle cx="-18" cy="-9" r="10" fill="none" stroke="#c9a23a" stroke-width="5"/><path d="M-8 -9 L26 -9 M18 -9 L18 -1 M24 -9 L24 -2" fill="none" stroke="#c9a23a" stroke-width="5"/>'), "0 0"),
    "bed": ("-130 -84 260 86", g(f'<path d="M-124 0 L-124 -80 L-110 -80 L-110 0 Z M110 0 L110 -50 L124 -50 L124 0 Z" fill="{P["wood_dark"]}"/>'
                                 f'<path d="M-110 -26 L110 -26 L110 -6 L-110 -6 Z" fill="{P["wood"]}"/><path d="M-110 -26 Q-110 -48 -80 -48 L106 -46 Q112 -34 110 -26 Z" fill="#e9e2d0"/>'
                                 f'<path d="M-104 -46 Q-104 -64 -80 -62 Q-62 -60 -64 -46 Z" fill="{WHITE}"/><path d="M-40 -48 L106 -46 Q114 -30 110 -18 L-40 -20 Z" fill="#6b8fc2"/>'), "0 0"),
    "throne": ("-72 -224 144 226", g(f'<path d="M-50 -100 L-50 -200 Q0 -232 50 -200 L50 -100 Z" fill="#8a2f2a"/><path d="M-40 -110 L-40 -190 Q0 -214 40 -190 L40 -110 Z" fill="#b3443a"/>'
                                     f'<path d="M-66 -100 L66 -100 L66 -76 L-66 -76 Z" fill="{P["gold"]}"/><path d="M-60 -76 L-56 0 M60 -76 L56 0" stroke="{P["gold"]}" stroke-width="10"/>'
                                     f'<circle cx="0" cy="-212" r="9" fill="{P["gold"]}"/>'), "0 0"),
    "crate": ("-62 -104 124 106", g(f'<path d="M-58 0 L-58 -100 L58 -100 L58 0 Z" fill="#b08a55"/><path d="M-58 -66 L58 -66 M-58 -33 L58 -33" stroke="#7a5a32" stroke-width="3"/>'
                                    f'<path d="M-58 0 L58 -100 M-58 -100 L-50 -100" stroke="#7a5a32" stroke-width="5"/>'
                                    f'<text x="0" y="-44" font-family="Oswald, sans-serif" font-size="20" fill="#2b2118" stroke="none" text-anchor="middle">XM-7</text>'), "0 0"),
    "car": ("-162 -112 324 114", g(f'<path d="M-150 -24 L-150 -56 Q-146 -66 -110 -68 L-70 -104 L60 -104 L104 -68 Q146 -64 152 -48 L152 -24 Z" fill="#c23b30"/>'
                                   f'<path d="M-62 -70 L-38 -96 L-6 -96 L-6 -70 Z M6 -70 L6 -96 L52 -96 L84 -70 Z" fill="{GLASS}"/><path d="M140 -54 L152 -54 L152 -44 L140 -44 Z" fill="#ffe9a0"/>'
                                   + wheel(-96, 26) + wheel(98, 26)), "0 0"),
    "truck": ("-204 -154 408 156", g(f'<path d="M-196 -30 L-196 -140 Q-130 -152 70 -140 L70 -30 Z" fill="{OLIVE}"/><path d="M-170 -140 L-170 -30 M-120 -144 L-120 -30 M-70 -146 L-70 -30 M-20 -146 L-20 -30 M30 -144 L30 -30" stroke="#55623a" stroke-width="3"/>'
                                     f'<path d="M76 -30 L76 -104 L140 -104 L190 -64 L196 -30 Z" fill="#5f6b40"/><path d="M92 -96 L134 -96 L170 -66 L92 -66 Z" fill="{GLASS}"/>'
                                     + wheel(-140, 30) + wheel(-70, 30) + wheel(150, 30)), "0 0"),
    "jet": ("-232 -96 464 100", g(f'<path d="M-200 -40 L150 -48 Q220 -40 228 -32 Q220 -22 150 -18 L-200 -22 Z" fill="{METAL}"/>'
                                   f'<path d="M-180 -40 L-224 -92 L-190 -92 L-130 -42 Z" fill="{STEEL}"/><path d="M-60 -24 L40 -24 L-80 30 L-120 30 Z" fill="{STEEL}"/>'
                                   f'<path d="M60 -46 Q100 -66 140 -46 Z" fill="#4a6fa0"/><path d="M-220 -36 L-200 -36 L-200 -26 L-220 -26 Z" fill="#ffb347"/>'), "0 0"),
    "helicopter": ("-204 -158 408 160", g(f'<path d="M-40 -40 Q-60 -110 20 -110 L80 -110 Q130 -100 130 -60 Q120 -30 70 -30 L-20 -30 Z" fill="{OLIVE}"/>'
                                          f'<path d="M30 -100 L76 -100 Q116 -92 114 -64 L30 -64 Z" fill="{GLASS}"/><path d="M-40 -70 L-180 -84 L-180 -72 L-40 -50 Z" fill="{OLIVE}"/>'
                                          f'<path d="M-184 -110 L-176 -50" stroke="{INK}" stroke-width="6"/><path d="M-190 -146 L190 -138" stroke="#3a3a40" stroke-width="6"/>'
                                          f'<path d="M30 -110 L30 -140" stroke="{INK}" stroke-width="6"/><path d="M-30 -2 L110 -2 M0 -30 L-6 -2 M80 -30 L86 -2" stroke="{INK}" stroke-width="5"/>'), "0 0"),
    "tank": ("-182 -134 364 136", g(f'<path d="M-160 -8 Q-176 -30 -150 -50 L150 -50 Q176 -30 160 -8 Q150 0 120 0 L-120 0 Q-150 0 -160 -8 Z" fill="#3a3a40"/>'
                                    + "".join(wheel(x, 18) for x in (-120, -70, -20, 30, 80, 126)) +
                                    f'<path d="M-150 -50 L-130 -76 L130 -76 L150 -50 Z" fill="{OLIVE}"/><path d="M-70 -76 L-50 -116 L60 -116 L80 -76 Z" fill="#5f6b40"/>'
                                    f'<path d="M70 -100 L180 -100 L180 -88 L70 -88 Z" fill="#55623a"/>'), "0 0"),
    "tv": ("-112 -174 224 176", g(f'<path d="M-104 -40 L-104 -168 L104 -168 L104 -40 Z" fill="#3a3a40"/><path d="M-92 -52 L-92 -156 L92 -156 L92 -52 Z" fill="#7fb6e0"/>'
                                  f'<path d="M-92 -80 L92 -80 L92 -60 L-92 -60 Z" fill="#c23b30" stroke="none"/><text x="-84" y="-65" font-family="Oswald, sans-serif" font-size="15" fill="#fff" stroke="none">BREAKING NEWS</text>'
                                  f'<path d="M-60 -40 L-80 0 M60 -40 L80 0" stroke="{INK}" stroke-width="6"/>'), "0 0"),
    "computer": ("-92 -144 184 146", g(f'<path d="M-80 -40 L-80 -138 L80 -138 L80 -40 Z" fill="#2c3440"/><path d="M-70 -50 L-70 -128 L70 -128 L70 -50 Z" fill="#163a5a"/>'
                                        '<path d="M-56 -66 L-20 -110 L10 -80 L50 -116 M-56 -96 L56 -96" fill="none" stroke="#7fe0ff" stroke-width="3"/>'
                                        f'<path d="M-12 -40 L-18 -14 L18 -14 L12 -40 Z" fill="{STEEL}"/><path d="M-80 -12 L80 -12 L88 0 L-88 0 Z" fill="{METAL}"/>'), "0 0"),
    "camera": ("-62 -62 124 64", g(f'<path d="M40 -60 L56 -60 L56 -20 L40 -20 Z" fill="{STEEL}"/><path d="M40 -40 L20 -40" stroke="{INK}" stroke-width="6"/>'
                                     f'<path d="M20 -54 L-40 -48 L-52 -40 L-40 -30 L20 -26 Z" fill="{METAL}"/><circle cx="-46" cy="-40" r="7" fill="#1e2630"/><circle cx="8" cy="-46" r="4" fill="#ff3b30"/>'), "0 0"),
    "case": ("-72 -204 144 206", g(f'<path d="M-60 0 L-60 -60 L60 -60 L60 0 Z" fill="#3a3a40"/><path d="M-66 -60 L66 -60 L66 -70 L-66 -70 Z" fill="{STEEL}"/>'
                                   f'<path d="M-56 -70 L-56 -200 L56 -200 L56 -70 Z" fill="{GLASS}" fill-opacity="0.35"/><path d="M-40 -186 L-20 -186 L-44 -110 Z" fill="#ffffff" opacity="0.5" stroke="none"/>'), "0 0"),
    "phone": ("-16 -52 32 54", g('<path d="M-13 0 L-13 -50 L13 -50 L13 0 Z" fill="#2c3440"/><path d="M-10 -6 L-10 -44 L10 -44 L10 -6 Z" fill="#7fb6e0"/>'), "0 0"),
    "torch": ("-18 -104 36 106", two("M0 0 L0 -64", 7, "#9a6a3c") + g('<path d="M0 -62 Q-16 -76 -6 -96 Q-2 -84 4 -100 Q16 -80 6 -62 Z" fill="#ff9a3c"/><path d="M0 -64 Q-6 -74 0 -84 Q6 -74 0 -64 Z" fill="#ffe066"/>'), "0 0"),
})


# ---------------------------------------------------------------- dressed lands (v3): the reference fills every frame
# Most screen time sits in the band y 450..850 behind the figures, so each land puts its place's things there, in
# three depths: far = silhouettes in haze (no ink line), mid = the place itself, near = the ground they stand on.
def cypress(x, y, h, col="#4a6e3a"):
    return f'<path d="M{x} {y} Q{x - h * 0.14:.0f} {y - h * 0.5:.0f} {x} {y - h} Q{x + h * 0.14:.0f} {y - h * 0.5:.0f} {x} {y} Z" fill="{col}"/>'


def far_town(x, y, s, col, win):  # a walled hill town in the haze: flat roofs, a tower, a few lit windows
    r, out = rng(int(x)), [f'<path d="M{x - 230 * s:.0f} {y} L{x - 210 * s:.0f} {y - 60 * s:.0f} L{x + 210 * s:.0f} {y - 60 * s:.0f} L{x + 230 * s:.0f} {y} Z" fill="{col}"/>']
    for k in range(9):
        bx, bw, bh = x - 200 * s + k * 45 * s, (34 + 20 * r()) * s, (40 + 70 * r()) * s
        out.append(f'<rect x="{bx:.0f}" y="{y - 60 * s - bh:.0f}" width="{bw:.0f}" height="{bh:.0f}" fill="{col}"/>'
                   f'<rect x="{bx + bw * 0.35:.0f}" y="{y - 60 * s - bh * 0.7:.0f}" width="{6 * s:.0f}" height="{9 * s:.0f}" fill="{win}"/>')
    out.append(f'<rect x="{x + 40 * s:.0f}" y="{y - 230 * s:.0f}" width="{40 * s:.0f}" height="{170 * s:.0f}" fill="{col}"/>')
    return "".join(out)


def stone_wall(x0, x1, y, h, fill, line):  # a dry-stone field wall running along the ground
    r = rng(int(x0 + y))
    d = "".join(f'<path d="M{x:.0f} {y - h * r() * 0.5:.0f} L{x:.0f} {y - h:.0f}" stroke="{line}" stroke-width="3"/>' for x in range(int(x0) + 30, int(x1), 46))
    return (f'<path d="M{x0} {y} L{x0} {y - h} Q{(x0 + x1) / 2} {y - h - 8} {x1} {y - h} L{x1} {y} Z" fill="{fill}" stroke="{INK}" stroke-width="{BG_SW}" stroke-linejoin="round"/>'
            f'<path d="M{x0} {y - h / 2} L{x1} {y - h / 2}" stroke="{line}" stroke-width="3"/>' + d)


def crag(x, y, w, h, fill, line):  # a layered rock outcrop with strata
    return (f'<path d="M{x - w / 2} {y} L{x - w * 0.42:.0f} {y - h * 0.55:.0f} L{x - w * 0.2:.0f} {y - h * 0.62:.0f} L{x - w * 0.1:.0f} {y - h:.0f} L{x + w * 0.22:.0f} {y - h * 0.92:.0f} L{x + w * 0.3:.0f} {y - h * 0.5:.0f} L{x + w / 2} {y} Z" fill="{fill}" stroke="{INK}" stroke-width="{BG_SW}" stroke-linejoin="round"/>'
            + "".join(f'<path d="M{x - w * (0.4 - k * 0.04):.0f} {y - h * (0.2 + k * 0.17):.0f} Q{x:.0f} {y - h * (0.26 + k * 0.17):.0f} {x + w * (0.3 - k * 0.03):.0f} {y - h * (0.18 + k * 0.17):.0f}" fill="none" stroke="{line}" stroke-width="3"/>' for k in range(4)))


def flat_houses(xs, y, seed, s=1.0, walls=("#e8d4ac", "#dcc496", "#efe0c0", "#d2b88a")):  # Near-Eastern town: flat roofs, arched doors, awnings, outside stairs
    r, out = rng(seed), []
    for x in xs:
        w, h = (150 + 110 * r()) * s, (140 + 140 * r()) * s
        wall, top = walls[int(r() * len(walls))], y - h
        out.append(f'<path d="M{x - w / 2:.0f} {y} L{x - w / 2:.0f} {top:.0f} L{x + w / 2:.0f} {top:.0f} L{x + w / 2:.0f} {y} Z" fill="{wall}"/>'
                   f'<path d="M{x - w / 2 - 8:.0f} {top:.0f} L{x + w / 2 + 8:.0f} {top:.0f} L{x + w / 2 + 8:.0f} {top - 14 * s:.0f} L{x - w / 2 - 8:.0f} {top - 14 * s:.0f} Z" fill="{darken(wall, 0.18)}"/>'
                   f'<path d="M{x - 22 * s:.0f} {y} L{x - 22 * s:.0f} {y - 60 * s:.0f} Q{x:.0f} {y - 84 * s:.0f} {x + 22 * s:.0f} {y - 60 * s:.0f} L{x + 22 * s:.0f} {y} Z" fill="#5a3e28"/>')
        for wx in (x - w / 3, x + w / 3):
            if r() > 0.3:
                out.append(f'<path d="M{wx - 14 * s:.0f} {top + 70 * s:.0f} L{wx - 14 * s:.0f} {top + 44 * s:.0f} Q{wx:.0f} {top + 30 * s:.0f} {wx + 14 * s:.0f} {top + 44 * s:.0f} L{wx + 14 * s:.0f} {top + 70 * s:.0f} Z" fill="#4a3526"/>')
        if r() > 0.55:  # a striped market awning over the door
            out.append(f'<path d="M{x - 60 * s:.0f} {y - 92 * s:.0f} L{x + 60 * s:.0f} {y - 92 * s:.0f} L{x + 70 * s:.0f} {y - 62 * s:.0f} L{x - 70 * s:.0f} {y - 62 * s:.0f} Z" fill="#c0503a"/>'
                       + "".join(f'<path d="M{x + k * s:.0f} {y - 92 * s:.0f} L{x + k * 1.16 * s:.0f} {y - 62 * s:.0f}" stroke="#f4e6c8" stroke-width="{9 * s:.0f}"/>' for k in (-40, 0, 40)))
        elif r() > 0.5:  # an outside stair to the roof
            out.append(f'<path d="M{x + w / 2:.0f} {y} L{x + w / 2 + 50 * s:.0f} {y} L{x + w / 2:.0f} {top + 20 * s:.0f} Z" fill="{darken(wall, 0.1)}"/>')
    return f'<g stroke="{INK}" stroke-width="3" stroke-linejoin="round">{"".join(out)}</g>'


def scrub(n, y0, y1, seed, col):  # low dry bushes scattered on the ground
    r = rng(seed)
    return "".join(f'<path d="M{x:.0f} {y:.0f} q-6 -{k:.0f} 8 -{k * 1.3:.0f} q6 {k * 0.5:.0f} 10 -{k * 0.4:.0f} q10 {k * 0.6:.0f} 14 {k * 1.7:.0f} Z" fill="{col}" stroke="{INK}" stroke-width="2.5"/>'
                   for x, y, k in ((r() * 2400, y0 + r() * (y1 - y0), 12 + 14 * r()) for _ in range(n)))


def pebbles(n, y0, y1, seed, col):
    r = rng(seed)
    return "".join(f'<ellipse cx="{r() * 2400:.0f}" cy="{y0 + r() * (y1 - y0):.0f}" rx="{5 + 9 * r():.0f}" ry="{3 + 4 * r():.0f}" fill="{col}" stroke="{INK}" stroke-width="2"/>' for _ in range(n))


def road(y0, y1, fill, rut):  # a beaten road across the ground, wheel ruts and edges
    return (f'<path d="M0 {y0} Q1200 {y0 - 14} 2400 {y0} L2400 {y1} Q1200 {y1 + 10} 0 {y1} Z" fill="{fill}" stroke="{INK}" stroke-width="3"/>'
            + "".join(f'<path d="M0 {y} Q1200 {y - 8} 2400 {y}" fill="none" stroke="{rut}" stroke-width="4" stroke-dasharray="90 40"/>' for y in (y0 + (y1 - y0) // 3, y0 + 2 * (y1 - y0) // 3)))


def palms(spots):
    return "".join(f'<g class="sway" data-p="{x} {y}"><g transform="translate({x} {y}) scale({s})">{PROPS["palm"][1]}</g></g>' for x, y, s in spots)


def olives(spots):
    return "".join(f'<g class="sway" data-p="{x} {y}"><g transform="translate({x} {y}) scale({s / 1.6:.3f})">{PROPS["tree"][1]}</g></g>' for x, y, s in spots)


def flowers(n, y0, y1, seed, cols=("#f2a6c0", "#f4c542", "#fbf7ee", "#c98ad8")):
    r = rng(seed)
    return "".join(f'<circle cx="{r() * 2400:.0f}" cy="{y0 + r() * (y1 - y0):.0f}" r="{4 + 3 * r():.0f}" fill="{cols[int(r() * len(cols))]}" stroke="{INK}" stroke-width="1.5"/>' for _ in range(n))


LANDS["desert"] = (  # the Judean wilderness: far purple ranges, a hill town, an oasis, a rocky road down to Jericho
    ridge(560, 140, 5, 40, "#d8b9a8") + ridge(640, 90, 6, 41, "#e2c39c") + far_town(1750, 640, 0.9, "#d9bc94", "#a88a64")
    + "".join(f'<g opacity="0.8">{cypress(x, 660, h, "#b9a57c")}</g>' for x, h in ((560, 90), (590, 70), (1380, 80))),
    ridge(780, 70, 4, 42, "#e6bd84", True) + crag(260, 800, 520, 330, "#d9a86c", "#b98a52") + crag(2180, 800, 380, 220, "#d4a066", "#b0844e")
    + palms([(1180, 790, 1.5), (1270, 800, 1.9), (1360, 785, 1.3)]) + scatter("rock", [760, 1620], 805, 0.8) + scatter("well", [1470], 812, 0.9)
    + stone_wall(600, 1000, 830, 34, "#cdb48c", "#a8916a") + scrub(14, 790, 830, 43, "#a8a060"),
    ridge(860, 18, 6, 11, "#e3c08a", True) + road(905, 985, "#ecd3a4", "#c9a874") + pebbles(70, 870, 1070, 44, "#c9a476")
    + scrub(10, 880, 1060, 45, "#9a9a58") + scatter("thorns", [420, 1880], 1010, 1.0),
)

LANDS["hills"] = (  # Galilee: blue far hills with a white village and cypresses, olive groves on terraces, a shepherd's path
    ridge(580, 120, 6, 46, "#a9c4c8") + ridge(660, 80, 7, 47, "#9cc0a0") + far_town(620, 670, 0.7, "#e8e2d0", "#8a9a90")
    + "".join(cypress(x, 690, h, "#6f9670") for x, h in ((1500, 110), (1530, 90), (1560, 120), (2060, 100))),
    ridge(790, 80, 5, 2, "#86b56c", True) + olives([(380, 805, 0.75), (820, 790, 0.6), (1650, 800, 0.8), (2150, 795, 0.65)])
    + stone_wall(0, 700, 815, 30, "#c9c0a8", "#a39a80") + stone_wall(1250, 2400, 820, 30, "#c9c0a8", "#a39a80")
    + scatter("fold", [1150], 812, 0.8) + scatter("bush", [1000, 1900], 815, 0.7) + flowers(30, 790, 830, 48),
    ridge(860, 20, 8, 3, "#6f9e57", True) + road(930, 990, "#c9b88e", "#a8976c") + tufts(880, 1060, 70, 4, "#4f7a3c") + flowers(40, 870, 1070, 49)
    + scatter("stones", [300, 2000], 1030, 1.0),
)

LANDS["field"] = (  # a farm at harvest: far hills and a farmstead under trees, wheat in rows, stooks, a fence
    ridge(620, 80, 6, 50, "#b9cfa6") + ridge(690, 50, 6, 51, "#a9c48e") + far_town(1900, 700, 0.5, "#e6dcc6", "#8a8070")
    + "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#8fb07a"/>' for x, y, r in ((520, 670, 50), (590, 680, 40), (1720, 680, 44), (2120, 690, 36))),
    ridge(800, 30, 6, 6, "#e8c85a", True) + "".join(f'<path d="M0 {y} Q1200 {y - 10} 2400 {y}" fill="none" stroke="#c9a640" stroke-width="3"/>' for y in range(770, 850, 14))
    + "".join(f'<path d="M{x - 40} 830 L{x} 742 L{x + 40} 830 Z" fill="#e8c85a" stroke="{INK}" stroke-width="3"/><path d="M{x - 30} 800 L{x + 30} 800" stroke="#b08d3a" stroke-width="5"/>' for x in (340, 520, 1500, 1660, 2200))
    + "".join(f'<path d="M{x} 840 L{x} 790" stroke="{P["wood_dark"]}" stroke-width="8"/>' for x in range(760, 1340, 96)) + '<path d="M760 800 L1316 800 M760 822 L1316 822" stroke="#9a6a3c" stroke-width="6"/>'
    + scatter("tree", [1000], 790, 0.45) + scatter("hut", [2000], 800, 0.8),
    ridge(860, 16, 8, 7, "#c9a95a", True) + tufts(880, 1060, 90, 8, "#a8862e") + "".join(f'<path d="M{x} 1080 l-8 -70 M{x + 10} 1080 l4 -80 M{x + 20} 1080 l12 -66" stroke="#b08d3a" stroke-width="4"/>' for x in range(20, 2400, 140)),
)

LANDS["zen"] = (  # a mountain temple's open pavilion: far misty peaks and a pagoda, posts and eaves, paper screens, a round window
    ridge(520, 200, 4, 52, "#c8d0d6") + ridge(600, 140, 5, 23, "#b8c4cc") + ridge(690, 90, 6, 24, "#a8b6c0")
    + f'<g transform="translate(1660 620) scale(0.55)" opacity="0.7">{PROPS["pagoda"][1]}</g>'
    + "".join(f'<path d="M{x} 700 L{x - 34} 700 L{x} 600 L{x + 34} 700 Z M{x} 640 L{x - 26} 640 L{x} 570 L{x + 26} 640 Z" fill="#8a9a92"/>' for x in (420, 470, 2050)),
    f'<g stroke="{INK}" stroke-width="{BG_SW}" stroke-linejoin="round">'
    + '<path d="M-40 250 L2440 250 L2440 330 L-40 330 Z" fill="#3e3026"/><path d="M-60 330 L2460 330 L2400 362 L0 362 Z" fill="#5a4a3a"/>'
    + "".join(f'<path d="M{x - 18} 860 L{x - 18} 362 L{x + 18} 362 L{x + 18} 860 Z" fill="#6e5a44"/>' for x in (120, 780, 1620, 2280))
    + "".join(f'<path d="M{x0} 860 L{x0} 380 L{x1} 380 L{x1} 860 Z" fill="#eee6d2"/>' + "".join(f'<path d="M{x} 380 L{x} 860" stroke-width="3"/>' for x in range(x0 + 66, x1, 66))
              + "".join(f'<path d="M{x0} {y} L{x1} {y}" stroke-width="3"/>' for y in range(440, 860, 70)) for x0, x1 in ((138, 762),))
    + '<path d="M1638 860 L1638 380 L2262 380 L2262 860 Z M1950 470 A170 170 0 1 0 1950 810 A170 170 0 1 0 1950 470 Z" fill="#d9ccb2" fill-rule="evenodd"/>'
    + '<circle cx="1950" cy="640" r="170" fill="none" stroke-width="10"/>'
    + '<path d="M798 760 L1602 760 M798 790 L1602 790" stroke-width="6"/>' + "".join(f'<path d="M{x} 760 L{x} 860" stroke-width="5"/>' for x in range(860, 1600, 110))
    + '<path d="M1200 362 L1200 420" stroke-width="3"/><path d="M1170 420 L1230 420 L1222 500 L1178 500 Z" fill="#f4e6c8"/><path d="M1180 450 L1220 450" stroke="#c0392b" stroke-width="4"/>'
    + '<path d="M400 420 L500 420 L500 640 L400 640 Z" fill="#f6f0e2"/><path d="M450 460 Q420 520 456 560 Q480 590 440 620" fill="none" stroke-width="5"/><path d="M394 414 L506 414 M394 646 L506 646" stroke-width="6"/>'
    + '</g>' + bamboo([40, 2360], 860),
    f'<path d="M0 840 L2400 840 L2400 1080 L0 1080 Z" fill="#cdb28a" stroke="{INK}" stroke-width="{BG_SW}"/>'
    + "".join(f'<path d="M0 {y} L2400 {y}" stroke="#a88c64" stroke-width="3"/>' for y in range(880, 1080, 44))
    + "".join(f'<path d="M{x + 120 * (k % 3)} {880 + 44 * k} l0 44" stroke="#a88c64" stroke-width="3"/>' for k in range(5) for x in range(60, 2400, 420))
    + f'<path d="M0 840 L2400 840 L2400 856 L0 856 Z" fill="#8a6e4c" stroke="{INK}" stroke-width="3"/>',
)

LANDS["town"] = (  # a Near-Eastern market town: far domes and a tower, flat-roofed houses with awnings and stairs, a paved street
    ridge(640, 60, 8, 28, "#cbb79a") + "".join(f'<path d="M{x - r} 700 A{r} {r} 0 0 1 {x + r} 700 Z" fill="#d6c4a6"/>' for x, r in ((500, 60), (1400, 80), (2000, 50)))
    + flat_houses(range(40, 2480, 170), 720, 53, 0.55, ("#d9c8a8", "#cfbd9c", "#e0d0b2")).replace(f'stroke="{INK}"', 'stroke="none"')
    + '<rect x="1120" y="440" width="70" height="280" fill="#cbb79a"/><path d="M1110 440 L1200 440 L1155 400 Z" fill="#cbb79a"/>',
    flat_houses(range(80, 2480, 260), 850, 54) + palms([(700, 850, 1.6), (1860, 850, 1.4)]) + scatter("jar", [420, 1290, 2140], 850, 0.9) + scatter("basket", [470, 1340], 850, 0.8),
    f'<path d="M0 850 L2400 850 L2400 1080 L0 1080 Z" fill="#b8a688" stroke="{INK}" stroke-width="{BG_SW}"/>'
    + "".join(f'<path d="M{x + (y // 40 % 2) * 50} {y} l90 0" stroke="#988868" stroke-width="3"/>' for y in range(880, 1080, 40) for x in range(0, 2400, 100))
    + pebbles(30, 880, 1060, 55, "#a89878"),
)


def sails(spots, col="#f4ecd8"):  # far fishing boats under a sail
    return "".join(f'<g class="bob"><path d="M{x - 30 * s:.0f} {y} L{x + 30 * s:.0f} {y} L{x + 22 * s:.0f} {y + 12 * s:.0f} L{x - 22 * s:.0f} {y + 12 * s:.0f} Z" fill="#7a5a3a"/>'
                   f'<path d="M{x:.0f} {y} L{x:.0f} {y - 70 * s:.0f} L{x + 34 * s:.0f} {y - 8 * s:.0f} Z" fill="{col}"/></g>' for x, y, s in spots)


def reeds(xs, y, col="#5e8a3a"):
    return "".join(f'<g class="sway" data-p="{x} {y}"><path d="M{x} {y} q-6 -60 -2 -110 M{x + 10} {y} q4 -50 14 -96 M{x + 20} {y} q-2 -40 -12 -80" fill="none" stroke="{col}" stroke-width="5"/>'
                   f'<path d="M{x - 6} {y - 104} l0 -24 M{x + 20} {y - 90} l2 -22" stroke="#7a5a32" stroke-width="9" stroke-linecap="round"/></g>' for x in xs)


LANDS["city"] = (  # Jerusalem: the temple mount and its walls above tiers of houses, a city gate onto a paved square
    ridge(660, 60, 8, 12, "#d6c3a0") + flat_houses(range(30, 2480, 140), 700, 56, 0.5, ("#e6d8bc", "#dccdaf")).replace(f'stroke="{INK}"', 'stroke="none"')
    + '<path d="M1300 600 L1300 470 L1780 470 L1780 600 Z" fill="#e8dcc0"/><path d="M1280 470 L1800 470 L1780 440 L1300 440 Z" fill="#d4c4a0"/>'
    + "".join(f'<rect x="{x}" y="490" width="22" height="90" fill="#cbb994"/>' for x in range(1330, 1760, 60)) + '<path d="M1500 440 L1500 380 L1580 380 L1580 440 Z" fill="#f0c860"/>',
    f'<g stroke="{INK}" stroke-width="{BG_SW}" stroke-linejoin="round"><path d="M-20 860 L-20 640 L2420 640 L2420 860 Z" fill="#d9c49a"/>'
    + "".join(f'<path d="M{x} 640 L{x} 610 L{x + 50} 610 L{x + 50} 640" fill="#d9c49a"/>' for x in range(0, 2400, 100))
    + "".join(f'<path d="M0 {y} L2400 {y}" stroke="#b9a47a" stroke-width="3"/>' for y in (700, 760, 820))
    + '<path d="M1000 860 L1000 600 L1400 600 L1400 860 Z" fill="#cdb68a"/><path d="M1110 860 L1110 720 Q1200 620 1290 720 L1290 860 Z" fill="#4a3526"/>'
    + '<path d="M980 600 L1420 600 L1420 560 L980 560 Z" fill="#bfa77a"/>' + "".join(f'<path d="M{x} 560 L{x} 530 L{x + 40} 530 L{x + 40} 560" fill="#bfa77a"/>' for x in range(990, 1400, 80)) + '</g>'
    + flat_houses((180, 460, 1650, 1950, 2250), 860, 57, 0.8) + palms([(820, 860, 1.5)]) + scatter("jar", [700, 1540], 860, 0.9),
    f'<path d="M0 850 L2400 850 L2400 1080 L0 1080 Z" fill="#c9b48e" stroke="{INK}" stroke-width="{BG_SW}"/>'
    + "".join(f'<path d="M{x + (y // 40 % 2) * 60} {y} l110 0" stroke="#a8946e" stroke-width="3"/>' for y in range(880, 1080, 40) for x in range(0, 2400, 120)) + pebbles(24, 880, 1060, 58, "#b09c78"),
)

LANDS["sea"] = (  # the Sea of Galilee: far hills and a lakeside town, fishing boats under sail, a rocky shore, gulls
    f'<path d="M0 700 L2400 700 L2400 1080 L0 1080 Z" fill="#7ab8de"/>' + ridge(705, 80, 5, 17, "#9db8a8", bottom=706) + far_town(1800, 704, 0.55, "#e8e2d0", "#7a8a88").replace("fill", "fill-opacity=\"0.9\" fill", 1)
    + sails([(400, 730, 0.7), (1200, 724, 0.55), (2150, 734, 0.6)]) + scatter("birds", [700, 1500], 520, 1.2),
    f'<path d="M0 760 L2400 760 L2400 1080 L0 1080 Z" fill="{PAL["water"]}"/>' + '<g class="ripple">' + "".join(f'<path d="M{x} {y} q30 -14 60 0" fill="none" stroke="#d6ecf8" stroke-width="4"/>' for x, y in ((r * 211 % 2400, 780 + r * 29 % 70) for r in range(1, 40))) + '</g>'
    + crag(150, 860, 420, 160, "#a89a86", "#86796a") + sails([(1650, 800, 1.2)]),
    f'<path d="M0 840 L2400 840 L2400 1080 L0 1080 Z" fill="{PAL["water_dark"]}" stroke="{INK}" stroke-width="{BG_SW}"/>' + '<g class="ripple">' + "".join(f'<path d="M{x} {y} q40 -18 80 0" fill="none" stroke="#e8f6fc" stroke-width="5"/>' for x, y in ((r * 157 % 2400, 880 + r * 41 % 180) for r in range(1, 46))) + '</g>',
)

LANDS["river"] = (  # a river valley: far hills and trees, a footbridge, reeds and willows on the banks, stepping stones
    ridge(640, 100, 6, 14, "#a8c9a0") + ridge(700, 60, 7, 59, "#98bc8e") + "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#86ad78"/>' for x, y, r in ((300, 690, 50), (360, 700, 38), (1500, 690, 46), (2200, 700, 54)))
    + far_town(900, 712, 0.4, "#e8e2d0", "#7a8a88"),
    ridge(770, 40, 6, 15, "#86b56c", True) + olives([(240, 780, 0.7), (2050, 775, 0.8)]) + f'<path d="M0 790 Q600 770 1200 795 T2400 785 L2400 850 L0 850 Z" fill="{PAL["water"]}" stroke="{INK}" stroke-width="{BG_SW}"/>'
    + '<g class="ripple">' + "".join(f'<path d="M{x} 815 q24 -8 48 0" fill="none" stroke="#cfe8f6" stroke-width="3"/>' for x in range(60, 2400, 150)) + '</g>' + (f'<g stroke="{INK}" stroke-width="3" stroke-linejoin="round"><path d="M1020 806 Q1250 770 1480 806 L1480 820 Q1250 784 1020 820 Z" fill="{P["wood"]}"/>'
       + "".join(f'<path d="M{x} {808 - 26 * (1 - ((x - 1250) / 230) ** 2):.0f} l0 -44" stroke="{P["wood_dark"]}" stroke-width="7"/>' for x in range(1040, 1480, 70))
       + f'<path d="M1030 764 Q1250 728 1470 764" fill="none" stroke="{P["wood_dark"]}" stroke-width="6"/></g>') + reeds([620, 680, 1700, 1760, 2300], 820),
    f'<path d="M0 845 Q1200 835 2400 848 L2400 1080 L0 1080 Z" fill="#7aa85c" stroke="{INK}" stroke-width="{BG_SW}"/>' + reeds([60, 900, 1500, 2350], 880) + tufts(900, 1060, 60, 16, "#4f7a3c") + flowers(24, 880, 1070, 60)
    + scatter("stones", [500, 1900], 1000, 1.0),
)


def pines(spots, col="#4f7a4a", trunk="#6e4a28"):  # layered conifers, each swaying a little
    return "".join(f'<g class="sway" data-p="{x} {y}"><g transform="translate({x} {y}) scale({s})" stroke="{INK}" stroke-width="3" stroke-linejoin="round">'
                   f'<path d="M-9 0 L-9 -60 L9 -60 L9 0 Z" fill="{trunk}"/><path d="M0 -300 L70 -150 L30 -160 L90 -60 L-90 -60 L-30 -160 L-70 -150 Z" fill="{col}"/></g></g>' for x, y, s in spots)


def stone_lantern(x, y, s=1.0):
    return (f'<g transform="translate({x} {y}) scale({s})" stroke="{INK}" stroke-width="3" stroke-linejoin="round"><path d="M-30 0 L-22 -20 L22 -20 L30 0 Z M-8 -20 L-8 -70 L8 -70 L8 -20 Z" fill="#b9ad99"/>'
            '<path d="M-26 -70 L26 -70 L26 -110 L-26 -110 Z" fill="#c9bfae"/><path d="M-12 -80 L12 -80 L12 -100 L-12 -100 Z" fill="#f4d68a"/><path d="M-46 -110 L46 -110 L0 -146 Z" fill="#9c9282"/></g>')


LANDS["mountain"] = (  # high country: snowy peaks behind peaks, a pine forest climbing the slope, a path of switchbacks, boulders
    f'<path d="M0 760 L300 420 L520 600 L900 300 L1250 620 L1600 380 L2000 640 L2400 460 L2400 1080 L0 1080 Z" fill="#9aa8c0"/>'
    '<path d="M900 300 L980 380 L940 370 L900 400 L860 370 L820 380 Z M1600 380 L1670 450 L1600 440 L1530 450 Z M300 420 L350 480 L300 470 L260 485 Z" fill="#fbf7ee"/>'
    + ridge(700, 90, 6, 61, "#8a9cb0") + "".join(f'<path d="M{x} 720 L{x - 22} 720 L{x} 650 L{x + 22} 720 Z" fill="#6f8296"/>' for x in range(80, 2400, 75)),
    ridge(800, 110, 5, 18, "#a8977a", True) + pines([(150, 790, 0.9), (290, 770, 0.7), (1850, 780, 0.8), (2000, 800, 1.0), (2150, 770, 0.7)])
    + crag(1100, 800, 600, 260, "#9a8a70", "#7a6c56") + '<path d="M600 800 Q800 760 760 720 Q700 690 900 660" fill="none" stroke="#c9b894" stroke-width="10" stroke-linecap="round"/>',
    ridge(860, 24, 7, 19, "#8c7d66", True) + scatter("rock", [220, 2150], 905, 0.9) + scatter("stones", [700, 1100, 1700], 930, 0.9) + pebbles(40, 880, 1070, 62, "#7a6c58")
    + tufts(890, 1060, 40, 63, "#5e6a3a"),
)

LANDS["garden"] = (  # a walled garden: far trees over a wall, an arbour of vines, flower beds, a pool and a lantern
    ridge(640, 70, 10, 20, "#6f9a66") + "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#5e8a58"/>' for x, y, r in ((300, 620, 80), (420, 640, 60), (1300, 610, 90), (1430, 630, 70), (2100, 620, 80))),
    f'<path d="M-20 800 L-20 690 L2420 690 L2420 800 Z" fill="#d9ccb0" stroke="{INK}" stroke-width="{BG_SW}"/><path d="M-20 690 L2420 690 L2420 672 L-20 672 Z" fill="#b9a888" stroke="{INK}" stroke-width="{BG_SW}"/>'
    + olives([(300, 830, 0.9), (1800, 830, 0.95)]) + f'<g stroke="{INK}" stroke-width="4"><path d="M900 830 L900 600 M1300 830 L1300 600" stroke="{P["wood_dark"]}" stroke-width="12"/><path d="M880 600 Q1100 540 1320 600" fill="none" stroke="{P["wood_dark"]}" stroke-width="12"/></g>'
    + '<g class="sway" data-p="1100 600">' + "".join(f'<circle cx="{x}" cy="{590 - 30 * (1 - ((x - 1100) / 220) ** 2) + (x % 3) * 8:.0f}" r="{22 + x % 9}" fill="{P["leaf"]}" stroke="{INK}" stroke-width="2.5"/>' for x in range(890, 1320, 34)) + "</g>"
    + "".join(f'<circle cx="{x}" cy="{y}" r="7" fill="#6a3a8a" stroke="{INK}" stroke-width="2"/>' for x, y in ((960, 620), (1040, 630), (1180, 625), (1240, 615))) + stone_lantern(1550, 830, 1.0),
    ridge(860, 12, 8, 22, "#7fb069", True) + f'<ellipse cx="600" cy="960" rx="230" ry="44" fill="{PAL["water"]}" stroke="{INK}" stroke-width="{BG_SW}"/>' + '<g class="ripple"><path d="M480 960 q30 -8 60 0 M620 950 q30 -8 60 0" fill="none" stroke="#cfe8f6" stroke-width="3"/></g>'
    + "".join(f'<circle cx="{r * 197 % 2400}" cy="{880 + r * 53 % 180}" r="7" fill="{c}" stroke="{INK}" stroke-width="2"/>' for r, c in zip(range(1, 60), ["#f2a6c0", "#f4c542", "#fbf7ee", "#e06a5a"] * 15)),
)

LANDS["forest"] = (  # deep woods: far tree lines in blue haze, big trunks and pines, ferns and a fallen log, light through the trees
    ridge(680, 70, 12, 25, "#5e8a66") + pines([(x, 720, 0.6 + (x % 5) * 0.05) for x in range(40, 2400, 120)], "#6f9a76", "#5a6a50").replace('class="sway"', 'class="still"'),
    pines([(120, 850, 1.3), (520, 840, 1.0), (980, 860, 1.4), (1500, 845, 1.1), (1950, 855, 1.35), (2300, 840, 0.95)], "#3f7a3a")
    + "".join(f'<path d="M{x - 26} 860 L{x - 20} 360 L{x + 20} 360 L{x + 26} 860 Z" fill="#7a5a3a" stroke="{INK}" stroke-width="{BG_SW}"/>' for x in (720, 1740))
    + "".join(f'<g class="sway" data-p="{x} 860">' + "".join(f'<circle cx="{x + dx}" cy="{cy}" r="{r}" fill="#4f8a44" stroke="{INK}" stroke-width="3"/>' for dx, cy, r in ((-110, 380, 100), (110, 370, 110), (0, 300, 130), (0, 420, 90))) + "</g>" for x in (720, 1740)),
    ridge(860, 14, 8, 26, "#5e7a3e", True) + f'<path d="M1100 930 L1460 900 L1468 930 L1108 958 Z" fill="#8a6a44" stroke="{INK}" stroke-width="3"/><ellipse cx="1104" cy="944" rx="10" ry="15" fill="#c9a87a" stroke="{INK}" stroke-width="3"/>'
    + "".join(f'<path d="M{x} 1000 q-30 -40 -60 -40 M{x} 1000 q0 -50 10 -70 M{x} 1000 q30 -40 64 -36" fill="none" stroke="#4f8a3a" stroke-width="6"/>' for x in (200, 860, 1900, 2250))
    + tufts(880, 1060, 70, 27, "#3f5a2a") + flowers(16, 900, 1060, 64, ("#fbf7ee", "#f4c542")),
)


LANDS["cave"] = (  # a cave: layered rock, a mouth open to the sky, firelight on the walls, stalactites and ledges
    f'<path d="M-20 -20 L2420 -20 L2420 870 L-20 870 Z M1820 870 L1840 560 Q1900 330 2060 300 Q2240 330 2290 560 L2300 870 Z" fill="#4a4036" fill-rule="evenodd"/>'
    + "".join(f'<path d="M0 {y} Q600 {y - 30} 1200 {y + 10} T{1800} {y}" fill="none" stroke="#5c5044" stroke-width="8"/>' for y in (200, 330, 470, 610))
    + '<ellipse cx="900" cy="700" rx="700" ry="360" fill="#e8823a" opacity="0.16"/><ellipse cx="900" cy="760" rx="380" ry="200" fill="#ffb060" opacity="0.14"/>',
    f'<g stroke="{INK}" stroke-width="{BG_SW}" stroke-linejoin="round">'
    + "".join(f'<path d="M{x} -10 L{x + w * 0.3:.0f} {h * 0.6:.0f} L{x + w / 2:.0f} {h} L{x + w * 0.7:.0f} {h * 0.55:.0f} L{x + w} -10 Z" fill="#5e5246"/>' for x, w, h in ((40, 120, 300), (420, 90, 200), (760, 140, 340), (1240, 100, 240), (1600, 120, 300), (2280, 110, 220)))
    + "".join(f'<path d="M{x} 870 L{x + w * 0.25:.0f} {870 - h * 0.6:.0f} L{x + w / 2:.0f} {870 - h} L{x + w * 0.75:.0f} {870 - h * 0.5:.0f} L{x + w} 870 Z" fill="#665848"/>' for x, w, h in ((200, 160, 260), (1450, 140, 200), (2100, 120, 170)))
    + '<path d="M-20 600 L420 600 L460 640 L-20 640 Z M1560 560 L1800 560 L1780 600 L1600 600 Z" fill="#776a5a"/></g>'
    + scatter("basket", [560], 864, 1.0) + scatter("jar", [340, 1700], 600, 0.8),
    f'<path d="M0 850 Q1200 830 2400 850 L2400 1080 L0 1080 Z" fill="#5a4e42" stroke="{INK}" stroke-width="{BG_SW}"/>'
    + "".join(f'<path d="M{x} {y} q50 -14 100 0" fill="none" stroke="#463c32" stroke-width="4"/>' for x, y in ((r * 233 % 2400, 900 + r * 47 % 160) for r in range(1, 30)))
    + pebbles(50, 880, 1070, 65, "#7a6c5a") + scatter("stones", [300, 1300, 2000], 960, 0.9),
)

_LAB_BENCH = (  # the lab's lower wall: shelves of bottles, a long bench of flasks and books, a cabinet
    f'<g stroke="{INK}" stroke-width="4" stroke-linejoin="round">'
    + '<path d="M680 540 L1560 540 L1560 556 L680 556 Z" fill="#8a6a44"/>'
    + "".join(f'<path d="M{x} 540 L{x} {540 - h} L{x + 26} {540 - h} L{x + 26} 540 Z" fill="{c}"/>' for x, h, c in ((700, 60, "#c0503a"), (740, 80, "#4f7fc0"), (790, 50, "#e8c85a"), (1000, 70, "#6aa84f"), (1040, 56, "#8a77b8"), (1300, 74, "#c0503a"), (1350, 60, "#e6e0d0"), (1500, 66, "#4f7fc0")))
    + '<path d="M640 700 L1580 700 L1580 724 L640 724 Z" fill="#6e5a46"/><path d="M670 724 L670 850 M1550 724 L1550 850 M1100 724 L1100 850" stroke-width="10"/>'
    + "".join(f'<path d="M{x - 12} 700 L{x - 12} 650 L{x - 32} 700 Z M{x + 12} 700 L{x + 12} 650 L{x + 32} 700 Z" fill="#cfe8f6" opacity="0.9"/><path d="M{x - 30} 700 L{x - 22} 680 L{x + 22} 680 L{x + 30} 700 Z" fill="{c}"/><path d="M{x - 12} 650 L{x + 12} 650" stroke-width="4"/>'
              for x, c in ((760, "#7dff9a"), (900, "#ff8a5a"), (1380, "#7fd8ff")))
    + '<path d="M1020 700 L1020 690 L1160 690 L1160 700 Z M1030 690 L1030 676 L1150 676 L1150 690 Z" fill="#c9a640"/><path d="M1220 700 L1240 640 L1260 640 L1270 620" fill="none" stroke-width="6"/><circle cx="1240" cy="700" r="8" fill="#5a6470"/>'
    + '<path d="M2240 860 L2240 560 L2380 560 L2380 860 Z" fill="#8a96a2"/><path d="M2240 660 L2380 660 M2240 760 L2380 760" stroke-width="3"/><circle cx="2360" cy="610" r="6" fill="#ffd060"/></g>'
)
_lab = list(LANDS["lab"])
_lab[1] = _lab[1] + _LAB_BENCH
LANDS["lab"] = tuple(_lab)


def eastern_houses(xs, y, seed, s=1.0):  # an East Asian street: plaster and timber, curved tile roofs with lifted eaves, lanterns
    r, out = rng(seed), []
    for x in xs:
        w, h = (180 + 100 * r()) * s, (130 + 90 * r()) * s
        top, e = y - h, 40 * s
        out.append(f'<path d="M{x - w / 2:.0f} {y} L{x - w / 2:.0f} {top:.0f} L{x + w / 2:.0f} {top:.0f} L{x + w / 2:.0f} {y} Z" fill="#efe8d8"/>'
                   f'<path d="M{x - w / 2:.0f} {y} L{x - w / 2:.0f} {y - 26 * s:.0f} L{x + w / 2:.0f} {y - 26 * s:.0f} L{x + w / 2:.0f} {y} Z" fill="#8a7a6a"/>'
                   + "".join(f'<path d="M{px:.0f} {y - 26 * s:.0f} L{px:.0f} {top:.0f}" stroke="#5a3e2c" stroke-width="{8 * s:.0f}"/>' for px in (x - w / 2 + 5, x, x + w / 2 - 5))
                   + f'<path d="M{x - w / 2 - e:.0f} {top + 6 * s:.0f} Q{x - w / 2:.0f} {top - 8 * s:.0f} {x - w / 2 + 16 * s:.0f} {top - 56 * s:.0f} L{x + w / 2 - 16 * s:.0f} {top - 56 * s:.0f} Q{x + w / 2:.0f} {top - 8 * s:.0f} {x + w / 2 + e:.0f} {top + 6 * s:.0f} Z" fill="#4e5560"/>'
                   + "".join(f'<path d="M{tx:.0f} {top - 50 * s:.0f} l0 {44 * s:.0f}" stroke="#383d46" stroke-width="3"/>' for tx in [x - w / 2 + 20 * s + k * 22 * s for k in range(int((w - 40 * s) / (22 * s)) + 1)])
                   + f'<path d="M{x - w / 2 + 10 * s:.0f} {top - 58 * s:.0f} L{x + w / 2 - 10 * s:.0f} {top - 58 * s:.0f}" stroke="{INK}" stroke-width="{10 * s:.0f}"/>'
                   f'<path d="M{x - 20 * s:.0f} {y} L{x - 20 * s:.0f} {y - 74 * s:.0f} L{x + 20 * s:.0f} {y - 74 * s:.0f} L{x + 20 * s:.0f} {y} Z" fill="#9c3a2e"/>')
        wx = x + (w / 4 if r() > 0.5 else -w / 4)
        if r() > 0.5:
            out.append(f'<circle cx="{wx:.0f}" cy="{top + h * 0.4:.0f}" r="{24 * s:.0f}" fill="#c9b894"/><path d="M{wx - 24 * s:.0f} {top + h * 0.4:.0f} L{wx + 24 * s:.0f} {top + h * 0.4:.0f} M{wx:.0f} {top + h * 0.4 - 24 * s:.0f} L{wx:.0f} {top + h * 0.4 + 24 * s:.0f}" stroke-width="3"/>')
        else:
            out.append(f'<path d="M{wx - 26 * s:.0f} {top + h * 0.25:.0f} l{52 * s:.0f} 0 l0 {44 * s:.0f} l-{52 * s:.0f} 0 Z" fill="#c9b894"/>'
                       + "".join(f'<path d="M{wx - 26 * s + k * 13 * s:.0f} {top + h * 0.25:.0f} l0 {44 * s:.0f}" stroke-width="2"/>' for k in (1, 2, 3)))
        if r() > 0.45:  # a red lantern under the eave
            lx = x + (-w / 2 + 30 * s if r() > 0.5 else w / 2 - 30 * s)
            out.append(f'<g class="sway" data-p="{lx:.0f} {top:.0f}"><path d="M{lx:.0f} {top:.0f} l0 {16 * s:.0f}" stroke-width="2"/><ellipse cx="{lx:.0f}" cy="{top + 36 * s:.0f}" rx="{16 * s:.0f}" ry="{20 * s:.0f}" fill="#d0402e"/>'
                       f'<path d="M{lx - 8 * s:.0f} {top + 56 * s:.0f} L{lx + 8 * s:.0f} {top + 56 * s:.0f}" stroke="{P["gold"]}" stroke-width="4"/></g>')
    return f'<g stroke="{INK}" stroke-width="3" stroke-linejoin="round">{"".join(out)}</g>'


_ZEN_FAR = (ridge(560, 160, 4, 66, "#c4ccd2") + ridge(650, 100, 6, 67, "#b0bcc4")
            + f'<g transform="translate(1900 700) scale(0.5)" opacity="0.6">{PROPS["pagoda"][1]}</g>' + "".join(f'<path d="M{x} 700 L{x - 30} 700 L{x} 620 L{x + 30} 700 Z" fill="#8a9a92"/>' for x in (300, 340, 1300)))

LANDS["town_zen"] = (_ZEN_FAR + eastern_houses(range(60, 2480, 210), 720, 68, 0.5).replace(f'stroke="{INK}"', 'stroke="none"'),
                     eastern_houses(range(100, 2480, 300), 850, 69) + pines([(560, 850, 0.8), (1820, 850, 0.9)]) + scatter("basket", [380, 1400], 850, 0.9) + scatter("jar", [1100, 2050], 850, 0.9),
                     f'<path d="M0 850 L2400 850 L2400 1080 L0 1080 Z" fill="#b4aa98" stroke="{INK}" stroke-width="{BG_SW}"/>'
                     + "".join(f'<path d="M{x + (y // 40 % 2) * 60} {y} l110 0" stroke="#968c7a" stroke-width="3"/>' for y in range(880, 1080, 40) for x in range(0, 2400, 120)) + pebbles(24, 880, 1060, 70, "#9c927e"))

LANDS["city_zen"] = (_ZEN_FAR + '<path d="M900 560 Q1000 520 1020 480 L1380 480 Q1400 520 1500 560 Z M980 560 L980 690 L1420 690 L1420 560 Z" fill="#a8b0b6"/>'
                     + eastern_houses(range(40, 2480, 170), 720, 71, 0.45).replace(f'stroke="{INK}"', 'stroke="none"'),
                     f'<g stroke="{INK}" stroke-width="{BG_SW}" stroke-linejoin="round"><path d="M-20 860 L-20 620 L2420 620 L2420 860 Z" fill="#b8a890"/>'
                     + "".join(f'<path d="M0 {y} L2400 {y}" stroke="#968a72" stroke-width="3"/>' for y in (680, 740, 800))
                     + '<path d="M900 860 L900 560 L1500 560 L1500 860 Z" fill="#9c3a2e"/><path d="M1080 860 L1080 700 Q1200 620 1320 700 L1320 860 Z" fill="#3a2a20"/>'
                     + '<path d="M820 570 Q900 560 920 500 L1480 500 Q1500 560 1580 570 Z" fill="#4e5560"/><path d="M930 496 L1470 496" stroke-width="10"/></g>'
                     + eastern_houses((200, 520, 1800, 2150), 860, 72, 0.85),
                     LANDS["town_zen"][2])

LANDS["palace_zen"] = (  # an emperor's hall: gold-tiled roof, red lacquer columns, lattice screens, a gold screen behind the dais
    _ZEN_FAR,
    f'<g stroke="{INK}" stroke-width="{BG_SW}" stroke-linejoin="round"><path d="M-20 860 L-20 380 L2420 380 L2420 860 Z" fill="#e8dcc4"/>'
    + '<path d="M-80 380 Q100 360 200 250 L2200 250 Q2300 360 2480 380 Z" fill="#d9a83a"/>' + "".join(f'<path d="M{x} 262 l0 104" stroke="#b08624" stroke-width="4"/>' for x in range(220, 2200, 40))
    + '<path d="M180 244 L2220 244" stroke-width="14"/><path d="M-40 380 L2440 380 L2440 410 L-40 410 Z" fill="#7a2a22"/>'
    + "".join(f'<path d="M{x0} 860 L{x0} 430 L{x1} 430 L{x1} 860 Z" fill="#c9a060"/>' + "".join(f'<path d="M{x} 430 L{x} 860" stroke="#8a6a30" stroke-width="4"/>' for x in range(x0 + 40, x1, 40))
              + "".join(f'<path d="M{x0} {y} L{x1} {y}" stroke="#8a6a30" stroke-width="4"/>' for y in range(470, 860, 40)) for x0, x1 in ((380, 620), (1780, 2020)))
    + '<path d="M960 800 L960 470 L1440 470 L1440 800 Z" fill="#e8c050"/>' + "".join(f'<path d="M{x} 470 L{x} 800" stroke="#b08624" stroke-width="4"/>' for x in (1080, 1200, 1320))
    + '<path d="M1010 560 Q1060 520 1110 560 T1210 560 T1310 560 T1390 560 M1010 680 Q1060 640 1110 680 T1210 680 T1310 680 T1390 680" fill="none" stroke="#b0402e" stroke-width="6"/>'
    + '<path d="M900 860 L920 800 L1480 800 L1500 860 Z" fill="#9c3a2e"/>'
    + "".join(f'<path d="M{x - 30} 860 L{x - 30} 420 L{x + 30} 420 L{x + 30} 860 Z" fill="#b8382e"/><path d="M{x - 40} 420 L{x + 40} 420 L{x + 40} 440 L{x - 40} 440 Z" fill="{P["gold"]}"/>' for x in (300, 760, 1640, 2100))
    + '</g>' + "".join(f'<g class="sway" data-p="{x} 410"><path d="M{x} 410 l0 30" stroke="{INK}" stroke-width="3"/><ellipse cx="{x}" cy="470" rx="26" ry="32" fill="#d0402e" stroke="{INK}" stroke-width="3"/><path d="M{x - 12} 504 L{x + 12} 504" stroke="{P["gold"]}" stroke-width="5"/></g>' for x in (530, 1870)),
    f'<path d="M0 850 L2400 850 L2400 1080 L0 1080 Z" fill="#a89a84" stroke="{INK}" stroke-width="{BG_SW}"/>'
    + "".join(f'<path d="M0 {y} L2400 {y}" stroke="#8a7e6a" stroke-width="3"/>' for y in range(900, 1080, 50)) + "".join(f'<path d="M{x} 850 l{(x - 1200) * 0.3:.0f} 230" stroke="#8a7e6a" stroke-width="3"/>' for x in range(0, 2400, 200))
    + '<path d="M1000 850 L1400 850 L1520 1080 L880 1080 Z" fill="#9c3a2e" stroke="#2b2118" stroke-width="3"/><path d="M1030 850 L1370 850 L1480 1080 L920 1080 Z" fill="none" stroke="#e8c050" stroke-width="4"/>',
)


LANDS["hall_lore"] = (  # a modern press hall: a blue backdrop of logo panels, flags, a podium on a low stage, spotlights
    f'<rect width="2400" height="860" fill="#2c3a52"/><rect y="0" width="2400" height="120" fill="#1e2838"/>'
    + "".join(f'<path d="M{x} 120 L{x - 60} 0 L{x + 60} 0 Z" fill="#fff6d0" opacity="0.08"/><circle cx="{x}" cy="110" r="16" fill="#fff2b0"/>' for x in range(200, 2400, 400)),
    f'<g stroke="{INK}" stroke-width="{BG_SW}" stroke-linejoin="round"><path d="M300 760 L300 240 L2100 240 L2100 760 Z" fill="#3e5a86"/>'
    + "".join(f'<rect x="{x}" y="{y}" width="160" height="90" rx="10" fill="#4f6fa0" stroke-width="3"/><circle cx="{x + 80}" cy="{y + 45}" r="24" fill="none" stroke="#c9d6ea" stroke-width="5"/>' for x in range(340, 2060, 200) for y in (280, 420, 560))
    + "".join(f'<path d="M{x} 860 L{x} 300" stroke="#8a8a90" stroke-width="8"/><g class="sway" data-p="{x} 310"><path d="M{x} 310 L{x + 110} 320 L{x + 104} 420 L{x} 410 Z" fill="{c}"/><path d="M{x} 345 L{x + 108} 355 M{x} 380 L{x + 106} 390" stroke="#f4f4f4" stroke-width="10"/></g>' for x, c in ((120, "#c0392b"), (2200, "#c0392b")))
    + '<path d="M200 860 L220 800 L2180 800 L2200 860 Z" fill="#46505e"/><path d="M1110 800 L1130 640 L1270 640 L1290 800 Z" fill="#5a4636"/><path d="M1120 640 L1280 640 L1280 620 L1120 620 Z" fill="#7a5e48"/>'
    + '<circle cx="1200" cy="720" r="34" fill="#c9d6ea" stroke-width="3"/><path d="M1180 620 L1170 580 M1220 620 L1230 580" stroke-width="4"/></g>',
    f'<rect y="850" width="2400" height="230" fill="#3a3e48" stroke="{INK}" stroke-width="{BG_SW}"/>'
    + "".join(f'<path d="M{x} 1080 L{x} 1000 Q{x + 40} 980 {x + 80} 1000 L{x + 80} 1080" fill="#2a2e36" stroke="{INK}" stroke-width="3"/>' for x in range(30, 2400, 130)),
)

LANDS["room_lore"] = (  # a modern family home: a big window on the suburb, a sofa, lamp, shelves, framed photos, a TV
    '<path d="M-20 -20 L2420 -20 L2420 870 L-20 870 Z M1500 180 L1500 580 L2060 580 L2060 180 Z" fill="#d9cdb8" fill-rule="evenodd"/><rect y="640" width="2400" height="220" fill="#c9bca4"/><path d="M0 640 L2400 640" stroke="#a89a80" stroke-width="6"/>'
    '<path d="M1500 580 L1500 470 L1600 470 L1600 420 L1700 420 L1700 500 L1800 500 L1800 450 L1900 450 L1900 520 L2060 520 L2060 580 Z" fill="#5a6a80"/>'  # the suburb, under whatever sky the scene has
    + f'<g stroke="{INK}" stroke-width="5" fill="none"><rect x="1500" y="180" width="560" height="400"/><path d="M1780 180 L1780 580 M1500 380 L2060 380" stroke-width="8" stroke="#f4f0e6"/></g>',
    f'<g stroke="{INK}" stroke-width="{BG_SW}" stroke-linejoin="round">'
    + '<path d="M560 850 L560 690 Q560 650 600 650 L1120 650 Q1160 650 1160 690 L1160 850 Z" fill="#5a7a9a"/><path d="M600 760 L1120 760 L1120 850 L600 850 Z" fill="#4a6a8a"/>'
    + '<path d="M520 700 L600 700 L600 850 L520 850 Z M1120 700 L1200 700 L1200 850 L1120 850 Z" fill="#4a6a8a"/><path d="M660 690 L780 690 L780 740 L660 740 Z" fill="#f2c14e"/>'
    + '<path d="M1300 850 L1300 500 M1250 860 L1350 860" stroke-width="6"/><path d="M1250 500 L1350 500 L1320 430 L1280 430 Z" fill="#f4e6c8"/>'
    + '<path d="M120 860 L120 300 L440 300 L440 860 Z" fill="#8a6a4c"/>' + "".join(f'<path d="M120 {y} L440 {y}" stroke-width="5"/>' for y in (420, 540, 660, 780))
    + "".join(f'<rect x="{x}" y="{y - h}" width="22" height="{h}" fill="{c}" stroke-width="2"/>' for y in (420, 540, 660) for x, h, c in ((140, 80, "#c0503a"), (166, 90, "#4f7fc0"), (192, 70, "#e8c85a"), (300, 86, "#6aa84f"), (330, 76, "#8a77b8")))
    + "".join(f'<rect x="{x}" y="260" width="{w}" height="{h}" fill="#f4f0e6" stroke-width="6"/><rect x="{x + 14}" y="274" width="{w - 28}" height="{h - 28}" fill="{c}" stroke-width="2"/>' for x, w, h, c in ((640, 160, 120, "#9cc8ec"), (860, 120, 150, "#e8c0a0"), (1040, 160, 120, "#b8d8a0")))
    + '<path d="M1820 860 L1820 760 L2180 760 L2180 860 Z" fill="#6e5a46"/><path d="M1860 760 L1860 600 L2140 600 L2140 760 Z" fill="#22262e"/><path d="M1876 616 L2124 616 L2124 744 L1876 744 Z" fill="#3a5a7a"/></g>'
    + scatter("plant", [470], 860, 1.4),
    f'<rect y="850" width="2400" height="230" fill="#b08a62" stroke="{INK}" stroke-width="{BG_SW}"/>'
    + "".join(f'<path d="M0 {y} L2400 {y}" stroke="#8e6c48" stroke-width="3"/>' for y in range(890, 1080, 45))
    + '<ellipse cx="860" cy="960" rx="420" ry="60" fill="#a8463a" stroke="#2b2118" stroke-width="3"/><ellipse cx="860" cy="960" rx="360" ry="44" fill="none" stroke="#e8c050" stroke-width="4"/>',
)


LANDS["room_gospel"] = (  # a Judean house: plastered walls under ceiling beams, a lamp niche, a lattice window, a loom, jars, mats
    '<path d="M-20 -20 L2420 -20 L2420 870 L-20 870 Z M1640 300 L1640 560 L1900 560 L1900 300 Z" fill="#e2cfa8" fill-rule="evenodd"/>'
    + '<rect y="0" width="2400" height="130" fill="#b89a70"/>' + "".join(f'<rect x="{x}" y="100" width="60" height="70" fill="#7a5a3a"/>' for x in range(80, 2400, 330))
    + '<path d="M0 640 L2400 640 L2400 870 L0 870 Z" fill="#d4bd92"/>',
    f'<g stroke="{INK}" stroke-width="{BG_SW}" stroke-linejoin="round"><path d="M-20 170 L2420 170" stroke-width="10" stroke="#6e4a28"/>'
    + '<path d="M1640 300 L1900 300 L1900 560 L1640 560 Z" fill="none" stroke-width="12" stroke="#7a5a3a"/>' + "".join(f'<path d="M{x} 300 L{x} 560" stroke="#7a5a3a" stroke-width="6"/>' for x in (1705, 1770, 1835))
    + '<path d="M420 460 L420 380 Q470 330 520 380 L520 460 Z" fill="#b8a07a"/><path d="M450 450 Q470 430 492 450 Q470 460 450 450 Z" fill="#c98a4e"/>'
    + '<path d="M472 430 Q466 414 472 404 Q478 414 472 430 Z" fill="#f4c542" stroke="#e8772e" stroke-width="2"/>'
    + '<path d="M760 860 L760 560 M1060 860 L1060 560 M740 560 L1080 560" stroke="#7a5a3a" stroke-width="12"/>' + "".join(f'<path d="M{x} 580 L{x} 780" stroke="{c}" stroke-width="5"/>' for x, c in zip(range(790, 1040, 22), ["#c0503a", "#e8c85a", "#4f7fc0"] * 5))
    + '<path d="M780 780 L1040 780" stroke="#7a5a3a" stroke-width="8"/><path d="M2120 860 L2120 420 L2340 420 L2340 860 Z" fill="#7a5a3a"/><path d="M2130 500 L2330 500 M2130 700 L2330 700" stroke-width="6"/></g>'
    + scatter("jar", [1300, 1370, 1460], 860, 1.1) + scatter("basket", [600], 860, 1.0),
    f'<path d="M0 850 L2400 850 L2400 1080 L0 1080 Z" fill="#c9ad80" stroke="{INK}" stroke-width="{BG_SW}"/>'
    + "".join(f'<path d="M{x} {y} q40 -10 80 0" fill="none" stroke="#a88c62" stroke-width="3"/>' for x, y in ((r * 211 % 2400, 880 + r * 37 % 180) for r in range(1, 30)))
    + '<path d="M300 960 L760 960 L780 1010 L280 1010 Z M1600 950 L2000 950 L2020 1000 L1580 1000 Z" fill="#a8463a" stroke="#2b2118" stroke-width="3"/>',
)

LANDS["room_zen"] = (  # a tatami room: sliding paper walls, an alcove with a hanging scroll and a flower, a lantern, cushions
    f'<rect width="2400" height="870" fill="#efe6d0"/><rect y="0" width="2400" height="150" fill="#6e5a44"/>' + "".join(f'<rect x="{x}" y="150" width="30" height="720" fill="#6e5a44"/>' for x in (0, 760, 1560, 2370)),
    f'<g stroke="{INK}" stroke-width="{BG_SW}" stroke-linejoin="round">'
    + "".join(f'<path d="M{x0} 860 L{x0} 200 L{x1} 200 L{x1} 860 Z" fill="#f6f0e0"/>' + "".join(f'<path d="M{x} 200 L{x} 860" stroke-width="3"/>' for x in range(x0 + 70, x1, 70))
              + "".join(f'<path d="M{x0} {y} L{x1} {y}" stroke-width="3"/>' for y in range(270, 860, 80)) for x0, x1 in ((40, 740), (1600, 2350)))
    + '<path d="M800 860 L800 200 L1540 200 L1540 860 Z" fill="#e2d4b4"/><path d="M790 200 L1550 200 L1550 230 L790 230 Z" fill="#6e5a44"/>'
    + '<path d="M1110 250 L1230 250 L1230 600 L1110 600 Z" fill="#fbf7ee"/><path d="M1170 290 Q1140 380 1176 440 Q1196 490 1150 560" fill="none" stroke-width="6"/><path d="M1100 244 L1240 244 M1100 606 L1240 606" stroke-width="7"/>'
    + '<path d="M800 760 L1540 760 L1540 790 L800 790 Z" fill="#8a6e4c"/><path d="M1350 760 Q1340 700 1370 690 Q1400 700 1390 760 Z" fill="#5a7a6a"/><path d="M1370 690 Q1360 630 1330 610 M1370 690 Q1390 640 1420 630" fill="none" stroke="#4f8a3a" stroke-width="4"/>'
    + '<circle cx="1330" cy="608" r="10" fill="#f2a6c0"/><circle cx="1420" cy="628" r="8" fill="#fbf7ee"/></g>'
    + '<g class="sway" data-p="1950 150"><path d="M1950 150 L1950 200" stroke="#2b2118" stroke-width="3"/><path d="M1915 200 L1985 200 L1978 300 L1922 300 Z" fill="#f4e6c8" stroke="#2b2118" stroke-width="3"/></g>'
    + scatter("cushion", [420, 2000], 860, 1.0) + scatter("lamp", [960], 860, 1.0),
    f'<rect y="850" width="2400" height="230" fill="#cfc596" stroke="{INK}" stroke-width="{BG_SW}"/>'
    + "".join(f'<path d="M{x} 850 L{x} 1080" stroke="#3a3428" stroke-width="5"/>' for x in range(0, 2400, 400)) + '<path d="M0 965 L2400 965" stroke="#3a3428" stroke-width="5"/>'
    + "".join(f'<path d="M0 {y} L2400 {y}" stroke="#b8ae80" stroke-width="2"/>' for y in range(870, 1080, 14)),
)


def brownstone(x, w, h, c):  # a city walk-up: rows of lit and dark windows, a cornice, stoop steps
    return (f'<rect x="{x}" y="{850 - h}" width="{w}" height="{h}" fill="{c}"/><rect x="{x - 8}" y="{850 - h - 18}" width="{w + 16}" height="22" fill="#5a3a2e"/>'
            + "".join(f'<rect x="{x + 26 + 84 * i}" y="{850 - h + 36 + 86 * j}" width="46" height="58" fill="{"#f4c95d" if (i * 3 + j + x // 7) % 3 else "#2a3040"}" stroke-width="3"/>'
                      for i in range(int((w - 30) // 84)) for j in range(int((h - 150) // 86)))
            + f'<path d="M{x + w / 2 - 40:.0f} 850 L{x + w / 2 - 30:.0f} 790 L{x + w / 2 + 30:.0f} 790 L{x + w / 2 + 40:.0f} 850 Z" fill="#8a7a6a"/><rect x="{x + w / 2 - 22:.0f}" y="730" width="44" height="60" fill="#3a2a22"/>')


def storefront(x, w, sign, awning, text):  # a shop: sign band, big lit window, a striped awning
    return (f'<rect x="{x}" y="560" width="{w}" height="290" fill="#c9bfae"/><rect x="{x}" y="600" width="{w}" height="56" fill="{sign}"/>'
            f'<text x="{x + w / 2:.0f}" y="640" font-family="Oswald, sans-serif" font-size="34" fill="#fff6dc" stroke="none" text-anchor="middle">{text}</text>'
            f'<rect x="{x + 24}" y="700" width="{w - 120}" height="120" fill="#f6dc9a"/><rect x="{x + w - 80}" y="700" width="56" height="150" fill="#3a2a22"/>'
            f'<path d="M{x - 10} 668 L{x + w + 10} 668 L{x + w + 30} 700 L{x - 30} 700 Z" fill="{awning}"/>'
            + "".join(f'<path d="M{x + k} 668 L{x + k * 1.04:.0f} 700" stroke="#f4f0e6" stroke-width="14"/>' for k in range(30, w, 60))
            + f'<rect x="{x}" y="500" width="{w}" height="60" fill="#a89a86"/>' + "".join(f'<rect x="{x + 30 + 90 * i}" y="512" width="46" height="40" fill="#2a3040" stroke-width="3"/>' for i in range(int((w - 30) // 90))))


LANDS["metro"] = (  # New York: a skyline of towers; brownstones, a diner and shops, the university portico off to one side; the sidewalk
    LANDS["metro"][0],
    f'<g stroke="{INK}" stroke-width="4">'
    + brownstone(-20, 300, 420, "#8a4a3a") + brownstone(300, 260, 360, "#7a4436")
    + storefront(590, 420, "#c0392b", "#c0392b", "DINER") + storefront(1030, 300, "#2f6a4a", "#2f6a4a", "BOOKS") + storefront(1350, 300, "#2a4f8a", "#2a4f8a", "DELI")
    + '<path d="M1700 850 L1700 560 L2420 560 L2420 850 Z" fill="#d8d0c0"/><path d="M1670 560 L2060 440 L2440 560 Z" fill="#c8c0b0"/>'
    + "".join(f'<rect x="{x}" y="580" width="36" height="270" fill="#ece6d8"/>' for x in range(1740, 2420, 100))
    + '<path d="M1660 850 L1660 620" stroke-width="8"/><path d="M1636 620 L1684 620 L1676 590 L1644 590 Z" fill="#f4e6a0"/>'
    + '<path d="M560 850 L560 820 Q575 800 590 820 L590 850 Z" fill="#c0392b"/><rect x="1300" y="790" width="40" height="60" rx="6" fill="#2a4f8a"/>'
    + '</g>' + "".join(f'<g class="sway" data-p="{x} 850"><path d="M{x} 850 L{x} 720" stroke="#5a3e28" stroke-width="10"/><circle cx="{x}" cy="690" r="54" fill="#5f8f4a" stroke="{INK}" stroke-width="4"/></g>' for x in (240, 1560)),
    LANDS["metro"][2],
)


def glass_tower(x, w, h):  # an office tower's base: a grid of blue-green glass panes, a revolving door
    return (f'<rect x="{x}" y="{850 - h}" width="{w}" height="{h}" fill="#5f7f9a"/>'
            + "".join(f'<rect x="{x + 14 + 56 * i}" y="{850 - h + 16 + 70 * j}" width="44" height="58" fill="{"#9fc3d8" if (i + 2 * j) % 5 else "#d9ecf2"}" stroke-width="2"/>'
                      for i in range(int((w - 14) // 56)) for j in range(int((h - 130) // 70)))
            + f'<rect x="{x + w / 2 - 50:.0f}" y="740" width="100" height="110" fill="#bcd8e4"/><path d="M{x + w / 2:.0f} 740 L{x + w / 2:.0f} 850" stroke-width="3"/>')


LANDS["downtown"] = (  # downtown: glass towers, a columned bank, a newsstand and a bus stop, a cafe, a traffic light; the sidewalk
    LANDS["metro"][0],
    f'<g stroke="{INK}" stroke-width="4">'
    + glass_tower(-20, 420, 480)
    + '<path d="M420 850 L420 560 L960 560 L960 850 Z" fill="#e2dccd"/><path d="M400 560 L690 470 L980 560 Z" fill="#d4ccba"/>'
    + '<text x="690" y="545" font-family="Oswald, sans-serif" font-size="34" fill="#5a4a3a" stroke="none" text-anchor="middle">BANK</text>'
    + "".join(f'<rect x="{x}" y="575" width="34" height="245" fill="#f2ede2"/>' for x in range(450, 940, 96))
    + '<rect x="400" y="820" width="580" height="14" fill="#cfc6b4"/><rect x="380" y="834" width="620" height="16" fill="#bfb6a4"/>'
    + '<rect x="1010" y="650" width="230" height="200" fill="#2f6a4a"/><rect x="996" y="620" width="258" height="40" fill="#24553a"/>'
    + '<text x="1125" y="651" font-family="Oswald, sans-serif" font-size="28" fill="#fff6dc" stroke="none" text-anchor="middle">NEWS</text>'
    + "".join(f'<rect x="{1026 + 42 * i}" y="{672 + 52 * j}" width="34" height="44" fill="{("#e85d4a", "#f4c542", "#5b8fd6", "#f2f0e6")[(i + j) % 4]}" stroke-width="2"/>'
              for i in range(5) for j in range(2))
    + '<path d="M1290 850 L1290 640 M1490 850 L1490 640" stroke-width="6"/><rect x="1280" y="626" width="220" height="20" fill="#3a3f48"/>'
    + '<rect x="1300" y="660" width="180" height="120" fill="#cfe4ee" opacity="0.6"/><rect x="1310" y="790" width="160" height="14" fill="#6a4a30"/>'
    + '<rect x="1468" y="600" width="44" height="26" fill="#2a4f8a"/><text x="1490" y="620" font-family="Oswald, sans-serif" font-size="16" fill="#fff" stroke="none" text-anchor="middle">BUS</text>'
    + storefront(1560, 340, "#8a5a2e", "#d97b2b", "CAFE")
    + glass_tower(1930, 480, 420)
    + '<path d="M1540 850 L1540 600" stroke-width="7"/><rect x="1524" y="560" width="32" height="76" rx="6" fill="#2b2b2b"/>'
    + '<circle cx="1540" cy="574" r="8" fill="#e04a3a"/><circle cx="1540" cy="598" r="8" fill="#5a4a20"/><circle cx="1540" cy="622" r="8" fill="#2a5a32"/>'
    + '<path d="M990 850 L990 822 Q1002 806 1014 822 L1014 850 Z" fill="#c0392b"/>'
    + '</g>' + "".join(f'<g class="sway" data-p="{x} 850"><path d="M{x} 850 L{x} 730" stroke="#5a3e28" stroke-width="10"/><circle cx="{x}" cy="700" r="52" fill="#5f8f4a" stroke="{INK}" stroke-width="4"/></g>' for x in (380, 1900)),
    LANDS["metro"][2],
)


def cloud_pine(x, y, s=1.0):  # a garden pine pruned into cloud pads on a leaning trunk
    pads = ((-60, -250, 90, 34), (70, -300, 100, 38), (-20, -360, 80, 30), (110, -200, 70, 26))
    return (f'<g class="sway" data-p="{x} {y}"><g transform="translate({x} {y}) scale({s})" stroke="{INK}" stroke-width="4" stroke-linejoin="round">'
            '<path d="M-14 0 Q-30 -120 10 -200 Q40 -260 0 -340 L14 -340 Q56 -260 26 -196 Q-6 -120 14 0 Z" fill="#6e5a44"/>'
            '<path d="M8 -220 Q60 -230 90 -200 M0 -280 Q-40 -260 -60 -250" fill="none" stroke="#6e5a44" stroke-width="12"/>'
            + "".join(f'<ellipse cx="{px}" cy="{py}" rx="{rx}" ry="{ry}" fill="#4f6e4a"/><path d="M{px - rx * 0.7:.0f} {py - 4} Q{px} {py - ry * 0.7:.0f} {px + rx * 0.7:.0f} {py - 4}" fill="none" stroke="#6f8e66" stroke-width="5"/>' for px, py, rx, ry in pads)
            + '</g></g>')


_ZEN_GARDEN = (cloud_pine(1020, 770, 1.0) + stone_lantern(1420, 770, 1.3)
               + "".join(f'<ellipse cx="{x}" cy="760" rx="{r}" ry="{r * 0.6:.0f}" fill="#5e7a56" stroke="{INK}" stroke-width="3"/>' for x, r in ((880, 46), (1240, 38), (1540, 50)))
               + '<path d="M800 770 L1600 770" stroke="#b8ae9a" stroke-width="14"/>')
_z = list(LANDS["zen"])
assert '<path d="M798 760 L1602 760' in _z[1]
_z[1] = _z[1].replace('<path d="M798 760 L1602 760', _ZEN_GARDEN + '<path d="M798 760 L1602 760', 1)
LANDS["zen"] = tuple(_z)

RAGGED = ("man", "woman", "seeker", "child", "farmer", "beggar")


def main() -> None:
    written, registry = 0, {}
    for kind, (robe, shade, acc, skin, length) in PEOPLE.items():
        art = character(kind, robe, shade, acc, skin, length)
        (ASSETS / "characters" / f"{kind}.svg").write_text(art)
        registry[kind] = registry_entry(art, {"robe": robe, "shade": shade, "accent": acc, "skin": skin, "length": length})
        written += 1
    for base in RAGGED:  # the same person after hard times: drab robe, patches, torn hem
        robe, shade, acc, skin, length = PEOPLE[base]
        art = character(base, "#8a7d66", "#6e624e", acc, skin, length)
        hem = -6 if length == "long" else -26
        rags = (f'<path d="M-40 {hem} L-32 {hem + 9} L-24 {hem - 1} L-16 {hem + 11} L-8 {hem} L2 {hem + 10} L10 {hem - 1} L20 {hem + 12} L28 {hem} L38 {hem + 8} L42 {hem}" '
                f'fill="#6e624e"/><path d="M-24 -84 L-8 -84 L-8 -68 L-24 -68 Z M10 -58 L24 -58 L24 -44 L10 -44 Z" fill="#a08a5e" stroke-width="1.6" stroke-dasharray="3 2"/>'
                f'<path d="M-18 -60 L-10 -50 M16 -86 L22 -76" stroke="#4a4234" stroke-width="2"/>')
        art = art.replace('<g id="arm_left"', rags + '<g id="arm_left"', 1)
        (ASSETS / "characters" / f"{base}_ragged.svg").write_text(art)
        registry[f"{base}_ragged"] = registry_entry(art, {"base": base, "ragged": True})
        written += 1
    for i, (base, robe, shade) in enumerate(CROWD, 1):
        _, _, acc, skin, length = PEOPLE[base]
        art = character(base, robe, shade, acc, skin, length)
        (ASSETS / "characters" / f"crowd_{i}.svg").write_text(art)
        registry[f"crowd_{i}"] = registry_entry(art, {"base": base, "robe": robe, "shade": shade, "skin": skin})
        written += 1
    for prefix, crowd in (("crowd_v", CROWD_V), ("crowd_p", CROWD_P)):  # the legends' period crowds
        for i, (base, robe, shade) in enumerate(crowd, 1):
            _, _, acc, skin, length = PEOPLE[base]
            art = character(base, robe, shade, acc, skin, length)
            (ASSETS / "characters" / f"{prefix}{i}.svg").write_text(art)
            registry[f"{prefix}{i}"] = registry_entry(art, {"base": base, "robe": robe, "shade": shade, "skin": skin})
            written += 1
    for name, (vb, body, anchor) in PROPS.items():
        (ASSETS / "props" / f"{name}.svg").write_text(svg(vb, body, anchor))
        written += 1
    for land, layers in LANDS.items():
        d = ASSETS / "backgrounds" / land
        d.mkdir(exist_ok=True)
        for name, body in zip(("bg_far", "bg_mid", "bg_near"), layers):
            (d / f"{name}.svg").write_text(svg("0 0 2400 1080", body))
            written += 1
    guide = ASSETS.parent / "style_guide.json"
    data = json.loads(guide.read_text())
    data["cutout"] = {"palette": PAL, "characters": registry, "outline": SW, "props": sorted(PROPS), "lands": sorted(LANDS),
                      "units": "paper-engine units: figure ~190 tall, feet at (0,0); horizon 760, ground 850"}
    guide.write_text(json.dumps(data, indent=2) + "\n")
    print(f"wrote {written} SVGs")


if __name__ == "__main__":
    main()
