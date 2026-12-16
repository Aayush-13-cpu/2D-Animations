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
import sys
from pathlib import Path

ASSETS = Path(__file__).resolve().parent
sys.path.insert(0, str(ASSETS))
import cast  # noqa: E402
import kit
import props_story  # noqa: E402
import sets_gospel  # noqa: E402
import sets_lore  # noqa: E402
import sets_zen  # noqa: E402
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
    "man": ("#4f7fc0", "#3a62a0", "#f2d6a8", "#e0ac7e", "short"),
    "woman": ("#d6587e", "#b0405f", "#f4b942", "#d29a6e", "long"),
    "elder": ("#8a77b8", "#6c5a98", "#fbf7ee", "#e6b48a", "long"),
    "child": ("#f2c14e", "#d9a52e", "#4caf50", "#f0c090", "short"),
    "shepherd": ("#a0703a", "#7d5528", "#e8d8b0", "#b97a4f", "short"),
    "master": ("#e8772e", "#c95f1f", "#f4c542", "#c98a5e", "long"),
    "monk": ("#a33b3b", "#7f2a2a", "#e8772e", "#d9a070", "long"),
    "seeker": ("#2f9e9a", "#237a77", "#f2d6a8", "#e2b088", "short"),
    "samurai": ("#2c3e78", "#1f2d5c", "#c0c4cc", "#e8b88e", "short"),
    "nun": ("#4f5678", "#3c4260", "#fbf7ee", "#f0c8a0", "long"),
    "nasruddin": ("#7b3fa0", "#5e2e80", "#fbf7ee", "#c98a5e", "long"),
    "farmer": ("#6aa84f", "#4f8a3a", "#e8c068", "#d9a070", "short"),
    "dancer": ("#c8408c", "#a02e6e", "#f4c542", "#e2b088", "long"),
    "widow": ("#4a3a5a", "#382a46", "#6a5a7a", "#d29a6e", "long"),
    "workman": ("#6b5a45", "#4a4f5a", "#d8c9a8", "#e0ac7e", "suit"),  # waistcoat, rolled shirt sleeves, flat cap
    "lady": ("#5a4a6e", "#4a3c5c", "#e8dcc4", "#f0c8a0", "long"),  # long day dress, shawl, bonnet tied under the chin
    "maid": ("#3c4a5c", "#323e4e", "#f6f3ec", "#f0c8a0", "long"),  # dark servant's dress, white cap and apron
    "soldier": ("#b22222", "#9a1c1c", "#f6f3ec", "#e8b88e", "suit"),  # British redcoat: shako, white cross-belts
    "legionary": ("#a3261c", "#86201a", "#c9a24a", "#d9a272", "short"),  # Roman legionary: bronze galea, red crest, banded armour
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
    "victor": ("#2a2a34", "#22222a", "#f2efe8", "#e8c0a0", "suit"),  # young Victor at university: dark suit
    "mephisto": ("#1a0f12", "#8a1a1e", "#c0282c", "#c4302c", "long"),  # red skin, black and crimson, high collar
    # the new gospel stories (Luke 10, 19; Mark 4; John 11)
    "priest": ("#f2efe8", "#d8d2c4", "#2f6fc0", "#e0ac7e", "long"),  # temple priest: white linen, blue sash, turban with a gold plate
    "levite": ("#b89a6a", "#9a7e50", "#3a62a0", "#d29a6e", "long"),  # temple Levite: tan robe banded in blue, small cap
    "samaritan": ("#2f8a7a", "#236a5e", "#e8a33a", "#c98a5e", "long"),  # Samaritan trader: teal robe, striped orange head cloth
    "robber": ("#4a3e32", "#352c24", "#1e1e22", "#c98a5e", "short"),  # bandit of the Jericho road: black head wrap, stubble, scar
    # superhero lore (original stylised designs after the costumes' well-known silhouettes)
    "tony": ("#6b7078", "#585d64", "#8fe0ff", "#e2b48c", "suit"),  # Tony Stark: grey tee, goatee, the arc reactor glowing in his chest
    "yinsen": ("#8a7a5e", "#76684f", "#3a3a3a", "#c98a5e", "short"),  # Ho Yinsen: worn shirt, round glasses, short grey beard
    "mk1": ("#8a9098", "#6e747c", "#9fe6ff", "#8a9098", "suit"),  # Mark I: riveted scrap-iron armour, bucket helmet with slits
    "ironman": ("#b3202a", "#8e1a22", "#e8b23a", "#b3202a", "suit"),  # Mark III: red and gold, gold faceplate, white eye slits
    "monger": ("#6f747c", "#565a61", "#9fe6ff", "#6f747c", "suit"),  # Iron Monger: a hulking gunmetal suit, glowing visor
    "obadiah": ("#34343c", "#28282f", "#f2efe8", "#e8b890", "suit"),  # Obadiah Stane: bald, grey beard, dark suit
    "pepper": ("#d9c7a8", "#c5b393", "#2f2a28", "#f3d2b0", "suit"),  # Pepper Potts: strawberry-blonde hair, cream office dress
    "rhodey": ("#3f5f8f", "#33507a", "#e0b040", "#7a4e32", "suit"),  # James Rhodes: Air Force blues, ribbons, short hair
    "omniman": ("#f2efe8", "#d9d5cb", "#c0282c", "#e8b890", "suit"),  # Omni-Man: white suit, red cape, black hair, big moustache
    "mark": ("#f2c21b", "#2a4fa0", "#1a2a5a", "#f0c8a0", "suit"),  # Invincible: yellow chest, blue arms and legs, dark goggle mask
    "debbie": ("#7a9a6a", "#66855a", "#f2efe8", "#f3d2b0", "suit"),  # Debbie Grayson: auburn bob, green cardigan
    "immortal": ("#1f2c4a", "#18233b", "#e0b040", "#e8b890", "suit"),  # the Immortal: navy suit, gold emblem, widow's peak
    "darkwing": ("#1e1e24", "#16161b", "#f2c21b", "#e8b890", "suit"),  # Darkwing: black bat cowl and cape, yellow lenses
    "redrush": ("#c0282c", "#9e1f24", "#f2c21b", "#f0c8a0", "suit"),  # Red Rush: red speedster suit, yellow bolt, cowl
    "warwoman": ("#b8862a", "#8e6820", "#c0282c", "#c98a5e", "short"),  # War Woman: bronze armour, winged helmet, a mace
    "innkeeper": ("#a85a2a", "#86461f", "#f2e6c8", "#e0ac7e", "short"),  # innkeeper: bald with a fringe, moustache, white apron
    "peter": ("#b0562e", "#8e4424", "#e8d8b0", "#c98a5e", "short"),  # Simon Peter: rust fisherman's tunic, curly greying hair and beard
    "john": ("#c0504d", "#9e3e3c", "#f2d6a8", "#e8b88e", "long"),  # John: the youngest disciple, beardless, wavy hair
    "zacchaeus": ("#7a2a6e", "#5e1f55", "#e0b040", "#e0ac7e", "long"),  # chief tax collector: rich purple, gold purse, balding
    "martha": ("#b8613a", "#964d2c", "#f2e6c8", "#d29a6e", "long"),  # Martha of Bethany: orange robe, white head cloth, apron
    "lazarus": ("#f2efe8", "#d8d2c4", "#e8dcc4", "#d8b090", "long"),  # Lazarus: grave linen wound in strips, dark hair
    # zen parables
    "professor": ("#3a3a4a", "#2c2c3a", "#8a8a9a", "#e8b88e", "suit"),  # Meiji professor: dark kimono and hakama, round spectacles
    "buddha": ("#d9822b", "#b86a1f", "#f4c542", "#d9a070", "long"),  # the Buddha: saffron robe, hair in curls and a topknot
    "lion": ("#d9a040", "#b8862e", "#8a4a1f", "#e0b060", "short"),  # the young lion raised by sheep: golden coat, brown mane
    "old_lion": ("#c09040", "#9a7430", "#d8d0c0", "#d8b070", "short"),  # the old lion: greying coat, white mane
    "lioness": ("#d9a848", "#c0903a", "#c0903a", "#e0b868", "short"),  # the cub's mother: sleek golden coat, no mane
    "shadow": ("#2e2b28", "#221f1c", "#1a1816", "#3a3632", "short"),  # a man's own shadow come to life: all dark but the eyes
    # lore: Theseus and the Minotaur
    "theseus": ("#f2efe8", "#c98a4a", "#2f6fc0", "#e0ac7e", "short"),  # white chiton, blue cloak, headband
}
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


def lighten(hex_: str, k: float) -> str:
    return "#" + "".join(f"{round(int(hex_[i:i + 2], 16) + (255 - int(hex_[i:i + 2], 16)) * k):02x}" for i in (1, 3, 5))


# Each genre draws people the way its own target video does (review: 2026-12-12). `lore`: big heads, clean flat shapes,
# heavy eyelids. `gospel`: long bodies, small oval heads, almond eyes, a drawn nose. `zen`: big heads, big soft noses and
# ears, a loose line. The joints and pivots are the same in all three; only `BUILD` scales them.
GENRES = ("gospel", "zen", "lore")
#        body scale, head scale x/y (about the neck), shoulder half-width
BUILD = {"gospel": (1.4, 0.6, 0.68, 23), "zen": (1.0, 1.0, 1.0, 30), "lore": (1.0, 1.0, 1.0, 30)}
FEMALE = {"woman", "widow", "nun", "dancer", "lady", "maid", "townswoman", "martha", "pepper", "debbie", "warwoman", "lioness"} | cast.FEMALE
BROWS = {k: "#8d867b" for k in ("master", "elder", "nasruddin", "pharisee", "priest", "blind", "obadiah")} | {"pepper": "#a5602c", "debbie": "#7a3a1c"} | cast.BROWS
LINE = "var(--line, #2b2118)"  # contours: stage.html sets the colour per genre (a soft tone, a brush brown); features stay INK


