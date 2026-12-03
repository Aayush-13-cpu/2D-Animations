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
    "mayor": ("#1d1d24", "#16161c", "#e0b040", "#ecc0a0", "long"),  # Lord Mayor: black gown, fur trim, gold chain
    "duke": ("#202838", "#1a2030", "#c9a640", "#ecc0a0", "short"),  # Wellington: dark coat, high collar, white hair, the nose
    "urchin": ("#7a5a3a", "#4a4f5a", "#d8c9a8", "#f0c090", "short"),  # Victorian boy: short jacket, flat cap
    "townsman": ("#3a3530", "#2c2824", "#c9b89a", "#e0ac7e", "long"),  # Prague Jewish quarter: long dark coat, flat hat, beard
    "townswoman": ("#5a3a3a", "#47302f", "#d8cfc0", "#e8b88e", "long"),  # dark dress, shawl, headscarf
    "emperor": ("#7a1f2a", "#5a1820", "#e0b040", "#ecc0a0", "long"),  # Rudolf II: crimson robe, white ruff, crown, beard
}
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
    }
    brows = {
        "neutral": '<path d="M-22 -161 Q-12 -165 -4 -161" fill="none"/><path d="M4 -161 Q12 -165 22 -161" fill="none"/>',
        "angry": '<path d="M-23 -166 L-3 -157" fill="none"/><path d="M23 -166 L3 -157" fill="none"/>',
        "worried": '<path d="M-22 -158 L-4 -166" fill="none"/><path d="M22 -158 L4 -166" fill="none"/>',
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
    }
    out = [f'<g id="eyes_{k}"{"" if k == "neutral" else " display=\"none\""}>{v}</g>' for k, v in eyes.items()]
    out += [f'<g id="eyebrows_{k}" stroke-width="3.4"{"" if k == "neutral" else " display=\"none\""}>{v}</g>' for k, v in brows.items()]
    out += [f'<g id="mouth_{k}"{"" if k == "X" else " display=\"none\""}>{v}</g>' for k, v in mouths.items()]
    return "".join(out)


def character(kind: str, robe: str, shade: str, acc: str, skin: str, length: str) -> str:
    hair = HAIR["brown"] if kind in ("jesus", "shepherd") else HAIR["dark"]
    back, top, beard, held, waist, behind = [], [], "", "", "", ""  # behind: drawn first inside the torso (capes)
    front, hand_r, claws, wide, eyes, rest, pants = "", 8, False, 1.0, (WHITE, INK), None, shade
    if kind in ("jesus", "master", "angel"):  # sunburst aureole behind the head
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
    if kind == "angel":
        back.insert(0, f'<g fill="{WHITE}"><path d="M-20 -90 C-110 -170 -150 -80 -120 -20 C-90 -60 -50 -70 -20 -60 Z"/>'
                       f'<path d="M20 -90 C110 -170 150 -80 120 -20 C90 -60 50 -70 20 -60 Z"/></g>')
        top.append(f'<ellipse cx="0" cy="-196" rx="26" ry="7" fill="none" stroke="{PAL["gold"]}" stroke-width="5"/>'
                   f'<path d="M-46 -146 Q-46 -186 0 -186 Q46 -186 46 -146 Q30 -166 0 -162 Q-30 -166 -46 -146 Z" fill="#e8c060"/>')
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
    legs = (f'<g id="legs"><g id="leg_left" data-pivot="-11 -34"><path d="M-17 -36 L-5 -36 L-5 -6 L-17 -6 Z" fill="{pants}"/>'
            f'<ellipse cx="-13" cy="-4" rx="11" ry="5" fill="{INK}"/></g>'
            f'<g id="leg_right" data-pivot="11 -34"><path d="M5 -36 L17 -36 L17 -6 L5 -6 Z" fill="{pants}"/>'
            f'<ellipse cx="13" cy="-4" rx="11" ry="5" fill="{INK}"/></g></g>')
    torso = (f'<g id="torso" data-pivot="0 -30">{behind}<path d="M-8 -104 L8 -104 L8 -90 L-8 -90 Z" fill="{darken(skin, 0.18)}"/>{body}{waist}'
             f'{arm(-1)}{arm(1)}</g>')
    face = face_groups(*eyes)
    if rest:  # a character's own resting mouth (the golem cannot speak; Jack grins)
        face = re.sub(r'(<g id="mouth_X"[^>]*>).*?</g>', lambda m: m.group(1) + rest + "</g>", face)
    blush = '' if kind in ("golem", "jack") else '<g fill="#e8806e" opacity="0.4" stroke="none"><ellipse cx="-29" cy="-121" rx="8" ry="5"/><ellipse cx="29" cy="-121" rx="8" ry="5"/></g>'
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
    return "".join(f'<g stroke="{INK}" stroke-width="3"><path d="M{x} {y} L{x} {y - 420}" stroke="#7da55a" stroke-width="16"/>'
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

def registry_entry(art: str, colours: dict) -> dict:
    """Model-sheet facts for one character, read back from its SVG: what every shot must keep the same."""
    return {"version": hashlib.sha1(art.encode()).hexdigest()[:10], **colours,
            "joints": dict(re.findall(r'id="(\w+)" data-pivot="([^"]+)"', art)),
            "expressions": sorted(set(re.findall(r'id="eyes_(\w+)"', art))),
            "mouths": sorted(set(re.findall(r'id="mouth_(\w)"', art)))}


def main() -> None:
    written, registry = 0, {}
    for kind, (robe, shade, acc, skin, length) in PEOPLE.items():
        art = character(kind, robe, shade, acc, skin, length)
        (ASSETS / "characters" / f"{kind}.svg").write_text(art)
        registry[kind] = registry_entry(art, {"robe": robe, "shade": shade, "accent": acc, "skin": skin, "length": length})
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
    data["cutout"] = {"palette": PAL, "characters": registry, "outline": SW,
                      "units": "paper-engine units: figure ~190 tall, feet at (0,0); horizon 760, ground 850"}
    guide.write_text(json.dumps(data, indent=2) + "\n")
    print(f"wrote {written} SVGs")


if __name__ == "__main__":
    main()
