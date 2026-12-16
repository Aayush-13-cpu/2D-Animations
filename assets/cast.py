"""People drawn for one story, as data: PEOPLE rows (robe, sleeve/shade, accent, skin, cut) and what each wears.

build_cutout.character() draws the body, limbs and face; LOOKS adds hair, beard, clothes and things in the hand, in the
same rig coordinates (feet at 0,0; shoulders y -98, x +-30; skull x +-46, y -181..-92; eyes y -142; mouth y -114).
Original cartoon designs: a person is told by hair, build and clothes, never by an actor's or a photograph's likeness."""
K = "#2b2118"
DARK, BROWN, GREY, WHITE, RED, BLOND = "#2a2320", "#5a3a22", "#9a948a", "#f1ede2", "#b23a1e", "#ecc568"


def p(d: str, fill: str, extra: str = "") -> str:
    return f'<path d="{d}" fill="{fill}"{" " + extra if extra else ""}/>'


def line(d: str, col: str, w: float = 2.4) -> str:
    return f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{w}"/>'


def dot(x: float, y: float, r: float, col: str) -> str:
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{col}" stroke-width="1"/>'


# --- hair: front pieces sit on the skull, back pieces hang behind it
short = lambda c: p("M-47 -144 Q-50 -190 0 -190 Q50 -190 47 -144 Q42 -164 16 -163 Q2 -172 -14 -163 Q-40 -164 -47 -144 Z", c)
parted = lambda c: p("M-47 -142 Q-52 -190 -8 -192 Q52 -194 47 -142 Q42 -162 20 -168 Q-4 -172 -22 -180 Q-28 -160 -47 -142 Z", c)
swept = lambda c: p("M-47 -142 Q-54 -188 -20 -196 Q30 -206 50 -176 Q52 -158 47 -142 Q42 -168 10 -172 Q-26 -174 -47 -142 Z", c)
messy = lambda c: p("M-48 -138 L-54 -160 L-46 -164 L-48 -184 L-30 -182 L-22 -200 L-6 -188 L8 -204 L20 -188 L38 -194 L38 -176 L54 -172 L46 -156 L50 -138 Q40 -160 24 -156 L14 -166 L2 -154 L-12 -168 L-24 -154 Q-38 -160 -48 -138 Z", c)
crop = lambda c: p("M-46 -146 Q-47 -184 0 -184 Q47 -184 46 -146 Q40 -164 0 -166 Q-40 -164 -46 -146 Z", c)
fringe = lambda c: p("M-47 -138 Q-52 -190 0 -192 Q52 -190 47 -138 Q44 -152 36 -160 Q14 -154 -8 -172 Q-20 -156 -40 -156 Q-44 -150 -47 -138 Z", c)
sides = lambda c: p("M-47 -134 Q-52 -160 -42 -172 Q-38 -152 -38 -138 Z M47 -134 Q52 -160 42 -172 Q38 -152 38 -138 Z", c)  # bald on top
long_back = lambda c, low=-66: p(f"M-50 -150 Q-58 -198 0 -198 Q58 -198 50 -150 Q62 -120 54 -96 Q62 -80 50 {low} Q36 {low + 8} 30 -84 L-30 -84 Q-36 {low + 8} -50 {low} Q-62 -80 -54 -96 Q-62 -120 -50 -150 Z", c)
bob_back = lambda c: p("M-50 -150 Q-58 -198 0 -198 Q58 -198 50 -150 Q60 -116 48 -100 L-48 -100 Q-60 -116 -50 -150 Z", c)
bun = lambda c: p("M-18 -188 Q-20 -214 0 -214 Q20 -214 18 -188 Z", c)
braid = lambda c, d: "".join(p(f"M{30 + i * 2} {-104 + i * 13} q12 -4 14 6 q0 10 -10 10 q-12 -2 -4 -16 Z", c if i % 2 else d) for i in range(5))
tails = lambda c, tie: "".join(p(f"M{48 * s} -160 Q{78 * s} -168 {80 * s} -138 Q{80 * s} -112 {64 * s} -106 Q{70 * s} -132 {48 * s} -146 Z", c) + dot(50 * s, -153, 5, tie) for s in (-1, 1))
beard = lambda c, low=-78, o="": p(f"M-43 -134 Q-44 {low - 10} 0 {low} Q44 {low - 10} 43 -134 Q36 -116 20 -121 Q0 -127 -20 -121 Q-36 -116 -43 -134 Z", c, o) + p("M-12 -113 Q0 -108 12 -113 Q0 -104 -12 -113 Z", "#7a4038", 'stroke="none"')
long_beard = lambda c, low=-34: p(f"M-43 -134 Q-50 -90 -30 -62 Q-14 {low - 6} 0 {low} Q14 {low - 6} 30 -62 Q50 -90 43 -134 Q36 -115 20 -120 Q0 -126 -20 -120 Q-36 -115 -43 -134 Z", c) \
    + line(f"M-24 -100 Q-18 -70 -6 {low - 8} M22 -100 Q18 -72 6 {low - 8} M-4 -98 Q-2 -70 0 {low - 12}", "#c9c4b6", 2)