def face_groups(genre: str, skin: str, white: str = WHITE, ink: str = INK, iris: str = "#6b4426", female: bool = False, brow: str = INK, young: bool = False) -> str:
    lid, crease = darken(skin, 0.1), darken(skin, 0.38)
    if genre == "gospel":  # almond eyes under real brows, after painted faces
        X, Y, RX, RY, R = 19, -140, 13, 7, 6
        ball = f'M{{l}} {Y + 1} Q{{c}} {Y - 2 * RY} {{r}} {Y - 1} Q{{c}} {Y + 1.7 * RY:.1f} {{l}} {Y + 1} Z'
    else:
        X, Y, RX, RY, R = (12, -142, 12, 14, 6) if genre == "lore" else (13, -144, 11.5, 13, 4.6)
        ball = None

    def eye(side, lower=0.0, ry=RY, r=R, dy=1.0, tilt=0.0):
        """One eye: the white, the looking pupil, and an upper lid that covers `lower` of it (tilt: inner end lower)."""
        c = X * side
        if ball:
            k = ry / RY
            shape = f'<path d="{ball.format(l=c - RX, c=c, r=c + RX)}" fill="{white}" stroke="none"' + (f' transform="translate(0 {Y * (1 - k):.1f}) scale(1 {k:.2f})"' if k != 1 else "") + "/>"
        else:
            shape = f'<ellipse cx="{c}" cy="{Y}" rx="{RX}" ry="{ry}" fill="{white}" stroke-width="1.6"/>'
        px = c - 2.5 * side
        look = (f'<g class="pupil"><circle cx="{px}" cy="{Y + dy}" r="{r}" fill="{iris if ink == INK else ink}" stroke="none"/>'
                f'<circle cx="{px}" cy="{Y + dy}" r="{r * 0.56:.1f}" fill="{ink}" stroke="none"/>'
                f'<circle cx="{px + r * 0.35:.1f}" cy="{Y + dy - r * 0.4:.1f}" r="{max(1.0, r * 0.3):.1f}" fill="{WHITE}" stroke="none"/></g>')
        top, cut = Y - ry - 2, Y - ry + 2 * ry * lower
        inner, outer = cut + tilt, cut - tilt
        xo, xi = c + side * (RX + 1.5), c - side * (RX + 1.5)
        if not ball:  # the lid's edge is a chord of the eye, so it never runs past it
            hw = lambda y: RX * math.sqrt(max(0.05, 1 - ((y - Y) / ry) ** 2))
            xo, xi = c + side * (hw(outer) + 0.8), c - side * (hw(inner) + 0.3)
        over = f"Q{c} {top - 4} {xi} {top - 1} L{xi}" if ball else f"A{RX + 0.8} {ry + 0.8} 0 0 {0 if side > 0 else 1} {xi:.1f}"
        lids = (f'<path d="M{xo:.1f} {top - 1 if ball else round(outer, 1)} {over} {inner:.1f} Q{c} {(inner + outer) / 2 + (2 if not ball else -3):.1f} {xo:.1f} {outer:.1f} Z" fill="{lid}" stroke="none"/>' if lower else "")
        lash = (f'<path d="M{xi:.1f} {inner:.1f} Q{c} {(inner + outer) / 2 + (2 if not ball else -3):.1f} {xo:.1f} {outer:.1f}" fill="none" stroke-width="{3.4 if female or ball else 2.4}"/>' if lower else
                f'<path d="M{c - RX} {Y + 1} Q{c} {Y - 2 * ry:.1f} {c + RX} {Y - 1}" fill="none" stroke-width="3"/>' if ball else "")
        if female and not (lower == 0 and not ball):
            lash += f'<path d="M{xo - side:.1f} {outer:.1f} L{xo + 4 * side:.1f} {outer - 4:.1f}" fill="none" stroke-width="2.6"/>'
        return shape + look + lids + lash
    both = lambda **k: eye(-1, **k) + eye(1, **k)
    if genre == "gospel":
        arcs = lambda up: "".join(f'<path d="M{c - RX} {Y} Q{c} {Y + (-9 if up else 8)} {c + RX} {Y}" fill="none" stroke-width="3.2"/>' for c in (-X, X))
        eyes = {"neutral": both(lower=0.16), "shocked": both(ry=10.5, r=4.6), "angry": both(lower=0.3, tilt=3), "happy": arcs(True), "closed": arcs(False),
                "sad": both(lower=0.36, tilt=-2.4, dy=2.5), "narrow": both(lower=0.42, r=5)}
    else:
        arcs = lambda up: "".join(f'<path d="M{c - RX + 1} {Y + (4 if up else 1)} Q{c} {Y + (-11 if up else 9)} {c + RX - 1} {Y + (4 if up else 1)}" fill="none" stroke-width="3.2"/>' for c in (-X, X))
        eyes = {"neutral": both(lower=0 if young else 0.12), "shocked": both(ry=RY + 3, r=R * 0.55), "angry": both(lower=0.3, tilt=4.5, dy=3), "happy": arcs(True), "closed": arcs(False),
                "sad": both(lower=0.36, tilt=-4, dy=5), "narrow": both(lower=0.46, dy=3)}
    bw = {"gospel": 4.2, "zen": 5.6, "lore": 4.4}[genre] - (1.6 if female else 0)
    by = -156 if genre == "gospel" else -161
    o = 33 if genre == "gospel" else 24
    brows = {
        "neutral": f'<path d="M-{o} {by + 2} Q-{o - 12} {by - 5} -6 {by + 1}" fill="none"/><path d="M6 {by + 1} Q{o - 12} {by - 5} {o} {by + 2}" fill="none"/>',
        "angry": f'<path d="M-{o} {by - 4} Q-{o - 10} {by - 2} -4 {by + 8}" fill="none"/><path d="M{o} {by - 4} Q{o - 10} {by - 2} 4 {by + 8}" fill="none"/>',
        "worried": f'<path d="M-{o} {by + 5} Q-{o - 12} {by - 2} -6 {by - 5}" fill="none"/><path d="M{o} {by + 5} Q{o - 12} {by - 2} 6 {by - 5}" fill="none"/>',
        "raised": f'<path d="M-{o} {by - 3} Q-{o - 11} {by - 14} -5 {by - 6}" fill="none"/><path d="M5 {by - 6} Q{o - 11} {by - 14} {o} {by - 3}" fill="none"/>',
    }
    M, T = PAL["mouth"], PAL["tongue"]
    teeth = lambda w, y: f'<path d="M-{w} {y} L{w} {y} L{w - 1.5} {y + 3.6} L-{w - 1.5} {y + 3.6} Z" fill="{WHITE}" stroke="none"/>'
    mouths = {  # Rhubarb shapes: A=MBP B=most consonants C=EH D=AA E=AO F=UW G=F/V H=L X=rest
        "A": '<path d="M-10 -113 Q0 -111 10 -113" fill="none"/>',
        "B": f'<path d="M-12 -117 Q0 -119 12 -117 Q10 -107 0 -107 Q-10 -107 -12 -117 Z" fill="{M}"/>' + teeth(10, -117.4),
        "C": f'<path d="M-13 -118 Q0 -120 13 -118 Q11 -102 0 -102 Q-11 -102 -13 -118 Z" fill="{M}"/>' + teeth(11, -118.4) + f'<path d="M-7 -105 Q0 -110 7 -105 Q0 -102 -7 -105 Z" fill="{T}" stroke="none"/>',
        "D": f'<path d="M-14 -120 Q0 -122 14 -120 Q13 -98 0 -98 Q-13 -98 -14 -120 Z" fill="{M}"/>' + teeth(12, -120.4) + f'<path d="M-9 -103 Q0 -111 9 -103 Q0 -98 -9 -103 Z" fill="{T}" stroke="none"/>',
        "E": f'<ellipse cx="0" cy="-111" rx="8" ry="9" fill="{M}"/>',
        "F": f'<ellipse cx="0" cy="-111" rx="5" ry="6" fill="{M}"/>',
        "G": f'<path d="M-11 -116 Q0 -118 11 -116 Q9 -108 0 -108 Q-9 -108 -11 -116 Z" fill="{M}"/>' + teeth(9, -116.6),
        "H": f'<path d="M-13 -118 Q0 -120 13 -118 Q11 -103 0 -103 Q-11 -103 -13 -118 Z" fill="{M}"/><path d="M-6 -109 Q0 -117 6 -109 Z" fill="{T}" stroke="none"/>',
        "X": '<path d="M-10 -114 Q1 -108 11 -115" fill="none"/>',
        "S": f'<path d="M-16 -119 Q0 -115 16 -119 Q11 -103 0 -103 Q-11 -103 -16 -119 Z" fill="{M}"/>' + '<path d="M-14 -118 Q0 -114.500 14 -118 L12 -113.500 Q0 -110.500 -12 -113.500 Z" fill="' + WHITE + '" stroke="none"/>',
        "frown": '<path d="M-10 -108 Q0 -117 10 -108" fill="none"/>',
        "smirk": '<path d="M-9 -113 Q5 -110 13 -120 M13 -120 L15 -117" fill="none"/>',
        "grit": f'<path d="M-13 -119 Q0 -121 13 -119 L12 -107 Q0 -105 -12 -107 Z" fill="{WHITE}"/><path d="M-12 -113 L12 -113 M-5 -119 L-5 -106 M5 -119 L5 -106" fill="none" stroke-width="1.4"/>',
    }
    out = [f'<g id="eyes_{k}"{"" if k == "neutral" else " display=\"none\""}>{v}</g>' for k, v in eyes.items()]
    out += [f'<g id="eyebrows_{k}" stroke="{brow}" stroke-width="{bw:.1f}"{"" if k == "neutral" else " display=\"none\""}>{v}</g>' for k, v in brows.items()]
    squeeze = ' transform="translate(0 -24) scale(0.86 0.78)"' if genre == "gospel" else ""  # a painted mouth is smaller
    out += [f'<g id="mouth_{k}"{"" if k == "X" else " display=\"none\""}><g{squeeze}>{v}</g></g>' for k, v in mouths.items()]
    nose = {"gospel": f'<path d="M4 -144 Q7 -132 11 -126 Q5 -121 -4 -124" fill="none" stroke="{crease}" stroke-width="3"/><path d="M4 -144 Q7 -132 11 -126 Q5 -122 1 -123 Z" fill="{crease}" opacity="0.35" stroke="none"/>',
            "zen": f'<path d="M-11 -129 Q-13 -141 0 -141 Q14 -141 13 -129 Q11 -120 0 -120 Q-10 -120 -11 -129 Z" fill="{darken(skin, 0.06)}"/><path d="M-5 -134 Q0 -138 5 -136" fill="none" stroke="{WHITE}" stroke-width="2.4" opacity="0.6"/>',
            "lore": f'<path d="M-3 -126 Q2 -122 6 -127" fill="none" stroke="{crease}" stroke-width="2.6"/>'}[genre]
    return f'<g stroke="{INK}">' + "".join(out) + "</g>", nose


