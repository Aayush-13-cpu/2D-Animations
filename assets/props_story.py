"""Story props drawn with the set kit: things a person holds, sits in or stands by, lit from the upper left like the sets.

Each is drawn with its foot on y=0 and its middle at x=0; BOXES is its height beside a 190-tall person. build_cutout.py
files them last, so a name here replaces the same name in a sets_<genre>.py. Words on a prop carry an id (a script's
prop text, "sign=townsign@1640:ANTELOPE", replaces them)."""
from kit import C, E, G, N, P, R, S, dk, lt, mix, shadow, wheel

INKY = "#2b2118"


def prop(body, w, h, under=6):
    return f"{-w / 2:.0f} {-h:.0f} {w:.0f} {h + under:.0f}", G(body), "0 0"


def words(x, y, text, size, c, id_="label", font="Inter", weight=800, extra=""):
    return f'<text id="{id_}" x="{x}" y="{y}" font-family="{font}, Inter, DejaVu Sans, sans-serif" font-weight="{weight}" font-size="{size}" fill="{c}" stroke="none" text-anchor="middle" {extra}>{text}</text>'


def ox(x, c="#e9dcc4"):  # a humped zebu, side on, walking right
    d, l = dk(c, .22), lt(c, .4)
    legs = "".join(P(f"M{x + a}-62L{x + a - 4}-4H{x + a + 14}L{x + a + 18}-62Z", k) + R(x + a - 5, -9, 20, 9, "#4a3a30") for a, k in ((-74, d), (-48, c), (46, d), (70, c)))
    body = P(f"M{x - 92}-112Q{x - 100}-58 {x - 60}-50Q{x}-40 {x + 72}-52Q{x + 104}-70 {x + 98}-118Q{x + 84}-134 {x + 66}-130Q{x + 58}-158 {x + 34}-150Q{x + 20}-128 {x - 20}-128Q{x - 70}-132 {x - 92}-112Z", c)
    shade = P(f"M{x - 90}-84Q{x - 20}-66 {x + 96}-92Q{x + 98}-62 {x + 72}-52Q{x}-40 {x - 60}-50Q{x - 90}-58 {x - 90}-84Z", d, N)
    neck = P(f"M{x + 74}-128Q{x + 104}-150 {x + 128}-146L{x + 120}-92Q{x + 96}-78 {x + 80}-72Z", c) + P(f"M{x + 84}-86Q{x + 94}-58 {x + 108}-62L{x + 116}-94Z", d)
    head = P(f"M{x + 108}-152Q{x + 138}-166 {x + 154}-142L{x + 176}-112Q{x + 178}-96 {x + 160}-96Q{x + 136}-98 {x + 120}-112Z", c) + E(x + 168, -104, 12, 9, "#c9a58c") + C(x + 141, -134, 4.5, INKY, N)
    horns = S(f"M{x + 118}-156Q{x + 112}-196 {x + 140}-204M{x + 132}-158Q{x + 140}-188 {x + 166}-188", "#7a6a58", 9) + P(f"M{x + 110}-146Q{x + 86}-146 {x + 82}-130Q{x + 100}-124 {x + 114}-134Z", d)
    tail = S(f"M{x - 92}-108Q{x - 112}-80 {x - 104}-44", d, 6) + P(f"M{x - 108}-48q-8 20 4 30q12-12 6-30Z", "#4a3a30")
    garland = S(f"M{x + 92}-134Q{x + 100}-96 {x + 122}-96", "#d8482c", 8) + C(x + 106, -92, 8, "#e8b23a")
    return tail + legs + body + shade + neck + horns + head + garland


def oxcart(front=False):  # cart on the left, ox on the right; riders sit in the bed between its two halves (adapt.RIDERS, FRONTS)
    wood, dark = "#a5703f", "#6f4627"
    far_ = P("M-232-96L-222-132H20L26-96Z", dk(wood, .35)) + P("M-226-98Q-150-128-70-120T20-100V-84H-226Z", "#d9b65c") + S("M-210-104l16-14M-160-112l18-12M-96-112l10-14M-30-106l16-12", "#b98f3c", 4)
    near = R(-236, -92, 266, 34, wood) + R(-236, -92, 266, 9, lt(wood, .25), N) + R(-236, -66, 266, 8, dk(wood, .25), N) + "".join(R(x, -104, 11, 50, dark) for x in (-236, -150, -64, 19))
    pole = S("M24-72L176-100", dark, 11) + R(146, -136, 12, 46, dark)
    return (far_ + pole + ox(112), near + wheel(-104, -44, 44, "#3a2a20", "#c98a4a", 10))[front]


def newspaper():
    return P("M-58-84L-4-90V-2L-58 4Z", "#efe6d0") + P("M58-84L-4-90V-2L58 4Z", "#fbf4e2") + words(27, -70, "NEWS", 17, INKY, "masthead", "Cinzel", 700) + S("M2-64L54-60M2-60L54-56", INKY, 2) \
        + R(4, -52, 26, 24, "#8f8a80") + C(17, -43, 5.5, "#4d4841", N) + P("M8-28Q17-38 26-28Z", "#4d4841", N) + S("M34-50L54-49M34-43L54-42M34-36L54-35M34-30L50-29M4-20L54-16M4-13L54-9M4-6L40-3", "#9a917f", 3) \
        + S("M-52-76L-10-81M-52-68L-10-73M-52-60L-10-65M-52-52L-10-57M-52-30L-10-35M-52-22L-10-27M-52-14L-10-19M-52-6L-24-9", "#b0a68f", 3) + R(-50, -49, 38, 14, "#a59c8a", N)


def sandalpair():
    one = lambda x, c: P(f"M{x - 34}-2Q{x - 42}-14 {x - 26}-16Q{x + 4}-12 {x + 26}-18Q{x + 42}-14 {x + 34}-3Q{x} 3 {x - 34}-2Z", c) + P(f"M{x - 30}-11Q{x}-7 {x + 34}-12Q{x + 34}-5 {x + 30}-4Q{x} 0 {x - 32}-5Z", dk(c, .3), N) \
        + S(f"M{x - 4}-13Q{x + 8}-36 {x + 26}-15M{x + 10}-28L{x + 27}-13", "#5a3522", 7)
    return one(-34, "#b5793f") + one(38, "#c98b4c")


def passport():
    c = "#1f4f6b"
    return R(-38, -98, 76, 98, dk(c, .3), 'rx="7"') + R(-40, -100, 74, 98, c, 'rx="7"') + R(-40, -100, 9, 98, lt(c, .15), N) + words(1, -80, "PASSPORT", 12, "#f0cf7a", "label", "Cinzel", 700) \
        + C(1, -46, 19, "none", 'stroke="#f0cf7a" stroke-width="4"') + S("M-18-46H20M1-65V-27M-12-60Q1-50 14-60M-12-32Q1-42 14-32", "#f0cf7a", 2.5) + S("M-16-14H18", "#f0cf7a", 4)


def gavel():
    w = "#8a4f2c"
    return E(26, -7, 42, 9, dk(w, .4)) + R(-16, -20, 84, 14, w, 'rx="5"') + R(-14, -20, 80, 5, lt(w, .3), N) \
        + f'<g transform="rotate(-24 -10 -40)">' + R(-94, -46, 92, 11, lt(w, .1), 'rx="5"') + R(-22, -74, 48, 66, w, 'rx="9"') + R(-18, -72, 11, 62, lt(w, .3), N) + R(-24, -62, 52, 7, "#d8a84a", N) + R(-24, -28, 52, 7, "#d8a84a", N) + "</g>"


def syringe():
    return f'<g transform="rotate(-32 0 -30)">' + S("M64-30H112", "#c5ccd2", 4) + R(-52, -44, 104, 28, "#e3f0f2", 'rx="4"') + R(-6, -42, 56, 24, "#b9d957", N) + R(52, -38, 14, 16, "#9aa4ac") + S("M-28-44v10M-12-44v10M4-44v10M20-44v10M36-44v10", "#6b7a80", 3) \
        + R(-92, -35, 42, 10, "#9aa4ac") + R(-100, -50, 10, 40, "#7d8890", 'rx="3"') + R(-58, -52, 8, 44, "#7d8890", 'rx="3"') + P("M112-30q12 8 2 14q-9-5-2-14Z", "#b9d957") + "</g>"


def bus():
    c = "#e3a52c"
    return shadow(0, 0, 230) + P("M-230-34V-168Q-228-186-208-186H188Q212-186 218-160L232-96V-34Z", c) + R(-230, -60, 462, 12, INKY, N) + P("M-230-168Q-228-186-208-186H188Q212-186 215-170H-230Z", lt(c, .35), N) \
        + "".join(R(x, -160, 50, 54, "#a9d8e6", 'rx="5"') + P(f"M{x + 6}-110L{x + 30}-156H{x + 44}L{x + 20}-110Z", "#d9f1f6", N) + C(x + 25, -122, 12, "#7a5a44", N) + P(f"M{x + 8}-106Q{x + 25}-122 {x + 42}-106Z", ("#b5483a", "#4f7a6a", "#4a5f8a")[i % 3], N) for i, x in enumerate((-216, -156, -96, -36, 24))) \
        + R(92, -160, 46, 126, "#7fb7c9", 'rx="4"') + S("M115-160V-34", INKY, 3) + P("M152-160H196L212-100H152Z", "#bfe4ee") + R(214, -84, 20, 18, "#fff0b0") + words(-40, -70, "COMMUNE", 22, INKY) + wheel(-136, -28, 30) + wheel(150, -28, 30)


def ballotbox():
    c = "#f2ead6"
    return R(-62, -84, 124, 84, c) + P("M62-84L84-100V-14L62 0Z", dk(c, .28)) + P("M-62-84L-40-100H84L62-84Z", lt(c, .5)) + S("M-12-92H36", INKY, 6) + f'<g transform="rotate(-8 14 -120)">' + R(-12, -146, 48, 52, "#ffffff") + S("M-4-132l8 10 16-20", "#c23a2e", 6) + "</g>" \
        + words(0, -30, "VOTE", 34, "#2f5590") + S("M-46-20H46", "#c23a2e", 5)


def mala():
    b = "".join(C(round(62 * __import__("math").cos(a), 1), round(-92 + 70 * __import__("math").sin(a) * (1.12 if a > 0 and a < 3.1416 else .9), 1), 9.5, "#8a4f2c" if i % 2 else "#a5673a") for i, a in enumerate(6.2832 * k / 24 for k in range(24)))
    return b + S("M0-16V-8", "#5a3522", 5) + E(0, 18, 24, 28, "#5a3522") + E(0, 18, 18, 22, "#f2e6cf") + P("M-12 34Q0 14 12 34Z", "#e8e2d2", N) + C(0, 12, 8, "#c98b63", N) + P("M-8 12Q0 36 8 12Z", "#f8f5ee", N)


def flask():
    g, w = "#cfe8e4", "#b7c96a"
    return P("M-15-92V-64L-40-12Q-42 0-28 0H28Q42 0 40-12L15-64V-92Z", g) + P("M-27-38L-38-13Q-39-3-28-3H28Q39-3 38-13L27-38Q12-30 0-38T-27-38Z", w, N) + S("M-9-86V-62L-30-18", "#ffffff", 5) + R(-20, -106, 40, 16, "#7a5232", 'rx="4"') \
        + C(-8, -20, 4, lt(w, .5), N) + C(10, -14, 3, lt(w, .5), N) + R(-17, -34, 34, 18, "#fff6e0") + S("M-10-28l14 8M4-28l-14 8", "#c23a2e", 4)


def tape():
    c = "#3c4450"
    return R(-64, -80, 128, 80, c, 'rx="8"') + R(-54, -72, 108, 46, "#f2ead6", 'rx="4"') + R(-54, -72, 108, 11, "#c23a2e", N) + R(-38, -54, 76, 24, "#22272f", 'rx="12"') + "".join(C(x, -42, 9, "#f2ead6") + S(f"M{x - 5}-42H{x + 5}M{x}-47V-37", INKY, 3) for x in (-24, 24)) \
        + P("M-40 0L-34-18H34L40 0Z", lt(c, .2)) + S("M-40-66H30", "#f2ead6", 3)