tache = lambda c: p("M-24 -117 Q-12 -128 0 -121 Q12 -128 24 -117 Q12 -114 0 -116 Q-12 -114 -24 -117 Z", c)
glasses = lambda c=K: f'<g fill="none" stroke="{c}" stroke-width="2.6"><circle cx="-13" cy="-142" r="15"/><circle cx="13" cy="-142" r="15"/><path d="M-28 -144 L-45 -148 M28 -144 L45 -148"/></g>'
jacket = lambda c, shirt, tie=None: p("M-14 -101 L0 -66 L14 -101 Z", shirt) + (p("M-3 -97 L3 -97 L6 -74 L0 -66 L-6 -74 Z", tie) if tie else "") + p("M-14 -102 L-24 -96 L-4 -60 L0 -66 Z M14 -102 L24 -96 L4 -60 L0 -66 Z", c)
belt = lambda c, buckle=None: p("M-34 -50 L34 -50 L34 -42 L-34 -42 Z", c) + (p("M-6 -52 L6 -52 L6 -40 L-6 -40 Z", buckle) if buckle else "")
hourglass = lambda y=-46, c="#d8232a", k=1.0: p(f"M{-8 * k} {y - 9 * k} L{8 * k} {y - 9 * k} L0 {y} L{8 * k} {y + 9 * k} L{-8 * k} {y + 9 * k} L0 {y} Z", c, 'stroke="none"')
straps = lambda c: line("M-26 -98 L-22 -52 M26 -98 L22 -52", c, 4)
shawl = lambda c, d: p("M-33 -99 Q0 -78 33 -99 Q38 -84 30 -60 Q0 -40 -30 -60 Q-38 -84 -33 -99 Z", c) + line("M-26 -88 Q0 -66 26 -88 M-28 -74 Q0 -52 28 -74", d, 2)
veil = lambda c: (p("M-54 -148 Q-58 -198 0 -198 Q58 -198 54 -148 Q62 -108 52 -78 Q0 -66 -52 -78 Q-62 -108 -54 -148 Z", c), p("M-50 -140 Q-52 -192 0 -192 Q52 -192 50 -140 Q42 -172 0 -172 Q-42 -172 -50 -140 Z", c))
turban = lambda c, d: p("M-50 -152 Q-58 -206 0 -208 Q58 -206 50 -152 Q24 -168 0 -167 Q-24 -168 -50 -152 Z", c) + line("M-46 -172 Q0 -204 44 -166 M-40 -188 Q4 -196 48 -178", d, 3)
kerchief = lambda c, d: p("M-50 -144 Q-54 -194 0 -194 Q54 -194 50 -144 Q26 -166 0 -165 Q-26 -166 -50 -144 Z", c) + line("M-50 -156 Q0 -176 50 -156", d, 4)
cape = lambda c, d: p("M-34 -104 Q-84 -50 -78 -4 L78 -4 Q84 -50 34 -104 Z", c) + p("M-30 -98 Q-68 -50 -64 -8 L64 -8 Q68 -50 30 -98 Z", d, 'stroke="none"')
kimono = lambda collar, sash: p("M-27 -101 L4 -71 L-3 -63 L-34 -95 Z", collar) + p("M27 -101 L-10 -60 L-2 -55 L34 -95 Z", collar) + p("M-35 -60 L35 -60 L37 -44 L-37 -44 Z", sash)
mala = lambda: line("M-18 -99 Q-20 -64 0 -52 Q20 -64 18 -99", "#6b3a1e", 3) + dot(0, -48, 6, "#f1e6d0")
coat = lambda c, d: p("M-33 -62 L-14 -62 L-20 -8 L-44 -8 Z M33 -62 L14 -62 L20 -8 L44 -8 Z", c) + line("M-14 -62 L-20 -8 M14 -62 L20 -8", d, 2)
wings = lambda c, d: p("M-20 -96 Q-70 -170 -128 -188 Q-112 -150 -118 -120 Q-96 -120 -104 -86 Q-80 -92 -84 -58 Q-50 -62 -20 -70 Z M20 -96 Q70 -170 128 -188 Q112 -150 118 -120 Q96 -120 104 -86 Q80 -92 84 -58 Q50 -62 20 -70 Z", c) \
    + line("M-36 -92 Q-80 -130 -112 -150 M-36 -84 Q-72 -104 -100 -112 M36 -92 Q80 -130 112 -150 M36 -84 Q72 -104 100 -112", d, 2.4)