def limb(x0, y0, x1, y1, r0, r1, fill, openend=False) -> str:
    """A tapered limb piece from (x0, y0) to (x1, y1) with round ends. `openend`: the near end is a joint hidden in the
    piece before it, so its outline runs only along the sides and round the far end: a bent elbow shows no seam."""
    d = math.hypot(x1 - x0, y1 - y0)
    nx, ny = -(y1 - y0) / d, (x1 - x0) / d
    a, b, c, e = ((x0 + nx * r0, y0 + ny * r0), (x1 + nx * r1, y1 + ny * r1), (x1 - nx * r1, y1 - ny * r1), (x0 - nx * r0, y0 - ny * r0))
    f = lambda p: f"{p[0]:.1f} {p[1]:.1f}"
    shape = f'M{f(a)} L{f(b)} A{r1} {r1} 0 0 0 {f(c)} L{f(e)} A{r0} {r0} 0 0 0 {f(a)} Z'
    if not openend:
        return f'<path d="{shape}" fill="{fill}"/>'
    return f'<path d="{shape}" fill="{fill}" stroke="none"/><path d="M{f(a)} L{f(b)} A{r1} {r1} 0 0 0 {f(c)} L{f(e)}" fill="none"/>'


SINK_SIT, SINK_KNEEL = 28, 34  # adapt.SINK: how far the hips drop, so where the floor is in a seated figure's own units


def lap(length: str, robe: str, leg: str, shoe: str, kb: float, sh: float) -> str:
    """The folded legs a front view needs, one group per posture (stage.html shows the one in use and hides the standing
    legs): lap_sit cross-legged on the ground, lap_kneel down on both knees, lap_chair thighs toward us on a seat."""
    dark, deep, light = darken(robe, 0.14), darken(robe, 0.26), lighten(robe, 0.16)
    cloth = leg if length == "suit" else robe  # what covers the thighs
    out = []
    f = -SINK_SIT / kb
    foot = lambda x, y, rx=9.5, ry=5: f'<ellipse cx="{x}" cy="{y:.1f}" rx="{rx}" ry="{ry}" fill="{shoe}"/>'
    crease = lambda d, w=1.8: f'<path d="{d}" fill="none" stroke="{deep if cloth == robe else darken(cloth, 0.3)}" stroke-width="{w}"/>'
    if length == "long":  # the robe draped over crossed legs, toes out in front
        out.append(("lap_sit", foot(-11, f + 1) + foot(11, f + 1) +
                    f'<path d="M-29 {f - 30:.1f} Q-52 {f - 21:.1f} -56 {f - 7:.1f} Q-57 {f + 2:.1f} -42 {f + 1:.1f} Q-18 {f + 1:.1f} 0 {f - 4:.1f} Q18 {f + 1:.1f} 42 {f + 1:.1f} Q57 {f + 2:.1f} 56 {f - 7:.1f} Q52 {f - 21:.1f} 29 {f - 30:.1f} Q0 {f - 22:.1f} -29 {f - 30:.1f} Z" fill="{robe}"/>'
                    f'<path d="M8 {f - 24:.1f} Q40 {f - 24:.1f} 54 {f - 8:.1f} Q55 {f:.1f} 42 {f - 0.5:.1f} Q26 {f - 0.5:.1f} 12 {f - 5:.1f} Q30 {f - 12:.1f} 8 {f - 24:.1f} Z" fill="{dark}" stroke="none"/>'
                    + f'<path d="M-46 {f - 16:.1f} Q-34 {f - 23:.1f} -20 {f - 21:.1f}" fill="none" stroke="{light}" stroke-width="4"/>'
                    + crease(f"M-4 {f - 18:.1f} Q-22 {f - 14:.1f} -44 {f - 6:.1f}") + crease(f"M4 {f - 18:.1f} Q22 {f - 14:.1f} 44 {f - 6:.1f}")))
        k = -SINK_KNEEL / kb
        out.append(("lap_kneel", f'<path d="M-28 {k - 32:.1f} Q-40 {k - 18:.1f} -45 {k - 2:.1f} Q-30 {k + 3:.1f} -15 {k + 1:.1f} Q0 {k + 4:.1f} 15 {k + 1:.1f} Q30 {k + 3:.1f} 45 {k - 2:.1f} Q40 {k - 18:.1f} 28 {k - 32:.1f} Q0 {k - 26:.1f} -28 {k - 32:.1f} Z" fill="{robe}"/>'
                    f'<path d="M10 {k - 28:.1f} L28 {k - 31:.1f} Q40 {k - 18:.1f} 44 {k - 3:.1f} Q32 {k + 1:.1f} 20 {k:.1f} Q30 {k - 14:.1f} 10 {k - 28:.1f} Z" fill="{dark}" stroke="none"/>'
                    f'<ellipse cx="-14" cy="{k - 10:.1f}" rx="11" ry="7" fill="{light}" stroke="none"/><ellipse cx="14" cy="{k - 10:.1f}" rx="10" ry="6.500" fill="{robe}" stroke="none"/>'
                    + crease(f"M-27 {k - 8:.1f} Q-14 {k + 2:.1f} -2 {k - 8:.1f}") + crease(f"M2 {k - 8:.1f} Q14 {k + 2:.1f} 27 {k - 8:.1f}") + crease(f"M0 {k - 26:.1f} L0 {k - 10:.1f}")))
        out.append(("lap_chair", f'<path d="M-29 -60 Q-42 -50 -40 -34 Q-38 -24 -20 -25 Q0 -20 20 -25 Q38 -24 40 -34 Q42 -50 29 -60 Q0 -54 -29 -60 Z" fill="{robe}"/>'
                    f'<path d="M-34 -42 Q-30 -54 -14 -52 Q-4 -48 -6 -36 Z" fill="{light}" stroke="none" opacity="0.8"/><path d="M10 -56 L29 -59 Q41 -50 39 -34 Q36 -26 22 -26 Q32 -40 10 -56 Z" fill="{dark}" stroke="none"/>'
                    + crease("M-37 -30 Q-20 -18 -2 -29") + crease("M2 -29 Q20 -18 37 -30") + crease("M0 -52 L0 -30")))
    else:
        thigh, shin = cloth, leg
        one = lambda s: (limb(38 * s, f - 8, -8 * s, f - 4.5, 8.5, 6.5, shin) + foot(-15 * s, f - 3.5) + limb(8 * s, f - 15, 37 * s, f - 10, 11.5, 10, thigh))
        out.append(("lap_sit", one(1) + one(-1) + crease(f"M-30 {f - 17:.1f} Q-22 {f - 12:.1f} -14 {f - 12:.1f}") + crease(f"M30 {f - 17:.1f} Q22 {f - 12:.1f} 14 {f - 12:.1f}")))
        k = -SINK_KNEEL / kb
        one = lambda s: foot(27 * s, k - 3, 8, 4.5) + limb(11 * s, k - 18, 16 * s, k - 8, 11.5, 11, thigh) + crease(f"M{8 * s} {k - 4:.1f} Q{16 * s} {k + 1:.1f} {24 * s} {k - 5:.1f}")
        out.append(("lap_kneel", one(1) + one(-1)))
        one = lambda s: f'<ellipse cx="{13 * s}" cy="-35" rx="14" ry="11" fill="{thigh}"/>' + crease(f"M{4 * s} -29 Q{13 * s} -24 {23 * s} -30") + f'<path d="M{6 * s} -41 Q{12 * s} -45 {19 * s} -41" fill="none" stroke="{lighten(thigh, 0.2)}" stroke-width="3"/>'
        out.append(("lap_chair", one(1) + one(-1)))
    return "".join(f'<g id="{i}" display="none"><g transform="scale({sh / 30:.3f} 1)">{body}</g></g>' for i, body in out)


# hands in their own coordinates: palm centre at 0,0, fingers down, thumb toward the body (mirrored for the other side);
# stage.html shows the one the gesture needs (hanging, spread, closed)
HANDS = {
    "rest": '<path d="M-6 -3 Q-11 0 -10.500 5 Q-9.500 8.500 -7 6 Q-6.600 3 -4 2 Z"/><path d="M-6.500 -7 L-7 4 Q-7.400 11.500 -4.700 12 Q-2.500 12.300 -2.400 9 Q-2.200 13.600 0.200 13.600 Q2.500 13.600 2.600 9.200 Q3.200 12.400 5 11.600 Q7.400 10.600 7 3.500 L6.500 -7 Z"/><path d="M-2.400 9.500 L-2.300 4.500 M2.600 9.600 L2.500 4.800" fill="none" stroke-width="1.5"/>',
    "open": '<path d="M-6 -7 L-7 0 L-14 2.500 Q-17 4.500 -14.500 7 Q-12.500 8 -7 6.500 L-10.500 15 Q-10.800 18.500 -7.800 18.200 Q-6 17.800 -3.400 9.500 L-3 18.500 Q-2 21.500 0.300 20 Q1.200 19 1 9.500 L4.200 17.600 Q6.400 20 8 17.800 Q8.500 16 5.200 8.200 L10.500 13.500 Q13.500 14.500 13.600 11.800 Q13 9.500 7 2 L6.500 -7 Z"/>',
    "fist": '<path d="M-6.500 -7 L-8 2 Q-8 9.500 -1 9.800 Q8 10 8 2 L6.500 -7 Z"/><path d="M-8 2 Q-3 6.500 3 3.500 M-3.500 9.500 L-3 6 M1 9.800 L1 5.800 M5 9 L4.600 5" fill="none" stroke-width="1.5"/>',
}