def podium():
    w = "#8f5a33"
    return shadow(0, 0, 66) + P("M-46 0L-52-96H52L46 0Z", w) + P("M18-96H52L46 0H22Z", dk(w, .25), N) + R(-34, -82, 60, 62, lt(w, .14), 'rx="4"') + C(-4, -51, 17, "#e0b45a") + S("M-4-62V-40M-15-51H7", w, 4) + P("M-66-96L-58-124H58L66-96Z", lt(w, .2)) + P("M-40-104L-34-122H30L36-104Z", "#fbf4e2") + S("M-30-116H24M-32-110H26", "#b0a68f", 2.5) \
        + R(-56, -8, 112, 8, dk(w, .3)) + S("M40-118Q44-146 30-156", "#4d555c", 5) + E(28, -160, 9, 12, "#3a4148")


def saladbar():
    c, g = "#b5483a", "#d6eef0"
    bowls = "".join(P(f"M{x - 25}-104Q{x}-78 {x + 25}-104Z", "#e9e2d2") + P(f"M{x - 23}-104Q{x - 12}-122 {x}-112Q{x + 12}-124 {x + 23}-104Z", k) + C(x - 6, -110, 4, d, N) + C(x + 9, -109, 3.5, d, N) for x, k, d in ((-126, "#6fae4a", "#d8342c"), (-70, "#e0b23a", "#fff0b0"), (-14, "#d8583a", "#ffd9b0"), (42, "#8fc45a", "#f2f0e0"), (98, "#f0d9a0", "#6fae4a"), (140, "#c9d95a", "#d8342c")))
    return shadow(0, 0, 170) + R(-166, -92, 332, 92, c) + P("M60-92H166V0H60Z", dk(c, .16), N) + "".join(R(x, -78, 66, 64, lt(c, .12), 'rx="4"') for x in (-154, -78, -2, 74)) + R(-176, -104, 352, 14, "#e9e2d2") + bowls \
        + S("M-160-104V-158M160-104V-158", "#9aa4ac", 7) + P("M-172-160H172L150-134H-150Z", g, 'opacity="0.75"') + S("M-120-152L-140-138M-60-154L-76-138", "#ffffff", 5) + R(-174, -168, 348, 9, "#9aa4ac")


def townsign(text="TOWN"):
    w = "#e9dcc0"
    return shadow(0, 0, 90) + R(-94, -116, 13, 116, "#8a6a48") + R(81, -116, 13, 116, "#7a5c3e") + R(-122, -150, 244, 72, dk(w, .3), 'rx="8"') + R(-122, -154, 244, 72, w, 'rx="8"') + R(-114, -146, 228, 56, "none", 'rx="6" stroke="#3f6b5a" stroke-width="4"') \
        + words(0, -108, text, 33, "#2f5546", "label", "Inter", 900, 'textLength="196" lengthAdjust="spacingAndGlyphs"')


def bonfire():
    log = "".join(f'<g transform="rotate({a} 0 -14)">' + R(-88, -24, 176, 22, "#6f4a30", 'rx="10"') + C(86, -13, 10, "#c99a6a") + C(86, -13, 5, "#8a5f3c", N) + "</g>" for a in (-16, 16, 0))
    return E(0, -2, 120, 12, "#3a2a24", N) + log + '<g id="flame">' + P("M-64-18Q-92-84-44-128Q-42-96-22-108Q-38-176 14-214Q12-168 40-156Q44-130 34-112Q58-120 62-146Q94-90 62-18Q0 0-64-18Z", "#e8592c") + P("M-42-18Q-58-64-26-92Q-18-70-6-78Q-12-126 18-152Q20-112 36-98Q52-58 40-18Q0-6-42-18Z", "#f6a12f", N) + P("M-20-18Q-30-48-6-66Q0-84 8-98Q26-56 20-18Q0-12-20-18Z", "#ffe27a", N) + "</g>" \
        + C(-78, -150, 4, "#f6a12f", N) + C(74, -184, 5, "#ffe27a", N) + C(-34, -206, 3.5, "#ffe27a", N)


def flower_string(cols=("#f0a02c", "#e8662c"), n=13):
    import math
    return "".join(C(x, y, 12, cols[i % 2]) + "".join(S(f"M{x:.1f} {y:.1f}l{7 * math.cos(a):.1f} {7 * math.sin(a):.1f}", dk(cols[i % 2], .2), 2) for a in (0.4, 1.7, 2.9, 4.2, 5.4)) + C(x, y, 3.6, lt(cols[i % 2], .5), N)
                   for i, (x, y) in enumerate((62 * math.cos(math.pi * k / (n - 1)), -58 + 52 * math.sin(math.pi * k / (n - 1))) for k in range(n)))


def woolcap():
    c = "#a8434a"
    return P("M-46-22Q-50-84 0-88Q50-84 46-22Z", c) + P("M12-87Q50-80 46-22H20Q34-60 12-87Z", dk(c, .2), N) + S("M-34-32Q-34-70-12-84M-12-30Q-14-64-2-86M12-30Q14-64 4-86M34-32Q34-68 14-84", dk(c, .3), 2.5) + S("M-44-54q11-10 22 0t22 0t22 0t22 0", "#f2e2c4", 5) \
        + R(-52, -30, 104, 28, lt(c, .12), 'rx="11"') + S("".join(f"M{x}-28v24" for x in range(-42, 46, 12)), dk(c, .22), 2.5) + C(0, -94, 13, "#f2e2c4") + S("M-8-98l6 6M2-104v10M10-98l-6 6", "#cdb88f", 2.5)


def microphone():
    return shadow(0, 0, 40) + P("M-36 0Q-34-13 0-14Q34-13 36 0Z", "#3f474f") + R(-4, -122, 8, 112, "#8a949c") + R(-4, -122, 3, 112, "#c5ccd2", N) + R(-9, -92, 18, 10, "#3f474f") + S("M0-122Q2-136 16-142", "#8a949c", 7) + f'<g transform="rotate(34 22 -150)">' + R(13, -160, 18, 30, "#3f474f", 'rx="5"') + E(22, -172, 17, 21, "#59636c") + S("M8-178H36M6-170H38M9-162H35M16-190V-154M28-190V-154", "#98a3ab", 2) + E(16, -181, 5, 7, "#dfe5e9", f'{N} opacity="0.6"') + "</g>"


def slate():
    w = "#a5703f"
    return R(-56, -84, 112, 84, w, 'rx="7"') + R(-46, -74, 92, 64, "#33433f") + S("M-34-58q8-12 14 0t14 0M0-60h30M-34-42h22M-4-44l8 8 12-16M-34-26h60", "#e9efe6", 3.5) + R(-56, -84, 112, 6, lt(w, .3), N) + R(20, -6, 34, 7, "#fbf6ea", 'rx="3"')


def mirror_tall():
    g = "#b98a3c"
    return shadow(0, 0, 60) + P("M-52 0L-38-30H38L52 0Z", dk(g, .2)) + E(0, -118, 62, 100, g) + E(0, -118, 62, 100, "none", f'stroke="{lt(g, .4)}" stroke-width="4"') + E(0, -118, 49, 86, "#bfe0e6") + P("M-34-70L14-196Q30-190 36-176L-12-46Q-26-54-34-70Z", "#e9f7f9", N) + P("M22-52L44-112Q48-90 40-70Z", "#e9f7f9", N) \
        + C(0, -222, 11, g) + P("M-18-214Q0-236 18-214Z", lt(g, .25))


def grave():  # a marble bed on two steps, roses along its top, the words cut in its face
    m = "#f3efe4"
    rose = "".join(C(x, -101, 10, k) + S(f"M{x - 4}-102q4-6 8 0M{x - 2}-98h5", dk(k, .25), 2) + P(f"M{x + 8}-97q10 0 12 8q-10 2-12-8Z", "#5f9150", N) for x, k in zip(range(-150, 160, 30), ("#e85d6a", "#f2b7c0", "#f0a02c") * 4))
    return shadow(0, 0, 215) + R(-210, -24, 420, 24, dk(m, .18)) + R(-210, -24, 420, 6, m, N) + R(-190, -46, 380, 24, dk(m, .09)) + R(-190, -46, 380, 6, "#ffffff", N) + R(-168, -92, 336, 48, m) + P("M90-92H168V-44H60Z", dk(m, .12), N) + R(-176, -100, 352, 12, "#ffffff") \
        + S("M-140-74q20 10 44 2M60-84q24 14 60 6M-30-50q20-8 34 0", "#cfc8b6", 2.5) + words(0, -70, "NEVER BORN", 17, "#8a7f66", "l1", "Cinzel", 700) + words(0, -52, "NEVER DIED", 17, "#8a7f66", "l2", "Cinzel", 700) + rose


def dam():
    c = "#c9c2b2"
    return P("M-190-150Q0-110 190-150V-120Q0-84-190-120Z", "#4f9fb8") + P("M-180-128Q0-92 180-128L150 0H-150Z", c) + P("M30-104Q110-108 180-128L150 0H40Z", dk(c, .18), N) + "".join(P(f"M{x}-84h26V0h-26Z", "#eaf6fa") + S(f"M{x + 8}-80V-6M{x + 18}-76V-4", "#9fd0de", 3) for x in (-80, -13, 54)) + P("M-170 0Q-80-20 0-8T170 0Z", "#7cc2d4") + S("M-180-128Q0-92 180-128", lt(c, .4), 9)


def barn():
    c = "#b5483a"
    return shadow(0, 0, 150) + P("M-120 0V-110L-92-160L0-200L92-160L120-110V0Z", c) + P("M40-182L92-160L120-110V0H60Z", dk(c, .18), N) + P("M-134-104L-98-168L0-212L98-168L134-104L120-104L90-156L0-196L-90-156L-120-104Z", "#e9e2d2") + R(-40, -92, 80, 92, dk(c, .3)) + S("M-40-92L40 0M40-92L-40 0M-40-92H40V0H-40Z", "#e9e2d2", 6) + R(-20, -158, 40, 34, "#ffe39a")


def shopfront():
    c = "#e2d2a8"
    awn = "".join(P(f"M{x}-128H{x + 32}L{x + 36}-92Q{x + 18}-80 {x}-92Z", k) for x, k in zip(range(-130, 130, 32), ("#b5483a", "#fbf4e2") * 4))
    return shadow(0, 0, 140) + R(-126, -190, 252, 190, c) + R(-134, -204, 268, 18, dk(c, .3)) + R(-106, -178, 212, 38, "#2f5546", 'rx="5"') + words(0, -150, "MALL", 27, "#fbf4e2") + R(-112, -90, 122, 74, "#a9d8e6") + P("M-96-20L-50-86H-28L-74-20Z", "#d9f1f6", N) + R(34, -96, 62, 96, "#7a4a2c") + R(42, -88, 46, 46, "#a9d8e6") + C(84, -34, 4, "#f0cf7a", N) + awn