PEOPLE = {
    # --- lore: Natasha and Yelena
    "nat": ("#24262e", "#1b1d24", "#d8232a", "#f2c9a8", "suit"),
    "nat_white": ("#e9e9ec", "#cfd0d6", "#d8232a", "#f2c9a8", "suit"),
    "nat_kid": ("#5b6fb0", "#e9e4d6", "#f4c542", "#f2c9a8", "suit"),
    "yelena": ("#6d7a4a", "#efefea", "#2b2d33", "#f6d3b4", "suit"),
    "yelena_black": ("#2a2c33", "#202228", "#c9a24a", "#f6d3b4", "suit"),
    "anya": ("#8a6a4a", "#6b4f38", "#c9b48a", "#efcbaa", "suit"),
    "antonia_kid": ("#b23a3a", "#8a2a2a", "#f4ecdc", "#f0cdae", "short"),
    "yelena_kid": ("#f08aa8", "#fbe3ea", "#7cc6d8", "#f6d3b4", "suit"),
    "alexei": ("#a3222a", "#831a21", "#e9e4d6", "#eabf9c", "suit"),
    "alexei_dad": ("#3f5f46", "#34503b", "#c9b89a", "#eabf9c", "suit"),
    "melina": ("#4a5a78", "#3c4a64", "#e9e4d6", "#eec4a2", "suit"),
    "dreykov": ("#3a3f4c", "#2f3340", "#7a1f26", "#e6b996", "suit"),
    "taskmaster": ("#39414f", "#2d3440", "#d9822b", "#c9ccd2", "suit"),
    "clint": ("#2f2a3c", "#262232", "#6a4fa8", "#e8b890", "suit"),
    "fury": ("#1d1d24", "#16161b", "#3a3a44", "#7a4e32", "suit"),
    "steve": ("#2f5aa8", "#264a8c", "#e9e4d6", "#f0c6a0", "suit"),
    "widow": None,  # (the parable's widow is in build_cutout)
    "agent": ("#2c2f3a", "#23262f", "#8a8f9c", "#e0ac7e", "suit"),
    "red_agent": ("#30242a", "#261c21", "#a3222a", "#e8c0a0", "suit"),
    "keeper": ("#22252c", "#1a1c22", "#a82a24", "#b8322a", "long"),
    "valentina": ("#5b2f6b", "#4a2658", "#d9c9e6", "#f0c8a8", "suit"),
    "bob": ("#7f93a8", "#6d8094", "#d8dde4", "#f0cba8", "suit"),
    "void": ("#08080c", "#050508", "#08080c", "#0b0b10", "suit"),
    "walker": ("#26324e", "#1e2840", "#a3222a", "#e8bd98", "suit"),
    "ghost": ("#d6d8de", "#b9bcc6", "#4a4e5a", "#b98a64", "suit"),
    "bucky": ("#3a3a44", "#8f969e", "#23232a", "#e8bd98", "suit"),
    "teen": ("#c0492f", "#a03c26", "#f2d6a8", "#e8b890", "suit"),
    # --- zen: one life, 1931-1990
    "osho_boy": ("#e9dcc0", "#d6c7a6", "#8a5a32", "#b9805a", "short"),
    "ramakrishna": ("#f6f0e2", "#ddd3bd", "#b3262e", "#b07a52", "long"),  # the priest of Dakshineswar: a white dhoti with a red border
    "vivekananda": ("#e8842a", "#c96c1c", "#b3262e", "#b98258", "long"),  # his student in Chicago: ochre coat, turban, crimson sash
    "prince": ("#2f7f86", "#24656b", "#e8b83a", "#d9a070", "long"),  # Siddhartha before he left: peacock silk, a gold circlet
    "ascetic": ("#b9a988", "#9c8d6e", "#7a6a4c", "#c08f62", "short"),  # ...and after six years of hunger: rags, ribs, matted hair
    "shogun": ("#3a3658", "#2c2944", "#d9a441", "#e8bd94", "long"),  # the lord of all Japan: tall black court hat, gold crests
    "teamaster": ("#57493c", "#43382e", "#a58f68", "#e3b68c", "long"),  # Rikyu: a flat black cap, a plain brown kimono
    "zenmaster": ("#757b82", "#5c6168", "#8a5a2c", "#e0b288", "long"),  # an old Chinese master: shaved, grey robe, a wisp of beard
    "emperor_east": ("#dfae38", "#bb8c22", "#b3262e", "#ecc49c", "long"),  # the Son of Heaven: imperial yellow, the flat crown with its strings of beads
    "osho_young": ("#f3eee0", "#ddd5c0", "#8a5a32", "#bd855e", "long"),
    "osho": ("#f4f1e8", "#dcd6c6", "#b9b2a0", "#c08a64", "long"),
    "osho_robe": ("#4a3f7a", "#3b3263", "#d8b04a", "#c08a64", "long"),
    "grandpa": ("#f2e9d6", "#dccfb4", "#b0722e", "#a87450", "long"),
    "grandma": ("#f6f1e6", "#dfd8c8", "#c04a3a", "#a87450", "long"),
    "merchant": ("#c9a86a", "#b09052", "#4a3322", "#b07c56", "long"),
    "sannyasin": ("#f07a2a", "#d8641a", "#6b3a1e", "#eabf9c", "long"),
    "sannyasini": ("#e8582e", "#cc4720", "#6b3a1e", "#f2cdb0", "long"),
    "laxmi": ("#f08a30", "#d87420", "#6b3a1e", "#b07c56", "long"),
    "sheela": ("#a82432", "#8c1c28", "#6b3a1e", "#b9845c", "long"),
    "swami": ("#b0303a", "#94262f", "#6b3a1e", "#eabf9c", "long"),
    "rancher": ("#7a94b0", "#677f9a", "#8a5a32", "#e8b890", "suit"),
    "townslady": ("#8fae8a", "#7a9a76", "#f6f3ec", "#f2cdb0", "long"),
    "judge": ("#22222a", "#1a1a20", "#f2efe8", "#e8bd98", "long"),
    "marshal": ("#4a5568", "#3c4656", "#d8b04a", "#e0ac7e", "suit"),
    "reporter": ("#c9b48e", "#b39e78", "#7a2f2a", "#f0c8a8", "suit"),
    "minister": ("#f6f3ea", "#e0dccf", "#5a4a3a", "#a87450", "long"),
    "boyhood": None,
    "shashi": ("#e07a9a", "#c8627f", "#f4c542", "#b9805a", "long"),
    # --- gospel: the case for Christ
    "moses": ("#8a5a3a", "#70472c", "#d8c9a8", "#b97a4f", "long"),
    "isaiah": ("#5a6a4a", "#48563a", "#d8b878", "#c08a5e", "long"),
    "daniel": ("#3a5a7a", "#2e4862", "#d9a441", "#c48c60", "long"),
    "angel": ("#fbf3dc", "#eadfbe", "#f0c45a", "#f0cfa6", "long"),
    "magdalene": ("#8a3a4a", "#702e3c", "#c9a06a", "#cf9a72", "long"),
    "thomas": ("#6a7a52", "#566442", "#c9b48a", "#c08a5e", "long"),
    "caiaphas": ("#e8dcc0", "#cfc0a0", "#4a63a0", "#d2a078", "long"),
    "paralytic": ("#a08c6a", "#887656", "#6a5a42", "#c98f64", "short"),
    "arius": ("#3a3a44", "#2e2e36", "#8a8478", "#d2a078", "long"),
    "athanasius": ("#7a2f2a", "#642622", "#e8dcc0", "#b07850", "long"),
    "constantine": ("#5a2a6a", "#482054", "#e0b040", "#e0b08a", "long"),
    "centurion": ("#8a2a22", "#70221c", "#c9a24a", "#d9a272", "short"),
    "martyr": ("#6a7f86", "#56696f", "#c9b48a", "#cf9a72", "long"),
    "polycarp": ("#b9a98a", "#a09072", "#6a5a42", "#d2a078", "long"),
}
PEOPLE = {k: v for k, v in PEOPLE.items() if v}
FEMALE = {"nat", "nat_white", "nat_kid", "yelena", "yelena_black", "yelena_kid", "anya", "antonia_kid", "melina", "valentina", "ghost", "grandma", "sannyasini", "laxmi", "sheela",
          "townslady", "reporter", "shashi", "magdalene", "martyr", "red_agent"}
YOUNG = {"child", "nat_kid", "yelena_kid", "anya", "antonia_kid", "osho_boy", "shashi"}  # wide open eyes
BROWS = {"nat": "#7a2a16", "nat_white": "#7a2a16", "nat_kid": "#7a2a16", "yelena": "#a8823a", "yelena_black": "#a8823a", "yelena_kid": "#a8823a", "osho": "#b9b2a4",
         "osho_robe": "#b9b2a4", "grandpa": "#c9c3b6", "grandma": "#b9b2a4", "dreykov": "#8d867b", "moses": "#b9b0a0", "caiaphas": "#8d867b", "polycarp": "#c9c3b6", "judge": "#8d867b", "isaiah": "#5a4a3a"}
IRIS = {"nat": "#3f7a52", "nat_white": "#3f7a52", "nat_kid": "#3f7a52", "yelena": "#4a7a4a", "yelena_black": "#4a7a4a", "yelena_kid": "#4a7a4a", "steve": "#3a6fb0", "bob": "#4a6f9a", "taskmaster": "#d9822b"}