def character(kind: str, robe: str, shade: str, acc: str, skin: str, length: str, genre: str = "lore") -> str:
    hair = HAIR["brown"] if kind in ("jesus", "shepherd") else HAIR["dark"]
    back, top, beard, held, waist, behind = [], [], "", "", "", ""  # behind: drawn first inside the torso (capes)
    front, hand_r, wide, eyes, rest, pants = "", 8, 1.0, (WHITE, INK), None, shade
    blush_off = kind in ("mephisto", "lion", "old_lion", "lioness", "shadow", "mk1", "ironman", "monger")
    if kind in ("jesus", "master", "buddha"):  # a thin gold nimbus and its glow behind the head
        back.append(f'<circle cx="0" cy="-142" r="66" fill="{PAL["glow"]}" opacity="0.28" stroke="none"/><circle cx="0" cy="-142" r="60" fill="{PAL["glow"]}" opacity="0.3" stroke="none"/>'
                    f'<circle cx="0" cy="-142" r="60" fill="none" stroke="{PAL["gold"]}" stroke-width="3"/>')
    if kind == "jesus":
        back.append(f'<path d="M-46 -150 Q-50 -92 -40 -84 L40 -84 Q50 -92 46 -150 Z" fill="{hair}"/>')
        top.append(f'<path d="M-46 -146 Q-44 -186 0 -184 Q44 -186 46 -146 Q30 -168 0 -164 Q-30 -168 -46 -146 Z" fill="{hair}"/>')
        beard = f'<path d="M-40 -128 Q-40 -92 0 -86 Q40 -92 40 -128 Q22 -108 0 -108 Q-22 -108 -40 -128 Z" fill="{hair}"/>'
    if kind in ("woman", "shepherd"):
        back.append(f'<path d="M-54 -150 Q-56 -192 0 -192 Q56 -192 54 -150 L56 -92 Q0 -82 -56 -92 Z" fill="{acc}"/>')
        top.append(f'<path d="M-48 -158 Q-40 -192 0 -192 Q40 -192 48 -158 Q24 -176 0 -176 Q-24 -176 -48 -158 Z" '
                   f'fill="{acc}"/>')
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
    if kind == "shepherd":
        beard = f'<path d="M-38 -126 Q-36 -98 0 -92 Q36 -98 38 -126 Q20 -108 0 -108 Q-20 -108 -38 -126 Z" fill="{hair}"/>'
        held = f'<path d="M5 -40 L5 -210 Q5 -232 24 -226" fill="none" stroke="{PAL["wood"]}" stroke-width="7"/>'
    if kind == "samurai":
        top.append(f'<path d="M-46 -146 Q-46 -186 0 -186 Q46 -186 46 -146 Q24 -160 0 -158 Q-24 -160 -46 -146 Z" fill="{hair}"/>'
                   f'<path d="M-6 -186 Q0 -204 6 -186 Z" fill="{hair}"/><circle cx="0" cy="-200" r="7" fill="{hair}"/>')
        waist = f'<path d="M-40 -40 L44 -64" stroke="{acc}" stroke-width="7"/><path d="M-40 -40 L-30 -43" stroke="{INK}" stroke-width="8"/>'
    hat = lambda w, h, col, brim: (f'<path d="M-{w} -172 L-{w - 3} -{172 + h} Q0 -{176 + h} {w - 3} -{172 + h} L{w} -172 Z" fill="{col}"/>'
                                   f'<ellipse cx="0" cy="-172" rx="{brim}" ry="8" fill="{col}"/>')
    whiskers = lambda col: f'<path d="M-46 -150 Q-50 -120 -36 -110 L-34 -140 Z M46 -150 Q50 -120 36 -110 L34 -140 Z" fill="{col}"/>'
    if kind == "workman":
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
    if kind == "victor":  # young Victor von Doom at university: black hair swept back, dark suit, green tie
        top.append(f'<path d="M-46 -146 Q-48 -192 0 -192 Q48 -192 46 -146 Q40 -174 6 -172 Q-30 -180 -46 -146 Z" fill="{HAIR["dark"]}"/>')
        waist = f'<path d="M-12 -101 L0 -84 L12 -101 Z" fill="{acc}"/><path d="M-3 -99 L3 -99 L5 -70 L0 -64 L-5 -70 Z" fill="#2a5e34"/>'
    if kind == "mephisto":  # lord of a hell: red skin, black hair swept into horns, a towering collar, yellow eyes
        behind = (f'<path d="M-34 -104 Q-90 -50 -84 -4 L84 -4 Q90 -50 34 -104 Z" fill="{robe}"/>'
                  f'<path d="M-30 -98 Q-72 -50 -68 -8 L68 -8 Q72 -50 30 -98 Z" fill="{acc}" stroke="none"/>')
        back.insert(0, f'<path d="M-34 -98 L-86 -200 L-60 -150 L-46 -214 L-20 -110 Z M34 -98 L86 -200 L60 -150 L46 -214 L20 -110 Z" fill="{robe}"/>')
        top.append(f'<path d="M-42 -142 L-70 -170 L-38 -156 Z M42 -142 L70 -170 L38 -156 Z" fill="{skin}"/>'
                   f'<path d="M-46 -150 Q-50 -188 -30 -196 L-40 -232 L-8 -190 Q0 -192 8 -190 L40 -232 L30 -196 Q50 -188 46 -150 Q24 -172 0 -164 Q-24 -172 -46 -150 Z" fill="#14100f"/>')
        eyes, rest = ("#ffe14a", "#1a0f12"), '<path d="M-14 -118 Q-4 -110 0 -112 Q8 -110 16 -120" fill="none" stroke-width="2"/>'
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
    if kind == "theseus":
        top.append(f'<path d="M-46 -146 Q-48 -192 0 -192 Q48 -192 46 -146 L38 -160 L26 -150 L12 -164 L-4 -152 L-20 -164 L-34 -150 Z" fill="{HAIR["dark"]}"/>'
                   f'<path d="M-46 -158 Q0 -172 46 -158" fill="none" stroke="{acc}" stroke-width="5"/>')
        behind = f'<path d="M-32 -100 L-56 -6 L56 -6 L32 -100 Z" fill="{acc}"/>'
        waist = f'<path d="M-36 -44 L36 -44" stroke="#8a5a2a" stroke-width="6"/>'
        held = f'<path d="M5 -40 L5 -130" stroke="#c8ccd2" stroke-width="6"/><path d="M-5 -46 L15 -46" stroke="#8a5a2a" stroke-width="5"/>'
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
    if look := cast.looks(kind, robe, shade, acc, skin):  # a person drawn for one story (cast.py)
        back.append(look.get("back", "")); top.append(look.get("top", ""))
        beard, front, waist, behind, held = (look.get(k, "") for k in ("beard", "front", "waist", "behind", "held"))
        wide, hand_r, pants, eyes, blush_off = look.get("wide", 1.0), look.get("hand", 8), look.get("pants", shade), look.get("eyes", eyes), look.get("bare", False)
    female = kind in FEMALE
    kb, kx, ky, sh = BUILD[genre]
    sw = round(SW / kb, 2)  # the same line whatever the build's scale
    dark, deep, light = darken(robe, 0.14), darken(robe, 0.26), lighten(robe, 0.14)
    if length == "long":  # a robe: waist, then folds spreading to a swinging hem
        w = 24 if female else 28
        outline = (f'M-30 -98 Q0 -105 30 -98 Q33 -84 {w} -62 Q36 -34 43 -8 Q34 -2 22 -5 Q10 -1 -2 -4 Q-16 -1 -24 -5 Q-36 -2 -43 -8 Q-36 -34 -{w} -62 Q-33 -84 -30 -98 Z')
        folds = (f'<path d="M14 -101 Q24 -100 30 -98 Q33 -84 {w} -62 Q36 -34 43 -8 Q34 -2 24 -5 Q20 -40 14 -62 Q18 -84 14 -101 Z" fill="{dark}"/>'
                 f'<path d="M-6 -58 Q-4 -30 2 -4 L-8 -3 Q-12 -30 -6 -58 Z M10 -56 Q16 -30 22 -5 L14 -4 Q10 -32 10 -56 Z M-18 -58 Q-24 -30 -24 -5 L-31 -3.500 Q-28 -32 -18 -58 Z" fill="{deep}" opacity="0.55"/>'
                 f'<path d="M-27 -94 Q-30 -80 -25 -62 Q-33 -36 -39 -10 L-34 -8 Q-28 -38 -21 -62 Q-25 -80 -22 -97 Z" fill="{light}" opacity="0.7"/>')
    elif length == "suit":  # modern clothes: shoulders, a waist, and trousers that start at the hips
        w, h = (22, 27) if female else (27, 27)
        outline = f'M-31 -98 Q0 -105 31 -98 Q35 -90 33 -80 Q{w + 4} -62 {w} -54 Q{w} -46 {h} -36 Q0 -31 -{h} -36 Q-{w} -46 -{w} -54 Q-{w + 4} -62 -33 -80 Q-35 -90 -31 -98 Z'
        folds = (f'<path d="M14 -101 Q24 -100 31 -98 Q35 -90 33 -80 Q{w + 4} -62 {w} -54 Q{w} -46 {h} -36 Q18 -34 12 -33 Q20 -70 14 -101 Z" fill="{dark}"/>'
                 f'<path d="M-{w} -54 Q-10 -48 -2 -50 Q-12 -44 -{w} -47 Z M{w} -56 Q12 -50 6 -52 Q14 -46 {w} -48 Z" fill="{deep}" opacity="0.6"/>'
                 f'<path d="M-29 -94 Q-32 -82 -25 -62 L-21 -62 Q-27 -80 -24 -97 Z" fill="{light}" opacity="0.7"/>')
    else:  # a belted tunic
        w = 25 if female else 29
        outline = f'M-30 -98 Q0 -105 30 -98 Q34 -84 {w} -58 Q36 -42 39 -27 Q28 -20 14 -23 Q0 -18 -14 -23 Q-28 -20 -39 -27 Q-36 -42 -{w} -58 Q-34 -84 -30 -98 Z'
        folds = (f'<path d="M14 -101 Q24 -100 30 -98 Q34 -84 {w} -58 Q36 -42 39 -27 Q30 -21 22 -22 Q20 -44 14 -58 Q18 -84 14 -101 Z" fill="{dark}"/>'
                 f'<path d="M-8 -56 Q-8 -36 -4 -21 L-13 -22 Q-14 -38 -8 -56 Z M9 -54 Q14 -38 17 -22 L10 -22 Q8 -38 9 -54 Z M-19 -56 Q-25 -40 -26 -23 L-32 -24 Q-28 -40 -19 -56 Z" fill="{deep}" opacity="0.55"/>'
                 f'<path d="M-27 -94 Q-31 -78 -26 -60 L-21 -60 Q-26 -78 -22 -97 Z" fill="{light}" opacity="0.7"/>')
    if kind in ("jesus", "master", "monk", "dancer"):  # a sash over one shoulder, narrow at the top, pleated
        folds += (f'<path d="M-24 -100 Q-14 -104 -6 -103 Q8 -60 34 -12 L14 -4 Q-6 -50 -24 -100 Z" fill="{acc}"/>'
                  f'<path d="M-16 -100 Q-2 -54 22 -8 M-10 -102 Q6 -56 29 -10" fill="none" stroke="{darken(acc, 0.22)}" stroke-width="1.8"/>')
    elif kind in ("man", "child", "seeker", "samurai", "shepherd"):
        folds += f'<path d="M-40 -60 Q0 -52 40 -60 L40 -52 Q0 -44 -40 -52 Z" fill="{shade}"/><path d="M8 -54 L12 -36 L17 -37 L14 -55 Z" fill="{darken(shade, 0.15)}"/>'
    if genre == "lore" and length != "long" or kind in ("man", "child", "seeker", "servant", "farmer", "workman"):
        folds += f'<path d="M-13 -102 Q0 -88 13 -102" fill="{darken(skin, 0.14)}"/>'  # an open collar
    clip = f"b-{genre}-{kind}-{robe[1:]}"
    body = (f'<g transform="scale({wide * sh / 30:.3f} 1)"><clipPath id="{clip}"><path d="{outline}"/></clipPath><path d="{outline}" fill="{robe}"/>'
            f'<g clip-path="url(#{clip})" stroke="none">{folds}</g><path d="{outline}" fill="none"/></g>')
    sleeve = {"long": 8.6, "short": 6.2, "suit": 5.8}[length]
    big = hand_r / 8 * (0.82 if genre == "gospel" else 1)
    thick = big ** 0.5

    def arm(s: int) -> str:
        side = "left" if s < 0 else "right"
        hands = "".join(f'<g id="hand_{side}_{k}"{"" if k == "rest" else " display=\"none\""} transform="translate({(sh + 9) * s} -42) scale({s * big:.2f} {big:.2f})">{v}</g>' for k, v in HANDS.items())
        crook = f'<path d="M{(sh + 1) * s} -73 Q{(sh + 5) * s} -70 {(sh + 11) * s} -71" fill="none" stroke="{deep}" stroke-width="1.8"/>' if length != "suit" else ""
        return (f'<g id="arm_{side}" data-pivot="{sh * s} -92">{limb(sh * s, -91, (sh + 6) * s, -65, 8.2 * thick, 6.8 * thick, shade)}{crook}'
                f'<g id="forearm_{side}" data-pivot="{(sh + 6) * s} -65">{held if s > 0 else ""}<g fill="{skin}" stroke-width="{sw * 0.8:.2f}">{hands}</g>'
                f'{limb((sh + 6) * s, -65, (sh + 8.6) * s, -51.5, 6.8 * thick, sleeve * thick, shade, True)}</g></g>')
    held = f'<g transform="translate({sh - 30} 0)">' + held.replace("M5 ", "M39 ").replace("L5 ", "L39 ").replace("Q5 ", "Q39 ").replace(" 24 -226", " 58 -226") + "</g>" if held else ""
    shoe = darken(pants, 0.45) if length == "suit" else "#4a3322" if genre != "lore" else "#2b2430"

    bare_leg = skin if genre == "gospel" and length == "short" and pants == shade else pants

    def leg(s: int) -> str:
        side = "left" if s < 0 else "right"
        return (f'<g id="leg_{side}" data-pivot="{11 * s} -34"><g transform="scale({sh / 30:.3f} 1)"><path d="M{2 * s} -40 L{20 * s} -40 Q{20 * s} -22 {17 * s} -6 L{6 * s} -6 Q{5 * s} -22 {2 * s} -36 Z" fill="{bare_leg}"/>'
                f'<path d="M{3 * s} 0 L{3.5 * s} -6 Q{10 * s} -9 {17 * s} -7 Q{25 * s} -5 {25 * s} 0 Z" fill="{shoe}"/></g></g>')
    hips = f'<path d="M-26 -46 L26 -46 L21 -30 Q0 -25 -21 -30 Z" fill="{pants}" transform="scale({sh / 30:.3f} 1)"/>' if length == "suit" else ""
    legs = f'<g id="legs">{leg(-1)}{leg(1)}{hips}</g>'
    laps = lap(length, robe, bare_leg, shoe, kb, sh)
    deco = f'<g clip-path="url(#{clip})">{waist}</g>' if waist and not blush_off and "circle" not in waist and kind not in ("emperor",) else waist
    neck = f'<path d="M-9 -106 L9 -106 L11 -95 Q0 -88 -11 -95 Z" fill="{darken(skin, 0.18)}" stroke="none"/>'
    torso = f'<g id="torso" data-pivot="0 -30"><g transform="scale({sh / 30:.3f} 1)">{behind}</g>{body}<g transform="scale({sh / 30:.3f} 1)">{deco}</g>{neck}{laps}</g>'
    face, nose = face_groups(genre, skin, *eyes, female=female, brow=BROWS.get(kind, INK), iris=cast.IRIS.get(kind, "#6b4426"), young=kind in cast.YOUNG)
    if rest:  # a character's own resting mouth (the sneer)
        face = re.sub(r'(<g id="mouth_X"[^>]*>).*?</g></g>', lambda m: m.group(1) + rest + "</g>", face)
    blush = '' if blush_off or genre == "gospel" else f'<g fill="#e8705e" opacity="{0.4 if genre == "zen" else 0.22}" stroke="none"><ellipse cx="-31" cy="-121" rx="8" ry="5"/><ellipse cx="31" cy="-121" rx="8" ry="5"/></g>'
    cheek, chin = (40, -93) if female else (43, -92)
    skull = f'M-46 -144 Q-47 -181 0 -181 Q47 -181 46 -144 Q46 -124 {cheek} -114 Q34 {chin} 0 {chin} Q-34 {chin} -{cheek} -114 Q-46 -124 -46 -144 Z'
    tone = darken(skin, 0.13)
    ears = "" if blush_off else "".join(f'<ellipse cx="{46 * e}" cy="-134" rx="{9 if genre == "zen" else 7}" ry="{13 if genre == "zen" else 9}" fill="{tone}"/>' for e in (-1, 1))
    cid = f"h-{genre}-{kind}-{skin[1:]}"
    head = (f'<g id="head" data-pivot="0 -96"><g transform="translate(0 -96) scale({kx / kb:.3f} {ky / kb:.3f}) translate(0 96)" stroke-width="{SW / ((kx + ky) / 2):.2f}">{"".join(back)}{ears}'
            f'<clipPath id="{cid}"><path d="{skull}"/></clipPath><path d="{skull}" fill="{tone}"/>'
            f'<g clip-path="url(#{cid})"><path d="{skull}" transform="translate(-5 -3)" fill="{skin}" stroke="none"/></g>'
            f'<path d="{skull}" fill="none"/>{blush}{beard}{"".join(top)}{"" if blush_off else nose}{face}{front}</g></g>')
    return svg("-130 -240 260 250",
               f'<g id="char_root" data-pivot="0 0" stroke="{LINE}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round">'
               f'<g transform="scale({kb})">{legs}{torso}{head}<g id="arms" data-pivot="0 -30">{arm(-1)}{arm(1)}</g></g></g>')  # hands pass in front of a beard