def cityblock():
    b = ((-130, 150, 70, "#8d7a9a"), (-64, 236, 64, "#b5684a"), (-4, 186, 60, "#5f8a96"), (52, 262, 58, "#c9a05a"), (106, 140, 44, "#7a8f6a"))
    return shadow(10, 0, 160) + "".join(R(x, -h, w, h, c) + R(x + w * .68, -h, w * .32, h, dk(c, .2), N) + "".join(R(x + 9 + (w - 20) / 3 * i, -h + 16 + 28 * j, 11, 14, "#ffe39a" if (i * 5 + j * 3 + x) % 4 else dk(c, .35), N) for i in range(3) for j in range(int((h - 24) // 28))) for x, h, w, c in b)


def train():
    c = "#8a3b34"
    return shadow(0, 0, 250) + R(-250, -142, 330, 104, c, 'rx="8"') + R(-250, -142, 330, 22, lt(c, .3), N) + "".join(R(x, -116, 42, 40, "#ffe39a", 'rx="4"') + C(x + 21, -90, 10, "#5a4034", N) for x in (-236, -184, -132, -80, -28, 24)) + R(-250, -66, 330, 10, "#f0cf7a", N) \
        + P("M92-38V-120H120V-156H168V-120H226Q246-118 246-92V-38Z", "#3a4148") + R(126, -148, 34, 30, "#ffe39a") + P("M202-120L196-168H222L216-120Z", "#3a4148") + R(190, -176, 38, 12, "#5a646c") + C(240, -84, 11, "#ffe9a8") + P("M246-40L270-8H236Z", "#b5483a") + R(80, -52, 14, 8, INKY) \
        + "".join(wheel(x, -22, 22, "#2b2a33", "#c98a4a", 6) for x in (-210, -150, -40, 20, 130, 186, 232)) + "".join(C(x, y, r, "#e9e6e2", f'{N} opacity="0.85"') for x, y, r in ((206, -196, 18), (184, -222, 26), (148, -244, 33)))


def water():  # the whole width of the stage, in front of whoever is in it; its bands run (stage.html .ripple)
    c = "#4f9fb8"
    band = lambda y, k, o, n, amp: '<g class="ripple">' + P(f"M-1400 20V{y}" + "".join(f"q{1400 / n:.0f}-{amp} {2800 / n:.0f} 0" + f"t{2800 / n:.0f} 0" for _ in range(n // 2)) + "V20Z", k, f'{N} opacity="{o}"') \
        + "".join(S(f"M{x} {y + 26 + (x * 7) % 34}q30-16 60 0t60 0", "#e4f5f8", 5, 'opacity="0.8"') for x in range(-1330 + (y % 90), 1300, 260)) + "</g>"
    return band(-300, lt(c, .12), .94, 26, 22) + band(-232, c, .95, 20, 26) + band(-150, dk(c, .12), .96, 16, 30) + band(-66, dk(c, .24), 1, 14, 30)


def cellbars():  # the front of a whole cell, for someone to sit behind
    st = "#6d7a84"
    bar = lambda x: R(x - 9, -470, 18, 470, st, 'rx="4"') + R(x - 6, -466, 5, 462, lt(st, .45), N)
    rail = lambda y: R(-560, y, 1120, 20, dk(st, .12), 'rx="4"') + R(-556, y + 2, 1112, 5, lt(st, .35), N)
    return "".join(bar(x) for x in range(-540, 560, 90)) + rail(-440) + rail(-60) + R(150, -290, 62, 78, dk(st, .2), 'rx="6"') + C(181, -258, 9, "#20262b") + R(177, -256, 8, 24, "#20262b", N)


def hull():  # a fishing boat big enough to fill the frame: planks, ribs, a rope and oars along its side (same size as the old one)
    w, d = "#9a6436", "#5d3a20"
    planks = "".join(P(f"M{-640 + 22 * i} {-196 + 34 * i}Q0 {-168 + 36 * i} {640 - 22 * i} {-196 + 34 * i}L{636 - 22 * i - 18} {-164 + 34 * i}Q0 {-134 + 36 * i} {-636 + 22 * i + 18} {-164 + 34 * i}Z", (w, lt(w, .09), w, dk(w, .1), dk(w, .18))[i]) for i in range(5))
    nails_ = "".join(C(x, -168 + 34 * i - abs(x) * .045, 4, d, N) for i in range(4) for x in range(-520 + 40 * i, 540 - 40 * i, 130))
    grain = "".join(S(f"M{x} {-178 + 34 * i}q60 8 120 4", dk(w, .22), 3) for i in range(4) for x in range(-470 + 70 * (i % 2), 420, 230))
    rim = P("M-660-214Q0-178 660-214L652-190Q0-154-652-190Z", lt(w, .25)) + S("M-640-204Q0-170 640-204", lt(w, .5), 4)
    rope = S("M-560-180Q-500-120-440-176T-320-166T-200-160T-80-156T40-156T160-158T280-164T400-172T540-182", "#d9c48f", 8) + C(-560, -182, 11, "#c9a24a") + C(540, -184, 11, "#c9a24a")
    ends = P("M-660-214Q-690-250-676-268L-640-252L-626-206Z", dk(w, .1)) + P("M660-214Q690-250 676-268L640-252L626-206Z", dk(w, .22))
    oar = lambda x, f: f'<g transform="translate({x} -190) rotate({f * 24}) ">' + R(-8, -30, 14, 210, "#c99a5c", 'rx="6"') + P("M-20 170Q-26 250 0 262Q26 250 18 170Z", "#d9b27a") + "</g>"
    return oar(-250, 1) + planks + grain + nails_ + rope + rim + ends + oar(300, -1)


def dog():
    c = "#b5793f"
    return shadow(0, 0, 60) + S("M-46-18Q-84-30-78-62", c, 13) + P("M-50 0Q-62-60-22-78Q18-92 34-60L40 0Z", c) + P("M6-84Q30-84 34-60L40 0H14Q22-40 6-84Z", dk(c, .18), N) + P("M10 0V-46Q22-56 34-46V0Z", lt(c, .15)) + P("M-52 0Q-58-30-34-34Q-8-32-8 0Z", lt(c, .08)) + R(6, -8, 34, 9, "#f1ddb0", 'rx="4"') + R(-52, -8, 46, 9, "#f1ddb0", 'rx="4"') \
        + P("M4-84Q-6-128 26-136Q58-142 66-112L86-100Q90-84 70-82Q44-72 22-76Z", c) + P("M8-124Q-14-118-12-84Q2-74 14-96Z", dk(c, .3)) + E(82, -100, 9, 7, INKY) + C(48, -114, 4.6, INKY, N) + P("M62-86Q72-62 60-60Q50-64 54-84Z", "#e2607a") + S("M44-84Q62-78 78-88", INKY, 3) + S("M8-76Q22-66 38-72", "#c23a2e", 8) + C(24, -64, 6, "#e6c368")


def glow():  # light with no edge
    return "".join(C(0, -300, r, k, f'{N} opacity="{o}"') for r, k, o in ((300, "#ffe9a0", .14), (236, "#ffe9a0", .16), (172, "#fff0b8", .2), (112, "#fff6d6", .28), (62, "#fffdf2", .35))) + "".join(P(f"M{x} {y - 13}l4 9 9 4-9 4-4 9-4-9-9-4 9-4Z", "#fffdf2", N) for x, y in ((-190, -420), (170, -470), (220, -250), (-230, -210), (60, -560), (-70, -60)))


def reddust():  # the antidote in the air: a room full of it
    import random
    r = random.Random(4)
    return "".join(C(r.uniform(-560, 560), r.uniform(-420, -60), r.uniform(60, 150), k, f'{N} opacity="{o}"') for k, o in (("#e0392c", .16), ("#ff6a4a", .15), ("#c22a22", .14)) * 9) + "".join(C(r.uniform(-600, 600), r.uniform(-470, -20), r.uniform(3, 8), "#ff8a6a", f'{N} opacity="0.9"') for _ in range(70))


def earth():  # the planet, with room for someone to sit on top of it
    sea, land = "#3f8fb8", "#7fae5a"
    cont = P("M-190-420Q-150-500-70-500Q-20-470-60-430Q-30-390-84-360Q-100-300-60-250Q-70-190-120-200Q-150-280-176-320Q-220-360-190-420Z", land) + P("M30-470Q90-520 160-480Q220-430 250-350Q236-300 190-320Q170-280 190-230Q150-150 100-190Q80-270 40-300Q0-360 46-400Z", land) + P("M-30-120Q30-150 80-110Q60-70 10-64Q-30-80-30-120Z", land) + P("M-236-220q30-10 40 20q-14 30-34 10z", land)
    return C(0, -290, 312, "#bfe6f2", f'{N} opacity="0.25"') + C(0, -290, 290, sea) + cont + P("M60-574Q290-540 290-290Q290-40 60-6Q230-110 210-300Q200-480 60-574Z", "#17324d", f'{N} opacity="0.28"') + P("M-226-420Q-180-540-60-566Q-190-480-210-330Q-240-360-226-420Z", "#ffffff", f'{N} opacity="0.25"') \
        + "".join(P(f"M{x}-{y}q20-24 46-6q24-18 44 4q26 2 20 18H{x - 6}q-12-8 6-16Z", "#ffffff", f'{N} opacity="0.85"') for x, y in ((-210, 270), (-20, 250), (70, 420), (-90, 60), (-120, 470)))


def exam():
    return P("M-40-110L36-114L44-4L-34 0Z", "#fffdf4") + words(0, -92, "EXAM", 17, INKY, "label", "Inter", 900) + S("M-26-78L32-81M-25-66L33-69M-24-54L22-56M-22-42L34-45M-21-30L30-32", "#a59c8a", 3) + C(18, -24, 17, "none", 'stroke="#c23a2e" stroke-width="4"') + words(18, -17, "A+", 19, "#c23a2e", "mark", "Inter", 900)


def letter():
    return R(-48, -66, 96, 66, "#fbf4e2", 'rx="3"') + P("M-48-66L0-26L48-66Z", "#efe2c2") + S("M-48 0L-12-34M48 0L12-34", "#b9a67c", 2.5) + C(0, -30, 10, "#b5362f") + R(26, -60, 16, 18, "#7fae9a") + P("M-70-50h14M-74-36h18M-68-22h12", "none", 'stroke="#8a7f66" stroke-width="4"')


# ---------------------------------------------------------------- gospel
def burningbush():
    import math
    leaf = "".join(C(x, y, r, k, N) for x, y, r, k in ((-66, -52, 40, "#4f7a3e"), (0, -70, 52, "#5f8f4a"), (64, -52, 42, "#4f7a3e"), (-34, -104, 40, "#6c9c52"), (38, -106, 42, "#5f8f4a"), (0, -140, 34, "#6c9c52")))
    fl = lambda x, y, k, c: P(f"M{x - 22 * k:.0f} {y}Q{x - 34 * k:.0f} {y - 44 * k:.0f} {x - 4 * k:.0f} {y - 78 * k:.0f}Q{x - 4 * k:.0f} {y - 48 * k:.0f} {x + 8 * k:.0f} {y - 58 * k:.0f}Q{x + 36 * k:.0f} {y - 30 * k:.0f} {x + 20 * k:.0f} {y}Z", c, N)
    return shadow(0, 0, 110) + C(0, -100, 128, "#ffd98a", f'{N} opacity="0.22"') + S("M-14 0Q-6-40-34-84M10 0Q4-50 34-92M0 0V-110", "#5a3f2a", 10) + leaf + '<g id="flame">' + "".join(fl(x, y, k, "#e8662c") for x, y, k in ((-78, -40, 1), (78, -42, 1), (-40, -84, 1.25), (42, -88, 1.25), (0, -110, 1.5))) \
        + "".join(fl(x, y, k, "#ffc24a") for x, y, k in ((-76, -42, .6), (76, -44, .6), (-40, -88, .8), (42, -92, .8), (0, -116, 1))) + "</g>" + C(-58, -190, 4, "#ffc24a", N) + C(52, -204, 5, "#ffc24a", N)


def tablets():
    c = "#b5ac98"
    one = lambda x, d: P(f"M{x - 36} 0V-96Q{x - 36}-128 {x}-128Q{x + 36}-128 {x + 36}-96V0Z", c) + P(f"M{x + 12}-126Q{x + 36}-122 {x + 36}-96V0H{x + 18}Z", dk(c, .2), N) + P(f"M{x - 30}-96Q{x - 30}-120 {x - 4}-122L{x - 8}-116Q{x - 24}-112 {x - 24}-94Z", lt(c, .5), N) \
        + "".join(S(f"M{x - 20} {y}h8l4 8M{x - 4} {y}v8h8M{x + 12} {y}q8 0 6 8", "#5f5848", 3.6) for y in (-98, -80, -62, -44, -26)) + (S(f"M{x - 36}-40l12 8l-4 10", "#8f8672", 3) if d else "")
    return one(-40, True) + one(40, False)


def linen():
    c = "#f3ead2"
    return P("M-74-4Q-82-24-60-30H58Q80-24 74-4Q0 6-74-4Z", c) + P("M-66-26Q-72-44-50-48H50Q70-42 64-27Q0-18-66-26Z", lt(c, .5)) + S("M-60-14Q0-4 62-14M-54-38Q0-30 56-38", dk(c, .18), 3) + P("M30-47H50Q70-42 64-27L74-4Q60 0 44-1Z", dk(c, .12), N)


def codex():
    c = "#7a3f2a"
    lines = lambda x: "".join(S(f"M{x} {y}h{w}", "#8a7050", 2.6) for y, w in zip(range(-64, -14, 9), (50, 46, 50, 42, 50, 30)))
    return P("M-84-6Q-44-18 0-2Q44-18 84-6V-84Q44-96 0-80Q-44-96-84-84Z", c) + P("M-76-12Q-40-22 0-8V-82Q-40-96-76-86Z", "#f6ebcd") + P("M76-12Q40-22 0-8V-82Q40-96 76-86Z", "#fff6dc") + lines(-66) + lines(14) + R(-66, -80, 14, 14, "#b5362f", N) + S("M0-82V-8", dk("#f6ebcd", .3), 3) + P("M20-92V-40l7-8 7 8V-91Z", "#b5362f")


def creed():
    c = "#f1e2b8"
    rod = lambda y: R(-70, y, 140, 14, "#8a5a34", 'rx="7"') + C(-74, y + 7, 9, "#c98a4a") + C(74, y + 7, 9, "#c98a4a")
    return P("M-54-166Q-48-90-54-16H54Q48-90 54-166Z", c) + P("M30-166H54Q48-90 54-16H34Q40-90 30-166Z", dk(c, .14), N) + "".join(S(f"M-40 {y}H{w}", "#7a6140", 3) for y, w in zip(range(-146, -34, 13), (38, 30, 38, 34, 38, 24, 38, 32, 10))) + C(22, -34, 11, "#b5362f") + S("M18-34h8M22-38v8", "#f1b0a0", 2.5) + rod(-178) + rod(-20)


def nails():
    one = lambda a, x: f'<g transform="translate({x} -8) rotate({a})">' + P("M-5 0L-4-56H4L5 0L0 14Z", "#6a7178") + S("M-2-52V-4", "#aeb6bc", 2.5) + R(-13, -64, 26, 10, "#565d64", 'rx="3"') + "</g>"
    return P("M-70-2Q0-18 70-2Q0 8-70-2Z", "#8a6a48") + one(-62, 14) + one(58, -16) + one(78, 34)


def pallet():  # a bed-mat on poles, corner ropes: someone lies on it
    c = "#c9a56a"
    return shadow(0, 0, 160) + R(-168, -20, 336, 10, "#7a5232", 'rx="5"') + P("M-146-34H146L156-14H-156Z", c) + "".join(S(f"M{x}-33l-4 18", dk(c, .25), 3) for x in range(-130, 150, 20)) + P("M-146-34H-84V-48Q-116-54-146-44Z", "#e9dcc0") + R(-172, -12, 344, 9, "#8f6238", 'rx="4"') + S("M-150-12l-16-16M150-12l16-16", "#d9c48f", 4)


def crown_gold():
    c = "#e6b23a"
    return P("M-58-12L-66-74L-32-44L0-92L32-44L66-74L58-12Z", c) + P("M20-60L32-44L66-74L58-12H26Z", dk(c, .18), N) + R(-60, -20, 120, 20, lt(c, .18), 'rx="5"') + "".join(C(x, y, 7, k) for x, y, k in ((-66, -78, "#c23a2e"), (0, -97, "#2f7fae"), (66, -78, "#c23a2e"))) + "".join(E(x, -10, 7, 5.5, k) for x, k in ((-36, "#2f7fae"), (-12, "#c23a2e"), (12, "#3f9a5a"), (36, "#2f7fae"))) + S("M-50-26L-56-60", lt(c, .6), 4)


def signboard():  # the charge nailed over the cross
    c = "#b98a58"
    return R(-92, -74, 184, 74, c, 'rx="3"') + S("M-86-52q60 8 120 0M-60-20q70-8 140 2", dk(c, .2), 2.5) + words(0, -44, "KING OF", 25, "#3a2418", "l1", "Cinzel", 700) + words(0, -16, "THE JEWS", 25, "#3a2418", "l2", "Cinzel", 700) + "".join(C(x, y, 4, "#565d64") for x, y in ((-82, -64), (82, -64), (-82, -10), (82, -10)))


def crossking():  # the cross with the charge over it; its bar is 237 above the foot (adapt RIDERS "cross")
    w = "#7a5233"
    return shadow(0, 0, 90) + P("M-74 0Q-60-26-26-24Q0-38 26-24Q60-26 74 0Z", "#8f8676") + R(-15, -318, 30, 306, w) + R(6, -318, 9, 306, dk(w, .25), N) + R(-112, -252, 224, 28, lt(w, .06)) + R(-112, -233, 224, 9, dk(w, .25), N) + S("M-6-300V-40M-96-243H-20M24-243H98", dk(w, .3), 2.5) \
        + R(-40, -316, 80, 34, "#c9a56a") + words(0, -302, "KING OF", 11, "#3a2418", "l1", "Cinzel", 700) + words(0, -289, "THE JEWS", 11, "#3a2418", "l2", "Cinzel", 700)


def lamb():
    w = "#fbf6ea"
    curl = "".join(C(x, y, r, w) for x, y, r in ((-44, -52, 20), (-24, -66, 20), (2, -68, 20), (26, -62, 18), (36, -44, 17), (-50, -36, 17), (14, -38, 22), (-18, -38, 24)))
    return shadow(0, 0, 62) + "".join(R(x, -24, 10, 24, "#d9cbb4") + R(x - 1, -6, 12, 6, "#4a3a30") for x in (-42, -24, 8, 26)) + curl + E(-8, -46, 40, 22, w, N) + S("M-40-50q8 8 16 0M-12-58q8 8 16 0M8-44q8 8 16 0M-26-36q8 8 16 0", "#d9cfba", 3) \
        + P("M40-78Q66-86 76-62Q82-46 66-42Q46-42 38-58Z", "#f0dcc4") + P("M44-78Q28-84 24-68Q36-60 46-66Z", "#e2c4a8") + C(62, -64, 3.6, INKY, N) + E(74, -52, 4, 3, "#c98a78", N) + C(46, -82, 10, w) + C(58, -84, 8, w)


def firecoals():  # breakfast on the shore: coals in a ring of stones, two fish and bread on it
    st = "".join(E(x, y, 17, 11, k) for x, y, k in ((-70, -8, "#8f8a80"), (-42, -3, "#a59f92"), (-10, 0, "#8f8a80"), (24, -1, "#a59f92"), (56, -5, "#8f8a80"), (76, -14, "#a59f92")))
    fish = lambda x, y, a: f'<g transform="translate({x} {y}) rotate({a})">' + P("M-26 0Q0-17 24 0L36-10V10L24 0Q0 17-26 0Z", "#9fb3b8") + C(-15, -2, 2.6, INKY, N) + S("M-6-6q4 6 0 12M4-6q4 6 0 12", "#6f8890", 2) + "</g>"
    return E(0, -8, 84, 15, "#3a2a24", N) + "".join(C(x, y, 9, k, N) for x, y, k in ((-44, -13, "#e8592c"), (-22, -17, "#f6a12f"), (2, -14, "#e8592c"), (26, -17, "#f6a12f"), (48, -13, "#e8592c"))) + '<g id="flame">' + P("M-30-18Q-36-38-20-50Q-14-34-4-40Q-2-58 12-66Q12-44 28-40Q34-28 26-18Z", "#f6a12f") + P("M-12-18Q-12-32 0-42Q14-32 12-18Z", "#ffe27a", N) + "</g>" + S("M-66-28L66-28", "#6f4a30", 6) + fish(-30, -34, -6) + fish(28, -34, 5) + st


def chains():
    link = lambda x, y, a, c="#8a939a": f'<g transform="translate({x} {y}) rotate({a})">' + R(-13, -8, 26, 16, "none", f'rx="8" stroke="{INKY}" stroke-width="9"') + R(-13, -8, 26, 16, "none", f'rx="8" stroke="{c}" stroke-width="5"') + "</g>"
    cuff = lambda x: C(x, -22, 20, "none", f'stroke="{INKY}" stroke-width="15"') + C(x, -22, 20, "none", 'stroke="#79838b" stroke-width="10"') + S(f"M{x - 15}-32Q{x - 6}-43 {x + 6}-41", "#c5ccd2", 3)
    return cuff(-58) + cuff(58) + "".join(link(x, y, a) for x, y, a in ((-31, -14, 25), (-14, -7, 10), (4, -6, -6), (21, -9, -16), (36, -16, -28)))


def scales():
    g = "#c99a3c"
    pan = lambda x, y: S(f"M{x}-128L{x - 30} {y}M{x}-128L{x + 30} {y}", "#8a6a2c", 3) + P(f"M{x - 36} {y}H{x + 36}Q{x + 26} {y + 22} {x} {y + 22}Q{x - 26} {y + 22} {x - 36} {y}Z", g) + S(f"M{x - 28} {y + 4}H{x + 20}", lt(g, .5), 3)
    return shadow(0, 0, 56) + P("M-42 0Q-36-16 0-18Q36-16 42 0Z", g) + R(-5, -140, 10, 124, g) + R(-5, -140, 3, 124, lt(g, .5), N) + S("M-64-132Q0-146 64-124", g, 9) + C(0, -146, 10, lt(g, .2)) + pan(-62, -66) + pan(62, -54) + C(62, -62, 9, "#c23a2e")


def quill():
    return P("M-34-4Q-40-34-18-36H18Q40-34 34-4Z", "#2f3a52") + E(0, -36, 17, 5, "#161c2a") + S("M-24-26Q-28-16-24-8", "#7f8fb0", 4) + P("M4-40Q10-100 62-134Q70-100 46-70Q30-50 10-38Z", "#fbf6ea") + P("M4-40Q22-86 62-134Q70-100 46-70Q30-50 10-38Z", "#e2d8c2", N) + S("M2-34Q22-86 60-130", "#8a7050", 3) + S("M30-74l20-6M22-60l20-4M38-92l18-8", "#cbbfa4", 2.5)


def dovelight():
    return C(0, -44, 62, "#fff0b8", f'{N} opacity="0.35"') + C(0, -44, 42, "#fff6d6", f'{N} opacity="0.5"') + P("M-8-46Q-60-96-92-78Q-76-52-44-40Z", "#ffffff") + P("M8-46Q60-96 92-78Q76-52 44-40Z", "#ffffff") + S("M-74-74Q-52-60-30-44M-56-84Q-40-66-20-48M74-74Q52-60 30-44M56-84Q40-66 20-48", "#d9d4c4", 2.5) + P("M-15-52Q0-70 15-52Q20-26 0-12Q-20-26-15-52Z", "#ffffff") + P("M-12-18L-20 8L0-2L20 8L12-18Z", "#f1ece0") + C(0, -62, 10, "#ffffff") + P("M-4-60L0-50L4-60Z", "#f0a02c") + C(-4, -65, 1.8, INKY, N) + C(4, -65, 1.8, INKY, N)


def seal():
    return R(-58, -62, 116, 44, "#f1e2b8", 'rx="4"') + R(-66, -68, 16, 56, "#e2cf9c", 'rx="8"') + R(50, -68, 16, 56, "#e2cf9c", 'rx="8"') + S("M0-64V-14", "#8a2c22", 6) + P("M-24-40q-4-12 6-16q4-10 16-7q12-5 18 5q12 4 8 16q4 12-8 16q-6 10-17 6q-13 3-17-6q-10-4-6-14Z", "#b5362f") + C(0, -40, 13, "none", 'stroke="#7a1f18" stroke-width="3"') + S("M-6-40h12M0-46v12", "#f1b0a0", 3)


def idol(kind):
    c = "#d6cfbe"
    d = dk(c, .2)
    base = R(-34, -20, 68, 20, d) + R(-28, -30, 56, 12, c)
    if kind == "spring":  # a water nymph with a jar pouring
        fig = P("M-18-30Q-26-74-12-92Q0-98 12-92Q26-74 18-30Z", c) + P("M6-94Q26-74 18-30H4Q14-64 6-94Z", d, N) + C(0, -108, 15, c) + P("M-16-106Q-18-128 0-128Q18-128 16-106Q8-116 0-116Q-8-116-16-106Z", d) + P("M14-82L40-70L34-52L12-64Z", c) + P("M30-74q18-6 22 8q2 12-12 14Z", d) + S("M50-58Q58-40 52-24", "#7cc2d4", 7)
    else:  # Pan: a man to the waist, a goat below, with his pipes
        fig = P("M-16-30Q-30-52-14-70L14-70Q30-52 16-30Z", "#b9ae98") + S("M-18-40l8 6M-8-50l8 6M4-42l8 6M8-58l6 6", "#8f8672", 3) + P("M-16-68Q-20-96 0-98Q20-96 16-68Z", c) + C(0, -112, 15, c) + S("M-9-124Q-22-136-16-150M9-124Q22-136 16-150", "#8f8672", 6) + P("M-9-104L0-88L9-104Z", "#b9ae98") + "".join(R(x, -106, 5, h, "#c98a4a") for x, h in ((14, 20), (20, 17), (26, 14), (32, 11)))
    return shadow(0, 0, 44) + base + fig


def statue():  # an emperor, one arm raised, very pleased with himself
    c = "#eee8da"
    d = dk(c, .17)
    return shadow(0, 0, 80) + R(-66, -46, 132, 46, dk(c, .1)) + R(-74, -54, 148, 12, c) + R(-74, -8, 148, 8, d) + words(0, -18, "CAESAR", 22, "#8a7f66", "label", "Cinzel", 700) + P("M-28-54L-36-150Q-34-186 0-188Q34-186 36-150L28-54Z", c) + P("M10-187Q34-184 36-150L28-54H8Z", d, N) + P("M-32-164Q10-150 30-84L14-72Q-12-128-36-140Z", lt(c, .5)) \
        + P("M30-170Q62-196 70-240L56-246Q46-206 20-186Z", c) + C(64, -250, 9, c) + P("M-32-162Q-52-130-44-96L-30-98Q-34-128-22-150Z", c) + C(0, -210, 25, c) + P("M6-234Q26-230 25-208Q22-190 6-186Z", d, N) + S("M-24-220Q-12-236 2-232M24-220Q12-236-2-232M-22-212l-8-6M-16-224l-7-8M22-212l8-6M16-224l7-8", "#9a8f74", 5) + S("M-10-210h4M6-210h4M-6-198q6 4 12 0", "#8f8672", 3)


# ---------------------------------------------------------------- lore
def vial():
    return C(0, -44, 50, "#ff6a5a", f'{N} opacity="0.2"') + R(-17, -84, 34, 84, "#d6eef2", 'rx="13"') + P("M-13-50H13V-12Q13-4 0-4Q-13-4-13-12Z", "#d8342c", N) + C(-4, -34, 4, "#ff9a8a", N) + C(5, -22, 3, "#ff9a8a", N) + C(3, -44, 2.6, "#ff9a8a", N) + R(-20, -102, 40, 22, "#79838b", 'rx="5"') + S("M-12-100v18M-4-100v18M4-100v18M12-100v18", "#4d555c", 2.5) + S("M-10-74V-16", "#ffffff", 5)


def drive():
    return R(-56, -34, 76, 34, "#2b3440", 'rx="7"') + R(20, -28, 32, 22, "#c5ccd2") + R(28, -22, 8, 5, "#4d555c", N) + R(28, -14, 8, 5, "#4d555c", N) + R(-46, -27, 46, 20, "#c23a2e", 'rx="3"') + P("M-34-12l8-10 8 10Z", "#f6efdc", N) + C(10, -17, 3.5, "#6fe0e8", N)


def vest():
    c = "#6b7d45"
    pocket = lambda x, y, w=30, h=26: R(x, y, w, h, lt(c, .12), 'rx="3"') + P(f"M{x - 2} {y}H{x + w + 2}V{y + 8}L{x + w / 2} {y + 14}L{x - 2} {y + 8}Z", lt(c, .24)) + C(x + w / 2, y + 9, 2.4, "#e6c368", N)
    return P("M-34-150Q-60-146-64-120Q-50-96-60-72V-2Q-30 6-2 0V-120Z", c) + P("M34-150Q60-146 64-120Q50-96 60-72V-2Q30 6 2 0V-120Z", dk(c, .1)) + P("M-34-150Q0-120 34-150Q20-160 0-160Q-20-160-34-150Z", dk(c, .35)) + P("M-34-150L-6-112L-22-104L-44-144Z", lt(c, .16)) + P("M34-150L6-112L22-104L44-144Z", lt(c, .1)) + S("M0-118V0", "#e6c368", 4) \
        + pocket(-50, -92) + pocket(20, -92) + pocket(-52, -50, 36, 34) + pocket(16, -50, 36, 34) + R(-18, -66, 12, 8, "#c23a2e", N)


def soulstone():
    return C(0, -44, 58, "#ff9a3c", f'{N} opacity="0.22"') + C(0, -44, 42, "#ffc24a", f'{N} opacity="0.3"') + P("M0-84L34-58L26-12L0 0L-26-12L-34-58Z", "#f08a2c") + P("M0-84L34-58L10-52Z", "#ffd98a", N) + P("M0-84L-34-58L-10-52Z", "#ffe9b8", N) + P("M-10-52H10L16-18L0-6L-16-18Z", "#ffb84a", N) + P("M10-52L34-58L26-12L16-18Z", "#d8662c", N) + S("M0-84L10-52L16-18L0 0M0-84L-10-52L-16-18M-34-58L-10-52H10L34-58", "#a5481c", 2.5) + P("M-24-100l4 8 8 4-8 4-4 8-4-8-8-4 8-4Z", "#fff6dc", N)


def batons():
    one = lambda a: f'<g transform="rotate({a} 0 -56)">' + R(-9, -112, 18, 74, "#7fe4f2", f'rx="9" {N} opacity="0.35"') + R(-5, -108, 10, 66, "#bff4fb", 'rx="5"') + S("M-3-104l6 10-6 10 6 10-6 10 6 10", "#2f9fd0", 2.5) + R(-7, -44, 14, 46, "#2b3440", 'rx="5"') + S("M-7-34H7M-7-24H7M-7-14H7", "#6f7d8c", 3) + C(0, -44, 8, "#4d5a68") + "</g>"
    return one(-38) + one(38) + S("M-10-122l8 12-8 6 10 12M16-118l-6 10 8 4-6 10", "#bff4fb", 4)


def vialcase():
    c = "#3a4148"
    v = "".join(R(x, -58, 15, 44, "#d6eef2", 'rx="6"') + R(x + 2.5, -42, 10, 25, "#d8342c", f'{N} rx="4"') + R(x - 1, -64, 17, 9, "#8a949c", 'rx="2"') for x in range(-84, 80, 24))
    return P("M-104-72L-92-140H92L104-72Z", lt(c, .1)) + P("M-88-80L-78-130H78L88-80Z", "#7a2a30") + R(-108, -72, 216, 72, c, 'rx="8"') + R(-96, -64, 192, 54, "#1e2329", 'rx="5"') + v + R(-18, -8, 36, 12, "#c5ccd2", 'rx="4"')


def gravestone(text="NATASHA"):
    c = "#a9aeb2"
    fl = "".join(S(f"M{x} 0Q{x - 4}-16 {x + d}-26", "#5f8f4a", 3) + C(x + d, -30, 8, k) + C(x + d, -30, 3, "#ffe39a", N) for x, d, k in ((-58, -8, "#e85d6a"), (-40, 4, "#ffffff"), (44, -2, "#f4c542"), (60, 8, "#e85d6a")))
    return shadow(0, 0, 92) + P("M-70 0V-112Q-70-172 0-172Q70-172 70-112V0Z", c) + P("M24-168Q70-160 70-112V0H40Q52-84 24-168Z", dk(c, .18), N) + P("M-62-110Q-62-160-10-164L-14-156Q-52-150-52-108V-12H-62Z", lt(c, .4), N) + R(-82, -12, 164, 12, dk(c, .25), 'rx="3"') + P("M0-146l5 11 12 1-9 8 3 12-11-6-11 6 3-12-9-8 12-1Z", "#7a8086", N) \
        + words(0, -78, text, 21, "#4d555c", "label", "Cinzel", 700) + words(0, -54, "DAUGHTER", 13, "#5d656c", "l2", "Cinzel", 700) + words(0, -38, "SISTER", 13, "#5d656c", "l3", "Cinzel", 700) + fl + P("M8-4Q4-24 18-26Q32-24 28-4Z", "#c98a4a") + C(18, -32, 10, "#c98a4a") + C(10, -40, 4.5, "#c98a4a") + C(26, -40, 4.5, "#c98a4a") + C(15, -33, 1.6, INKY, N) + C(21, -33, 1.6, INKY, N)


def quinjet():
    c = "#5a6c7c"
    return shadow(0, 0, 220, .16) + P("M-240-72Q-250-104-200-112L-30-146Q60-160 150-128Q226-104 250-78Q226-56 120-50H-190Q-232-52-240-72Z", c) + P("M-240-72Q-60-84 250-78Q226-56 120-50H-190Q-232-52-240-72Z", dk(c, .24), N) + P("M96-140Q168-130 212-98Q160-92 110-100Z", "#bfe4ee") + P("M108-134Q150-128 178-110", "none", 'stroke="#ffffff" stroke-width="5"') \
        + P("M-210-110L-250-186H-196L-130-124Z", lt(c, .12)) + P("M-60-80L-176-30H-92L50-76Z", lt(c, .1)) + P("M-196-92q-40 4-56 14q16 12 56 12Z", "#2b3440") + P("M-252-92l-40 14 40 14Z", "#ffc24a", N) + P("M-252-86l-22 8 22 8Z", "#fff0b0", N) + S("M-150-118L110-112M-120-60H110", lt(c, .35), 3) + C(-20, -112, 13, "#f6efdc") + P("M-20-121l3 6h6l-5 4 2 7-6-4-6 4 2-7-5-4h6Z", "#c23a2e", N) \
        + S("M-96-50V-12M86-50V-12", "#3a4148", 8) + wheel(-96, -13, 13) + wheel(86, -13, 13)


def bomb():
    return R(-58, -66, 116, 66, "#3f474f", 'rx="9"') + R(-58, -66, 116, 13, "#5d6871", f'{N} rx="7"') + "".join(R(x, -92, 22, 48, "#c23a2e", 'rx="5"') + R(x, -80, 22, 6, "#f6efdc", N) for x in (-46, -20, 6)) + R(34, -56, 18, 34, "#22272f") + R(-40, -40, 66, 28, "#161b22", 'rx="4"') + words(-7, -18, "00:07", 22, "#ff5a4a", "label") + S("M-36-92Q-30-112-8-104T40-92M10-92Q26-118 44-98V-56", "#e6b23a", 4) + C(43, -38, 5, "#6fe06a", N)


def shield():  # a soldier's shield of our own: steel rim, blue field, a white star over two bars
    star = "M0-30l7 20 21 0-17 13 6 21-17-13-17 13 6-21-17-13 21 0Z"
    return P("M-54-118Q0-134 54-118V-58Q50-20 0 0Q-50-20-54-58Z", "#aeb7be") + P("M-45-110Q0-124 45-110V-59Q41-28 0-11Q-41-28-45-59Z", "#2f5590") + P("M14-119Q32-116 45-110V-59Q41-28 0-11Q18-40 14-119Z", "#254677", N) + P("M-45-52H45Q44-42 39-36H-39Q-44-42-45-52Z", "#c23a2e", N) \
        + f'<g transform="translate(0 -82) scale(.8)">' + P(star, "#f6efdc") + "</g>" + P("M-38-104Q-20-112-4-113Q-30-92-34-62Q-40-84-38-104Z", "#ffffff", f'{N} opacity="0.3"')


def fridge():
    c = "#dfe6e6"
    note = lambda x, y, k, t: f'<g transform="rotate({(x * 7) % 9 - 4} {x} {y})">' + R(x - 19, y - 15, 38, 28, k) + words(x, y + 4, t, 11, INKY, f"n{abs(x)}") + C(x, y - 13, 3.4, "#c23a2e", N) + "</g>"
    return shadow(0, 0, 78) + R(-66, -232, 132, 232, c, 'rx="9"') + P("M32-232H57Q66-232 66-223V-9Q66 0 57 0H32Z", dk(c, .14), N) + S("M-66-150H66", INKY, 3) + R(-54, -212, 8, 46, "#8a949c", 'rx="4"') + R(-54, -134, 8, 74, "#8a949c", 'rx="4"') + note(-8, -196, "#ffe39a", "STEVE") + note(34, -186, "#bfe4ee", "TONY") + note(4, -112, "#f2b7c0", "NAT") + note(38, -92, "#c9e6a8", "CLINT") + R(-8, -70, 44, 34, "#ffffff") + P("M-4-40l12-18 10 10 8-12 10 20Z", "#6fae8a", N)


def skullflag():  # the hidden enemy's banner, our own design: a red skull-faced squid
    return R(-4, -206, 8, 206, "#8a949c") + P("M4-200H116L98-156L116-112H4Z", "#a82a24") + f'<g transform="translate(54 -158)">' + C(0, -6, 20, "#17141a", N) + R(-11, 8, 22, 11, "#17141a", N) + C(-7, -7, 5, "#a82a24", N) + C(7, -7, 5, "#a82a24", N) + S("M-12 18q-10 10-20 2M-5 20q-4 14-14 12M5 20q4 14 14 12M12 18q10 10 20 2", "#17141a", 5) + "</g>" + shadow(0, 0, 30)


def arrow():
    return f'<g transform="rotate(-8 0 -20)">' + S("M-72-20H62", "#8a6a48", 6) + P("M60-32L92-20L60-8L68-20Z", "#c5ccd2") + P("M-72-20L-92-34H-70L-56-20L-70-6H-92Z", "#6a4fa8") + "</g>"


def hammer():  # a storm god's, our own: a stone block on a strapped haft, sparking
    return f'<g transform="rotate(18 0 -60)">' + R(-9, -78, 18, 82, "#7a4f30", 'rx="5"') + S("M-9-64L9-54M-9-46L9-36M-9-28L9-18", "#d8a84a", 4) + C(0, 8, 9, "#8a949c") + P("M-62-138L-52-148H52L62-138V-88L52-78H-52L-62-88Z", "#8d97a1") + P("M18-148H52L62-138V-88L52-78H24Z", dk("#8d97a1", .2), N) + S("M-40-132H38M-40-94H38M-30-113q12-12 24 0t24 0", "#c5ced6", 4) + "</g>" + S("M-84-128l16 8-8 8 16 8M86-150l-14 12 10 4-14 12", "#8fe0ff", 5)


def helmet():  # a flying suit's
    c = "#c9402f"
    return P("M-50-20Q-58-118 0-122Q58-118 50-20L30 0H-30Z", c) + P("M14-121Q58-112 50-20L30 0H14Q34-60 14-121Z", dk(c, .22), N) + P("M-34-88Q0-100 34-88L30-36L18-8H-18L-30-36Z", "#e8b23a") + P("M-28-66L-8-60L-10-50L-28-54ZM28-66L8-60L10-50L28-54Z", "#d9f6ff") + S("M-14-24H14M-10-16H10", "#8a5f1c", 4) + P("M-42-90Q-34-112-10-116Q-30-100-34-84Z", "#ffffff", f'{N} opacity="0.35"')


def greenfist():
    c = "#6fae4a"
    return P("M-34 0L-40-58Q-48-112-20-114H30Q56-112 50-70L38 0Z", c) + "".join(P(f"M{x}-112Q{x - 4}-134 {x + 9}-134Q{x + 22}-134 {x + 20}-110V-84Q{x + 10}-76 {x}-84Z", lt(c, .08 * i)) for i, x in enumerate((-32, -11, 10, 30))) + P("M-46-84Q-62-70-46-54L6-58Q18-70 6-82Z", lt(c, .12)) + P("M-38-14L-60-2 -44-30ZM38-14L58-2 44-30Z", "#6a4fa8") + S("M-26-40q8-10 18-4M4-34q10-8 20 0", dk(c, .3), 4)


def revolver():  # side on, barrel to the right, held by its grip
    return P("M-34-20Q-50-4-52 20L-26 24Q-24 6-12-4Z", "#7a4a2b") + P("M-40-44L64-44L64-28L-8-28L-12-10L-30-14L-44-26Z", "#59636b") + R(58, -50, 8, 8, "#59636b") \
        + R(-22, -50, 34, 28, "#79858e", 'rx="6"') + S("M-12-48V-24M0-48V-24", "#4a535a", 2.4) + S("M-8-10Q-6 6 10-2Q12-14 6-26", INKY, 3.4) + P("M-40-44L-50-56L-38-58L-30-44Z", "#59636b")


def rifle():  # stands on its stock
    return P("M-16 0L14 0L9-46L-6-48Z", "#7a4a2b") + P("M-6-48L9-46L7-92L-5-92Z", "#8d5a36") + R(-5, -190, 9, 100, "#59636b") + R(-8, -118, 15, 34, "#8d5a36") \
        + R(-5, -196, 9, 7, INKY) + S("M7-64Q22-60 16-46", INKY, 3) + S("M9-70L20-74", "#59636b", 4)


def pyre():  # a stake in a stack of split logs, not yet lit (fire: a separate prop that pops onto it)
    logs = "".join(f'<g transform="translate(0 {y}) rotate({a} 0 -12)">' + R(-w / 2, -22, w, 20, "#6f4a30", 'rx="9"') + C(w / 2 - 2, -12, 9, "#c99a6a") + C(w / 2 - 2, -12, 4.5, "#8a5f3c", N) + "</g>"
                   for y, a, w in ((0, -9, 190), (0, 9, 190), (-20, -6, 160), (-20, 7, 150), (-40, 0, 120), (-56, -4, 84)))
    return E(0, -2, 120, 12, "#3a2a24", N) + R(-8, -228, 16, 214, "#5a3a24", 'rx="4"') + S("M-9-168h18M-9-158h18", "#3a2a1c", 3) + logs


def pistols():
    one = lambda a, x: f'<g transform="translate({x} -44) rotate({a})">' + R(-20, -20, 92, 21, "#3a434c", 'rx="3"') + R(-20, -20, 92, 7, "#6d7a86", N) + R(-14, 0, 60, 9, "#2b323a") + P("M-16 6L-30 46H-6L6 6Z", "#22272e") + S("M6 10q4 18 18 16l4-16", "#22272e", 5) + S("M-20 18l14 2M-23 28l14 2", "#566270", 3) + "</g>"
    return one(-32, -26) + f'<g transform="scale(-1 1)">{one(-32, -26)}</g>'


def bulb():
    return C(0, -86, 62, "#ffe9a0", f'{N} opacity="0.35"') + P("M-40-88Q-40-130 0-132Q40-130 40-88Q40-64 20-46V-30H-20V-46Q-40-64-40-88Z", "#ffd94a") + P("M-24-96Q-22-118-4-120Q-16-104-14-84Z", "#fff6d6", N) + S("M-12-46V-70L-18-80L0-72L18-80L12-70V-46", "#c9821c", 4) + R(-20, -30, 40, 9, "#aeb7be") + R(-18, -21, 36, 9, "#8a949c") + R(-12, -12, 24, 9, "#6d7a86") + S("M-66-128l-12-10M66-128l12-10M0-146v-14M-74-84h-14M74-84h14", "#ffc24a", 6)


def policecar():
    c = "#f1f3f4"
    return shadow(0, 0, 170) + P("M-168-26V-64Q-164-78-140-80L-96-86L-56-122Q-50-128-40-128H40Q52-128 60-120L96-84L146-76Q168-72 168-50V-26Z", c) + P("M-168-52H168V-26H-168Z", "#23364e", N) + P("M-86-86L-50-118H-6V-86ZM6-86V-118H40Q48-118 54-112L80-86Z", "#8fc4d8") + words(0, -58, "POLICE", 19, "#23364e") + R(-30, -144, 28, 16, "#d8342c", 'rx="4"') + R(2, -144, 28, 16, "#2f7fd8", 'rx="4"') \
        + '<g id="flame">' + C(-16, -138, 34, "#ff6a5a", f'{N} opacity="0.35"') + C(16, -138, 34, "#6ab8ff", f'{N} opacity="0.35"') + "</g>" + C(160, -56, 8, "#fff0b0") + R(-170, -62, 8, 14, "#d8342c") + wheel(-104, -26, 26) + wheel(104, -26, 26)


def cabrio():  # an open car that has had a bad day: riders sit in it (adapt.RIDERS); one door is gone
    c = "#e0b23a"
    return shadow(0, 0, 190) + P("M44-76L78-120L86-120L64-76Z", "#bfe0ea") + S("M78-120L58-76", "#6d7a86", 5) + P("M-186-34Q-192-74-158-80L-100-84Q-84-72-50-72L48-78L150-70Q186-66 190-40V-26H-186Z", c) + P("M-60-72L40-77L34-30H-54Z", "#4a3a36") + P("M-60-72L-50-30H-40L-46-72Z", dk(c, .3), N) + P("M-186-42H190V-26H-186Z", dk(c, .2), N) + S("M-150-60l18-8 8 12 20-10M96-58l14-6 6 10", dk(c, .45), 4) + C(180, -56, 10, "#ffe9a8") + R(-192, -62, 9, 14, "#d8342c") + S("M-194-24H194", "#8a949c", 7) + wheel(-116, -27, 28) + wheel(116, -27, 28)


def sandwich():
    return E(0, -5, 66, 9, "#e9e2d2") + P("M-46-10L0-62L46-10Z", "#f1ddb0") + P("M-46-10L0-62L4-50L-30-10Z", "#c98f52", N) + P("M-40-18Q-20-8 0-18T40-18L46-10H-46Z", "#7fae5a") + P("M-30-27H30L36-20H-36Z", "#e8592c") + P("M-24-34H24L30-27H-30Z", "#ffd94a")


def chip():
    return C(0, -36, 46, "#ff5a4a", f'{N} opacity="0.22"') + "".join(S(f"M{x}-72V-62M{x}-10V0M-36 {y}H-26M26 {y}H36", "#c9a24a", 5) for x, y in ((-14, -50), (0, -36), (14, -22))) + R(-27, -63, 54, 54, "#2b3440", 'rx="5"') + R(-15, -51, 30, 30, "#3f4c5c", 'rx="3"') + C(0, -36, 7, "#ff5a4a")


def teacup(full=False):  # a raku tea bowl, steaming; full: the tea runs over the brim and across the table
    glaze, tea = "#4f6f64", "#9a6a2c"
    steam = "".join(S(f"M{x}-118q-12-16 0-32t0-32", "#cfc8b8", 5, 'opacity="0.7"') for x in (-24, 4, 32))
    body = P("M-70-100Q-72-34-38-12H38Q72-34 70-100Z", glaze) + P("M18-100H70Q72-34 38-12H16Q44-40 18-100Z", dk(glaze, .2), N) + P("M-60-88Q-60-50-44-30", "none", f'stroke="{lt(glaze, .4)}" stroke-width="6"') \
        + R(-30, -14, 60, 14, dk(glaze, .3)) + E(0, -100, 70, 16, dk(glaze, .35)) + E(0, -98, 60, 11, tea) + P("M-70-100Q-58-70-40-74T-8-66T26-76T70-100Q40-86 0-84T-70-100Z", "#e6dcc2", N)
    if not full:
        return steam + body
    run = "".join(P(f"M{x - 9}-98Q{x - 12}-50 {x - 8}-4H{x + 8}Q{x + 12}-50 {x + 9}-98Z", tea, N) + S(f"M{x - 3}-84v60", lt(tea, .4), 3) for x in (-56, -14, 34, 62))
    return E(6, -3, 190, 17, tea, N) + E(-30, -6, 70, 5, lt(tea, .35), N) + steam + body + E(0, -104, 64, 13, tea) + E(-14, -107, 26, 4, lt(tea, .45), N) + run


def elephant(c="#8f8c92"):  # side on, walking right, a rope round the near hind foot
    d, l = dk(c, .2), lt(c, .3)
    legs = "".join(P(f"M{x}-110V0H{x + 50}V-110Z", k) + "".join(E(x + 9 + 16 * i, -5, 7, 5, "#e8e2d4", 'stroke-width="1.5"') for i in range(3)) for x, k in ((-130, d), (-74, c), (44, d), (92, c)))
    body = P("M-160-150Q-160-270-30-276Q90-282 140-214Q156-150 130-104Q0-70-140-96Q-158-110-160-150Z", c) + P("M-156-140Q0-96 138-140Q146-116 130-104Q0-70-140-96Q-152-106-156-140Z", d, N)
    trunk = P("M196-206Q238-150 222-84Q216-46 236-34L222-18Q190-30 192-84Q196-136 168-160Z", c) + S("M204-140q14-4 22-2M204-112q12-2 20 0M200-86q12 0 20 2", d, 3)
    head = P("M96-214Q100-292 168-290Q226-284 222-206Q214-154 170-152Q104-150 96-214Z", c)
    ear = P("M96-266Q36-264 40-196Q48-142 92-150Q128-170 126-226Q122-258 96-266Z", d) + P("M92-250Q56-246 58-198Q64-162 90-166Q112-182 110-224Z", lt(d, .14), N)
    tusk = P("M180-166Q206-140 236-152Q212-122 178-142Z", "#f4ecd8")
    tail = S("M-158-200Q-182-160-172-112", d, 7) + P("M-178-116q-6 20 6 28q10-12 4-28Z", "#4a4448")
    return tail + legs + body + head + trunk + tusk + ear + C(176, -232, 6, INKY, N) + S("M-76-14h54", "#b98a4a", 9) + S("M-76-24h54", "#8a6230", 4)


def lute(c="#a8632c"):  # a three-stringed lute of old India: a gourd, a long neck
    return R(-11, -330, 22, 214, dk(c, .25), 'rx="6"') + P("M-16-330Q0-362 16-330Z", dk(c, .35)) + "".join(S(f"M{s * 11}-{y}h{s * 22}", "#e8c878", 7) for s, y in ((-1, 312), (1, 296), (-1, 280))) \
        + P("M0-130Q64-124 62-60Q58 0 0 0Q-58 0-62-60Q-64-124 0-130Z", c) + P("M20-126Q64-116 62-60Q58 0 0 0Q44-20 40-66Q38-104 20-126Z", dk(c, .2), N) + C(0, -70, 20, "#3a2414") \
        + R(-22, -26, 44, 9, "#f0e2bc") + "".join(S(f"M{x}-322V-22", "#f4ecd2", 2) for x in (-6, 0, 6))


def raft():  # seven bamboo poles lashed with cord, seen from a little above
    poles = "".join(R(-200 + 5 * (i % 2), -66 + 9 * i, 396, 11, k, 'rx="5.5"') + "".join(S(f"M{x + 14 * (i % 3)}-{66 - 9 * i}v11", dk(k, .3), 2.4) for x in (-150, -60, 50, 140)) for i, k in enumerate(("#9fb864", "#b6c878", "#8fa854", "#adc06c", "#98b05c", "#b6c878", "#8fa854")))
    return poles + "".join(P(f"M{x}-70h16V0h-16Z", "#b98a4a") + S(f"M{x}-54l16-8M{x}-36l16-8M{x}-18l16-8", "#7a5426", 2.4) for x in (-128, 112))


def salt():  # a lump of rock salt
    return P("M-60 0L-52-40L-16-66L30-58L60-26L54 0Z", "#f6f2ea") + P("M30-58L60-26L54 0H14L4-30Z", "#d8d4d0", N) + S("M-52-40L4-30L30-58M4-30L14 0", "#b9b4ae", 2.6) + C(-30, -44, 4, "#ffffff", N)


def dharmawheel():  # the wheel of the teaching: gold, eight spokes
    gold = "#e2b23a"  # (class wheel: stage.html turns it as it rolls)
    rim = f'<circle cx="0" cy="-140" r="112" fill="none" stroke="{INKY}" stroke-width="30"/><circle cx="0" cy="-140" r="112" fill="none" stroke="{gold}" stroke-width="23"/>'
    spokes = "".join(f'<g transform="rotate({a} 0 -140)">' + R(-6, -246, 12, 98, gold) + C(0, -252, 9, "#c2452e") + "</g>" for a in range(0, 360, 45))
    return f'<g class="wheel" data-c="0 -140 126">{rim}{spokes}{C(0, -140, 26, gold)}{C(0, -140, 10, "#c2452e")}</g>'


def katana():  # a samurai's sword: one long curve, a round guard, a bound grip
    grip = S("M-7-18L7-30M7-18L-7-30M-7-38L7-50M7-38L-7-50M-7-58L7-70M7-58L-7-70", "#e9dfc8", 3)
    return P("M-7-88Q-16-200 10-296Q18-280 14-262Q0-190 8-88Z", "#e4e9ee") + S("M-1-92Q-8-190 9-272", "#a9b2bc", 2.6) + R(-9, -84, 18, 84, "#26313f", 'rx="6"') + grip + R(-22, -94, 44, 11, "#c9a13c", 'rx="5"')


def bokken():  # the same sword cut from one piece of oak
    return P("M-8 0Q-18-170 8-286Q18-272 15-254Q2-160 9 0Z", "#b07a42") + S("M-2-14Q-8-160 9-262", "#8a5a2c", 2.8) + R(-13, -92, 25, 10, "#7a4c24", 'rx="4"')


def horse(c="#9a6436"):
    d, m = dk(c, .26), "#3a2414"
    leg = lambda x, k, b=0: P(f"M{x}-156Q{x + 4}-96 {x + 6 + b}-78L{x + 4 + b}-18H{x + 26 + b}L{x + 30 + b}-80Q{x + 40}-110 {x + 46}-156", k) + P(f"M{x + 1 + b}-20H{x + 29 + b}L{x + 33 + b} 0H{x - 3 + b}Z", "#2c2019")
    body = P("M-160-190Q-164-250-92-250Q-20-234 58-248Q126-254 138-206Q142-148 96-138Q0-120-102-136Q-156-146-160-190Z", c) + P("M-140-156Q-10-128 120-152Q108-138 92-136Q0-120-102-136Q-128-140-140-156Z", d, N)
    neck = P("M62-244Q100-292 116-334L168-318Q164-250 140-192Q108-168 78-204Z", c)
    head = P("M110-318Q114-350 148-348L208-296Q226-276 212-260Q196-246 170-258L148-272Q124-270 112-292Z", c) + P("M192-310L208-296Q226-276 212-260Q198-248 178-254Q178-288 192-310Z", lt(c, .35), N) + S("M184-262Q198-262 208-270", INKY, 3) + C(206, -280, 3.4, INKY, N)
    ears = P("M120-340L114-378L142-346Z", d) + P("M136-344L138-382L158-342Z", c)
    mane = P("M134-346Q84-314 58-238Q78-254 92-246Q100-262 98-274Q112-274 112-294Q126-300 122-318Q138-322 140-344Z", m) + P("M134-350Q160-346 164-320Q146-326 134-336Z", m)
    eye = C(156, -312, 7, "#1c1410", N) + C(158.500, -314.500, 2.4, "#ffffff", N)
    tack = P("M-56-252Q-6-236 44-248L54-182Q0-166-62-180Z", "#b3402e") + S("M-60-190Q0-176 52-192", "#e2b23a", 5) + S("M172-322L150-272M190-300Q120-210 40-240", "#4a2f1a", 4.5)
    return P("M-154-222Q-214-212-206-112Q-204-70-188-54Q-180-120-148-168Z", m) + leg(-118, d, -6) + leg(58, d, 8) + neck + body + leg(-150, c) + leg(86, c) + mane + head + ears + eye + tack


def lowtable():  # for people who sit on the floor
    return S("M-84-24L-90 0M84-24L90 0", "#4a2f1c", 9) + P("M-104-34H104L98-22H-98Z", "#7d4a2a") + S("M-92-30H92", "#a5693f", 3)


def arrowin():  # one that has struck: the wound at the anchor, the shaft out of it toward the side they face
    return C(0, 0, 11, "#8e1f1f", N) + f'<g transform="rotate(-24)">' + S("M0 0H104", "#8a6a48", 6) + P("M92 0L112-14H134L120 0L134 14H112Z", "#6a4fa8") + "</g>"


def teastream():  # tea on its way into a cup: the top at the spout, the foot in the cup
    return P("M-9-196Q-5-100-7 0H7Q5-100 5-196Z", "#b98a34") + S("M-1-186Q1-90 0-8", "#ecd08a", 3) + P("M-22 2Q-26-12-14-8Q0-18 14-8Q26-12 22 2Z", "#d9b25a")


def donkey(c="#9b918a"):  # small, grey, all ears; a blanket for whoever rides it
    d, l, m = dk(c, .24), "#e3dbd0", "#4c443f"
    leg = lambda x, k, b=0: P(f"M{x}-140Q{x + 4}-92 {x + 6 + b}-74L{x + 4 + b}-16H{x + 26 + b}L{x + 30 + b}-76Q{x + 40}-104 {x + 46}-140", k) + P(f"M{x + 1 + b}-20H{x + 29 + b}L{x + 32 + b} 0H{x - 2 + b}Z", "#2c2019")
    body = P("M-150-180Q-156-242-84-244Q-14-232 62-242Q126-246 134-196Q138-140 92-126Q0-104-96-122Q-146-132-150-180Z", c) + P("M-132-146Q-8-114 116-142Q106-128 92-126Q0-104-96-122Q-118-128-132-146Z", l, N)
    neck = P("M62-236Q98-280 110-322L166-304Q162-240 140-188Q108-160 78-198Z", c)
    head = P("M102-306Q106-346 144-344L214-284Q236-262 218-242Q200-228 172-242L144-258Q114-258 102-282Z", c) + P("M192-303L214-284Q236-262 218-242Q200-230 178-238Q174-276 192-303Z", l, N) + S("M186-248Q202-246 214-256", INKY, 3) + C(211, -268, 3.6, INKY, N)
    ear = lambda x, k, a: f'<g transform="rotate({a} {x} -336)">' + P(f"M{x - 13}-334Q{x - 24}-396 {x}-440Q{x + 24}-396 {x + 13}-334Z", k) + P(f"M{x - 5}-342Q{x - 11}-394 {x}-422Q{x + 11}-394 {x + 5}-342Z", "#d9b3a2" if k == c else dk(k, .2), N) + "</g>"
    mane = P("M112-340L100-352L98-328L84-332L86-308L72-308L78-284L62-280L72-256L58-240Q92-244 104-280Q112-310 124-338Z", m)
    eye = E(150, -306, 8, 8.5, "#1c1410", N) + C(153, -309, 2.8, "#ffffff", N) + S("M138-320Q150-328 162-318", INKY, 4)
    tack = P("M-62-248Q-8-232 46-246L56-176Q0-160-70-174Z", "#b3402e") + S("M-68-184Q0-170 54-186", "#e2b23a", 5) + S("M166-318L142-262M186-290Q120-200 40-236", "#4a2f1a", 4.5)
    tail = S("M-146-206Q-184-176-176-112", d, 8) + P("M-182-118Q-196-84-178-64Q-162-84-170-118Z", m)
    return tail + leg(-112, d, -6) + leg(54, d, 8) + ear(118, d, -16) + neck + body + leg(-142, c) + leg(82, c) + mane + head + ear(138, c, 10) + eye + tack


def wolf(c="#7d8391"):  # lean and grey, head low, a bushy tail
    d, l = dk(c, .28), "#d5d6da"
    leg = lambda x, k: P(f"M{x - 4}-116Q{x + 6}-70 {x + 4}-50L{x + 1}-10H{x + 20}L{x + 24}-50Q{x + 34}-80 {x + 38}-116", k) + P(f"M{x - 1}-12H{x + 20}Q{x + 34}-10 {x + 34} 0H{x - 2}Z", dk(k, .12))
    tail = P("M-120-164Q-182-172-206-122Q-222-84-204-58Q-196-74-184-76Q-186-62-176-60Q-158-84-154-104Q-140-128-112-128Z", c) + P("M-214-92Q-216-72-204-58Q-196-74-184-76Q-186-62-176-60Q-166-72-162-84Q-190-104-214-92Z", d, N)
    body = P("M-132-142Q-138-188-74-186Q0-172 54-190Q112-196 118-150Q112-92 60-92Q36-92 0-100Q-40-112-78-94Q-126-96-132-142Z", c) + P("M-116-110Q-60-118-30-112Q20-98 108-122Q96-92 60-92Q36-92 0-100Q-40-112-78-94Q-102-96-116-110Z", l, N)
    ruff = P("M36-184L52-208L66-204L80-226L96-218L126-232L146-152L128-146L128-124L108-126L100-104L84-114L70-100L62-118L46-118Z", c) + P("M128-146L128-124L108-126L100-104L84-114L70-100Q80-146 140-176L146-152Z", l, N)
    ears = P("M104-234L96-284L130-250Z", d) + P("M122-242L124-296L152-250Z", c) + P("M128-250L129-280L144-252Z", "#3a3d46", N)
    head = P("M92-200Q96-244 138-248Q160-248 172-228L226-206Q238-198 230-186Q206-172 178-174Q150-160 118-168Z", c) + P("M168-210L228-200Q236-194 230-186Q206-172 178-174Q150-160 128-166Q140-196 168-210Z", l, N)
    jaw = S("M228-188Q200-180 176-186", INKY, 3.4) + P("M214-186L209-174L205-185ZM196-184L192-174L187-184Z", "#ffffff", 'stroke-width="1.4"') + E(229, -201, 8, 6.5, "#1c1a20", N)
    eye = P("M144-222Q156-230 168-216Q156-210 144-222Z", "#f2b632", 'stroke-width="2"') + C(157, -218, 3.2, INKY, N) + S("M138-232L168-224", INKY, 5)
    return tail + leg(-112, d) + leg(50, d) + body + leg(-138, c) + leg(76, c) + ruff + ears + head + jaw + eye


def beef():  # a side of beef on the block: ribs, fat, a shank
    r = "".join(S(f"M{x}-74Q{x + 12}-44 {x + 2}-14", "#f0dcc8", 6) for x in range(-58, 60, 24))
    return P("M-150-30Q-156-84-96-92Q0-104 84-88Q120-84 128-62L176-70Q190-72 190-60Q196-48 180-46L128-34Q110 0 40-2H-104Q-146-2-150-30Z", "#b4382f") \
        + P("M-150-30Q-156-84-96-92Q0-104 84-88Q112-84 124-68Q40-88-60-76Q-122-70-128-12Q-146-14-150-30Z", "#f0dcc8", N) + r + P("M128-62L176-70Q190-72 190-60Q196-48 180-46L128-40Z", "#f4ead8")


def stream():  # a stream across the whole stage, lying on the ground in front of the bank: its bands run (stage.html .ripple)
    c = "#4f9fb8"
    edge = lambda y, n, a: f"M-1400 {y}" + "".join(f"q{1400 / n:.0f}-{a} {2800 / n:.0f} 0t{2800 / n:.0f} 0" for _ in range(n // 2))
    band = lambda y, k, n, a: '<g class="ripple">' + P(edge(y, n, a) + "V8H-1400Z", k, N) + "".join(S(f"M{x} {y + 22 + (x * 7) % 18}q30-12 60 0t60 0", "#e4f5f8", 4, 'opacity="0.8"') for x in range(-1330 + (-y * 3 % 130), 1300, 230)) + "</g>"
    bank = P(edge(-176, 18, 9) + "V8H-1400Z", "#6f5638", N)
    return bank + band(-158, lt(c, .12), 22, 10) + band(-104, c, 18, 12) + band(-50, dk(c, .14), 14, 14)


def irongate():  # a fort's gate: two stone towers, iron leaves, and one enormous padlock
    st, ir = "#b9a88c", "#3d4248"
    tower = lambda x: R(x, -330, 74, 330, st) + "".join(S(f"M{x + (0 if i % 2 else 30)}-{y}h{44}", dk(st, .22), 3) for i, y in enumerate(range(40, 320, 38))) + "".join(R(x - 6 + 30 * i, -356, 22, 30, st) for i in range(3)) + R(x, -330, 14, 330, lt(st, .3), N)
    bars = "".join(R(x - 5, -262 + abs(x) * .22, 10, 262 - abs(x) * .22, ir) + P(f"M{x - 10}-{258 - abs(x) * .22:.0f}L{x}-{288 - abs(x) * .22:.0f}L{x + 10}-{258 - abs(x) * .22:.0f}Z", ir) for x in range(-112, 113, 28) if x)
    rails = R(-128, -60, 256, 14, ir) + R(-128, -206, 256, 14, ir)
    lock = S("M-30-146V-176Q-30-208 0-208Q30-208 30-176V-146", "#8d969e", 13) + R(-48, -150, 96, 84, "#d7a53a", 'rx="10"') + R(-40, -143, 12, 70, "#f0cf77", N) + C(0, -116, 11, INKY, N) + P("M-5-112H5L9-84H-9Z", INKY, N)
    return bars + rails + tower(-200) + tower(126) + lock


def tether():  # a little peg in the ground and a thin old rope to the foot it holds (the foot is to the right)
    return S("M2-28Q44 4 84-18", "#b98a4a", 4) + S("M16-18l5 6M40-8l3 7M62-8l5 5", "#8a6230", 2) + P("M-6-34H8L5 0H-2Z", "#7d4a2a") + E(1, -35, 9, 4.5, "#a5703f") + S("M-6-27H8", "#b98a4a", 5)


def mound():  # an old Chinese grave: grass over a heap of earth, a plain stone in front
    return P("M-170 0Q-150-96-60-118Q0-132 60-116Q150-92 170 0Z", "#6f9a58") + P("M-170 0Q-150-96-60-118Q-20-126 0-124Q-92-92-104 0Z", "#8fb873", N) \
        + "".join(S(f"M{x}-{y}q4-16 2-24M{x}-{y}q10-12 14-18", "#4d7440", 3) for x, y in ((-120, 40), (-84, 84), (-20, 112), (64, 96), (116, 52), (140, 18))) \
        + P("M-42 0V-88Q-42-100-30-100H30Q42-100 42-88V0Z", "#a9a79c") + P("M18 0V-100H30Q42-100 42-88V0Z", "#87857c", N) + S("M-30-84V-14", "#cfcdc2", 5) + R(-58, -12, 116, 14, "#8d8b82")


def stool():
    return S("M-24-42L-32 0M24-42L32 0M-28-18H28", "#5d3b22", 8) + R(-40, -50, 80, 13, "#8a5730", 'rx="4"') + S("M-32-46H30", "#b07a48", 3)


PROPS = {
    # zen
    "stool": prop(stool(), 90, 52),
    "mound": prop(mound(), 350, 126),
    "donkey": prop(donkey(), 452, 444), "wolf": prop(wolf(), 476, 300), "beef": prop(beef(), 360, 104), "stream": prop(stream(), 2800, 190, 8), "irongate": prop(irongate(), 420, 362), "tether": prop(tether(), 190, 42), "oxen": prop(ox(0), 372, 210),
    "horse": prop(horse(), 456, 388), "teastream": prop(teastream(), 60, 198), "lowtable": prop(lowtable(), 220, 40), "arrowin": prop(arrowin(), 290, 150, 75),
    "katana": prop(katana(), 90, 310), "bokken": prop(bokken(), 80, 300),
    "teacup": prop(teacup(), 160, 190), "teacup_full": prop(teacup(True), 400, 190, 18), "elephant": prop(elephant(), 490, 300), "lute": prop(lute(), 140, 352), "raft": prop(raft(), 410, 76),
    "salt": prop(salt(), 130, 72), "dharmawheel": prop(dharmawheel(), 290, 278),
    "oxcart": prop(oxcart(), 610, 226), "oxcart_front": ("-240 -110 276 116", G(oxcart(True)), "0 0"), "newspaper": prop(newspaper(), 132, 98), "sandalpair": prop(sandalpair(), 156, 42), "passport": prop(passport(), 92, 108), "gavel": prop(gavel(), 208, 104),
    "syringe": prop(syringe(), 226, 112, 40), "bus": prop(bus(), 480, 196), "ballotbox": prop(ballotbox(), 170, 156), "mala": prop(mala(), 150, 180, 50), "flask": prop(flask(), 92, 112), "tape": prop(tape(), 140, 88),
    "podium": prop(podium(), 150, 178), "saladbar": prop(saladbar(), 364, 176), "townsign": prop(townsign(), 260, 162), "bonfire": prop(bonfire(), 250, 224, 16), "garland": prop(flower_string(), 160, 76, 10), "woolcap": prop(woolcap(), 116, 114),
    "microphone": prop(microphone(), 110, 200), "slate": prop(slate(), 124, 92), "mirror_tall": prop(mirror_tall(), 140, 240), "grave": prop(grave(), 440, 118), "dam": prop(dam(), 400, 158), "barn": prop(barn(), 310, 220),
    "shopfront": prop(shopfront(), 290, 212), "cityblock": prop(cityblock(), 350, 270), "train": prop(train(), 580, 284), "earth": prop(earth(), 640, 606, 24), "exam": prop(exam(), 100, 120), "letter": prop(letter(), 160, 74), "water": prop(water(), 2800, 330, 20), "glow": prop(glow(), 620, 610), "cellbars": prop(cellbars(), 1130, 476), "hull": ("-700 -218 1400 280", G(hull()), "0 0"), "dog": prop(dog(), 190, 146), "reddust": prop(reddust(), 1400, 560),
    # gospel
    "burningbush": prop(burningbush(), 270, 240), "tablets": prop(tablets(), 160, 134), "linen": prop(linen(), 164, 54), "codex": prop(codex(), 176, 100), "creed": prop(creed(), 176, 186), "nails": prop(nails(), 230, 62, 14),
    "pallet": prop(pallet(), 356, 60), "crown_gold": prop(crown_gold(), 152, 110), "signboard": prop(signboard(), 196, 80), "lamb": prop(lamb(), 172, 98), "crossking": prop(crossking(), 236, 324), "firecoals": prop(firecoals(), 196, 76, 14), "chains": prop(chains(), 176, 52), "scales": prop(scales(), 210, 162),
    "quill": prop(quill(), 150, 142), "dovelight": prop(dovelight(), 192, 112, 18), "seal": prop(seal(), 140, 74), "idol_spring": prop(idol("spring"), 130, 136), "idol_goat": prop(idol("goat"), 100, 160), "statue": prop(statue(), 170, 264),
    # lore
    "vial": prop(vial(), 108, 108), "drive": prop(drive(), 124, 42), "vest": prop(vest(), 140, 168), "soulstone": prop(soulstone(), 124, 108), "batons": prop(batons(), 170, 130), "vialcase": prop(vialcase(), 226, 148),
    "gravestone": prop(gravestone(), 190, 180), "quinjet": prop(quinjet(), 590, 194), "bomb": prop(bomb(), 130, 116), "shield": prop(shield(), 124, 132), "fridge": prop(fridge(), 160, 240), "skullflag": prop(skullflag(), 260, 212), "arrow": prop(arrow(), 196, 56),
    "hammer": prop(hammer(), 190, 166), "helmet": prop(helmet(), 124, 126), "greenfist": prop(greenfist(), 136, 138), "pistols": prop(pistols(), 190, 108), "revolver": prop(revolver(), 150, 96, 34), "rifle": prop(rifle(), 60, 204), "pyre": prop(pyre(), 260, 236, 14), "bulb": prop(bulb(), 190, 164),
    "policecar": prop(policecar(), 356, 178), "cabrio": prop(cabrio(), 400, 126), "sandwich": prop(sandwich(), 136, 66), "chip": prop(chip(), 96, 84),
}
BOXES = {  # height beside a 190-tall person
    "stool": 50, "mound": 104, "donkey": 146, "wolf": 108, "beef": 46, "stream": 190, "irongate": 250, "tether": 42, "oxen": 150,
    "teacup": 56, "teacup_full": 56, "elephant": 270, "lute": 128, "raft": 62, "salt": 30, "dharmawheel": 170, "katana": 150, "bokken": 140, "horse": 176, "teastream": 100, "lowtable": 34, "arrowin": 68,
    "oxcart": 176, "oxcart_front": 88, "newspaper": 66, "sandalpair": 26, "passport": 56, "gavel": 52, "syringe": 58, "bus": 196, "ballotbox": 88, "mala": 78, "flask": 60, "tape": 50, "podium": 150, "saladbar": 132, "townsign": 150, "bonfire": 170,
    "garland": 56, "woolcap": 54, "microphone": 150, "slate": 60, "mirror_tall": 214, "grave": 104, "dam": 190, "barn": 230, "shopfront": 210, "cityblock": 250, "train": 220, "water": 350, "glow": 420, "cellbars": 480, "hull": 65.6, "dog": 78, "reddust": 560, "earth": 620, "exam": 62, "letter": 44,
    "burningbush": 196, "tablets": 84, "linen": 36, "codex": 62, "creed": 112, "nails": 40, "pallet": 42, "crown_gold": 58, "signboard": 56, "lamb": 74, "crossking": 330, "firecoals": 54, "chains": 40, "scales": 116, "quill": 64, "dovelight": 80, "seal": 52,
    "idol_spring": 96, "idol_goat": 106, "statue": 264,
    "vial": 58, "drive": 24, "vest": 92, "soulstone": 64, "batons": 88, "vialcase": 92, "gravestone": 168, "quinjet": 190, "bomb": 72, "shield": 100, "fridge": 226, "skullflag": 190, "arrow": 30,
    "hammer": 110, "helmet": 84, "greenfist": 100, "pistols": 74, "revolver": 40, "rifle": 168, "pyre": 205, "bulb": 90, "policecar": 150, "cabrio": 118, "sandwich": 44, "chip": 46,
}
