"""The set builder's kit: lit, shaded, furnished pieces that a place is composed from (assets/sets_<genre>.py).

Canvas 2400x1080, horizon 760, the floor line people stand on 850; a person is 190 tall, a door 240, a storey 300.
Light comes from the upper left: every solid has a lit side, its own colour, a shade side and a shadow on the ground.
A set is (far, mid, near): far = ridges, skyline or wall() with its windows; mid = buildings, trees, columns, doors, hanging
things; near = floor() first, then the furniture and small things that stand on it (people are drawn in front of all three).
Pieces take x (middle unless said), the y of their foot and colours; `seed` varies them. Contours are var(--line) (stage.html colours it per genre), so shapes must read by fill. No gradients or filters:
stage.html repaints fills by tone for the ink genre, and frames must encode cheaply."""
import math
import random

LINE = 'stroke="var(--line, #2b2118)" stroke-width="3" stroke-linejoin="round" stroke-linecap="round"'
N = 'stroke="none"'
W, FOOT, FRONT = 2400, 779, 814  # canvas width; the foot of buildings and walls (mid layer), of furniture on the floor (near layer, after floor())


def mix(a: str, b: str, t: float) -> str:
    p = lambda c: [int(c[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(u + (v - u) * t):02x}" for u, v in zip(p(a), p(b)))


dk = lambda c, k=0.22: mix(c, "#1c1430", k)  # shade leans violet
lt = lambda c, k=0.28: mix(c, "#fff4d6", k)  # light leans warm
far = lambda c, sky="#b9c9d6", k=0.5: mix(c, sky, k)  # distance: toward the air's colour


def G(body: str, extra: str = "") -> str:
    return f"<g {LINE} {extra}>{body}</g>"


def at(x: float, y: float, body: str, s: float = 1, flip: bool = False) -> str:
    return f'<g transform="translate({x:.0f} {y:.0f}) scale({-s if flip else s} {s})">{body}</g>'


def sway(x: float, y: float, body: str, how: str = "sway") -> str:
    return f'<g class="{how}" data-p="{x:.0f} {y:.0f}">{body}</g>'


def R(x, y, w, h, f, e="") -> str:
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{max(0, w):.1f}" height="{max(0, h):.1f}" fill="{f}" {e}/>'


def P(d, f, e="") -> str:
    return f'<path d="{d}" fill="{f}" {e}/>'


def S(d, c="var(--line, #2b2118)", w=3.0, e="") -> str:
    return f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" {e}/>'


def C(x, y, r, f, e="") -> str:
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{f}" {e}/>'


def E(x, y, rx, ry, f, e="") -> str:
    return f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="{f}" {e}/>'


def shadow(x, y, rx, o=0.22) -> str:
    return E(x, y, rx, max(5, rx * 0.09), "#1c1430", f'{N} opacity="{o}"')


def block(x, y, w, h, c, side=0.16) -> str:
    """A lit box: left edge light, right fifth in shade. x = left, y = top."""
    return (R(x, y, w, h, c) + R(x + 2, y + 2, w * 0.07, h - 4, lt(c), N) + R(x + w * 0.8, y + 1.5, w * 0.2 - 1.5, h - 3, "#1c1430", f'{N} opacity="{side}"'))


def wheel(x, y, r, c="#2b2a33", rim="#b9bcc2", spokes=8) -> str:
    """A wheel stage.html turns as the thing rolls (class wheel, data-c = centre and radius)."""
    sp = "".join(f'<path d="M{x} {y} L{x + r * 0.62 * math.cos(math.pi * 2 * k / spokes):.1f} {y + r * 0.62 * math.sin(math.pi * 2 * k / spokes):.1f}" stroke="{dk(rim, 0.35)}" stroke-width="{max(2.5, r * 0.09):.1f}"/>' for k in range(spokes))
    return f'<g class="wheel" data-c="{x} {y} {r}">{C(x, y, r, c)}{C(x, y, r * 0.66, rim)}{sp}{C(x, y, r * 0.18, dk(rim, 0.3), N)}</g>'


def rotor(x, y, length, body, how="rotor") -> str:
    """Blades stage.html spins (class rotor: seen edge-on; data-c = the hub)."""
    return f'<g class="rotor" data-c="{x} {y}">{body}</g>'


def label(x, y, text, size=30, c="#fff6dc", font="Oswald") -> str:
    return f'<text x="{x}" y="{y}" font-family="{font}, sans-serif" font-size="{size}" font-weight="600" fill="{c}" stroke="none" text-anchor="middle">{text}</text>'


# ---------------------------------------------------------------- walls (far layer, whole width) and what hangs on them
def wall(c, kind="plaster", seed=1, y1=782, dado=None, cornice=True) -> str:
    rng = random.Random(seed)
    o = R(-10, -10, W + 20, y1 + 10, c, N)
    if kind == "brick":
        for j in range(int(y1 // 30) + 1):
            for i in range(-1, 42):
                if rng.random() < 0.42:
                    o += R(i * 60 + (j % 2) * 30, j * 30, 56, 26, rng.choice((dk(c, 0.1), lt(c, 0.1), dk(c, 0.18), lt(c, 0.16))), f'{N} rx="3"')
    elif kind == "stone":
        for j in range(int(y1 // 76) + 1):
            x = -rng.randint(0, 90)
            while x < W:
                w = rng.randint(90, 190)
                o += R(x + 3, j * 76 + 3, w - 6, 70, rng.choice((c, dk(c, 0.07), lt(c, 0.09), dk(c, 0.13))), f'{N} rx="9"')
                if rng.random() < 0.5:
                    o += S(f"M{x + 14} {j * 76 + 14} h{w * 0.4:.0f}", lt(c, 0.3), 4, 'opacity=".5"')
                x += w
    elif kind == "panel":  # wood panels, floor to ceiling
        for i in range(0, 15):
            x = i * 165 - 20
            o += R(x, 0, 165, y1, c if i % 2 else dk(c, 0.05), N) + S(f"M{x} 0 V{y1}", dk(c, 0.4), 4)
            for y, h in ((60, 250), (340, 180), (550, y1 - 590)):
                o += R(x + 22, y, 121, h, lt(c, 0.08), f'stroke="{dk(c, 0.35)}" stroke-width="3"') + S(f"M{x + 25} {y + h - 4} V{y + 3} H{x + 140}", lt(c, 0.35), 3, 'opacity=".7"')
    elif kind == "paper":  # patterned wallpaper
        for i in range(0, 41):
            o += R(i * 60, 0, 30, y1, lt(c, 0.07), N)
        for j in range(0, 9):
            for i in range(0, 21):
                x, y = i * 120 + 15 + (j % 2) * 60, 40 + j * 92
                o += P(f"M{x} {y - 14} Q{x + 11} {y} {x} {y + 14} Q{x - 11} {y} {x} {y - 14}Z", dk(c, 0.14), f'{N} opacity=".55"')
    elif kind == "concrete":
        for i in range(0, 13):
            for j in range(0, 5):
                o += R(i * 200 + 3, j * 170 + 3, 194, 164, rng.choice((c, lt(c, 0.05), dk(c, 0.06))), N)
                o += "".join(C(i * 200 + a, j * 170 + b, 4, dk(c, 0.3), N) for a in (18, 182) for b in (18, 152))
    elif kind == "metal":
        for i in range(0, 17):
            o += R(i * 150, 0, 146, y1, rng.choice((c, dk(c, 0.08), lt(c, 0.05))), N) + R(i * 150, 0, 8, y1, lt(c, 0.2), f'{N} opacity=".6"')
            o += "".join(C(i * 150 + 132, y, 4, dk(c, 0.35), N) for y in range(40, int(y1), 90))
        o += "".join(R(0, y, W, 12, dk(c, 0.22), N) for y in (190, 520))
    elif kind == "mud":
        for k in range(130):
            x, y = rng.randint(0, W), rng.randint(0, int(y1))
            o += S(f"M{x} {y} q{rng.randint(30, 80)} {rng.randint(-10, 10)} {rng.randint(80, 170)} 0", rng.choice((lt(c, 0.15), dk(c, 0.1))), rng.choice((4, 7, 10)), 'opacity=".5"')
    elif kind == "marble":
        for i in range(0, 9):
            x = i * 300
            o += R(x + 2, 0, 296, y1, rng.choice((c, lt(c, 0.12), dk(c, 0.03))), N) + S(f"M{x} 0 V{y1}", dk(c, 0.18), 3)
            for k in range(3):
                a, b = x + rng.randint(10, 240), rng.randint(0, 600)
                o += S(f"M{a} {b} q{rng.randint(-30, 50)} 60 {rng.randint(10, 60)} 130 t{rng.randint(-40, 30)} 110", dk(c, 0.14), 3, 'opacity=".5"')
    else:  # plaster: trowel marks, a stain, a patch where the stones show
        for k in range(46):
            x, y, w = rng.randint(0, W), rng.randint(20, int(y1)), rng.randint(60, 220)
            o += S(f"M{x} {y} q{w / 2} {rng.randint(-14, 14)} {w} 0", rng.choice((lt(c, 0.2), dk(c, 0.08))), rng.choice((5, 9, 14)), 'opacity=".45"')
        for k in range(4):
            x, y = rng.randint(80, W - 260), rng.randint(300, 640)
            o += "".join(R(x + (i % 4) * 46 + (i // 4 % 2) * 20, y + i // 4 * 25, 42, 21, rng.choice((dk(c, 0.2), dk(c, 0.12), dk(c, 0.27))), f'{N} rx="5"') for i in range(rng.randint(5, 11)))
    o += R(-10, -10, W + 20, 120, "#1c1430", f'{N} opacity=".14"') + R(-10, 110, W + 20, 90, "#1c1430", f'{N} opacity=".07"')
    if dado:  # the lower third in another colour under a rail
        o += R(-10, 590, W + 20, y1 - 590, dado, N) + R(-10, 580, W + 20, 16, lt(dado, 0.25), LINE) + R(-10, 596, W + 20, 8, "#1c1430", f'{N} opacity=".2"')
        o += "".join(S(f"M{x} 606 V{y1}", dk(dado, 0.3), 3) for x in range(20, W, 70))
    if cornice:
        o += R(-10, y1 - 26, W + 20, 30, dk(dado or c, 0.3), LINE) + R(-10, y1 - 26, W + 20, 7, lt(dado or c, 0.1), N)
    return o


def window(x, y, w, h, view="#a9d4ea", frame="#8a5a36", panes=(2, 3), arch=False, curtain=None, sill=True, bars=False) -> str:
    """x = middle, y = top. `view`: the colour outside, or None to leave it open on the sky."""
    l, top = x - w / 2, f"M{x - w / 2} {y + h} V{y + w / 2} A{w / 2} {w / 2} 0 0 1 {x + w / 2} {y + w / 2} V{y + h}Z" if arch else None
    hole = (P(top, view) if arch else R(l, y, w, h, view)) if view else ""
    shine = P(f"M{l + w * 0.1} {y + h * 0.55} L{l + w * 0.4} {y + h * 0.18} L{l + w * 0.55} {y + h * 0.18} L{l + w * 0.2} {y + h * 0.65}Z", "#ffffff", f'{N} opacity=".3"') if view else ""
    bar = "".join(S(f"M{l + w * i / panes[0]} {y + (w * 0.06 if arch else 0)} V{y + h}", frame, 8) for i in range(1, panes[0]))
    bar += "".join(S(f"M{l} {y + (w / 2 if arch else 0) + (h - (w / 2 if arch else 0)) * j / panes[1]} H{l + w}", frame, 7) for j in range(0 if arch else 1, panes[1]))
    bar += "".join(S(f"M{l + w * i / 7} {y + (w * 0.25 if arch else 0)} V{y + h}", "#3a3f48", 6) for i in range(1, 7)) if bars else ""
    edge = f'<path d="{top}" fill="none" stroke="{dk(frame, 0.35)}" stroke-width="24"/><path d="{top}" fill="none" stroke="{frame}" stroke-width="16"/>' if arch else \
        f'<rect x="{l}" y="{y}" width="{w}" height="{h}" fill="none" stroke="{dk(frame, 0.35)}" stroke-width="22"/><rect x="{l}" y="{y}" width="{w}" height="{h}" fill="none" stroke="{frame}" stroke-width="15"/>'
    o = hole + shine + bar + edge
    if sill:
        o += block(l - 22, y + h + 6, w + 44, 16, lt(frame, 0.1)) + R(l - 14, y + h + 22, w + 28, 9, "#1c1430", f'{N} opacity=".2"')
    if curtain:
        o += R(l - 46, y - 34, w + 92, 12, dk(frame, 0.2))
        for k, d in ((0, 1), (1, -1)):
            a = l - 34 if k == 0 else l + w + 34
            o += sway(a, y - 24, P(f"M{a} {y - 24} L{a + d * w * 0.36} {y - 24} Q{a + d * w * 0.3} {y + h * 0.4} {a + d * w * 0.12} {y + h * 0.62} Q{a + d * w * 0.22} {y + h * 0.9} {a + d * w * 0.2} {y + h + 46} L{a} {y + h + 46}Z", curtain)
                      + "".join(S(f"M{a + d * w * t} {y - 18} Q{a + d * w * t * 0.8} {y + h * 0.4} {a + d * w * t * 0.45} {y + h * 0.62} T{a + d * w * t * 0.6} {y + h + 40}", dk(curtain, 0.3), 3, 'opacity=".6"') for t in (0.1, 0.2)))
    return G(o)


def door(x, c="#7a4a2c", w=120, h=240, y=FOOT, arch=False, open_=False, frame="#d8cbb0") -> str:
    l, t = x - w / 2, y - h
    shape = f"M{l} {y} V{t + w / 2} A{w / 2} {w / 2} 0 0 1 {l + w} {t + w / 2} V{y}Z" if arch else f"M{l} {y} V{t} H{l + w} V{y}Z"
    o = f'<path d="{shape}" fill="{dk(frame, 0.3)}" stroke="{frame}" stroke-width="22"/>' + P(shape, "#241a2c" if open_ else c)
    if not open_:
        o += "".join(R(l + 14 + i * (w - 20) / 2, t + a * h, (w - 44) / 2, b * h, lt(c, 0.1), f'stroke="{dk(c, 0.4)}" stroke-width="3"') for i in (0, 1) for a, b in (((0.3, 0.26), (0.62, 0.3)) if arch else ((0.08, 0.36), (0.52, 0.38))))
        o += R(l + w * 0.82, t + (w / 2 if arch else 4), w * 0.18 - 2, h - (w / 2 if arch else 4) - 2, "#1c1430", f'{N} opacity=".2"') + C(l + w - 18, y - h * 0.46, 6, "#e0b95a")
    return G(shadow(x, y, w * 0.75) + o)


def picture(x, y, w, h, kind="portrait", frame="#a5722e", seed=1) -> str:
    """Something framed on a wall: portrait, landscape, map, chart, certificate. x, y = middle."""
    rng, l, t = random.Random(seed), x - w / 2, y - h / 2
    o = R(l + 8, t + 10, w, h, "#1c1430", f'{N} opacity=".25"') + R(l, t, w, h, frame) + R(l + 2, t + 2, w - 4, 5, lt(frame, 0.4), N)
    a, b, u, v = l + 11, t + 11, w - 22, h - 22
    if kind == "portrait":
        robe, skin = rng.choice(("#5a3f6e", "#7c2f2f", "#2f4f5e", "#3d5a3a")), rng.choice(("#e0b48a", "#c99468", "#a87048"))
        o += R(a, b, u, v, "#4a4238") + P(f"M{x - u * 0.38} {b + v} Q{x - u * 0.34} {b + v * 0.62} {x} {b + v * 0.6} Q{x + u * 0.34} {b + v * 0.62} {x + u * 0.38} {b + v}Z", robe) + E(x, b + v * 0.4, u * 0.17, v * 0.2, skin) + P(f"M{x - u * 0.19} {b + v * 0.38} Q{x - u * 0.2} {b + v * 0.14} {x} {b + v * 0.14} Q{x + u * 0.2} {b + v * 0.14} {x + u * 0.19} {b + v * 0.38} Q{x} {b + v * 0.22} {x - u * 0.19} {b + v * 0.38}Z", rng.choice(("#2a2320", "#8a8278", "#5a3a22")))
    elif kind == "landscape":
        o += R(a, b, u, v, "#a9cfe0") + C(a + u * 0.75, b + v * 0.28, v * 0.1, "#ffe9a8", N) + P(f"M{a} {b + v * 0.6} L{a + u * 0.3} {b + v * 0.28} L{a + u * 0.55} {b + v * 0.6} L{a + u * 0.75} {b + v * 0.4} L{a + u} {b + v * 0.62} V{b + v} H{a}Z", "#7b93a8", N) + P(f"M{a} {b + v} V{b + v * 0.72} Q{a + u / 2} {b + v * 0.55} {a + u} {b + v * 0.75} V{b + v}Z", "#6f9a5a", N)
    elif kind in ("map", "india"):
        o += R(a, b, u, v, "#e9dcb6")
        if kind == "india":
            o += P(f"M{x - u * 0.12} {b + v * 0.08} L{x + u * 0.02} {b + v * 0.14} L{x + u * 0.06} {b + v * 0.3} L{x + u * 0.34} {b + v * 0.33} L{x + u * 0.3} {b + v * 0.46} L{x + u * 0.14} {b + v * 0.5} L{x + u * 0.04} {b + v * 0.74} L{x - u * 0.03} {b + v * 0.94} L{x - u * 0.1} {b + v * 0.76} L{x - u * 0.16} {b + v * 0.54} L{x - u * 0.34} {b + v * 0.46} L{x - u * 0.2} {b + v * 0.3}Z", "#d98f4e")
        else:
            o += "".join(P(d.format(*[a + u * q if i % 2 == 0 else b + v * q for i, q in enumerate(qs)]), f) for d, qs, f in (
                ("M{} {} Q{} {} {} {} Q{} {} {} {} Q{} {} {} {}Z", (0.08, 0.3, 0.12, 0.1, 0.3, 0.14, 0.36, 0.3, 0.24, 0.48, 0.26, 0.8, 0.08, 0.3), "#8aa66a"),
                ("M{} {} Q{} {} {} {} Q{} {} {} {} Q{} {} {} {}Z", (0.44, 0.2, 0.7, 0.04, 0.92, 0.2, 0.94, 0.5, 0.76, 0.52, 0.56, 0.9, 0.44, 0.2), "#c9a05a")))
        o += S(f"M{a + 6} {b + v * 0.34} H{a + u - 6} M{a + 6} {b + v * 0.67} H{a + u - 6} M{a + u * 0.33} {b + 6} V{b + v - 6} M{a + u * 0.66} {b + 6} V{b + v - 6}", "#8a7448", 1.5, 'opacity=".5"')
    else:  # certificate / notice: lines of writing and a seal
        o += R(a, b, u, v, "#f4ecd8") + "".join(S(f"M{a + u * 0.14} {b + v * (0.2 + 0.13 * k)} h{u * (0.72 if k % 3 else 0.5):.0f}", "#8a7a5e", 3) for k in range(5)) + C(a + u * 0.76, b + v * 0.84, min(u, v) * 0.08, "#c0392b")
    return G(o)


def shelf(x, y, w, h, rows=4, kind="books", wood="#7a5232", seed=1) -> str:
    """A standing bookcase/cupboard: x = left, y = foot. kind books, scrolls, jars, trophies, files, mixed."""
    rng, t = random.Random(seed), y - h
    o = shadow(x + w / 2, y, w * 0.55) + R(x, t, w, h, dk(wood, 0.45)) + R(x - 8, t - 16, w + 16, 18, lt(wood, 0.1)) + R(x - 4, y - 14, w + 8, 14, wood)
    rh = (h - 22) / rows
    for j in range(rows):
        b = t + rh * (j + 1)
        u, col = x + 12, ("#9c3b32", "#2f5f73", "#c99a3c", "#4f6b3f", "#6b4a7a", "#d8c7a0", "#b5653a", "#33485e")
        while u < x + w - 26:
            k = kind if kind != "mixed" else rng.choice(("books", "books", "jars", "scrolls", "trophies"))
            if k == "books":
                bw, bh = rng.randint(11, 23), rh * rng.uniform(0.56, 0.84)
                f = rng.choice(col)
                lean = rng.random() < 0.08
                o += (f'<g transform="rotate(12 {u} {b})">' if lean else "<g>") + R(u, b - bh, bw, bh, f, 'stroke-width="2"') + S(f"M{u + 3} {b - bh * 0.78} h{bw - 6} M{u + 3} {b - bh * 0.24} h{bw - 6}", lt(f, 0.5), 2) + "</g>"
                u += bw + (12 if lean else 1.5)
            elif k == "scrolls":
                r = rh * 0.16
                o += "".join(C(u + r + 2 * r * a, b - r - 1.8 * r * c, r, "#ead9ae", 'stroke-width="2"') + C(u + r + 2 * r * a, b - r - 1.8 * r * c, r * 0.4, "#8a6a3e", N) for c in range(2) for a in range(2 - c))
                u += 4 * r + 12
            elif k == "jars":
                jw, jh, f = rng.randint(26, 38), rh * rng.uniform(0.45, 0.72), rng.choice(("#b5653a", "#8fa6a0", "#d2b27c", "#5f7f8f"))
                o += P(f"M{u + jw * 0.3} {b - jh} h{jw * 0.4} v{jh * 0.16} q{jw * 0.34} {jh * 0.1} {jw * 0.28} {jh * 0.5} q{-jw * 0.04} {jh * 0.34} {-jw * 0.2} {jh * 0.34} h{-jw * 0.56} q{-jw * 0.2} 0 {-jw * 0.2} {-jh * 0.34} q{-jw * 0.04} {-jh * 0.4} {jw * 0.28} {-jh * 0.5}Z", f, 'stroke-width="2"') + S(f"M{u + jw * 0.2} {b - jh * 0.55} v{jh * 0.3}", lt(f, 0.6), 4)
                u += jw + 10
            elif k == "files":
                o += R(u, b - rh * 0.74, 44, rh * 0.74, "#c9b48a", 'stroke-width="2"') + R(u + 10, b - rh * 0.56, 24, rh * 0.18, "#f4ecd8", 'stroke-width="2"') + C(u + 22, b - rh * 0.2, 4, "#5a4a30", N)
                u += 48
            else:
                o += P(f"M{u} {b - rh * 0.7} h30 q0 {rh * 0.32} -11 {rh * 0.4} v{rh * 0.14} h8 v{rh * 0.14} h-24 v{-rh * 0.14} h8 v{-rh * 0.14} q-11 {-rh * 0.08} -11 {-rh * 0.4}Z", "#e0b23c", 'stroke-width="2"')
                u += 44
        o += R(x + 4, b, w - 8, 8, wood) + R(x + 4, b + 8, w - 8, 9, "#1c1430", f'{N} opacity=".3"')
    return G(o + R(x + w - 12, t, 12, h, dk(wood, 0.15)) + R(x, t, 12, h, lt(wood, 0.12)))


def hang(x, y, kind="pendant", c="#e8b84a", drop=None) -> str:
    """Hanging from above, gently swinging. y = the light's own height; the cord runs up out of frame."""
    cord = S(f"M{x} -10 V{y - 30}", "#3a3038", 4)
    glow = C(x, y + 8, 74, "#ffe9a8", f'{N} opacity=".2"') + C(x, y + 8, 40, "#fff0bf", f'{N} opacity=".28"')
    if kind == "chandelier":
        o = cord + "".join(S(f"M{x} {y - 20} Q{x + d * 0.5} {y + 46} {x + d} {y + 4}", c, 7) + R(x + d - 5, y - 26, 10, 26, "#f7f0dc", 'stroke-width="2"') + P(f"M{x + d} {y - 46} q9 13 0 20 q-9 -7 0 -20Z", "#ffcf5a", N) for d in (-104, -56, 0, 56, 104)) + C(x, y + 34, 12, lt(c, 0.3)) + C(x, y - 24, 10, c)
    elif kind == "fan":
        o = S(f"M{x} -10 V{y}", "#6a6058", 8) + P(f"M{x - 150} {y - 4} Q{x} {y - 18} {x + 150} {y - 4} Q{x} {y + 12} {x - 150} {y - 4}Z", "#b59a72") + E(x, y + 4, 24, 13, "#8a7350")
        glow = ""
    elif kind == "lantern":
        o = cord + P(f"M{x - 24} {y - 30} H{x + 24} L{x + 32} {y - 16} H{x - 32}Z", dk(c, 0.4)) + P(f"M{x - 28} {y - 16} H{x + 28} L{x + 22} {y + 42} H{x - 22}Z", "#ffe49a") + S(f"M{x} {y - 16} V{y + 42} M{x - 25} {y + 12} H{x + 25}", dk(c, 0.4), 5) + R(x - 26, y + 42, 52, 10, dk(c, 0.4))
    elif kind == "oil":  # a clay lamp on three chains
        o = S(f"M{x} {y - 80} L{x - 40} {y} M{x} {y - 80} L{x + 40} {y} M{x} -10 V{y - 80}", "#4a3a30", 3) + P(f"M{x - 46} {y} H{x + 46} Q{x + 30} {y + 34} {x} {y + 34} Q{x - 30} {y + 34} {x - 46} {y}Z", "#a5643a") + P(f"M{x} {y - 40} q16 22 0 40 q-16 -18 0 -40Z", "#ffb23c", N) + P(f"M{x} {y - 24} q8 12 0 22 q-8 -10 0 -22Z", "#fff0b8", N)
    elif kind == "neon":
        return G(S(f"M{x - 90} -10 V{y} M{x + 90} -10 V{y}", "#3a3038", 3) + R(x - 130, y, 260, 16, "#5a626c") + R(x - 124, y + 14, 248, 9, "#f4fbff")) + P(f"M{x - 124} {y + 23} H{x + 124} L{x + 260} {y + 330} H{x - 260}Z", "#ffffff", f'{N} opacity=".06"')
    else:
        o = cord + P(f"M{x - 14} {y - 34} H{x + 14} L{x + 48} {y + 8} H{x - 48}Z", c) + P(f"M{x - 14} {y - 34} H{x - 4} L{x - 24} {y + 8} H{x - 48}Z", lt(c, 0.4), N) + E(x, y + 8, 30, 9, "#fff3c4")
    return glow + sway(x, 0, G(o))


def sconce(x, y, flame=True) -> str:
    return C(x, y - 30, 90, "#ffcf70", f'{N} opacity=".16"') + C(x, y - 30, 46, "#ffe09a", f'{N} opacity=".24"') + G(P(f"M{x - 14} {y} H{x + 14} L{x + 5} {y + 52} H{x - 5}Z", "#5a4030") + sway(x, y, P(f"M{x} {y - 58} q26 34 0 60 q-26 -26 0 -60Z", "#ff9a3c", N) + P(f"M{x} {y - 34} q12 18 0 34 q-12 -16 0 -34Z", "#ffe79a", N)))


def banner(x, y, w, h, c, emblem=None, tail=True) -> str:
    return sway(x, y, G(R(x - w / 2 - 12, y - 10, w + 24, 10, "#8a6a3e") + P(f"M{x - w / 2} {y} H{x + w / 2} V{y + h} " + (f"L{x} {y + h - w * 0.4} L{x - w / 2} {y + h}Z" if tail else f"H{x - w / 2}Z"), c)
                        + P(f"M{x + w * 0.28} {y} H{x + w / 2} V{y + h - 2} L{x + w * 0.28} {y + h - (w * 0.2 if tail else 2)}Z", "#1c1430", f'{N} opacity=".18"') + (emblem or "")))


def curtain(x0, x1, c="#9c2f3a", h=790, folds=7) -> str:
    """A heavy stage curtain from x0 (gathered side) to x1."""
    w = (x1 - x0) / folds
    o = "".join(P(f"M{x0 + i * w} -10 H{x0 + (i + 1) * w} Q{x0 + (i + 1.25) * w} {h / 2} {x0 + (i + 1) * w} {h} Q{x0 + (i + 0.5) * w} {h + 14} {x0 + i * w} {h} Q{x0 + (i + 0.25) * w} {h / 2} {x0 + i * w} -10Z", c if i % 2 else dk(c, 0.16)) + S(f"M{x0 + (i + 0.3) * w} 10 Q{x0 + (i + 0.5) * w} {h / 2} {x0 + (i + 0.3) * w} {h - 20}", lt(c, 0.25), 5, 'opacity=".6"') for i in range(folds))
    return sway((x0 + x1) / 2, 0, G(o))


def heads(x0, x1, y, seed=1, c="#3a3448", r=26, gap=52, rows=1) -> str:
    """People seen from behind, sitting in rows: an audience, a congregation."""
    rng, o = random.Random(seed), ""
    for j in range(rows):
        x = x0 + (j % 2) * gap / 2
        while x < x1:
            f, q = rng.choice((c, dk(c, 0.2), lt(c, 0.08))), r * rng.uniform(0.88, 1.1)
            yy = y + j * r * 1.5 + rng.uniform(-5, 5)
            o += P(f"M{x - q * 1.5:.0f} {yy + q * 3.2:.0f} Q{x - q * 1.4:.0f} {yy + q * 1.1:.0f} {x:.0f} {yy + q:.0f} Q{x + q * 1.4:.0f} {yy + q * 1.1:.0f} {x + q * 1.5:.0f} {yy + q * 3.2:.0f}Z", f, 'stroke-width="2"') + C(x, yy, q, rng.choice((f, dk(f, 0.15))), 'stroke-width="2"')
            x += gap * rng.uniform(0.92, 1.12)
    return G(o)


# ---------------------------------------------------------------- floors (near layer)
VX, VY, TOP = 1200, 420, 775
_px = lambda x, y: VX + (x - VX) * (y - VY) / (TOP - VY)  # a floor line through (x, TOP), seen toward the vanishing point


def floor(c, kind="boards", seed=1, c2=None) -> str:
    """The ground people stand on, from y 775 down. boards, tiles, flags, marble, dirt, grass, sand, snow, road, deck, ice, water, carpet."""
    rng, o = random.Random(seed), R(-10, TOP, W + 20, 320, c, N)
    if kind in ("boards", "deck"):
        step = 88 if kind == "boards" else 130
        for i in range(-12, 44):
            x = i * step - 1400 + 600
            f = rng.choice((c, lt(c, 0.08), dk(c, 0.08), dk(c, 0.04)))
            o += P(f"M{x} {TOP} H{x + step} L{_px(x + step, 1090):.0f} 1090 H{_px(x, 1090):.0f}Z", f, f'stroke="{dk(c, 0.34)}" stroke-width="2.5"')
            y = rng.randint(800, 1040)
            o += S(f"M{_px(x, y):.0f} {y} H{_px(x + step, y):.0f}", dk(c, 0.34), 2.5) + S(f"M{_px(x + step * 0.4, TOP + 20):.0f} {TOP + 20} L{_px(x + step * 0.4, 1000):.0f} 1000", dk(c, 0.14), 2, 'opacity=".7"')
    elif kind in ("tiles", "flags", "marble"):
        ys = [775, 792, 816, 850, 898, 964, 1056, 1180]
        step, c2 = (110, c2 or dk(c, 0.16)) if kind != "flags" else (150, c2 or dk(c, 0.07))
        for j, (a, b) in enumerate(zip(ys, ys[1:])):
            for i in range(-14, 34):
                x = i * step + (step / 2 * (j % 2) if kind == "flags" else 0) - 300
                f = (c if (i + j) % 2 else c2) if kind != "flags" else rng.choice((c, c2, lt(c, 0.07), dk(c, 0.12)))
                p = [_px(x, a), _px(x + step, a), _px(x + step, b), _px(x, b)]
                if p[1] < -20 and p[2] < -20 or p[0] > W + 20 and p[3] > W + 20:
                    continue
                o += P(f"M{p[0]:.0f} {a} L{p[1]:.0f} {a} L{p[2]:.0f} {b} L{p[3]:.0f} {b}Z", f, f'stroke="{dk(c, 0.3)}" stroke-width="{2 if kind != "flags" else 3.5}"')
        if kind == "marble":
            o += "".join(P(f"M{x} {TOP} h{w} l{w * 0.2:.0f} 310 h{-w * 1.4:.0f}Z", "#ffffff", f'{N} opacity=".1"') for x, w in ((300, 120), (900, 80), (1500, 160), (2050, 90)))
    elif kind == "road":  # a kerbed pavement people stand on, the street in front of it
        o += "".join(S(f"M{_px(x, TOP):.0f} {TOP} L{_px(x, 930):.0f} 930", dk(c, 0.22), 3) for x in range(-600, 3000, 170)) + S(f"M-10 846 H{W + 10}", dk(c, 0.22), 3)
        road = c2 or "#4c4f5c"
        o += R(-10, 930, W + 20, 22, lt(c, 0.25), LINE) + R(-10, 950, W + 20, 16, dk(c, 0.3), N) + R(-10, 966, W + 20, 130, road, N) + "".join(P(f"M{x} 1030 h120 l10 14 h-128Z", "#f0e2b0", N) for x in range(-60, 2400, 260))
        o += "".join(S(f"M{rng.randint(0, 2300)} {rng.randint(975, 1070)} h{rng.randint(30, 120)}", lt(road, 0.15), 3, 'opacity=".5"') for _ in range(24))
    elif kind in ("grass", "dirt", "sand", "snow"):
        for k in range(16):  # broad patches of light and shade
            x, y = rng.randint(0, W), rng.randint(800, 1070)
            o += E(x, y, rng.randint(130, 380), rng.randint(9, 24), rng.choice((lt(c, 0.16), dk(c, 0.09), dk(c, 0.14))), f'{N} opacity=".55"')
        o += P(f"M-10 {TOP} Q300 {TOP - 12} 600 {TOP} T1200 {TOP} T1800 {TOP} T2410 {TOP} V{TOP + 12} H-10Z", lt(c, 0.2), N)
        for k in range({"grass": 120, "dirt": 60, "sand": 40, "snow": 26}[kind]):
            x, y = rng.randint(0, W), rng.randint(792, 1075)
            s = 0.6 + (y - 775) / 260
            if kind == "grass" or kind == "dirt" and k % 3 == 0:
                g = c if kind == "grass" else "#8a9a52"
                o += S(f"M{x} {y} q{-4 * s:.0f} {-12 * s:.0f} {-9 * s:.0f} {-18 * s:.0f} M{x} {y} q0 {-14 * s:.0f} {2 * s:.0f} {-24 * s:.0f} M{x} {y} q{4 * s:.0f} {-10 * s:.0f} {10 * s:.0f} {-16 * s:.0f}", rng.choice((dk(g, 0.3), lt(g, 0.3), dk(g, 0.16))), 3 * s)
            elif kind == "dirt":
                o += E(x, y, rng.randint(6, 16) * s, rng.randint(4, 7) * s, rng.choice((dk(c, 0.22), lt(c, 0.24))), N)
            elif kind == "sand":
                o += S(f"M{x} {y} q{40 * s:.0f} {-10 * s:.0f} {80 * s:.0f} 0 t{80 * s:.0f} 0", rng.choice((dk(c, 0.14), lt(c, 0.3))), 3.5 * s)
            else:
                o += E(x, y, 50 * s, 8 * s, "#ffffff", f'{N} opacity=".7"') + S(f"M{x - 50 * s:.0f} {y + 5 * s:.0f} q{50 * s:.0f} {12 * s:.0f} {100 * s:.0f} 0", dk(c, 0.16), 3)
    elif kind in ("water", "ice"):
        for k in range(60):
            x, y = rng.randint(0, W), rng.randint(785, 1075)
            s = 0.5 + (y - 775) / 200
            b = S(f"M{x} {y} q{24 * s:.0f} {-9 * s:.0f} {48 * s:.0f} 0 t{48 * s:.0f} 0", rng.choice((lt(c, 0.4), lt(c, 0.2), dk(c, 0.16))), 3.5 * s, 'opacity=".75"') if kind == "water" else \
                S(f"M{x} {y} q{80 * s:.0f} {rng.randint(-26, 26)} {170 * s:.0f} {rng.randint(-10, 10)}", rng.choice(("#ffffff", dk(c, 0.1))), 2.5 * s, 'opacity=".7"')
            o += f'<g class="ripple">{b}</g>' if kind == "water" and k % 9 == 0 else b
    elif kind == "carpet":
        o += "".join(P(f"M{_px(x, TOP):.0f} {TOP} h24 L{_px(x + 24, 1090):.0f} 1090 H{_px(x, 1090):.0f}Z", lt(c, 0.07), N) for x in range(-900, 3300, 96))
    return o + R(-10, TOP, W + 20, 10, "#1c1430", f'{N} opacity=".16"') + R(-10, TOP + 10, W + 20, 16, "#1c1430", f'{N} opacity=".08"')


def rug(x, y, rx, c="#a5483a", c2="#e0b45a", runner=False) -> str:
    """A rug lying on the floor (middle x, y); `runner`: a strip coming toward the lens."""
    if runner:
        return G(P(f"M{_px(x - rx, TOP):.0f} {TOP} H{_px(x + rx, TOP):.0f} L{_px(x + rx, 1090):.0f} 1090 H{_px(x - rx, 1090):.0f}Z", c) + "".join(S(f"M{_px(x + d, TOP):.0f} {TOP} L{_px(x + d, 1090):.0f} 1090", c2, 7) for d in (-rx * 0.82, rx * 0.82)))
    ry = rx * 0.17
    return G(E(x, y, rx, ry, c) + E(x, y, rx * 0.86, ry * 0.84, "none", f'stroke="{c2}" stroke-width="6"') + E(x, y, rx * 0.5, ry * 0.48, dk(c, 0.2), N) + "".join(P(f"M{x + rx * 0.68 * math.cos(a):.0f} {y + ry * 0.66 * math.sin(a) - 7:.0f} l14 7 l-14 7 l-14 -7Z", c2, N) for a in [k * math.pi / 5 for k in range(10)]))


# ---------------------------------------------------------------- furniture (mid layer). x = middle, y = foot
def table(x, w=260, h=86, c="#8a5a34", cloth=None, y=FRONT, things="") -> str:
    o = shadow(x, y, w * 0.55) + "".join(P(f"M{x + d - 9} {y - h} h18 l-3 {h} h-12Z", dk(c, 0.15)) for d in (-w * 0.42, w * 0.42))
    o += block(x - w / 2, y - h - 8, w, 18, c)
    if cloth:
        o += P(f"M{x - w / 2 - 6} {y - h - 10} H{x + w / 2 + 6} L{x + w / 2 + 12} {y - h * 0.42} Q{x + w * 0.3} {y - h * 0.28} {x + w * 0.16} {y - h * 0.42} T{x - w * 0.16} {y - h * 0.42} T{x - w / 2 - 12} {y - h * 0.42}Z", cloth) + S(f"M{x - w * 0.3} {y - h} v{h * 0.5} M{x} {y - h} v{h * 0.5} M{x + w * 0.3} {y - h} v{h * 0.5}", dk(cloth, 0.2), 3)
    return G(o + at(x, y - h - 10, things))


def desk(x, w=300, h=96, c="#6e4428", y=FRONT, things="") -> str:
    o = shadow(x, y, w * 0.56) + block(x - w / 2, y - h, w, h, c) + R(x - w / 2 - 12, y - h - 14, w + 24, 18, lt(c, 0.12)) + R(x - w / 2 - 12, y - h + 2, w + 24, 8, "#1c1430", f'{N} opacity=".25"')
    n = max(2, round(w / 110))
    o += "".join(R(x - w / 2 + 14 + i * (w - 18) / n, y - h + 20, (w - 18) / n - 12, h - 36, lt(c, 0.06), f'stroke="{dk(c, 0.4)}" stroke-width="3"') + C(x - w / 2 + 8 + (i + 0.5) * (w - 18) / n, y - h * 0.5, 5, "#e0b95a", 'stroke-width="2"') for i in range(n))
    return G(o + at(x, y - h - 14, things))


def chair(x, c="#8a5a34", flip=False, y=FRONT, h=150, seat="#b5483a") -> str:
    return at(x, y, G(shadow(4, 0, 54) + P("M-40 0 L-34 -74 M0 0", "none") + "".join(P(f"M{a} -72 h12 l{b} 72 h-9Z", dk(c, 0.2)) for a, b in ((-40, -4), (28, 4), (-16, -2), (10, 2))) + P(f"M-46 -{h} q4 -14 16 -12 L-26 -70 H-44Z", c) + R(-46, -86, 92, 15, c) + R(-44, -96, 88, 13, seat, 'rx="6"') + "".join(R(-42, -h + 14 + k * 22, 18, 9, lt(c, 0.15), 'stroke-width="2"') for k in range(2))), flip=flip)


def armchair(x, c="#7a3b34", y=FRONT, w=170, h=160) -> str:
    return G(shadow(x, y, w * 0.6) + P(f"M{x - w * 0.36} {y - 30} V{y - h * 0.8} Q{x - w * 0.34} {y - h} {x} {y - h} Q{x + w * 0.34} {y - h} {x + w * 0.36} {y - h * 0.8} V{y - 30}Z", c) + "".join(C(x + a, y - b, 4, dk(c, 0.4), N) for a in (-30, 0, 30) for b in (h * 0.84, h * 0.64)) + R(x - w * 0.34, y - h * 0.46, w * 0.68, 34, lt(c, 0.14), 'rx="14"')
             + P(f"M{x - w / 2} {y - 12} V{y - h * 0.46} Q{x - w * 0.48} {y - h * 0.6} {x - w * 0.38} {y - h * 0.58} Q{x - w * 0.28} {y - h * 0.56} {x - w * 0.28} {y - h * 0.42} V{y - 12}Z", lt(c, 0.06)) + P(f"M{x + w / 2} {y - 12} V{y - h * 0.46} Q{x + w * 0.48} {y - h * 0.6} {x + w * 0.38} {y - h * 0.58} Q{x + w * 0.28} {y - h * 0.56} {x + w * 0.28} {y - h * 0.42} V{y - 12}Z", dk(c, 0.18)) + R(x - w * 0.28, y - h * 0.26, w * 0.56, h * 0.2, dk(c, 0.1)) + "".join(R(x + d, y - 12, 12, 12, "#3a2a20") for d in (-w * 0.44, w * 0.38)))


def sofa(x, w=360, c="#4f6f86", y=FRONT, h=130, seats=3) -> str:
    sw = (w - 60) / seats
    return G(shadow(x, y, w * 0.54) + R(x - w / 2 + 14, y - h, w - 28, h - 20, dk(c, 0.1), 'rx="22"') + "".join(R(x - w / 2 + 30 + i * sw, y - h + 10, sw - 4, 64, c, 'rx="14"') + R(x - w / 2 + 30 + i * sw, y - 66, sw - 4, 30, lt(c, 0.16), 'rx="10"') for i in range(seats))
             + R(x - w / 2, y - h * 0.68, 36, h * 0.6, lt(c, 0.08), 'rx="16"') + R(x + w / 2 - 36, y - h * 0.68, 36, h * 0.6, dk(c, 0.18), 'rx="16"') + R(x - w / 2 + 20, y - 38, w - 40, 26, dk(c, 0.16)) + "".join(R(x + d, y - 12, 12, 12, "#3a2a20") for d in (-w * 0.42, w * 0.4))
             + at(x - w * 0.26, y - 92, P("M-24 -20 L22 -26 L26 18 L-20 24Z", "#e0b45a")))


def bench(x, w=240, c="#7a5232", y=FRONT, back=False) -> str:
    return G(shadow(x, y, w * 0.54) + "".join(R(x + d, y - 44, 14, 44, dk(c, 0.2)) for d in (-w * 0.42, w * 0.36)) + block(x - w / 2, y - 56, w, 16, c) + (block(x - w / 2, y - 108, w, 16, c) + block(x - w / 2, y - 84, w, 14, dk(c, 0.06)) + "".join(R(x + d, y - 112, 10, 70, dk(c, 0.25)) for d in (-w * 0.4, w * 0.36)) if back else ""))


def bed(x, w=230, c="#6e4a30", sheet="#e6ddc8", blanket="#8a3b3b", y=FRONT) -> str:
    return G(shadow(x, y, w * 0.55) + R(x - w / 2, y - 96, 16, 96, c) + R(x + w / 2 - 14, y - 66, 14, 66, dk(c, 0.2)) + R(x - w / 2 + 10, y - 40, w - 20, 16, c) + R(x - w / 2 + 14, y - 62, w - 26, 24, sheet, 'rx="8"') + P(f"M{x - w * 0.12} {y - 66} H{x + w / 2 - 12} V{y - 28} Q{x + w * 0.2} {y - 22} {x - w * 0.12} {y - 30}Z", blanket) + E(x - w * 0.32, y - 68, 32, 12, "#f7f2e4"))


def lamp(x, h=230, c="#d8a04a", y=FRONT) -> str:
    return C(x, y - h, 96, "#ffe3a0", f'{N} opacity=".2"') + G(shadow(x, y, 34) + E(x, y - 4, 28, 8, "#4a4038") + R(x - 4, y - h, 8, h - 6, "#5a4e44") + P(f"M{x - 22} {y - h - 34} H{x + 22} L{x + 44} {y - h + 22} H{x - 44}Z", c) + P(f"M{x - 22} {y - h - 34} H{x - 6} L{x - 20} {y - h + 22} H{x - 44}Z", lt(c, 0.45), N))


def screen(x, y, w, h, kind="map", c="#173a52", glow="#6fe0e8", seed=1) -> str:
    """A lit display. x, y = middle. kind map, graph, face, radar, text."""
    rng, l, t = random.Random(seed), x - w / 2, y - h / 2
    o = R(l - 9, t - 9, w + 18, h + 18, "#1c2430", 'rx="8"') + R(l, t, w, h, c)
    q = lambda a, b: (l + w * a, t + h * b)
    if kind == "map":
        for pts in (((0.06, 0.28), (0.2, 0.16), (0.33, 0.26), (0.26, 0.46), (0.3, 0.6), (0.24, 0.84), (0.18, 0.56)), ((0.44, 0.2), (0.62, 0.12), (0.88, 0.2), (0.92, 0.4), (0.74, 0.5), (0.66, 0.42), (0.56, 0.5), (0.58, 0.74), (0.5, 0.78), (0.44, 0.48)), ((0.8, 0.66), (0.9, 0.62), (0.92, 0.76), (0.82, 0.78))):
            o += P("M" + " L".join(f"{q(a, b)[0]:.0f} {q(a, b)[1]:.0f}" for a, b in pts) + "Z", mix(c, glow, 0.42), f'stroke="{glow}" stroke-width="2"')
        o += "".join(C(*q(rng.uniform(0.1, 0.9), rng.uniform(0.2, 0.75)), 4, "#ff6a5a", N) for _ in range(11))
    elif kind == "graph":
        ys = [0.8]
        for _ in range(8):
            ys.append(min(0.85, max(0.15, ys[-1] + rng.uniform(-0.22, 0.14))))
        o += "".join(R(q(0.08 + 0.105 * i, ys[i])[0], q(0, ys[i])[1], w * 0.06, h * (0.9 - ys[i]), mix(c, glow, 0.35), N) for i in range(9)) + S("M" + " L".join(f"{q(0.11 + 0.105 * i, ys[i] - 0.06)[0]:.0f} {q(0, ys[i] - 0.06)[1]:.0f}" for i in range(9)), "#ffd166", 4)
    elif kind == "face":
        fx, fy = q(0.3, 0.45)
        o += P(f"M{fx - h * 0.3} {t + h} Q{fx - h * 0.28} {t + h * 0.72} {fx} {t + h * 0.7} Q{fx + h * 0.28} {t + h * 0.72} {fx + h * 0.3} {t + h}Z", mix(c, glow, 0.5), N) + E(fx, fy, h * 0.16, h * 0.21, mix(c, glow, 0.65), N) + "".join(S(f"M{q(0.58, 0.25 + 0.14 * k)[0]:.0f} {q(0, 0.25 + 0.14 * k)[1]:.0f} h{w * rng.uniform(0.18, 0.34):.0f}", glow, 4, 'opacity=".8"') for k in range(5))
    elif kind == "radar":
        o += "".join(C(x, y, h * k, "none", f'stroke="{glow}" stroke-width="2.5" opacity=".7"') for k in (0.14, 0.28, 0.42)) + S(f"M{x} {y} L{x + h * 0.3} {y - h * 0.3}", glow, 5) + "".join(C(x + rng.uniform(-0.36, 0.36) * h, y + rng.uniform(-0.36, 0.36) * h, 5, "#ff6a5a", N) for _ in range(4))
    else:
        o += "".join(S(f"M{l + 14} {t + 18 + 17 * k} h{w * rng.uniform(0.3, 0.8):.0f}", glow, 4, 'opacity=".75"') for k in range(int((h - 24) // 17)))
    return G(o) + P(f"M{l} {t} H{l + w * 0.36} L{l + w * 0.12} {t + h} H{l}Z", "#ffffff", f'{N} opacity=".08"')


def jars(x, n=3, c="#b5683c", seed=1, y=FRONT) -> str:
    rng, o = random.Random(seed), ""
    for i in range(n):
        h, f, a = rng.randint(62, 112), rng.choice((c, dk(c, 0.14), lt(c, 0.16), "#8a5a3a")), x + i * 58 + rng.randint(-6, 6)
        w = h * 0.36
        o += shadow(a, y, w * 1.2) + P(f"M{a - w * 0.42} {y - h} H{a + w * 0.42} L{a + w * 0.34} {y - h * 0.86} Q{a + w * 1.15} {y - h * 0.62} {a + w * 0.86} {y - h * 0.26} L{a + w * 0.42} {y} H{a - w * 0.42} L{a - w * 0.86} {y - h * 0.26} Q{a - w * 1.15} {y - h * 0.62} {a - w * 0.34} {y - h * 0.86}Z", f) + P(f"M{a + w * 0.3} {y - h * 0.84} Q{a + w * 1.1} {y - h * 0.6} {a + w * 0.82} {y - h * 0.26} L{a + w * 0.4} {y - 2} Q{a + w * 0.5} {y - h * 0.5} {a + w * 0.3} {y - h * 0.84}Z", "#1c1430", f'{N} opacity=".2"') + S(f"M{a - w * 0.5} {y - h * 0.66} q{-w * 0.14} {h * 0.16} 0 {h * 0.3}", lt(f, 0.55), 5) + S(f"M{a - w * 0.8} {y - h * 0.5} q{w * 0.8} 10 {w * 1.6} 0", dk(f, 0.3), 3)
    return G(o)


def crates(x, n=3, c="#b58a52", y=FRONT, seed=1) -> str:
    rng, o = random.Random(seed), shadow(x + 46, y, 84)
    for k, (dx, dy, s) in enumerate(((0, 0, 78), (84, 0, 66), (30, 78, 60))[:n]):
        a, b = x + dx - 39, y - dy - s
        o += block(a, b, s, s, c if k != 1 else dk(c, 0.1)) + "".join(S(f"M{a} {b + s * t} h{s}", dk(c, 0.36), 3) for t in (0.33, 0.66)) + R(a + 5, b, 10, s, lt(c, 0.12), 'stroke-width="2"') + R(a + s - 15, b, 10, s, dk(c, 0.1), 'stroke-width="2"')
    return G(o)


# ---------------------------------------------------------------- architecture outdoors and in. x = middle, y = foot
def column(x, h=560, w=56, c="#e2d8c2", y=FOOT, order="plain") -> str:
    o = shadow(x, y, w * 1.1) + R(x - w * 0.82, y - 22, w * 1.64, 22, lt(c, 0.1)) + R(x - w * 0.66, y - 38, w * 1.32, 18, c)
    o += P(f"M{x - w / 2} {y - 38} L{x - w * 0.43} {y - h + 44} H{x + w * 0.43} L{x + w / 2} {y - 38}Z", c) + P(f"M{x + w * 0.14} {y - 39} L{x + w * 0.12} {y - h + 45} H{x + w * 0.42} L{x + w * 0.49} {y - 39}Z", "#1c1430", f'{N} opacity=".2"') + P(f"M{x - w * 0.42} {y - 39} L{x - w * 0.36} {y - h + 45} H{x - w * 0.22} L{x - w * 0.27} {y - 39}Z", "#fff8e4", f'{N} opacity=".5"')
    if order == "lotus":
        o += P(f"M{x - w * 0.43} {y - h + 46} Q{x - w} {y - h + 20} {x - w * 0.8} {y - h} H{x + w * 0.8} Q{x + w} {y - h + 20} {x + w * 0.43} {y - h + 46}Z", "#c9903c")
    elif order == "leaf":
        o += P(f"M{x - w * 0.43} {y - h + 64} Q{x - w * 0.6} {y - h + 34} {x - w * 0.84} {y - h + 14} H{x + w * 0.84} Q{x + w * 0.6} {y - h + 34} {x + w * 0.43} {y - h + 64}Z", lt(c, 0.14)) + "".join(S(f"M{x + d * w} {y - h + 60} q{d * 14:.0f} -24 {d * 30:.0f} -38", dk(c, 0.34), 4) for d in (-0.3, -0.1, 0.1, 0.3))
    else:
        o += R(x - w * 0.62, y - h + 26, w * 1.24, 20, c)
    return G(o + R(x - w * 0.86, y - h, w * 1.72, 26, lt(c, 0.14)) + R(x + w * 0.4, y - h + 2, w * 0.44, 22, "#1c1430", f'{N} opacity=".16"'))


def arch(x, w=280, h=460, c="#cdb78c", y=FOOT, view=None, thick=44) -> str:
    """A stone arch; `view`: the colour seen through it (None: see the layer behind)."""
    l, r, t = x - w / 2, x + w / 2, y - h
    inner = f"M{l} {y} V{t + w / 2} A{w / 2} {w / 2} 0 0 1 {r} {t + w / 2} V{y}"
    o = (P(inner + "Z", view) if view else "") + P(f"M{l - thick} {y} V{t + w / 2} A{w / 2 + thick} {w / 2 + thick} 0 0 1 {r + thick} {t + w / 2} V{y} H{r} V{t + w / 2} A{w / 2} {w / 2} 0 0 0 {l} {t + w / 2} V{y}Z", c)
    cy = t + w / 2
    o += "".join(S(f"M{x + (w / 2) * math.cos(a):.0f} {cy - (w / 2) * math.sin(a):.0f} L{x + (w / 2 + thick) * math.cos(a):.0f} {cy - (w / 2 + thick) * math.sin(a):.0f}", dk(c, 0.34), 3) for a in [math.pi * k / 11 for k in range(12)])
    o += "".join(S(f"M{a} {b} h{thick}", dk(c, 0.34), 3) for a in (l - thick, r) for b in range(int(cy) + 50, int(y), 54))
    return G(o + P(f"M{r} {y} V{cy} A{w / 2} {w / 2} 0 0 0 {x + w * 0.3:.0f} {cy - w * 0.4:.0f} L{x + w * 0.36:.0f} {cy - w * 0.34:.0f} A{w / 2 + 14} {w / 2 + 14} 0 0 1 {r + 14} {cy} V{y}Z", "#1c1430", f'{N} opacity=".2"'))


def steps(x, w=500, n=4, c="#cfc4ac", y=FRONT, rise=20) -> str:
    return G(shadow(x, y, w * 0.56) + "".join(R(x - w / 2 + k * 26, y - rise * (k + 1), w - 52 * k, rise, lt(c, 0.05 + 0.05 * k)) + R(x - w / 2 + k * 26 + 2, y - rise * (k + 1) + rise * 0.6, w - 52 * k - 4, rise * 0.36, "#1c1430", f'{N} opacity=".14"') for k in range(n)))


def house(x, style="suburb", w=340, h=250, c="#cfd6cc", roof="#6f4d42", y=FOOT, lit=True, seed=1, storeys=1) -> str:
    """suburb, barn, mud, judean, western, facade (a tall old-European front), cabin. x = middle."""
    rng, l, r, t = random.Random(seed), x - w / 2, x + w / 2, y - h
    pane = "#ffe49a" if lit else "#8fb4c6"
    trim = lt(c, 0.5)
    def win(a, b, ww, hh, shut=None):
        o = R(a - ww / 2 - 5, b - 5, ww + 10, hh + 10, trim) + R(a - ww / 2, b, ww, hh, pane) + S(f"M{a} {b} v{hh} M{a - ww / 2} {b + hh / 2} h{ww}", trim, 5) + R(a - ww / 2 - 9, b + hh + 4, ww + 18, 8, trim)
        return o + ("".join(R(a + d, b - 3, 15, hh + 6, shut) + S(f"M{a + d + 3} {b + 12} h9 M{a + d + 3} {b + 26} h9 M{a + d + 3} {b + 40} h9", dk(shut, 0.4), 2) for d in (-ww / 2 - 22, ww / 2 + 7)) if shut else "")
    body = block(l, t, w, h, c, 0.18)
    if style in ("suburb", "cabin", "barn"):
        rise = {"suburb": 108, "cabin": 120, "barn": 130}[style]
        if style == "barn":
            body += "".join(S(f"M{a} {t} V{y}", dk(c, 0.26), 3) for a in range(int(l) + 22, int(r), 24)) + P(f"M{l - 18} {t + 8} L{l + w * 0.16} {t - rise * 0.62} L{x} {t - rise} L{r - w * 0.16} {t - rise * 0.62} L{r + 18} {t + 8}Z", c) + S(f"M{l - 22} {t + 10} L{l + w * 0.15} {t - rise * 0.64} L{x} {t - rise - 4} L{r - w * 0.15} {t - rise * 0.64} L{r + 22} {t + 10}", roof, 18)
            body += R(x - 70, y - 168, 140, 168, dk(c, 0.18), f'stroke="{trim}" stroke-width="8"') + S(f"M{x - 66} {y - 164} L{x + 66} {y - 4} M{x + 66} {y - 164} L{x - 66} {y - 4} M{x} {y - 168} V{y}", trim, 8) + R(x - 32, t - rise * 0.52, 64, 56, "#3a2430", f'stroke="{trim}" stroke-width="7"') + S(f"M{x} {t - rise - 2} v-22 h34", "#4a4038", 6)
        else:
            lap = "".join(S(f"M{l + 3} {yy} H{r - 3}", dk(c, 0.16), 2.5) for yy in range(int(t) + 16, int(y), 17))
            body += lap + P(f"M{l - 26} {t + 6} L{x} {t - rise} L{r + 26} {t + 6}Z", roof) + P(f"M{x} {t - rise} L{r + 26} {t + 6} H{x + w * 0.16}Z", "#1c1430", f'{N} opacity=".18"') + "".join(S(f"M{x - (w / 2 + 22) * k:.0f} {t - rise * (1 - k) + 2:.0f} H{x + (w / 2 + 22) * k:.0f}", dk(roof, 0.28), 2.5) for k in (0.3, 0.48, 0.66, 0.84))
            body += R(r - w * 0.26, t - rise - 14, 34, 74, "#a5573f") + R(r - w * 0.26 - 5, t - rise - 24, 44, 12, "#d8cbb0") + win(x, t - rise * 0.5, 44, 40)
            body += win(l + w * 0.2, y - 178, 62, 74, rng.choice(("#3f6f5e", "#5a4a7a", "#a5483a"))) + win(r - w * 0.2, y - 178, 62, 74, None)
            body += R(x - 35, y - 190, 70, 152, rng.choice(("#a5483a", "#2f5f73", "#7a5232"))) + R(x - 26, y - 180, 52, 44, pane) + C(x + 24, y - 108, 5, "#e0b95a", 'stroke-width="2"') + P(f"M{x - 92} {y - 198} L{x} {y - 238} L{x + 92} {y - 198}Z", dk(roof, 0.12)) + "".join(R(x + d, y - 198, 10, 160, trim) for d in (-84, 74))
            body += R(x - 96, y - 40, 192, 14, lt(c, 0.3)) + "".join(R(x - 58 + k * 4, y - 27 + k * 13, 116 - 8 * k + 0, 13, "#b9b2a4") for k in range(2)) + "".join(R(x + d, y - 82, 5, 44, trim) for d in (-80, -66, -52, 48, 62, 76))
    elif style == "mud":  # an Indian village house: thick walls, a deep veranda on posts, clay tiles, painted patterns
        body += P(f"M{l - 40} {t + 22} L{l + 34} {t - 92} H{r - 34} L{r + 40} {t + 22}Z", roof) + "".join(S(f"M{l - 34 + 20 * i} {t + 18} L{l + 36 + 20 * i * (w - 68) / (w + 80):.0f} {t - 88}", dk(roof, 0.26), 3) for i in range(1, int((w + 80) // 20))) + R(l - 44, t + 18, w + 88, 14, dk(roof, 0.3)) + R(l, t + 32, w, 46, "#1c1430", f'{N} opacity=".22"')
        body += P(f"M{x - 34} {y - 12} V{y - 176} Q{x} {y - 206} {x + 34} {y - 176} V{y - 12}Z", "#5b3a2a") + S(f"M{x - 42} {y - 10} V{y - 180} Q{x} {y - 216} {x + 42} {y - 180} V{y - 10}", "#e6d2a2", 7) + S(f"M{x} {y - 192} V{y - 12}", dk("#5b3a2a", 0.4), 4) + win(l + w * 0.2, y - 172, 46, 54) + win(r - w * 0.2, y - 172, 46, 54)
        body += "".join(R(a, t + 26, 14, h - 34, "#7a5232") + R(a - 6, t + 26, 26, 12, "#8f6238") for a in (l - 26, l + w * 0.32, r - w * 0.32 - 14, r + 12)) + R(l - 40, y - 12, w + 80, 22, lt(c, 0.12)) + "".join(C(l + 14 + 26 * i, y - 34, 4, "#f4ecd8", N) + P(f"M{l + 14 + 26 * i} {y - 52} l7 10 h-14Z", "#f4ecd8", N) for i in range(int(w // 26)) if abs(l + 14 + 26 * i - x) > 50)
    elif style == "judean":  # stacked flat roofs, an outside stair, small deep windows, an awning
        up, uh = w * 0.56, h * 0.62
        body += block(l + w * 0.36, t - uh, up, uh, lt(c, 0.08), 0.18) + "".join(R(a, b, ww, 14, lt(c, 0.28)) for a, b, ww in ((l - 8, t - 8, w + 16), (l + w * 0.36 - 8, t - uh - 8, up + 16)))
        body += "".join(R(l + w * 0.36 + up * k - 15, t - uh * 0.66, 30, 46, "#3a2a34") + R(l + w * 0.36 + up * k - 19, t - uh * 0.66 + 46, 38, 8, lt(c, 0.3)) for k in (0.28, 0.7)) + "".join(S(f"M{l + 20 + 50 * i} {t + 14} v10", "#5a4030", 8) for i in range(int(w // 52)))
        body += P(f"M{x - w * 0.1 - 32} {y} V{y - 150} A32 32 0 0 1 {x - w * 0.1 + 32} {y - 150} V{y}Z", "#33232e") + R(l + w * 0.1, y - 160, 34, 44, "#3a2a34") + "".join(R(r - 24 - 22 * k, y - 22 * (k + 1), 22 * (k + 1) + 10, 22, lt(c, 0.12) if k % 2 else c) for k in range(6))
        a, cl = x + w * 0.16, rng.choice(("#b5483a", "#3f6f86", "#c98a3a"))
        body += "".join(P(f"M{a - 60 + 24 * i} {y - 178} h24 l6 44 h-28Z", cl if i % 2 else "#f0e4c8") for i in range(5)) + "".join(P(f"M{rng.randint(int(l), int(r))} {t + rng.randint(30, int(h) - 60)} h30 v12 h-30Z", dk(c, 0.12), N) for _ in range(9))
    elif style == "western":  # a false front, a boardwalk porch on posts
        f = dk(c, 0.05)
        body += "".join(S(f"M{l + 3} {yy} H{r - 3}", dk(c, 0.2), 2.5) for yy in range(int(t), int(y), 18)) + P(f"M{l - 10} {t + 10} V{t - 84} H{x - w * 0.22} L{x - w * 0.18} {t - 112} H{x + w * 0.18} L{x + w * 0.22} {t - 84} H{r + 10} V{t + 10}Z", f) + R(l - 18, t - 94, w * 0.3, 14, roof) + R(r - w * 0.3 + 18, t - 94, w * 0.3, 14, roof) + R(x - w * 0.22, t - 122, w * 0.44, 14, roof)
        body += "".join(win(x + d * w, t + 20, 50, 58) for d in (-0.32, 0, 0.32)) + P(f"M{l - 34} {y - 176} H{r + 34} L{r + 20} {y - 206} H{l - 20}Z", roof) + R(l, y - 176, w, 22, "#1c1430", f'{N} opacity=".22"') + "".join(R(a, y - 176, 11, 162, "#d8cbb0") for a in (l - 22, l + w * 0.26, r - w * 0.26 - 10, r + 12)) + win(l + w * 0.2, y - 142, 86, 84) + win(r - w * 0.2, y - 142, 86, 84) + R(x - 32, y - 160, 64, 148, "#6b3f2a") + R(x - 24, y - 150, 48, 62, pane) + R(l - 34, y - 14, w + 68, 20, "#9a7448")
    elif style == "facade":  # four or five storeys of plaster, balconies, a mansard with dormers
        n = max(3, storeys)
        sh = h / n
        for j in range(n):
            b = y - sh * (j + 1)
            body += R(l - 4, b + sh - 8, w + 8, 9, trim)
            for k in range(3):
                a = l + w * (0.2 + 0.3 * k)
                if j == 0:
                    body += P(f"M{a - 26} {y} V{y - sh * 0.62} A26 26 0 0 1 {a + 26} {y - sh * 0.62} V{y}Z", "#4a3038" if k == 1 else pane)
                else:
                    body += win(a, b + sh * 0.2, 34, sh * 0.5) + P(f"M{a - 28} {b + sh * 0.17} L{a} {b + sh * 0.04} L{a + 28} {b + sh * 0.17}Z", trim)
                    if j == 1:
                        body += R(a - 34, b + sh * 0.74, 68, 5, "#3a3440") + "".join(S(f"M{a - 32 + 8 * q} {b + sh * 0.74} v-24", "#3a3440", 2.5) for q in range(9)) + R(a - 34, b + sh * 0.74 - 26, 68, 4, "#3a3440")
        body += P(f"M{l - 10} {t + 2} L{l + 22} {t - 96} H{r - 22} L{r + 10} {t + 2}Z", roof) + "".join(S(f"M{l + 4 + 8 * k} {t - 14 * k - 8} H{r - 4 - 8 * k}", dk(roof, 0.24), 2.5) for k in range(1, 6)) + "".join(P(f"M{a - 22} {t - 18} V{t - 58} L{a} {t - 80} L{a + 22} {t - 58} V{t - 18}Z", trim) + R(a - 12, t - 54, 24, 32, pane) for a in (l + w * 0.28, l + w * 0.72)) + "".join(R(a, t - 134, 26, 48, "#a5573f") + R(a - 4, t - 142, 34, 10, trim) for a in (l + w * 0.46, r - 60))
    return G(shadow(x, y + 4, w * 0.62) + body)


def skyline(x0, x1, y=760, seed=1, c="#7f90ac", lit="#ffe9a8", lo=160, hi=520) -> str:
    """Towers standing in the distance: two depths, windows, spires, water tanks."""
    rng, o = random.Random(seed), ""
    for layer, f in ((0, lt(c, 0.24)), (1, c)):
        x = x0
        while x < x1:
            w, h = rng.randint(70, 150), rng.randint(lo, hi) * (1 if layer else 1.12)
            o += R(x, y - h, w, h + 20, f, N) + R(x + w * 0.74, y - h, w * 0.26, h + 20, dk(f, 0.12), N)
            kind = rng.random()
            o += (P(f"M{x + w * 0.3} {y - h} L{x + w / 2} {y - h - 90} L{x + w * 0.7} {y - h}Z", f, N) if kind < 0.2 else R(x + w * 0.18, y - h - 34, w * 0.64, 36, f, N) + S(f"M{x + w / 2} {y - h - 34} v-46", f, 5) if kind < 0.45 else
                  S(f"M{x + w * 0.3} {y - h} v-16 M{x + w * 0.6} {y - h} v-16", f, 5) + R(x + w * 0.22, y - h - 44, w * 0.46, 30, dk(f, 0.1), N) if kind < 0.6 else "")
            if layer:
                o += "".join(R(x + 10 + 18 * i, y - h + 16 + 26 * j, 9, 14, lit if rng.random() < 0.42 else dk(f, 0.16), f'{N} opacity=".8"') for i in range(int((w - 14) // 18)) for j in range(int((h - 30) // 26)))
            x += w + rng.randint(-14, 24)
    return o


def facade_row(x0, x1, styles, seed=1, y=FOOT, gap=20) -> str:
    """Houses side by side from x0 to x1: styles = [(style, w, h, wall, roof), ...] repeated."""
    o, x, i = "", x0, 0
    while x < x1:
        st, w, h, c, roof = styles[i % len(styles)]
        o += house(x + w / 2, st, w, h, c, roof, y, seed=seed + i, storeys=max(3, h // 110))
        x, i = x + w + gap, i + 1
    return o


# ---------------------------------------------------------------- nature
def hills(y=700, amp=90, c="#8fae9a", seed=1, kind="soft", trees=0) -> str:
    """A ridge across the whole width. soft, mesa, peaks (snow-capped), dunes."""
    rng, n = random.Random(seed), {"soft": 7, "mesa": 6, "peaks": 8, "dunes": 5}[kind]
    xs = [-100 + i * 2600 / n for i in range(n + 1)]
    ys = [y - amp * rng.uniform(0.15, 1) for _ in xs]
    if kind == "peaks":
        o = ""
        for i in range(n):
            a, b, w = xs[i] + 160, y - amp * rng.uniform(0.6, 1), rng.randint(230, 330)
            o += P(f"M{a - w} {y + 30} L{a} {b} L{a + w} {y + 30}Z", c, N) + P(f"M{a} {b} L{a + w} {y + 30} H{a + w * 0.16} L{a + 24} {b + amp * 0.4}Z", dk(c, 0.2), N) + P(f"M{a} {b} L{a - w * 0.28} {b + amp * 0.3} L{a - w * 0.1} {b + amp * 0.24} L{a - 8} {b + amp * 0.36} L{a + w * 0.08} {b + amp * 0.22} L{a + w * 0.26} {b + amp * 0.3}Z", lt(c, 0.75), N)
        return o + R(-10, y, W + 20, 120, c, N)
    if kind == "mesa":
        d = f"M-100 {y}"
        for x, v in zip(xs, ys):
            w = rng.randint(120, 260)
            d += f" L{x} {y} L{x + 40} {v} H{x + w} L{x + w + 50} {y}"
        return P(d + f" H2500 V{y + 120} H-100Z", c, N) + "".join(P(f"M{x + 40 + 60} {v} H{x + 190} L{x + 220} {y} H{x + 150}Z", dk(c, 0.14), N) for x, v in zip(xs, ys)) + S(f"M-100 {y - amp * 0.2} H2500", dk(c, 0.1), 6, 'opacity=".4"')
    d = f"M{xs[0]} {ys[0]}" + "".join(f" C{(a + b) / 2:.0f} {ya:.0f} {(a + b) / 2:.0f} {yb:.0f} {b:.0f} {yb:.0f}" for a, b, ya, yb in zip(xs, xs[1:], ys, ys[1:]))
    o = P(d + f" V{y + 130} H-100Z", c, N) + S(d, lt(c, 0.3), 7, 'opacity=".8"')
    for a, b, ya, yb in zip(xs, xs[1:], ys, ys[1:]):  # the shaded flank of each fold
        if yb > ya:
            o += P(f"M{a} {ya} C{(a + b) / 2:.0f} {ya:.0f} {(a + b) / 2:.0f} {yb:.0f} {b:.0f} {yb:.0f} L{b:.0f} {y + 130} L{(a + b) / 2:.0f} {y + 130}Z", dk(c, 0.1), f'{N} opacity=".8"')
    for _ in range(trees):
        i = rng.randrange(len(xs) - 1)
        t = rng.random()
        x, yy, r = xs[i] + (xs[i + 1] - xs[i]) * t, ys[i] + (ys[i + 1] - ys[i]) * (3 * t * t - 2 * t ** 3), rng.randint(12, 26)
        o += E(x, yy - r * 0.6, r, r * 1.05, dk(c, 0.22), N) + E(x - r * 0.3, yy - r * 0.9, r * 0.5, r * 0.5, dk(c, 0.08), N)
    return o


def clouds(y, c="#ffffff", seed=1, n=7, s=1.0) -> str:
    rng, o = random.Random(seed), ""
    for i in range(n):
        x, yy, k = i * W / n + rng.randint(0, 160), y + rng.randint(-40, 40), s * rng.uniform(0.7, 1.3)
        o += sway(x, yy, "".join(E(x + a * k, yy + b * k, r * k, r * 0.62 * k, f, N) for a, b, r, f in ((-90, 16, 78, dk(c, 0.1)), (100, 18, 84, dk(c, 0.1)), (0, 22, 120, dk(c, 0.1)), (-70, 0, 70, c), (70, 2, 78, c), (0, -22, 86, c), (-30, -34, 40, lt(c, 0.5)))), "bob")
    return o


def foliage(x, y, r, c, rng, n=11, flat=1.0) -> str:
    """A crown of leaves: dark masses beneath, the colour, light ones toward the sun."""
    o = ""
    for f, k, m in ((dk(c, 0.26), 1.0, n), (c, 0.82, n), (lt(c, 0.2), 0.5, n // 2)):
        for i in range(m):
            a, d = i * 2 * math.pi / m + rng.uniform(-0.3, 0.3), r * k * rng.uniform(0.42, 0.72)
            dx, dy = (0, 0) if k == 1.0 else (-r * 0.08, -r * 0.1) if k > 0.6 else (-r * 0.22, -r * 0.3)
            q = r * rng.uniform(0.3, 0.42) * (1 if k > 0.6 else 0.6)
            o += E(x + dx + d * math.cos(a), y + dy + d * math.sin(a) * 0.78 * flat, q, q * 0.84 * flat, f, 'stroke-width="2"' if k == 1.0 else N)
        if k > 0.6:
            o += E(x - (0 if k == 1.0 else r * 0.08), y - (0 if k == 1.0 else r * 0.1), r * k * 0.66, r * k * 0.52 * flat, f, N)
    return o


def tree(x, kind="round", h=420, c="#5f9150", bark="#6b4a34", y=FOOT, seed=1) -> str:
    """round, maple, olive, banyan, blossom, bare, birch, pine, cypress, juniper, palm, acacia."""
    rng = random.Random(seed)
    tw, top = h * 0.055, y - h
    if kind == "cypress":
        b = P(f"M{x} {top} Q{x + h * 0.13} {y - h * 0.4} {x + h * 0.07} {y - h * 0.06} H{x - h * 0.07} Q{x - h * 0.13} {y - h * 0.4} {x} {top}Z", c) + P(f"M{x} {top + 10} Q{x + h * 0.12} {y - h * 0.4} {x + h * 0.065} {y - h * 0.07} H{x + 4} Q{x + h * 0.05} {y - h * 0.5} {x} {top + 10}Z", dk(c, 0.22), N) + "".join(S(f"M{x - h * 0.05 + rng.uniform(0, h * 0.06):.0f} {y - h * k:.0f} q-5 {-h * 0.05:.0f} 3 {-h * 0.09:.0f}", lt(c, 0.25), 4) for k in (0.16, 0.28, 0.42, 0.56, 0.7))
        return G(shadow(x, y, h * 0.12) + R(x - 6, y - h * 0.08, 12, h * 0.08, bark) + sway(x, y, b))
    if kind == "pine":
        b = "".join(P(f"M{x} {top + h * 0.2 * k} L{x + h * (0.1 + 0.055 * k):.0f} {top + h * (0.26 + 0.2 * k):.0f} Q{x + h * 0.06:.0f} {top + h * (0.22 + 0.2 * k):.0f} {x} {top + h * (0.27 + 0.2 * k):.0f} Q{x - h * 0.06:.0f} {top + h * (0.22 + 0.2 * k):.0f} {x - h * (0.1 + 0.055 * k):.0f} {top + h * (0.26 + 0.2 * k):.0f}Z", c if k % 2 else lt(c, 0.08)) + P(f"M{x} {top + h * 0.2 * k + 6} L{x + h * (0.1 + 0.055 * k) - 4:.0f} {top + h * (0.255 + 0.2 * k):.0f} L{x + 4} {top + h * (0.24 + 0.2 * k):.0f}Z", dk(c, 0.2), N) for k in (3, 2, 1, 0))
        return G(shadow(x, y, h * 0.26) + R(x - tw * 0.6, y - h * 0.16, tw * 1.2, h * 0.16, bark) + sway(x, y, b))
    if kind == "palm":
        trunk = P(f"M{x - tw * 0.7} {y} Q{x + h * 0.04} {y - h * 0.5} {x + h * 0.05} {top + 20} L{x + h * 0.05 + tw * 0.8} {top + 20} Q{x + h * 0.09} {y - h * 0.5} {x + tw * 0.8} {y}Z", bark) + "".join(S(f"M{x - tw * 0.4 + h * 0.07 * math.sin(k * 1.6):.0f} {y - h * k:.0f} q{tw * 0.8:.0f} 7 {tw * 1.3:.0f} 0", dk(bark, 0.3), 3) for k in (0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8))
        cx, cy = x + h * 0.06 + tw * 0.3, top + 24
        fr = "".join(P(f"M{cx:.0f} {cy:.0f} Q{cx + a * 0.55:.0f} {cy + b - h * 0.14:.0f} {cx + a:.0f} {cy + b + h * 0.06:.0f} Q{cx + a * 0.5:.0f} {cy + b - h * 0.04:.0f} {cx:.0f} {cy + 8:.0f}Z", f) for a, b, f in ((-h * 0.36, 30, dk(c, 0.2)), (h * 0.36, 34, dk(c, 0.24)), (-h * 0.3, -24, c), (h * 0.31, -20, dk(c, 0.1)), (-h * 0.15, -58, lt(c, 0.16)), (h * 0.17, -54, c), (-h * 0.2, 84, dk(c, 0.12)), (h * 0.2, 88, dk(c, 0.3))))
        return G(shadow(x, y, h * 0.1) + trunk + sway(cx, cy, fr + C(cx - 8, cy + 14, 9, "#8a5a34") + C(cx + 12, cy + 16, 9, "#7a4a2c")))
    lean = rng.uniform(-0.05, 0.05) * h
    fork = y - h * (0.42 if kind not in ("olive", "acacia", "juniper") else 0.36)
    col = "#e6e0d2" if kind == "birch" else bark
    trunk = P(f"M{x - tw * 1.5} {y} Q{x - tw * 0.7} {y - h * 0.1} {x - tw * 0.6 + lean} {fork} L{x - h * 0.17 + lean} {y - h * 0.66} L{x - h * 0.13 + lean} {y - h * 0.68} L{x + lean} {fork - h * 0.06} L{x + h * 0.03 + lean} {y - h * 0.76} L{x + h * 0.06 + lean} {y - h * 0.74} L{x + tw * 0.5 + lean} {fork - h * 0.02} L{x + h * 0.17 + lean} {y - h * 0.62} L{x + h * 0.19 + lean} {y - h * 0.59} L{x + tw * 0.8 + lean} {fork + h * 0.07} Q{x + tw * 0.8} {y - h * 0.1} {x + tw * 1.6} {y}Z", col)
    trunk += P(f"M{x + tw * 0.2 + lean * 0.5} {fork + 10} L{x + tw * 0.78 + lean} {fork + h * 0.08} Q{x + tw * 0.75} {y - h * 0.1} {x + tw * 1.5} {y - 2} H{x + tw * 0.3}Z", "#1c1430", f'{N} opacity=".22"')
    trunk += "".join(S(f"M{x - tw * 0.4 + rng.uniform(-3, tw * 0.5):.0f} {y - h * k:.0f} " + (f"h{tw * 0.5:.0f}" if kind == "birch" else f"q4 {-h * 0.03:.0f} 0 {-h * 0.06:.0f}"), dk(bark, 0.35) if kind != "birch" else "#3a3038", 3.5) for k in (0.08, 0.15, 0.23, 0.31))
    if kind == "bare":
        tw2 = "".join(S(f"M{x + a * h + lean:.0f} {y - b * h:.0f} q{d * h * 0.05:.0f} {-h * 0.08:.0f} {d * h * 0.13:.0f} {-h * 0.13:.0f} m{-d * h * 0.06:.0f} {h * 0.06:.0f} q{-d * h * 0.01:.0f} {-h * 0.07:.0f} {d * h * 0.02:.0f} {-h * 0.12:.0f}", dk(bark, 0.05), w) for a, b, d, w in ((-0.15, 0.66, -1, 9), (0.04, 0.74, 1, 8), (0.18, 0.6, 1, 9), (-0.02, 0.6, -1, 7), (0.04, 0.74, -1, 6), (-0.14, 0.66, 1, 6), (0.17, 0.6, 0.4, 6)))
        return G(shadow(x, y, h * 0.16) + sway(x, y, trunk + tw2))
    if kind == "banyan":  # a broad roof of leaves on many trunks and hanging roots
        roots = "".join(S(f"M{x + d * h:.0f} {y - h * 0.62} q{rng.randint(-10, 10)} {h * 0.2:.0f} {rng.randint(-8, 8)} {h * rng.uniform(0.3, 0.6):.0f}", rng.choice((bark, dk(bark, 0.2), lt(bark, 0.1))), rng.choice((5, 7, 12, 4))) for d in (-0.62, -0.5, -0.41, -0.3, -0.22, 0.24, 0.33, 0.42, 0.53, 0.64))
        crown = "".join(foliage(x + d * h, y - h * b, h * r, c, rng, 10, 0.72) for d, b, r in ((-0.56, 0.68, 0.24), (0.58, 0.67, 0.25), (-0.28, 0.8, 0.28), (0.3, 0.8, 0.28), (0, 0.88, 0.3)))
        thick = at(x, y, f'<g transform="scale(1.9 1)">{P(f"M-{tw * 1.4} 0 Q-{tw * 0.7} -{h * 0.16} -{tw * 0.7} -{h * 0.5} L-{h * 0.2} -{h * 0.72} L-{h * 0.16} -{h * 0.76} L0 -{h * 0.56} L{h * 0.17} -{h * 0.76} L{h * 0.2} -{h * 0.72} L{tw * 0.8} -{h * 0.46} Q{tw * 0.7} -{h * 0.16} {tw * 1.5} 0Z", bark)}</g>' + "".join(S(f"M{a} -8 q{-a * 0.3:.0f} -{h * 0.2:.0f} {-a * 0.2:.0f} -{h * 0.46:.0f}", dk(bark, 0.3), 5) for a in (-34, -16, 4, 24, 40)))
        return G(shadow(x, y, h * 0.6, 0.26) + roots + thick + sway(x, y, crown))
    R_ = {"round": 0.3, "maple": 0.33, "olive": 0.3, "blossom": 0.3, "birch": 0.22, "juniper": 0.26, "acacia": 0.3}[kind]
    c = {"olive": mix(c, "#9aa98a", 0.5), "juniper": mix(c, "#54705c", 0.4)}.get(kind, c)
    spots = {"acacia": ((-0.24, 0.72, 0.2), (0.24, 0.7, 0.22), (0, 0.8, 0.24)), "birch": ((0, 0.84, 0.2), (-0.1, 0.64, 0.17), (0.12, 0.6, 0.17))}.get(kind, ((-0.19, 0.66, R_ * 0.72), (0.2, 0.64, R_ * 0.74), (0.02, 0.8, R_)))
    crown = "".join(foliage(x + a * h + lean, y - b * h, r * h, c, rng, 10, 0.5 if kind == "acacia" else 0.94) for a, b, r in spots)
    if kind == "blossom":
        crown += "".join(C(x + lean + rng.uniform(-0.38, 0.38) * h, y - h * rng.uniform(0.52, 1.0), rng.randint(4, 8), rng.choice(("#fff4f0", "#ffd0da", "#ffe9a8")), N) for _ in range(46))
    return G(shadow(x, y, h * 0.3) + trunk + sway(x, y, crown))


def bush(x, w=150, c="#6a9455", y=FRONT, seed=1, flowers=None) -> str:
    rng = random.Random(seed)
    o = shadow(x, y, w * 0.55) + foliage(x, y - w * 0.22, w * 0.5, c, rng, 9, 0.6) + P(f"M{x - w * 0.46} {y} Q{x} {y - 16} {x + w * 0.46} {y}Z", dk(c, 0.3), N)
    return G(o + ("".join(C(x + rng.uniform(-0.42, 0.42) * w, y - w * rng.uniform(0.08, 0.44), rng.randint(5, 8), flowers, 'stroke-width="1.5"') for _ in range(12)) if flowers else ""))


def rocks(x, w=180, c="#9a8f84", y=FRONT, seed=1) -> str:
    rng, o = random.Random(seed), shadow(x, y, w * 0.6)
    for k, (dx, s) in enumerate(((0.12, 1), (-0.3, 0.66), (0.42, 0.5))):
        a, r = x + dx * w, w * 0.34 * s
        j = [rng.uniform(0.88, 1.12) for _ in range(6)]
        pts = [(-1, 0), (-0.86 * j[0], -0.62 * j[1]), (-0.3 * j[2], -1.12 * j[3]), (0.42 * j[4], -1.0), (0.95 * j[5], -0.5), (1.08, 0)]
        q = [(a + u * r, y + v * r * 0.9) for u, v in pts]
        f = lambda i: f"{q[i][0]:.0f} {q[i][1]:.0f}"
        o += P(f"M{f(0)} L{f(1)} L{f(2)} L{f(3)} L{f(4)} L{f(5)}Z", c if k else lt(c, 0.06)) + P(f"M{f(1)} L{f(2)} L{f(3)} L{a - r * 0.1:.0f} {y - r * 0.6:.0f}Z", lt(c, 0.3), N) + P(f"M{f(3)} L{f(4)} L{f(5)} L{a + r * 0.3:.0f} {y - 2:.0f} L{a - r * 0.1:.0f} {y - r * 0.6:.0f}Z", dk(c, 0.2), N)
    return G(o)


def flowers(x0, x1, n=24, y0=800, y1=860, cols=("#e85d6a", "#f4c542", "#ffffff", "#b06ad0"), seed=1) -> str:
    rng, o = random.Random(seed), ""
    for _ in range(n):
        x, y, s, f = rng.uniform(x0, x1), rng.uniform(y0, y1), rng.uniform(0.8, 1.4), rng.choice(cols)
        o += S(f"M{x:.0f} {y:.0f} q{3 * s:.0f} {-12 * s:.0f} 0 {-24 * s:.0f} M{x:.0f} {y - 8 * s:.0f} l{9 * s:.0f} {-7 * s:.0f}", "#4f7a45", 3) + "".join(C(x + 5 * s * math.cos(a), y - 26 * s + 5 * s * math.sin(a), 4 * s, f, N) for a in (0, 1.57, 3.14, 4.71)) + C(x, y - 26 * s, 3 * s, "#ffd84a", N)
    return o


def plant(x, h=150, c="#4f8a4e", pot="#b5683c", y=FRONT, kind="leafy", seed=1) -> str:
    rng, b = random.Random(seed), y - h * 0.3
    n = 9
    leaves = "".join(P(f"M{x} {b} Q{x + d * 0.4:.0f} {b - hh * 0.7:.0f} {x + d:.0f} {b - hh:.0f} Q{x + d * 0.8:.0f} {b - hh * 0.4:.0f} {x + 5} {b}Z", rng.choice((c, dk(c, 0.18), lt(c, 0.16)))) for d, hh in [((k - n / 2 + 0.5) * h * (0.11 if kind == "leafy" else 0.04), h * (0.8 - 0.05 * abs(k - n / 2 + 0.5) * (1.6 if kind == "leafy" else 0.4))) for k in (0, 8, 1, 7, 2, 6, 3, 5, 4)])
    return G(shadow(x, y, h * 0.26) + sway(x, b, leaves) + P(f"M{x - h * 0.2} {b - 4} H{x + h * 0.2} L{x + h * 0.15} {y} H{x - h * 0.15}Z", pot) + P(f"M{x + h * 0.06} {b - 4} H{x + h * 0.2} L{x + h * 0.15} {y} H{x + h * 0.04}Z", "#1c1430", f'{N} opacity=".2"') + R(x - h * 0.23, b - 12, h * 0.46, 14, lt(pot, 0.12)))


def water(y0=640, y1=800, c="#4f93a8", seed=1) -> str:
    """A river, lake or sea in the middle distance, glittering."""
    rng = random.Random(seed)
    o = R(-10, y0, W + 20, y1 - y0, c, N) + R(-10, y0, W + 20, 9, lt(c, 0.5), N) + R(-10, y0 + (y1 - y0) * 0.6, W + 20, (y1 - y0) * 0.4, dk(c, 0.12), N)
    for k in range(46):
        x, y = rng.randint(0, W), rng.uniform(y0 + 10, y1 - 6)
        w = 20 + 60 * (y - y0) / (y1 - y0)
        b = S(f"M{x} {y:.0f} q{w / 2:.0f} -6 {w:.0f} 0", rng.choice((lt(c, 0.55), lt(c, 0.3), dk(c, 0.2))), 2 + 2.5 * (y - y0) / (y1 - y0))
        o += f'<g class="ripple">{b}</g>' if k % 8 == 0 else b
    return o


# ---------------------------------------------------------------- things outdoors
def fence(x0, x1, kind="picket", c="#f4efe2", y=FRONT, h=84) -> str:
    o, w = "", {"picket": 26, "rail": 130, "iron": 22, "wire": 120}[kind]
    n = int((x1 - x0) // w)
    if kind == "wire":
        for i in range(n + 1):
            x = x0 + i * w
            o += R(x - 5, y - h, 10, h, c) + S(f"M{x} {y - h} l16 -20", c, 6)
        o += "".join(S(f"M{x0} {y - h * k} H{x1}", c, 2.5) + "".join(S(f"M{x} {y - h * k - 5} l8 10 m0 -10 l-8 10", c, 2) for x in range(int(x0) + 20, int(x1), 44)) for k in (0.25, 0.5, 0.75, 1.0))
        return G(o)
    o += "".join(R(x0, y - h * k, x1 - x0, 9 if kind != "iron" else 6, dk(c, 0.1)) for k in ((0.72, 0.3) if kind != "rail" else (0.9, 0.56, 0.24)))
    for i in range(n + 1):
        x = x0 + i * w
        o += P(f"M{x - 7} {y} V{y - h + 9} L{x} {y - h - 3} L{x + 7} {y - h + 9} V{y}Z", c) + R(x + 2, y - h + 10, 5, h - 12, dk(c, 0.14), N) if kind == "picket" else \
            R(x - 8, y - h, 16, h + 6, dk(c, 0.16)) if kind == "rail" else S(f"M{x} {y} V{y - h}", c, 5) + P(f"M{x - 5} {y - h} L{x} {y - h - 16} L{x + 5} {y - h}Z", c, N)
    return G(shadow((x0 + x1) / 2, y, (x1 - x0) / 2, 0.12) + o)


def post(x, h=330, kind="lamp", c="#3f4650", y=FRONT, flip=False) -> str:
    """A street lamp (lamp, modern), power pole (power), flag (flag:c as the colours) or signpost."""
    d = -1 if flip else 1
    if kind == "modern":
        o = R(x - 5, y - h, 10, h, c) + S(f"M{x} {y - h} q{d * 10} -34 {d * 70} -34", c, 9) + P(f"M{x + d * 50} {y - h - 42} h{d * 56} l{d * 8} 14 h{-d * 70}Z", c) + E(x + d * 80, y - h - 24, 26, 6, "#fff0b8")
        return P(f"M{x + d * 56} {y - h - 22} h{d * 50} L{x + d * 210} {y} H{x - d * 60}Z", "#ffe9a8", f'{N} opacity=".1"') + G(shadow(x, y, 26) + o)
    if kind == "power":
        return G(shadow(x, y, 26) + R(x - 8, y - h, 16, h, "#7a5f48") + "".join(R(x - w, y - h + a, 2 * w, 11, "#6a5040") + "".join(R(x + b - 4, y - h + a - 14, 8, 14, "#b9c4c6", 'stroke-width="2"') for b in (-w + 10, w - 10)) for a, w in ((20, 74), (66, 54))))
    return C(x, y - h - 18, 64, "#ffe9a8", f'{N} opacity=".26"') + G(shadow(x, y, 28) + P(f"M{x - 18} {y} L{x - 9} {y - 40} H{x + 9} L{x + 18} {y}Z", c) + R(x - 5, y - h, 10, h - 30, c) + R(x - 24, y - h + 24, 48, 7, c) + P(f"M{x - 17} {y - h} L{x - 24} {y - h - 42} H{x + 24} L{x + 17} {y - h}Z", "#ffe9a8") + P(f"M{x - 30} {y - h - 42} L{x} {y - h - 66} L{x + 30} {y - h - 42}Z", c) + C(x, y - h - 68, 5, c))


def wires(x0, x1, y, n=3, c="#3a3440", sag=40) -> str:
    return "".join(S(f"M{x0} {y + 12 * k} Q{(x0 + x1) / 2} {y + sag + 12 * k} {x1} {y + 12 * k}", c, 2.5) for k in range(n))


def flag(x, h=380, cols=("#b5483a", "#f4efe2", "#33548a"), y=FRONT, dirn="h") -> str:
    t = y - h
    bands = "".join(P(f"M{x + 5} {t + 10 + k * 28} q36 -14 72 0 t72 0 v28 q-36 14 -72 0 t-72 0Z", f) for k, f in enumerate(cols))
    return G(shadow(x, y, 22) + R(x - 4, t, 8, h, "#c9c4b8") + C(x, t - 4, 8, "#e0b95a") + sway(x, t + 40, bands))


def sign(x, y, text, w=200, h=56, c="#b5483a", ink="#fff6dc", legs=True, size=32) -> str:
    """A signboard, its middle at (x, y); legs: stands on the ground."""
    return G(("".join(R(x + d * w * 0.36 - 5, y, 10, FRONT - y, "#6a5040") for d in (-1, 1)) if legs else "") + R(x - w / 2, y - h / 2, w, h, c, 'rx="8"') + R(x - w / 2 + 6, y - h / 2 + 6, w - 12, h - 12, "none", f'stroke="{ink}" stroke-width="2.5" rx="5"') + label(x, y + size * 0.36, text, size, ink))


def vehicle(x, kind="car", c="#b5483a", y=FRONT + 8, s=1.0, flip=False) -> str:
    """car, wagon (a 90s family car), pickup, bus, van, tractor, fueltruck. Faces right."""
    wheel = lambda a, r=27: C(a, -r, r, "#2b2a33") + C(a, -r, r * 0.55, "#b9bcc2") + C(a, -r, r * 0.18, "#5a5e68", N)
    g_ = "#bfe0ea"
    if kind == "bus":
        b = R(-260, -190, 520, 160, c, 'rx="20"') + R(-260, -76, 520, 16, lt(c, 0.5), N) + "".join(R(-236 + 62 * i, -168, 50, 60, g_, 'rx="6"') for i in range(7)) + R(202, -168, 50, 104, g_, 'rx="6"') + R(-260, -46, 520, 18, dk(c, 0.3), N) + wheel(-160, 32) + wheel(170, 32) + R(-200, -204, 300, 14, dk(c, 0.1))
    elif kind == "tractor":
        b = R(-20, -120, 120, 54, c, 'rx="8"') + P("M-96 -78 Q-94 -116 -40 -112 L-20 -66 H-96Z", c) + R(-84, -190, 96, 12, dk(c, 0.2)) + S("M-78 -180 V-110 M4 -180 V-120", "#3a3440", 7) + R(62, -166, 9, 48, "#3a3440") + R(90, -110, 12, 36, "#e8d48a") + wheel(-50, 52) + wheel(78, 30)
    elif kind in ("pickup", "fueltruck"):
        b = P("M-190 -42 V-92 H10 V-42Z", c) if kind == "pickup" else R(-200, -160, 214, 108, "#d8dde0", 'rx="46"') + R(-200, -112, 214, 16, "#b5483a", N) + S("M-130 -158 V-54 M-60 -158 V-54", "#8a9298", 4) + R(-204, -54, 226, 16, "#3a3f48")
        b += P("M10 -42 V-146 Q12 -158 26 -158 H84 Q98 -158 106 -144 L128 -98 H166 Q182 -96 184 -80 V-42Z", c) + P("M26 -144 H82 L104 -98 H26Z", g_) + S("M30 -90 h16", dk(c, 0.4), 5) + R(172, -82, 14, 16, "#ffe9a8") + R(-196, -44, 388, 13, "#4a4e58") + wheel(-128, 30) + wheel(122, 30)
    else:
        long_ = kind in ("wagon", "van")
        b = P("M-178 -38 V-84 Q-176 -98 -158 -100 L-118 -104 L-84 -150 Q-78 -156 -66 -156 H" + ("112 Q128 -156 134 -142 L150 -102" if long_ else "40 Q54 -156 64 -146 L104 -102") + " L164 -94 Q180 -90 182 -74 V-38Z", c) if not long_ else \
            P("M-182 -38 V-140 Q-180 -156 -164 -156 H40 Q54 -156 64 -146 L104 -102 L164 -94 Q180 -90 182 -74 V-38Z", c)
        b += (P("M-168 -144 H-104 V-104 H-168Z", g_) + P("M-92 -144 H-30 V-104 H-92Z", g_) if long_ else P("M-74 -144 H-26 V-104 H-104Z", g_)) + P("M-16 -144 H38 L78 -104 H-16Z", g_) + S("M-22 -100 V-44 M-100 -100 V-44", dk(c, 0.34), 3) + S("M-10 -88 h16 M-88 -88 h16", dk(c, 0.45), 5) + P("M-182 -62 H182 V-38 H-182Z", dk(c, 0.2), N) + R(168, -84, 14, 16, "#ffe9a8") + R(-184, -84, 10, 18, "#d8342c") + R(-186, -46, 372, 11, "#6a6e78") + wheel(-108) + wheel(112)
    return at(x, y, G(shadow(0, 0, 210 if kind != "bus" else 290, 0.28) + b), s, flip)


def boat(x, w=300, c="#7a4f30", y=FOOT, sail=None, flip=False) -> str:
    k = w / 300
    b = (sway(10, -60, R(6, -250, 9, 200, "#6a4a30") + P("M20 -240 Q120 -170 130 -90 H20Z", sail) + P("M20 -240 Q60 -170 62 -90 H20Z", lt(sail, 0.3), N)) if sail else "") + P("M-150 -66 Q-120 -10 -80 0 H90 Q130 -12 156 -80 Q60 -50 -150 -66Z", c) + P("M-128 -38 Q0 -20 138 -46 M-108 -18 Q0 -6 118 -24", "none", f'stroke="{dk(c, 0.36)}" stroke-width="3"') + P("M-150 -66 Q60 -50 156 -80 L150 -66 Q60 -36 -142 -52Z", lt(c, 0.25)) + R(-70, -62, 60, 9, lt(c, 0.1)) + R(30, -62, 56, 9, lt(c, 0.1))
    return sway(x, y, at(x, y, G(b), k, flip), "bob")


def tent(x, w=240, h=170, c="#e0c48a", y=FRONT) -> str:
    return G(shadow(x, y, w * 0.56) + P(f"M{x - w / 2} {y} Q{x - w * 0.2} {y - h * 0.5} {x} {y - h} Q{x + w * 0.2} {y - h * 0.5} {x + w / 2} {y}Z", c) + P(f"M{x} {y - h} Q{x + w * 0.2} {y - h * 0.5} {x + w / 2} {y} H{x + w * 0.16}Z", dk(c, 0.16), N) + P(f"M{x - w * 0.1} {y} Q{x - w * 0.03} {y - h * 0.4} {x} {y - h * 0.62} Q{x + w * 0.04} {y - h * 0.4} {x + w * 0.12} {y}Z", "#3a2a34") + S(f"M{x} {y - h} v-16", "#6a5040", 6) + S(f"M{x - w * 0.36} {y - h * 0.2} L{x - w * 0.66} {y + 4} M{x + w * 0.36} {y - h * 0.2} L{x + w * 0.66} {y + 4}", "#6a5a48", 2.5))


def stall(x, w=260, c="#b5483a", goods="fruit", y=FRONT, seed=1) -> str:
    """A market stall: striped awning on posts, a counter piled with goods (fruit, cloth, pots, bread)."""
    rng, o = random.Random(seed), shadow(x, y, w * 0.58)
    o += "".join(R(x + d * w * 0.46 - 6, y - 230, 12, 230, "#7a5232") for d in (-1, 1)) + block(x - w / 2, y - 86, w, 86, "#9a6f42") + "".join(S(f"M{x - w / 2 + 34 * i} {y - 84} V{y}", "#6a4a2c", 3) for i in range(1, int(w // 34)))
    n = int(w // 26)
    for i in range(n):
        a = x - w / 2 + 14 + 26 * i
        o += (C(a, y - 98, 13, rng.choice(("#d9822b", "#b5483a", "#e0b23c", "#7a9a4a")), 'stroke-width="2"') + C(a + 12, y - 116, 12, rng.choice(("#d9822b", "#e0b23c", "#b5483a")), 'stroke-width="2"')) if goods == "fruit" else \
            R(a - 12, y - 86 - (h := rng.randint(16, 52)), 24, h, rng.choice(("#b5483a", "#3f6f86", "#e0b23c", "#6b4a7a", "#4f7a5a")), 'stroke-width="2"') if goods == "cloth" else \
            E(a, y - 96, 16, 11, "#d9a45a", 'stroke-width="2"') + S(f"M{a - 6} {y - 102} l4 8 M{a + 2} {y - 103} l4 8", "#a5703a", 2.5) if goods == "bread" else \
            P(f"M{a - 8} {y - 122} h16 l5 12 q4 18 -6 24 h-14 q-10 -6 -6 -24Z", rng.choice(("#b5683c", "#8a5a3a", "#c98a5a")), 'stroke-width="2"')
    k = w * 1.16 / 8
    o += sway(x, y - 236, "".join(P(f"M{x - w * 0.5 + i * w / 8:.0f} {y - 262} h{w / 8:.0f} L{x - w * 0.58 + (i + 1) * k:.0f} {y - 206} q{-k / 2:.0f} 18 {-k:.0f} 0Z", c if i % 2 else "#f4ead2") for i in range(8)))
    return G(o)


def well(x, y=FRONT, c="#a89a86", roof="#7a4a34") -> str:
    return G(shadow(x, y, 96) + "".join(R(x + d, y - 190, 12, 120, "#6a4a30") for d in (-74, 62)) + P(f"M{x - 104} {y - 180} L{x} {y - 244} L{x + 104} {y - 180}Z", roof) + R(x - 66, y - 158, 132, 9, "#8a6a48") + S(f"M{x} {y - 150} V{y - 88}", "#c9b48a", 4) + P(f"M{x - 16} {y - 104} h32 l-5 30 h-22Z", "#7a5a3a") + P(f"M{x - 84} {y - 78} H{x + 84} V{y - 8} Q{x} {y + 10} {x - 84} {y - 8}Z", c) + E(x, y - 78, 84, 15, dk(c, 0.5)) + "".join(S(f"M{x - 82} {y - 78 + k} q82 12 164 0", dk(c, 0.28), 3) for k in (26, 48)) + "".join(S(f"M{x + a} {y - 70 + b} v22", dk(c, 0.28), 3) for a, b in ((-50, 0), (-10, 4), (34, 2), (-30, 26), (14, 28), (56, 22))))


def light(x0, w0, x1, w1, y0=-10, y1=860, c="#fff0bf", o=0.18) -> str:
    """A shaft of light from a window or a hole, (x0, width w0) at y0 to (x1, w1) at y1."""
    return P(f"M{x0} {y0} h{w0} L{x1 + w1} {y1} H{x1}Z", c, f'{N} opacity="{o}"') + P(f"M{x0 + w0 * 0.3} {y0} h{w0 * 0.3} L{x1 + w1 * 0.62} {y1} H{x1 + w1 * 0.28}Z", c, f'{N} opacity="{o * 0.7:.2f}"')