def looks(kind: str, robe: str, shade: str, acc: str, skin: str) -> dict:
    """What `kind` wears: back (behind the head), top (on it), beard, front (over the face), waist (on the body),
    behind (capes, wings), held (in the forward hand), plus pants, wide, hand, eyes."""
    blue, plait = "#3f6fd0", "#d4a94a"
    table = {
        "nat": lambda: dict(back=long_back(RED, -78), top=fringe(RED), waist=straps("#3a3d48") + belt("#15161b", "#8d929c") + hourglass(-46, acc, 0.7) + line("M0 -100 L0 -52", "#4a4e5a"), pants=robe),
        "nat_white": lambda: dict(back=p("M-30 -150 Q-64 -130 -58 -70 Q-40 -60 -34 -86 Z", RED), top=swept(RED), waist=straps("#b9bcc6") + belt("#3a3d48", "#d8232a") + line("M0 -100 L0 -52", "#a9adb8"), pants=robe),
        "nat_kid": lambda: dict(back=long_back(RED, -84), top=fringe(RED) + p("M-47 -138 Q-54 -184 -22 -192 Q-34 -170 -40 -156 Z M30 -158 Q52 -150 47 -120 Q40 -130 36 -150 Z", blue), waist=p("M-18 -100 L-10 -60 L10 -60 L18 -100 L12 -100 L8 -74 L-8 -74 L-12 -100 Z", robe), pants=robe),
        "yelena": lambda: dict(back=bob_back(BLOND), top=swept(BLOND) + braid(BLOND, plait), waist=p("M-33 -99 L-12 -101 L-10 -50 L-30 -50 Z M33 -99 L12 -101 L10 -50 L30 -50 Z", robe) + p("M-12 -101 L12 -101 L10 -50 L-10 -50 Z", "#efefea") + "".join(p(f"M{x} {y} h13 v11 h-13 Z", "#5a6640") for x in (-28, 15) for y in (-84, -66)), pants="#efefea"),
        "yelena_black": lambda: dict(back=bob_back(BLOND), top=p("M-47 -140 Q-52 -192 0 -192 Q52 -192 47 -140 Q40 -166 6 -170 L0 -178 L-6 -170 Q-40 -166 -47 -140 Z", BLOND), waist=straps("#44474f") + belt("#15161b", acc) + line("M0 -100 L0 -52", "#555962"), pants=robe),
        "anya": lambda: dict(back=long_back(BROWN, -88), top=fringe(BROWN), waist=p("M-24 -100 L-10 -100 L0 -84 L10 -100 L24 -100 L16 -88 L0 -72 L-16 -88 Z", acc), pants="#4a4f5c"),
        "antonia_kid": lambda: dict(back=tails(DARK, acc), top=fringe(DARK), waist=p("M-24 -101 Q0 -84 24 -101 L22 -92 Q0 -74 -22 -92 Z", acc) + dot(0, -66, 3, acc) + dot(0, -54, 3, acc)),
        "yelena_kid": lambda: dict(back=tails(BLOND, acc), top=fringe(BLOND), waist=p("M-20 -101 L-12 -62 L12 -62 L20 -101 L13 -101 L8 -78 L-8 -78 L-13 -101 Z", robe) + dot(0, -70, 4, acc), pants=robe),
        "alexei": lambda: dict(top=swept("#4a3a30"), beard=beard("#4a3a30", -80), waist=hourglass(-76, acc, 0.0) + p("M0 -92 L5 -80 L18 -80 L8 -72 L12 -59 L0 -67 L-12 -59 L-8 -72 L-18 -80 L-5 -80 Z", acc) + belt("#e9e4d6", "#c9a24a"), wide=1.32, hand=10.5, pants=robe),
        "alexei_dad": lambda: dict(top=parted("#4a3a30"), beard=tache("#4a3a30"), waist=line("M-30 -86 L30 -86 M-30 -72 L30 -72 M-28 -58 L28 -58 M-18 -100 L-18 -50 M16 -100 L16 -50", "#2c4432", 3), wide=1.28, hand=10, pants="#5a4a3a"),
        "melina": lambda: dict(back=bun(DARK), top=parted(DARK), waist=p("M-12 -101 L0 -80 L12 -101 Z", acc) + belt("#2a3346"), pants="#2f3a50"),
        "dreykov": lambda: dict(top=sides(GREY) + p("M-34 -168 Q0 -190 34 -168 Q0 -178 -34 -168 Z", GREY), front=glasses(), waist=jacket(robe, WHITE, acc), wide=1.15, pants=robe),
        "taskmaster": lambda: dict(behind=cape("#c9c9c4", "#8f9298"), back=p("M-58 -84 Q-70 -206 0 -212 Q70 -206 58 -84 Z", "#d4d4ce"), top=p("M-47 -120 L-44 -178 Q0 -196 44 -178 L47 -120 Q40 -160 0 -166 Q-40 -160 -47 -120 Z", "#b9bab8"),
                                   front=p("M-40 -152 L40 -152 L34 -128 L0 -120 L-34 -128 Z", "#22262e") + p("M-26 -144 L-8 -140 L-10 -134 L-26 -138 Z M26 -144 L8 -140 L10 -134 L26 -138 Z", acc, 'stroke="none"') + line("M-16 -110 L16 -110 M-12 -116 L-12 -104 M0 -116 L0 -104 M12 -116 L12 -104", "#4a4e58", 2), waist=belt(acc, "#22262e") + line("M-30 -80 L30 -80", acc, 4), pants=robe, bare=True),
        "clint": lambda: dict(top=short("#7a5a34"), waist=line("M-30 -98 L24 -48", "#15131c", 7) + p("M-30 -100 L-14 -102 L-16 -60 L-30 -60 Z", acc) + belt("#15131c"), behind=p("M18 -146 L34 -150 L44 -60 L28 -56 Z", "#4a3a30") + line("M22 -146 L18 -168 M28 -148 L26 -172 M33 -150 L36 -170", "#6a4fa8", 3.4), pants=robe),
        "fury": lambda: dict(behind=p("M-34 -100 Q-52 -50 -50 -2 L50 -2 Q52 -50 34 -100 Z", "#14141a"), beard=p("M-20 -118 Q0 -126 20 -118 L16 -100 Q0 -94 -16 -100 Z", "#1c1a18") + p("M-9 -113 Q0 -109 9 -113 Q0 -105 -9 -113 Z", "#5a2a24", 'stroke="none"'), front=p("M-27 -152 L-3 -150 L-5 -132 Q-16 -126 -26 -134 Z", "#0e0e12") + line("M-27 -152 L-45 -166 M-3 -150 L44 -172", "#0e0e12", 3), waist=jacket("#14141a", "#2c2c34"), pants="#16161b"),
        "steve": lambda: dict(top=parted("#c9a050"), waist=p("M0 -94 L4 -84 L15 -84 L6 -77 L10 -66 L0 -73 L-10 -66 L-6 -77 L-15 -84 L-4 -84 Z", acc) + p("M-30 -62 h8 v14 h-8 Z M-14 -62 h8 v14 h-8 Z M6 -62 h8 v14 h-8 Z M22 -62 h8 v14 h-8 Z", "#b8323a") + belt("#6a4a30"), wide=1.1, pants=robe),
        "agent": lambda: dict(top=crop(DARK), front=p("M-30 -150 L-3 -150 L-5 -135 L-26 -135 Z M30 -150 L3 -150 L5 -135 L26 -135 Z", "#14161c") + line("M-30 -148 L-46 -152 M30 -148 L46 -152", "#14161c"), waist=jacket(robe, WHITE, "#1a1c24"), pants=robe),
        "red_agent": lambda: dict(back=p("M-16 -190 Q-40 -220 -58 -186 Q-60 -150 -52 -120 Q-40 -150 -34 -176 Z", DARK), top=crop(DARK), waist=straps("#1a1216") + belt(acc, "#1a1216") + hourglass(-76, acc, 0.6), pants=robe),
        "keeper": lambda: dict(behind=cape("#2a2e37", "#14161b"), back=p("M-62 -84 Q-74 -208 0 -216 Q74 -208 62 -84 Q30 -70 0 -72 Q-30 -70 -62 -84 Z", "#22252c"), front=p("M-30 -150 Q-16 -160 -4 -146 Q-8 -130 -20 -130 Q-32 -134 -30 -150 Z M30 -150 Q16 -160 4 -146 Q8 -130 20 -130 Q32 -134 30 -150 Z", "#2a0c0a") + dot(-16, -142, 3.4, "#ffd98a") + dot(16, -142, 3.4, "#ffd98a") + p("M-5 -128 L0 -136 L5 -128 Z", "#2a0c0a") + line("M-18 -112 L18 -112 M-12 -117 L-12 -107 M-4 -118 L-4 -106 M4 -118 L4 -106 M12 -117 L12 -107", "#2a0c0a", 2), bare=True),
        "valentina": lambda: dict(back=bob_back(DARK), top=parted(DARK) + p("M20 -190 Q46 -184 47 -142 Q42 -160 30 -166 Z", "#7a3a8a"), waist=jacket(robe, "#e9dcf0") + belt("#2a1832"), pants="#2a1832"),
        "bob": lambda: dict(top=messy("#8a6038"), beard=p("M-42 -126 Q-38 -94 0 -90 Q38 -94 42 -126 Q22 -112 0 -113 Q-22 -112 -42 -126 Z", "#8a6038", 'opacity="0.35" stroke="none"'), waist=line("M-14 -101 L0 -84 L14 -101", "#5a6c80", 3) + line("M-28 -60 L28 -60", "#6d8094", 2), pants="#6d8094"),
        "void": lambda: dict(top=messy("#08080c"), eyes=("#f6f6ff", "#f6f6ff"), bare=True, pants="#08080c"),
        "walker": lambda: dict(top=crop("#a8844a"), beard=beard("#a8844a", -86), waist=p("M-12 -101 L12 -101 L10 -50 L-10 -50 Z", acc) + p("M0 -90 L3 -82 L11 -82 L5 -77 L7 -69 L0 -74 L-7 -69 L-5 -77 L-11 -82 L-3 -82 Z", WHITE) + belt("#15131c"), wide=1.12, pants=robe),
        "ghost": lambda: dict(back=p("M-52 -90 Q-62 -200 0 -206 Q62 -200 52 -90 Z", "#c2c4cc"), top=fringe(DARK), waist=line("M-30 -90 L0 -70 L30 -90 M0 -70 L0 -50", acc, 4) + belt(acc), pants=robe),
        "bucky": lambda: dict(back=bob_back("#4a3428"), top=parted("#4a3428"), beard=beard("#4a3428", -88, 'opacity="0.7"'), waist=jacket("#2a2a32", "#4a4a56"), pants="#26262e"),
        "teen": lambda: dict(top=messy(DARK), waist=line("M-12 -101 Q0 -88 12 -101", WHITE, 3) + p("M-20 -66 L20 -66 L24 -50 L-24 -50 Z", shade), pants="#3f5f8f"),
        "ballet": lambda: dict(back=bun(BROWN), top=parted(BROWN), waist=p("M-30 -60 L30 -60 L44 -40 L-44 -40 Z", "#d8ccd0"), pants="#f0e6e0"),
        "osho_boy": lambda: dict(top=messy(DARK), waist=line("M0 -100 L0 -76", "#b9a988", 2) + dot(0, -92, 1.8, "#8a5a32") + dot(0, -82, 1.8, "#8a5a32")),
        "ramakrishna": lambda: dict(top=crop(DARK), beard=beard("#3a2f28", -88), waist=p("M-33 -99 L-14 -103 L36 -20 L14 -8 Z", "#fffaf0") + line("M-31 -97 L15 -9 M-15 -102 L35 -21", acc, 3.4)),
        "vivekananda": lambda: dict(top=turban("#f0a040", "#c96c1c") + p("M36 -186 Q62 -176 56 -128 Q50 -118 42 -130 Q46 -160 30 -176 Z", "#f0a040"), waist=p("M-45 -56 Q0 -44 45 -56 L46 -42 Q0 -30 -46 -42 Z", acc) + line("M0 -100 L0 -54", shade, 3)),
        "prince": lambda: dict(back=long_back(DARK, -96), top=crop(DARK) + '<ellipse cx="0" cy="-192" rx="17" ry="13" fill="#2a2320"/>' + p("M-47 -156 Q0 -176 47 -156 L47 -164 Q22 -178 12 -178 L0 -196 L-12 -178 Q-22 -178 -47 -164 Z", acc) + dot(0, -177, 4.5, "#c2342e"),
                               waist=p("M-33 -99 L-16 -103 L34 -16 L12 -6 Z", "#d8487a") + line("M-25 -101 L23 -11", acc, 3) + p("M-26 -101 Q0 -72 26 -101 L20 -103 Q0 -82 -20 -103 Z", acc) + dot(0, -80, 4.5, "#c2342e")),
        "ascetic": lambda: dict(back=long_back("#3a2c22", -74), top=messy("#3a2c22"), beard=long_beard("#3a2c22", -62).replace("#c9c4b6", "#5a4a3a"), wide=0.78,
                                waist=p("M-27 -97 L27 -97 L23 -60 L-23 -60 Z", skin, 'stroke="none"') + line("M-20 -90 Q0 -82 20 -90 M-21 -81 Q0 -73 21 -81 M-20 -72 Q0 -64 20 -72 M0 -96 L0 -64", shade, 2.6)),
        "shogun": lambda: dict(top=crop(DARK) + p("M-27 -178 Q-32 -232 4 -238 Q34 -232 28 -178 Q0 -188 -27 -178 Z", "#1d1b22") + line("M-18 -196 Q0 -204 20 -196", "#4a4654", 2.4), beard=tache(DARK) + p("M-8 -106 Q0 -103 8 -106 L2 -92 L-2 -92 Z", DARK),
                               waist=kimono("#f1ede2", acc) + dot(-22, -78, 5.5, acc) + dot(22, -78, 5.5, acc)),
        "teamaster": lambda: dict(top=p("M-48 -152 Q-51 -192 0 -194 Q51 -192 48 -152 Q24 -164 0 -164 Q-24 -164 -48 -152 Z", "#221f1f") + line("M-44 -172 Q0 -180 44 -172", "#4a4543", 2.4), beard=tache("#8f8a80"), waist=kimono("#efe6d2", "#2f2822")),
        "zenmaster": lambda: dict(top="", beard=p("M-11 -107 Q0 -101 11 -107 Q8 -84 0 -70 Q-8 -84 -11 -107 Z", "#eae5d8"), waist=line("M-18 -101 L-13 -80 M18 -101 L13 -80", acc, 4) + p("M-17 -82 L17 -82 L17 -56 L-17 -56 Z", acc) + line("M-17 -69 L17 -69 M0 -82 L0 -56", "#6a421e", 2)),
        "emperor_east": lambda: dict(top=crop(DARK) + p("M-36 -176 Q-34 -200 0 -200 Q34 -200 36 -176 Q0 -186 -36 -176 Z", "#1f1c22") + p("M-66 -210 L66 -210 L60 -198 L-60 -198 Z", "#1f1c22") + line("M-66 -210 L66 -210", acc, 3)
                                     + "".join(line(f"M{x} -198 L{x} -172", "#c9a13c", 2) + "".join(dot(x, y, 3.2, c) for y, c in ((-190, "#b3262e"), (-181, "#f1ede2"), (-172, "#3f8072"))) for x in (-58, -50, -42, 42, 50, 58)),
                                     beard=tache(DARK) + p("M-7 -106 Q0 -103 7 -106 L2 -76 L-2 -76 Z", DARK), waist=kimono(acc, acc) + dot(0, -30, 11, acc) + dot(0, -30, 5, "#f4d060")),
        "osho_young": lambda: dict(back=long_back(DARK, -98), top=p("M-47 -138 Q-52 -192 0 -192 Q52 -192 47 -138 Q44 -166 24 -176 Q0 -184 -24 -176 Q-44 -166 -47 -138 Z", DARK), beard=long_beard("#33291f", -58).replace("#c9c4b6", "#54473a"), waist=p("M-33 -99 L-18 -102 L26 -20 L6 -12 Z", "#d9c79a") + line("M-22 -96 L18 -18", "#b9a678", 2)),
        "osho": lambda: dict(back=long_back("#d9d4c8", -92), top=sides("#e4dfd3") + p("M-30 -172 Q0 -186 30 -172 Q0 -180 -30 -172 Z", "#e4dfd3"), beard=long_beard("#f1ede2", -32), waist=line("M-26 -96 L-30 -14 M26 -96 L30 -14", "#c9c2b0", 2.4)),
        "osho_robe": lambda: dict(back=long_back("#d9d4c8", -92), top=p("M-48 -150 Q-52 -210 0 -212 Q52 -210 48 -150 Q24 -162 0 -162 Q-24 -162 -48 -150 Z", "#3b3263") + line("M-48 -154 Q0 -170 48 -154", acc, 6) + dot(-20, -188, 3, acc) + dot(16, -194, 3, acc) + dot(0, -178, 2.4, acc), beard=long_beard("#f1ede2", -32), waist=p("M-33 -99 L-14 -102 L-8 -10 L-28 -8 Z M33 -99 L14 -102 L8 -10 L28 -8 Z", "#5c5092") + line("M-11 -60 L-8 -10 M11 -60 L8 -10", acc, 3)),
        "grandpa": lambda: dict(top=turban("#e8b860", "#c9923a"), beard=tache("#d9d4c8") + "", waist=shawl("#b0722e", "#8a5520")),
        "grandma": lambda: dict(back=veil("#f6f1e6")[0], top=p("M-46 -140 Q-48 -184 0 -184 Q48 -184 46 -140 Q36 -164 0 -168 Q-36 -164 -46 -140 Z", "#c9c3b6") + veil("#f6f1e6")[1], waist=p("M-33 -99 L-14 -102 L34 -20 L14 -8 Z", "#ece4d2") + line("M-30 -94 L20 -10", acc, 4)),
        "merchant": lambda: dict(top=p("M-46 -156 L-42 -188 Q0 -200 42 -188 L46 -156 Q0 -170 -46 -156 Z", "#2f2620"), beard=tache(DARK), waist=line("M0 -100 L0 -60", "#8a6c38", 2) + shawl("#f2e9d6", "#cbbd9c")),
        "sannyasin": lambda: dict(back=long_back("#a8743a", -92), top=parted("#a8743a"), beard=beard("#a8743a", -74), waist=mala()),
        "sannyasini": lambda: dict(back=long_back("#8a4a2a", -70), top=fringe("#8a4a2a"), waist=mala()),
        "laxmi": lambda: dict(back=veil("#f08a30")[0], top=crop(DARK) + veil("#f08a30")[1], waist=mala()),
        "sheela": lambda: dict(back=bob_back(DARK), top=parted(DARK), waist=mala()),
        "swami": lambda: dict(top=sides("#4a3a30"), beard=beard("#4a3a30", -76), front=glasses("#4a3a30"), waist=mala()),
        "rancher": lambda: dict(top=crop(GREY) + p("M-78 -164 Q-40 -176 -36 -172 Q-34 -212 -10 -206 Q0 -200 10 -206 Q34 -212 36 -172 Q40 -176 78 -164 Q40 -150 0 -154 Q-40 -150 -78 -164 Z", "#c9a06a") + line("M-36 -174 Q0 -184 36 -174", "#6b3a1e", 4), beard=tache(GREY), waist=line("M0 -100 L0 -52 M-30 -78 L-10 -74 M30 -78 L10 -74", "#54697f", 2) + belt("#6b3a1e", "#d8b04a"), pants="#3f5478"),
        "townslady": lambda: dict(back=bob_back(GREY), top=fringe(GREY), front=glasses("#7a5a4a"), waist=p("M-22 -78 L22 -78 L28 -12 L-28 -12 Z", acc) + line("M-24 -44 L24 -44", "#d8cfc0", 2)),
        "judge": lambda: dict(top=sides(GREY), front=glasses("#5a4a3a"), waist=p("M-10 -102 L10 -102 L6 -78 L-6 -78 Z", acc) + line("M-18 -98 L-24 -10 M18 -98 L24 -10", "#3a3a46", 2.4)),
        "marshal": lambda: dict(top=crop(BROWN) + p("M-50 -162 Q0 -182 50 -162 L46 -190 Q0 -208 -46 -190 Z", "#3c4656") + p("M-50 -162 Q0 -176 50 -162 Q30 -150 0 -150 Q-30 -150 -50 -162 Z", "#2a303c"), waist=p("M-20 -86 L-16 -78 L-8 -78 L-14 -72 L-12 -64 L-20 -69 L-28 -64 L-26 -72 L-32 -78 L-24 -78 Z", acc) + belt("#2a2018", "#d8b04a"), pants="#3c4656"),
        "reporter": lambda: dict(back=bob_back("#a8602a"), top=swept("#a8602a"), waist=jacket(robe, WHITE) + belt(acc), pants="#5a4a3a"),
        "minister": lambda: dict(top=p("M-46 -158 L-40 -188 L40 -188 L46 -158 Q0 -170 -46 -158 Z", "#f6f3ea"), front=glasses("#4a3a2a"), waist=p("M-30 -100 L-14 -102 L-16 -44 L-34 -44 Z M30 -100 L14 -102 L16 -44 L34 -44 Z", "#7a6a4a")),
        "shashi": lambda: dict(back=long_back(DARK, -66), top=fringe(DARK) + dot(0, -166, 3, "#c0282c"), waist=p("M-33 -99 L-14 -102 L32 -16 L12 -6 Z", acc)),
        "moses": lambda: dict(back=long_back("#cfc6b4", -88), top=kerchief("#d8c9a8", "#8a3a2a"), beard=long_beard("#d9d2c2", -44), held=line("M39 0 L39 -190 Q39 -206 52 -204", "#6e4a28", 7), waist=line("M-26 -98 L-34 -10 M26 -98 L34 -10", "#5a3826", 5) + belt("#d8c9a8")),
        "isaiah": lambda: dict(back=long_back("#4a3a30", -80), top=parted("#4a3a30"), beard=long_beard("#4a3a30", -52).replace("#c9c4b6", "#6a584a"), waist=shawl(acc, "#b0925a")),
        "daniel": lambda: dict(top=short(DARK) + line("M-46 -158 Q0 -176 46 -158", acc, 5), beard=beard(DARK, -84), waist=p("M-30 -60 L30 -60 L30 -50 L-30 -50 Z", acc) + line("M-16 -100 L-22 -10 M16 -100 L22 -10", acc, 3)),
        "angel": lambda: dict(behind=wings("#fff8e0", "#e6cf94"), back=f'<circle cx="0" cy="-142" r="66" fill="#fff1b8" opacity="0.35" stroke="none"/>' + long_back("#e8c878", -92), top=parted("#e8c878"), waist=p("M-30 -60 L30 -60 L30 -52 L-30 -52 Z", acc)),
        "magdalene": lambda: dict(back=veil(acc)[0] + long_back(BROWN, -70), top=parted(BROWN) + veil(acc)[1], waist=p("M-33 -99 L-16 -102 L30 -30 L14 -18 Z", acc)),
        "thomas": lambda: dict(top=short("#4a3424"), beard=beard("#4a3424", -86), waist=shawl(acc, "#a08c62")),
        "caiaphas": lambda: dict(top=p("M-48 -150 Q-56 -214 0 -218 Q56 -214 48 -150 Q24 -164 0 -164 Q-24 -164 -48 -150 Z", "#f2efe8") + p("M-28 -176 h56 v11 h-56 Z", "#e0b040"), beard=long_beard("#c2bcae", -62), waist="".join(p(f"M{x} {y} h10 v9 h-10 Z", c) for (x, y, c) in ((-17, -90, "#b8323a"), (-5, -90, "#2f6fc0"), (7, -90, "#3a8a5a"), (-17, -78, "#e0b040"), (-5, -78, "#6a3a8a"), (7, -78, "#c9602a"))) + p("M-34 -56 L34 -56 L34 -46 L-34 -46 Z", acc)),
        "paralytic": lambda: dict(top=messy(BROWN), beard=beard(BROWN, -88), waist=p("M-22 -84 h14 v14 h-14 Z M8 -62 h14 v13 h-14 Z", "#8a7450", 'stroke-dasharray="3 2"')),
        "arius": lambda: dict(top=p("M-46 -148 Q-50 -196 0 -198 Q50 -196 46 -148 Q24 -164 0 -164 Q-24 -164 -46 -148 Z", "#2e2e36"), beard=long_beard("#8a8478", -56).replace("#c9c4b6", "#6a655a"), waist=p("M-8 -100 L8 -100 L8 -6 L-8 -6 Z", "#55555f")),
        "athanasius": lambda: dict(top=crop(DARK), beard=beard("#7a3a20", -72), waist=p("M-10 -101 L10 -101 L10 -4 L-10 -4 Z", acc) + "".join(p(f"M-2 {y} h4 v4 h4 v4 h-4 v4 h-4 v-4 h-4 v-4 h4 Z", "#22201c", 'stroke="none"') for y in (-92, -62, -32))),
        "constantine": lambda: dict(behind=cape("#5a2a6a", "#3c1c48"), top=parted("#4a3424") + p("M-44 -164 Q0 -182 44 -164 L44 -174 Q0 -192 -44 -174 Z", acc) + dot(0, -180, 5, "#b8323a"), waist=p("M-32 -99 Q0 -84 32 -99 L34 -88 Q0 -70 -34 -88 Z", acc) + belt(acc)),
        "centurion": lambda: dict(top=p("M-34 -186 Q0 -244 34 -186 L30 -180 Q0 -206 -30 -180 Z", "#a82a22") + p("M-49 -144 Q-52 -196 0 -196 Q52 -196 49 -144 Q24 -158 0 -158 Q-24 -158 -49 -144 Z", "#c0964a") + p("M-49 -144 L-44 -108 L-34 -114 L-37 -144 Z M49 -144 L44 -108 L34 -114 L37 -144 Z", "#a8803a"), behind=cape("#8a2a22", "#641c16"), waist=p("M-30 -98 Q0 -86 30 -98 L30 -58 Q0 -48 -30 -58 Z", "#b08a42") + line("M0 -90 L0 -54 M-26 -76 Q0 -68 26 -76", "#8a6a2e") + line("M-20 -52 L-20 -26 M-7 -50 L-7 -24 M7 -50 L7 -24 M20 -52 L20 -26", "#5a3a20", 6), pants=skin),
        "martyr": lambda: dict(back=veil("#c9d4d6")[0], top=parted(BROWN) + veil("#c9d4d6")[1], waist=p("M-30 -58 L30 -58 L30 -50 L-30 -50 Z", acc)),
        "polycarp": lambda: dict(top=sides(WHITE), beard=long_beard("#f1ede2", -50), waist=shawl("#8a7a5c", "#6a5c42")),
    }
    return table[kind]() if kind in table else {}