# ---------------------------------------------------------------- props (base at 0,0 unless sky objects)
def g(body: str, sw: float = SW) -> str:
    return f'<g stroke="{LINE}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round">{body}</g>'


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


def houses(xs, y, s, seed):
    r = rng(seed)
    return "".join(f'<g transform="translate({x} {y}) scale({s * (0.8 + 0.4 * r()):.2f})">{PROPS["house"][1]}</g>' for x in xs)


def bamboo(xs, y):
    return "".join(f'<g class="sway" data-p="{x} {y}" stroke="{INK}" stroke-width="3"><path d="M{x} {y} L{x} {y - 420}" stroke="#7da55a" stroke-width="16"/>'
                   + "".join(f'<path d="M{x - 9} {y - k} L{x + 9} {y - k}"/>' for k in range(60, 420, 70))
                   + f'<path d="M{x} {y - 300} q40 -10 60 10 q-30 6 -60 -10 Z" fill="{PAL["leaf"]}"/></g>' for x in xs)


LANDS: dict[str, tuple[str, str, str]] = {}  # land: (far, mid, near)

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

# interiors: the back wall hides the sky entirely

# the custom videos' places: a Judean banquet hall; Latveria (Doctor Doom), his throne room, a laboratory, Mephisto's realm,
# the multiverse, New York
def stars(n: int, seed: int, y1: int = 860) -> str:
    r = rng(seed)
    return "".join(f'<circle cx="{r() * 2400:.0f}" cy="{r() * y1:.0f}" r="{1 + 2.4 * r():.1f}" fill="{WHITE}" opacity="{0.4 + 0.6 * r():.2f}"/>' for _ in range(n))


def lamps(xs, y: int) -> str:  # hanging oil lamps on chains, glowing
    return "".join(f'<path d="M{x} 0 L{x} {y - 30}" stroke="#3a2a1e" stroke-width="3"/><circle cx="{x}" cy="{y}" r="60" fill="{PAL["glow"]}" opacity="0.35"/>'
                   f'<g stroke="{INK}" stroke-width="3"><path d="M{x - 30} {y - 10} Q{x} {y + 26} {x + 30} {y - 10} Z" fill="{PAL["wood"]}"/>'
                   f'<path d="M{x + 26} {y - 14} Q{x + 34} {y - 40} {x + 40} {y - 20} Q{x + 36} {y - 10} {x + 26} {y - 14} Z" fill="{PAL["gold"]}"/></g>' for x in xs)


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
    kit.R(-40, 750, 2480, 170, "#5c677e", kit.N) + kit.skyline(-40, 2440, 760, 5, "#6a7690", "#ffe9a8", 240, 600)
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
    "crown": ("-60 -70 120 74", g(f'<path d="M-46 0 L-52 -56 L-24 -28 L0 -64 L24 -28 L52 -56 L46 0 Z" fill="{P["gold"]}"/><circle cx="0" cy="-20" r="7" fill="#c0392b"/>'), "0 0"),
    "portal": ("-170 -360 340 364", f'<ellipse cx="0" cy="-180" rx="150" ry="170" fill="#9fd8ff" opacity="0.3"/>'
               + g(f'<ellipse cx="0" cy="-180" rx="140" ry="160" fill="none" stroke="#5a6470" stroke-width="30"/><ellipse cx="0" cy="-180" rx="140" ry="160" fill="none"/>'
                   '<ellipse cx="0" cy="-180" rx="100" ry="120" fill="#c8f0ff" opacity="0.5"/><path d="M-60 0 L-40 -30 L40 -30 L60 0 Z" fill="#5a6470"/>'), "0 0"),
})