# A scene's `crowd` wears the place and time: cast art "crowd_<kind>" picks one of these (default: robed townsfolk).
# Six to a crowd: (who they are drawn as, robe, sleeves)
CROWDS = {
    "east": [("farmer", "#8a9a4a", "#6f7d3a"), ("seeker", "#b5623a", "#954c2c"), ("dancer", "#4f7f9a", "#3f6780"), ("samurai", "#6a6a72", "#54545c"), ("farmer", "#a8734a", "#8a5c3a"), ("seeker", "#5a7a5a", "#476247")],
    "monks": [("monk", "#c26a2a", "#a1541f"), ("monk", "#a33b3b", "#7f2a2a"), ("monk", "#b8802e", "#966522")] * 2,
    "modern": [("teen", "#3f7f8f", "#346a78"), ("reporter", "#c98a9a", "#b3707f"), ("agent", "#6b7486", "#586072"), ("sannyasini", "#5f8a5a", "#4e744a"),
               ("bob", "#8a6f9a", "#735b82"), ("townslady", "#c9a24a", "#ab873a")],
    "widow": [("red_agent", "#30242a", "#261c21")] * 6,
    "ballet": [("ballet", c, d) for c, d in (("#3a3a44", "#f0e6e0"), ("#4a3a4a", "#efe0dc"), ("#34404a", "#f0e6e0")) * 2],
    "agents": [("agent", "#2c2f3a", "#23262f"), ("marshal", "#4a5568", "#3c4656")] * 3,
    "india": [("merchant", "#c9a86a", "#b09052"), ("grandma", "#e9d8d0", "#d6c2b8"), ("grandpa", "#e8dcc4", "#d2c4a6"), ("shashi", "#4f9a8a", "#3f8072"),
              ("minister", "#f6f3ea", "#e0dccf"), ("shashi", "#c9603a", "#ad4e2c")],
    "white": [(k, r, d) for k, r, d in (("sannyasin", "#f6f3ea", "#dcd7c8"), ("sannyasini", "#fbf8f0", "#e2ddcf"), ("swami", "#f1ede0", "#d8d2c2"), ("laxmi", "#f8f5ec", "#dfdacb"), ("sannyasini", "#f3efe4", "#dad5c6"), ("sannyasin", "#fbf9f2", "#e0dbcd"))],
    "kids": [("osho_boy", "#e6c98a", "#cfb070"), ("shashi", "#c9808a", "#b0687a"), ("osho_boy", "#a9c4d0", "#8fabb8"), ("shashi", "#f0b84a", "#d69d30"), ("osho_boy", "#e9e2d2", "#d0c8b6"), ("shashi", "#8fb89a", "#769f82")],
    "orange": [("sannyasin", "#f07a2a", "#d8641a"), ("sannyasini", "#e8582e", "#cc4720"), ("seeker", "#d8482e", "#bd3a22"), ("laxmi", "#f59a3a", "#dc8326"),
               ("sannyasini", "#f28a4a", "#d87436"), ("sannyasin", "#c93a2a", "#ad2e20")],
    "west": [("rancher", "#7a94b0", "#677f9a"), ("townslady", "#b08a9a", "#97727f"), ("rancher", "#a8745a", "#8e5f48"), ("townslady", "#8fae8a", "#7a9a76"),
             ("marshal", "#7a6a4a", "#66583c"), ("rancher", "#6a8a6a", "#587458")],
    "council": [("pharisee", "#3a4a6e", "#2e3c5a"), ("isaiah", "#6e5a4a", "#5a483a"), ("pharisee", "#5a3a4a", "#482e3c"), ("caiaphas", "#d8ccb0", "#bfb092"),
                ("pharisee", "#4a5a4a", "#3a483a"), ("elder", "#7a6a8a", "#645672")],
    "bishops": [("athanasius", "#7a2f2a", "#642622"), ("polycarp", "#c9bea2", "#b0a486"), ("arius", "#4a4a5a", "#3c3c4a"), ("athanasius", "#3a5a6a", "#2e4856"),
                ("polycarp", "#8a6a8a", "#725672"), ("arius", "#5a4a3a", "#483a2c")],
    "disciples": [("peter", "#5a7a9a", "#486480"), ("john", "#a3483f", "#873a32"), ("thomas", "#6a7a52", "#566442"), ("daniel", "#8a6a4a", "#70543a"),
                  ("thomas", "#8a5a6a", "#704856"), ("john", "#5a8a7a", "#487264")],
    "soldiers": [("legionary", "#a3261c", "#86201a")] * 6,
}
PEOPLE["ballet"] = ("#3a3a44", "#f0e6e0", "#a3222a", "#f2cdb0", "suit")
FEMALE.add("ballet")