PROPS.update({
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
wheel = lambda x, r: kit.wheel(x, -r, r, "#3a3a40", STEEL)  # turns as it rolls (stage.html)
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
                                          f'<path d="M-184 -110 L-176 -50" stroke="{INK}" stroke-width="6"/><g class="rotor" data-c="30 -142"><path d="M-190 -146 L190 -138" stroke="#3a3a40" stroke-width="6"/></g>'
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
    # supports: what a raised lamp or camera stands on (adapt.settle), scaled to the height it needs; top at y=-300 / -180
    "stand": ("-30 -302 60 304", g(f'<path d="M-26 0 Q-26 -12 -8 -14 L8 -14 Q26 -12 26 0 Z" fill="{P["wood_dark"]}"/><path d="M-5 -14 L-5 -290 L5 -290 L5 -14 Z" fill="{P["wood"]}"/>'
              f'<ellipse cx="0" cy="-110" rx="9" ry="5" fill="{P["wood_dark"]}"/><ellipse cx="0" cy="-210" rx="9" ry="5" fill="{P["wood_dark"]}"/>'
              '<path d="M-22 -292 L22 -292 L16 -300 L-16 -300 Z" fill="#b08624"/>'), "0 0"),
    "tripod": ("-56 -182 112 184", g('<path d="M0 -168 L-50 0 M0 -168 L50 0 M0 -168 L0 0" fill="none" stroke="#3a3a40" stroke-width="6"/>'
               '<path d="M-20 -180 L20 -180 L20 -168 L-20 -168 Z" fill="#2c3440"/><path d="M-8 -120 L8 -120" stroke="#3a3a40" stroke-width="5"/>'), "0 0"),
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

LANDS["desert_lore"] = (  # the desert in the lore look: tall crags at the sides, a telegraph line along the road
    LANDS["desert"][0] + crag(420, 720, 300, 500, "#c99a70", "#a8805a") + crag(1990, 720, 280, 440, "#c99a70", "#a8805a"),
    LANDS["desert"][1] + "".join(kit.post(x, 300, "power", y=790) for x in (520, 1040, 1560, 2080)) + "".join(kit.wires(a, b, 510, 3, "#3a3440", 30) for a, b in ((-40, 520), (520, 1040), (1040, 1560), (1560, 2080), (2080, 2440))),
    LANDS["desert"][2],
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
LANDS["isle"] = (  # an empty island far out at sea: open water to the horizon, bare rock and scrub, a sandy shore
    f'<path d="M0 640 L2400 640 L2400 1080 L0 1080 Z" fill="#2f6fa8"/>' + ridge(650, 50, 3, 56, "#7a9a8a", bottom=652)
    + '<g class="ripple">' + "".join(f'<path d="M{x} {y} q30 -12 60 0" fill="none" stroke="#a8d0ec" stroke-width="4"/>' for x, y in ((r * 233 % 2400, 690 + r * 41 % 120) for r in range(1, 30))) + '</g>',
    ridge(780, 120, 4, 57, "#c9b48e", True) + crag(560, 800, 380, 170, "#a89a86", "#86796a") + crag(1840, 790, 300, 130, "#a89a86", "#86796a")
    + scatter("bush", (1100, 1350), 790, 0.9) + scrub(26, 770, 840, 59, "#8a9a5a"),
    f'<path d="M0 850 L2400 850 L2400 1080 L0 1080 Z" fill="#d8c08a" stroke="{INK}" stroke-width="{BG_SW}"/>' + scatter("rock", (240, 2160), 880, 0.9) + tufts(880, 1060, 30, 58, "#a8925a"),
)

LANDS["isle_lore"] = (  # the island in the lore look: a lighthouse on the far point, a ship's lights, the moon's path, palms framing it
    LANDS["isle"][0] + sets_lore.inkclouds(575, "#c9d3ea", 21, 6, 0.55, 25) + '<path d="M1300 642 Q1600 590 1960 642 Z" fill="#4f6a66"/>' + "".join(kit.C(x, 628 + (x * 7) % 10, 3.5, "#ffe9a0", kit.N) for x in range(1440, 1840, 34))
    + '<path d="M-20 660 Q180 560 560 652 Z" fill="#5f7a70"/>' + kit.block(330, 470, 44, 186, "#e8e2d4") + "".join(kit.R(330, y, 44, 22, "#b5483a", kit.N) for y in (500, 560, 620))
    + kit.R(322, 446, 60, 26, "#3a3f48") + kit.C(352, 458, 13, "#fff1b2", kit.N) + "".join(kit.P(f"M352 458 L{x} {458 - (x - 352) * .11:.0f} L{x} {458 + (x - 352) * .11:.0f} Z", "#fff1b2", f'{kit.N} opacity=".035"') for x in range(700, 2600, 240))
    + kit.G(kit.P("M1820 640 h240 l-30 22 h-190 Z", "#3a3f48") + kit.R(1880, 612, 90, 28, "#e8e2d4") + kit.S("M1925 612 V570", "#3a3f48", 5)) + "".join(kit.C(x, 626, 4, "#ffe9a0", kit.N) for x in (1892, 1912, 1932, 1952))
    + kit.G(kit.R(1180, 672, 330, 14, "#8a6a4a") + "".join(kit.R(x, 680, 10, 40, "#6a4a32") for x in range(1190, 1510, 64))) + kit.boat(1450, 200, "#a8563a", 684),  # a jetty, a boat tied up
    LANDS["isle"][1] + "".join(kit.tree(x, "palm", h, "#4f7a4a", y=kit.FOOT, seed=x) for x, h in ((300, 560), (720, 440), (1720, 480), (2120, 560)))
    + kit.house(1060, "cabin", 260, 170, "#c9a06a", "#6a4a32", 712, seed=31) + "".join(kit.S(f"M{x} 712 V760", "#6a4a32", 8) for x in (950, 1170))  # a bungalow up on the dune
    + "".join(kit.G(kit.S(f"M{x} 780 V600", "#6a4a32", 8)) + kit.sway(x, 600, kit.P(f"M{x - 14} 600 q0 -30 14 -52 q14 22 14 52 Z", "#f5b54a") + kit.P(f"M{x - 6} 600 q0 -16 6 -26 q6 10 6 26 Z", "#fff1b2", kit.N)) for x in (860, 1300)),  # torches
    LANDS["isle"][2] + sets_lore.beach(17),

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
    + "".join(f'<path d="M{x} 120 L{x - 60} 0 L{x + 60} 0 Z" fill="#fff6d0" opacity="0.08"/><circle cx="{x}" cy="110" r="16" fill="#fff2b0"/>' for x in range(200, 2400, 400))
    + kit.S("M-20 60 H2420 M-20 96 H2420", "#8a8a90", 6) + "".join(kit.S(f"M{x} 60 L{x + 40} 96", "#8a8a90", 3) for x in range(-20, 2420, 40))  # the lighting truss
    + "".join(kit.G(kit.R(x - 22, 96, 44, 44, "#2a2e36") + kit.C(x, 140, 14, "#fff2b0")) + kit.P(f"M{x - 14} 150 L{x - 150} 780 H{x + 150} L{x + 14} 150 Z", "#fff6d0", f'{kit.N} opacity=".07"') for x in (400, 800, 1600, 2000)),
    f'<g stroke="{INK}" stroke-width="{BG_SW}" stroke-linejoin="round"><path d="M300 760 L300 240 L2100 240 L2100 760 Z" fill="#3e5a86"/>'
    + "".join(f'<rect x="{x}" y="{y}" width="160" height="90" rx="10" fill="#5f84bd" stroke-width="4"/><circle cx="{x + 80}" cy="{y + 45}" r="24" fill="none" stroke="#e8f0fb" stroke-width="7"/><path d="M{x + 80} {y + 27}l5 12 13 1-10 8 3 13-11-7-11 7 3-13-10-8 13-1z" fill="#e8f0fb" stroke="none"/>' for x in range(340, 2060, 200) for y in (280, 420, 560))
    + "".join(f'<path d="M{x} 860 L{x} 300" stroke="#8a8a90" stroke-width="8"/><g class="sway" data-p="{x} 310"><path d="M{x} 310 L{x + 110} 320 L{x + 104} 420 L{x} 410 Z" fill="{c}"/><path d="M{x} 345 L{x + 108} 355 M{x} 380 L{x + 106} 390" stroke="#f4f4f4" stroke-width="10"/></g>' for x, c in ((120, "#c0392b"), (960, "#2a4f8a"), (1440, "#2a4f8a"), (2200, "#c0392b")))
    + '<path d="M200 860 L220 800 L2180 800 L2200 860 Z" fill="#46505e"/><path d="M1110 800 L1130 640 L1270 640 L1290 800 Z" fill="#5a4636"/><path d="M1120 640 L1280 640 L1280 620 L1120 620 Z" fill="#7a5e48"/>'
    + '<circle cx="1200" cy="720" r="34" fill="#c9d6ea" stroke-width="3"/><path d="M1180 620 L1170 580 M1220 620 L1230 580" stroke-width="4"/></g>',
    f'<rect y="850" width="2400" height="230" fill="#3a3e48" stroke="{INK}" stroke-width="{BG_SW}"/>'
    + "".join(f'<path d="M{x} 1080 L{x} 1000 Q{x + 40} 980 {x + 80} 1000 L{x + 80} 1080" fill="#2a2e36" stroke="{INK}" stroke-width="3"/>' for x in range(30, 2400, 130))
    + "".join(kit.G(kit.S(f"M{x} 930 L{x - 40} 1050 M{x} 930 L{x + 40} 1050 M{x} 930 V1050", "#3a3f48", 6) + kit.R(x - 50, 870, 100, 60, "#30343c") + kit.C(x + d * 56, 900, 22, "#4a5a70") + kit.R(x - 40, 850, 40, 20, "#30343c")) for x, d in ((90, 1), (2310, -1))),  # TV cameras at the edges
)

LANDS["room_lore"] = (  # a modern family home: a big window on the suburb, a sofa, lamp, shelves, framed photos, a TV
    '<path d="M-20 -20 L2420 -20 L2420 870 L-20 870 Z M1500 180 L1500 580 L2060 580 L2060 180 Z" fill="#d9cdb8" fill-rule="evenodd"/><rect y="640" width="2400" height="220" fill="#c9bca4"/><path d="M0 640 L2400 640" stroke="#a89a80" stroke-width="6"/>'
    + "".join(f'<path transform="translate({x} {y})" d="M0-24q15 13 0 28q-15-13 0-28M0 4v22M0 14q13-2 18-15M0 14q-13-2-18-15" fill="none" stroke="#a8946f" stroke-width="5" stroke-linecap="round"/>'
              for j, y in enumerate(range(96, 620, 88)) for x in range(40 + 52 * (j % 2), 2400, 104) if not 1460 < x < 2100 or not 140 < y < 620) +  # wallpaper: a sprig, half-drop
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
    + scatter("plant", [470], 860, 1.4) + kit.S("M-20 36 H2420", "#f4f0e6", 14) + kit.S("M-20 48 H2420", "#a89a80", 4)  # crown moulding
    + kit.G(kit.C(1300, 230, 46, "#f4f0e6") + kit.S("M1300 230 V200 M1300 230 L1322 242", "#2b2118", 5)) + kit.hang(1010, 170, "pendant", "#e8b84a")  # a wall clock, a pendant lamp
    + kit.curtain(1420, 1530, "#b5543a", 640, 4) + kit.curtain(2030, 2140, "#b5543a", 640, 4)
    + "".join(kit.S(f"M{x} 652 V850", "#a89a80", 4) for x in range(30, 2400, 64) if not 560 < x < 1200),  # the panelled dado
    f'<rect y="850" width="2400" height="230" fill="#b08a62" stroke="{INK}" stroke-width="{BG_SW}"/>'
    + "".join(f'<path d="M0 {y} L2400 {y}" stroke="#8e6c48" stroke-width="3"/>' for y in range(890, 1080, 45))
    + '<ellipse cx="860" cy="960" rx="420" ry="60" fill="#a8463a" stroke="#2b2118" stroke-width="3"/><ellipse cx="860" cy="960" rx="360" ry="44" fill="none" stroke="#e8c050" stroke-width="4"/>'
    + kit.table(860, 260, 60, "#6e5a46", y=905) + kit.plant(1480, 170, "#527b62", y=880),
)


LANDS["room"] = (  # a Judean house: plastered walls under ceiling beams, a lamp niche, a lattice window, a loom, jars, mats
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


def arch(x, y0, y1, w):  # a pointed arch opening from the sill y1 up to its point near y0
    return f'M{x - w / 2} {y1} L{x - w / 2} {y0 + w * 0.45:.0f} Q{x - w / 2} {y0 + w * 0.12:.0f} {x} {y0} Q{x + w / 2} {y0 + w * 0.12:.0f} {x + w / 2} {y0 + w * 0.45:.0f} L{x + w / 2} {y1} Z'


LANDS["palace"] = (  # a Near-Eastern palace hall: a tiled frieze, pointed arches onto a city of domes, a canopied dais, lamps
    '<rect width="2400" height="870" fill="#e8d6b0"/><rect width="2400" height="140" fill="#2a5a78"/>'
    + "".join(f'<path d="M{x} 30 L{x + 40} 70 L{x} 110 L{x - 40} 70 Z" fill="#e8c050"/><circle cx="{x}" cy="70" r="10" fill="#2a5a78"/>' for x in range(60, 2400, 120))
    + '<path d="M0 140 L2400 140" stroke="#e8c050" stroke-width="8"/>'
    + "".join(f'<path d="{arch(x, 290, 690, 280)}" fill="#bcd6e4"/><path d="M{x - 140} 690 L{x - 140} 660 L{x - 60} 660 L{x - 60} 640 L{x + 140} 640 L{x + 140} 690 Z" fill="#d8c7a2"/>'
              f'<path d="M{x - 70} 650 A70 70 0 0 1 {x + 70} 650 Z" fill="#cdb48a"/><path d="M{x} 580 L{x} 560" stroke="#b08624" stroke-width="4"/>'
              f'<rect x="{x + 88}" y="520" width="22" height="130" fill="#d8c7a2"/><path d="M{x + 84} 520 L{x + 99} 494 L{x + 114} 520 Z" fill="#cdb48a"/>'
              f'<path d="{arch(x, 290, 690, 280)}" fill="none" stroke="#2a5a78" stroke-width="18"/><path d="{arch(x, 290, 690, 280)}" fill="none" stroke="{INK}" stroke-width="4"/>'
              for x in (330, 870, 1530, 2070))
    + f'<path d="M0 690 L2400 690 L2400 870 L0 870 Z" fill="#2f7a86"/>' + "".join(f'<path d="M{x} 690 L{x} 870" stroke="#5aa0a8" stroke-width="3"/>' for x in range(40, 2400, 60))
    + "".join(f'<path d="M0 {y} L2400 {y}" stroke="#5aa0a8" stroke-width="3"/>' for y in (750, 810)) + '<path d="M0 690 L2400 690" stroke="#e8c050" stroke-width="8"/>',
    f'<g stroke="{INK}" stroke-width="{BG_SW}" stroke-linejoin="round">'
    + "".join(f'<path d="M{x - 24} 860 L{x - 24} 440 L{x + 24} 440 L{x + 24} 860 Z" fill="#f2e6cc"/><path d="M{x - 40} 412 L{x + 40} 412 L{x + 28} 444 L{x - 28} 444 Z" fill="{P["gold"]}"/>'
              f'<path d="M{x - 38} 860 L{x - 38} 826 L{x + 38} 826 L{x + 38} 860 Z" fill="#d8c49a"/>' for x in (600, 1800))
    + '<path d="M820 860 L840 820 L1560 820 L1580 860 Z" fill="#7a2a36"/><path d="M880 820 L896 790 L1504 790 L1520 820 Z" fill="#8e3240"/>'
    + '<path d="M934 790 L934 470 L946 470 L946 790 Z M1454 790 L1454 470 L1466 470 L1466 790 Z" fill="#b08624"/>'
    + '<path d="M900 480 Q1200 400 1500 480 L1500 520 Q1200 444 900 520 Z" fill="#2a5a78"/><path d="M900 520 Q1200 444 1500 520" fill="none" stroke="#e8c050" stroke-width="6"/>'
    + '<path d="M946 518 Q1000 600 960 690 L946 690 Z M1454 518 Q1400 600 1440 690 L1454 690 Z" fill="#a8323e"/>'
    + '<ellipse cx="1110" cy="772" rx="70" ry="24" fill="#e8c050"/><ellipse cx="1290" cy="772" rx="70" ry="24" fill="#c0503a"/></g>'
    + "".join(f'<g class="sway" data-p="{x} 140">{lamps((x,), 330)}</g>' for x in (330, 870, 1530, 2070))
    + scatter("jar", [250, 2150], 860, 1.3) + scatter("plant", [720, 1680], 860, 1.4),
    f'<path d="M0 850 L2400 850 L2400 1080 L0 1080 Z" fill="#e0d2b4" stroke="{INK}" stroke-width="{BG_SW}"/>'
    + "".join(f'<path d="M0 {y} L2400 {y}" stroke="#bfae8a" stroke-width="3"/>' for y in (884, 930, 990, 1060))
    + "".join(f'<path d="M{x} 850 l{(x - 1200) * 0.3:.0f} 230" stroke="#bfae8a" stroke-width="3"/>' for x in range(0, 2400, 160))
    + "".join(f'<path d="{star_path(x + 80 + (x + 80 - 1200) * 0.3 * (y - 850) / 230, y, 15, 6)}" fill="#2f7a86"/>' for x in range(0, 2400, 320) for y in (907, 1025))
    + '<path d="M1000 850 L1400 850 L1520 1080 L880 1080 Z" fill="#7a2a36" stroke="#2b2118" stroke-width="3"/><path d="M1030 850 L1370 850 L1480 1080 L920 1080 Z" fill="none" stroke="#e8c050" stroke-width="4"/>',
)
LANDS["hall_zen"] = (  # a farmhouse hall and kitchen: timber posts, whitewash, a moon window on bamboo, a clay stove with a wok
    '<rect width="2400" height="870" fill="#ece2cc"/><rect width="2400" height="140" fill="#5a4634"/>'
    + "".join(f'<path d="M{x} 140 L{x + 40} 0" stroke="#463628" stroke-width="10"/>' for x in range(0, 2400, 160))
    + "".join(f'<rect x="{x}" y="140" width="36" height="730" fill="#5a4634"/>' for x in (0, 620, 1180, 1760, 2364))
    + '<circle cx="900" cy="420" r="150" fill="#dfe8d8"/>' + "".join(f'<path d="M{x} 290 L{x + 6} 560" stroke="#7da55a" stroke-width="12"/>' for x in (820, 880, 960))
    + "".join(f'<path d="M{x} 380 Q{x + 30} 360 {x + 60} 372" fill="none" stroke="#5f8a3a" stroke-width="5"/>' for x in (826, 890))
    + '<circle cx="900" cy="420" r="150" fill="none" stroke="#5a4634" stroke-width="16"/>'
    + '<path d="M1400 240 L1520 240 L1520 560 L1400 560 Z" fill="#f6f0e0" stroke="#5a4634" stroke-width="5"/><path d="M1460 290 Q1430 380 1466 440 Q1484 490 1440 530" fill="none" stroke="#2b2118" stroke-width="5"/>',
    f'<g stroke="{INK}" stroke-width="{BG_SW}" stroke-linejoin="round">'
    + '<path d="M1640 860 L1640 690 Q1640 660 1670 660 L2160 660 Q2190 660 2190 690 L2190 860 Z" fill="#b8a48a"/>'
    + '<path d="M1700 860 L1700 790 Q1740 750 1780 790 L1780 860 Z M2010 860 L2010 790 Q2050 750 2090 790 L2090 860 Z" fill="#2b2118"/>'
    + '<path d="M1712 860 Q1724 820 1740 836 Q1752 812 1768 860 Z M2022 860 Q2034 820 2050 836 Q2062 812 2078 860 Z" fill="#e8772e" stroke="none"/>'
    + '<path d="M1670 664 Q1740 716 1810 664 Z M1980 664 Q2050 716 2120 664 Z" fill="#3a3a40"/>'
    + '<path d="M200 560 L640 560" stroke="#6e4a28" stroke-width="12"/><path d="M200 440 L640 440" stroke="#6e4a28" stroke-width="12"/></g>'
    + scatter("bowl", [250, 350, 450, 550], 554, 0.8) + scatter("jar", [280, 420, 560], 434, 0.7)
    + "".join(f'<g class="sway" data-p="{x} 660"><path d="M{x} 656 Q{x - 20} 610 {x} 570 Q{x + 20} 530 {x} 490" fill="none" stroke="#fbf7ee" stroke-width="10" opacity="0.6" stroke-linecap="round"/></g>' for x in (1740, 2050))
    + scatter("table", [1100], 860, 1.4) + scatter("teapot", [1060], 772, 0.9) + scatter("cup", [1160], 772, 0.8) + scatter("jar", [2260], 860, 1.2)
    + "".join(f'<g class="sway" data-p="{x} 140"><path d="M{x} 140 L{x} 200" stroke="#2b2118" stroke-width="3"/><ellipse cx="{x}" cy="240" rx="30" ry="40" fill="#d0402e" stroke="#2b2118" stroke-width="3"/>'
              f'<path d="M{x - 14} 282 L{x + 14} 282" stroke="#e8c050" stroke-width="5"/></g>' for x in (420, 1300)),
    f'<rect y="850" width="2400" height="230" fill="#b8a888" stroke="{INK}" stroke-width="{BG_SW}"/>'
    + "".join(f'<path d="M0 {y} L2400 {y}" stroke="#9a8a6a" stroke-width="3"/>' for y in (900, 965, 1040))
    + "".join(f'<path d="M{x + k % 2 * 90} {y0} L{x + k % 2 * 90} {y1}" stroke="#9a8a6a" stroke-width="3"/>'
              for k, (y0, y1) in enumerate(((850, 900), (900, 965), (965, 1040), (1040, 1080))) for x in range(0, 2400, 180)),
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

for _sets in (sets_gospel, sets_zen, sets_lore, props_story):  # each title's own places, one file per genre; the things in them
    assert not set(getattr(_sets, "SETS", {})) & set(LANDS) and not set(_sets.PROPS) & set(PROPS), "a set or prop is drawn twice"
    LANDS.update(getattr(_sets, "SETS", {}))
    for _name, (_vb, _body, _anchor) in _sets.PROPS.items():  # drawn at any size, filed at the size it has beside a person (BOXES)
        _x, _y, _w, _h = map(float, _vb.split())
        _k = _sets.BOXES[_name] / _h
        PROPS[_name] = (" ".join(f"{v * _k:.1f}" for v in (_x, _y, _w, _h)), f'<g transform="scale({_k:.3f})">{_body}</g>',
                        " ".join(f"{float(v) * _k:.1f}" for v in _anchor.split()))

RAGGED = ("man", "seeker", "beggar", "nasruddin")
# Marks a story needs on one person: the bishops of Nicaea (an eye lost, hands burnt useless), the risen Jesus's hands
SCARRED = {"crowd_bishops_2": "eye", "crowd_bishops_5": "eye", "crowd_bishops_3": "hands", "crowd_bishops_6": "hands", "jesus_risen": "wounds"}


def scar(art: str, kind: str) -> str:
    if kind == "eye":  # a patch over the near eye on a strap, above the eyes and brows (head units)
        patch = ('<path d="M-46 -147 L-30 -141 M-8 -143 L46 -158" fill="none" stroke="#2b2118" stroke-width="4.5"/>'
                 '<ellipse cx="-19" cy="-140" rx="15" ry="12.5" fill="#2b2118" stroke="none"/>')
        return art.replace('<g id="mouth_A"', patch + '<g id="mouth_A"', 1)
    mark = ('<path d="M-7.5 -4.5 L7.5 -4.5 L7.5 0.5 L-7.5 0.5 Z M-7.5 3.5 L7.5 3.5 L7.5 8.5 L-7.5 8.5 Z" fill="#f2ecdc" stroke-width="1.3"/>'
            if kind == "hands" else '<circle cx="0.5" cy="3" r="3.3" fill="#8e2b22" stroke="none"/>')  # bandages / a nail wound in each palm
    return re.sub(r'(<g id="hand_(?:left|right)_(?:rest|open|fist)"[^>]*>(?:(?!</g>).)*)(</g>)', lambda m: m.group(1) + mark + m.group(2), art)


def main() -> None:
    written, registry = 0, {}
    PEOPLE.update(cast.PEOPLE)
    people = {kind: (kind, *colours) for kind, colours in PEOPLE.items()}
    people |= {f"{k}_ragged": (k, "#8a7d66", "#6e624e", *PEOPLE[k][2:]) for k in RAGGED}  # the same person after hard times
    people["jesus_risen"] = people["jesus"]
    people["elder_ochre"] = ("elder", "#a8772e", "#8a5f22", *PEOPLE["elder"][2:])  # a second old master in the same film
    people["nasruddin_coat"] = ("nasruddin", "#a8242c", "#861c24", *PEOPLE["nasruddin"][2:])  # the coat they invited to the feast
    people |= {f"crowd_{i}": (base, robe, shade, *PEOPLE[base][2:]) for i, (base, robe, shade) in enumerate(CROWD, 1)}
    people |= {f"crowd_{kind}_{i}": (base, robe, shade, *PEOPLE[base][2:]) for kind, six in cast.CROWDS.items() for i, (base, robe, shade) in enumerate(six, 1)}
    for genre in GENRES:
        (ASSETS / "characters" / genre).mkdir(exist_ok=True)
        for name, look in people.items():
            art = character(*look, genre)
            if name.endswith("_ragged"):  # patches and a torn hem
                hem = -6 if look[5] == "long" else -24
                rags = (f'<path d="M-40 {hem} L-32 {hem + 9} L-24 {hem - 1} L-16 {hem + 11} L-8 {hem} L2 {hem + 10} L10 {hem - 1} L20 {hem + 12} L28 {hem} L38 {hem + 8} L42 {hem}" '
                        f'fill="#6e624e"/><path d="M-24 -84 L-8 -84 L-8 -68 L-24 -68 Z M10 -58 L24 -58 L24 -44 L10 -44 Z" fill="#a08a5e" stroke-width="1.6" stroke-dasharray="3 2"/>'
                        f'<path d="M-18 -60 L-10 -50 M16 -86 L22 -76" stroke="#4a4234" stroke-width="2"/>')
                art = art.replace('<g id="arm_left"', rags + '<g id="arm_left"', 1)
            if name == "nasruddin_coat":  # fur at the collar, down the front and round the hem, gold braid
                fur = "#e9dcc0"
                art = art.replace('<g id="arm_left"', f'<path d="M-34 -98 Q0 -84 34 -98 L36 -86 Q10 -74 8 -74 L9 -8 L-9 -8 L-8 -74 Q-10 -74 -36 -86 Z M-46 -18 Q0 -6 46 -18 L48 -5 Q0 7 -48 -5 Z" fill="{fur}"/>'
                                  '<path d="M-26 -64 L-12 -64 M-27 -50 L-12 -50 M-29 -36 L-12 -36 M26 -64 L12 -64 M27 -50 L12 -50 M29 -36 L12 -36" stroke="#e8b83a" stroke-width="3.4"/><g id="arm_left"', 1)
            if name in SCARRED:
                art = scar(art, SCARRED[name])
            (ASSETS / "characters" / genre / f"{name}.svg").write_text(art)
            written += 1
            registry.setdefault(name, registry_entry(art, dict(zip(("base", "robe", "shade", "accent", "skin", "length"), look))))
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
