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
          "samurai", "nun", "nasruddin", "farmer", "dancer", "widow"}
SIZES = {"child": 0.62, "master": 1.06, "jesus": 1.06}
SKY_OBJECTS = {"star", "moon", "cloud", "dove", "birds", "eagle"}  # never framed by the camera
FLICKER = {"lamp", "candle", "fire"}
MOODS = [("worried", r"\b(afraid|fear|feared|wept|weep|cried|grief|sorrow|alone|storm|trembl|doubt|lost|died|death|dying)"),
         ("shocked", r"\b(suddenly|amazed|astonish|terrified|shock|miracle|could not believe)"),
         ("angry", r"\b(angry|anger|rage|furious|shouted|hate)"),
         ("calm", r"\b(peace|silence|silent|still|meditat|breath|calm|rest)")]
POSES = {
    "rest": {"arm_left": 0, "forearm_left": 0, "arm_right": 0, "forearm_right": 0, "head": 0},
    "raise": {"arm_left": 150, "forearm_left": 0, "arm_right": -150, "forearm_right": 0, "head": -3},
    "reach": {"arm_left": 0, "forearm_left": 0, "arm_right": -80, "forearm_right": -10, "head": -4},
    "bless": {"arm_left": 0, "forearm_left": 0, "arm_right": -130, "forearm_right": 30, "head": 4},
    "pray": {"arm_left": -25, "forearm_left": -60, "arm_right": 25, "forearm_right": 60, "head": 5},
}
LEGS_STAND = {"leg_left": 0, "leg_right": 0}
LEGS_SIT = {"leg_left": 80, "leg_right": -80}
LEGS_KNEEL = {"leg_left": 55, "leg_right": -55}


def F(t: float) -> int:
    return max(0, round(t * FPS))


def mood(say: str) -> str:
    for name, pattern in MOODS:
        if re.search(pattern, say, re.I):
            return name
    return "neutral"


def act_beats(c: dict, kind: str, t0: float, t1: float, x: float, y: float, s: float, to_world) -> tuple[list, dict]:
    """Paper acts -> engine beats. Returns (beats, overrides) where overrides may set enter/exit/scale/idle.
    to_world(x, y) maps a paper-frame point (an act's to/toy) into world units."""
    beats, extra = [], {}
    for a in c.get("acts", []):
        do, at = a["do"], t0 + a.get("at", 0)
        dur = a.get("dur", 1.5 if do == "run" else 3.0)
        f = F(at)
        if do in ("walk", "run", "climb", "fly", "drift", "glide", "roll"):
            tx, ty = to_world(a.get("to"), a.get("toy"))
            tx, ty = x if tx is None else tx, y if ty is None else ty
            tr = {"x": tx, "y": ty}
            if do == "roll":
                tr["rotation"] = -math.degrees((tx - x) / (60 * s))
            beats.append({"frame": f, "ease": F(dur), "transform": tr})
            if do in ("walk", "run", "climb") and kind in PEOPLE:
                k = 0
                for g in range(f, F(at + dur), 8):  # waddle: legs and arms swing every 8 frames
                    sw = 18 if k % 2 else -18
                    beats.append({"frame": g, "pose": {"leg_left": sw, "leg_right": -sw, "arm_left": -sw / 2, "arm_right": -sw / 2}})
                    k += 1
                beats.append({"frame": F(at + dur), "pose": {**LEGS_STAND, "arm_left": 0, "arm_right": 0}})
            x, y = tx, ty
        elif do in ("raise", "reach", "bless"):
            beats.append({"frame": f, "pose": POSES[do]})
        elif do in ("lower", "stand"):
            beats.append({"frame": f, "pose": {**POSES["rest"], **(LEGS_STAND if do == "stand" else {})},
                          **({"transform": {"y": y, "rotation": 0}} if do == "stand" else {})})
        elif do in ("kneel", "bow"):
            sink = (18 if do == "kneel" else 6) * s
            beats.append({"frame": f, "pose": {**POSES["pray"], **(LEGS_KNEEL if do == "kneel" else {})}, "transform": {"y": y + sink}})
        elif do == "sit":
            beats.append({"frame": f, "pose": {**LEGS_SIT, "arm_left": 15, "forearm_left": -50, "arm_right": -15, "forearm_right": 50},
                          "transform": {"y": y + 26 * s}})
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


def build_cast(beat: dict, t0: float, t1: float, start_f: int, end_f: int, say: str, sid: str, fr: dict):
    cast, characters, props, focus = beat.get("cast", []), [], [], []
    K = fr["K"]
    wx = lambda v: None if v is None else 960 + (v - fr["W"] / 2) * K
    wy = lambda v: None if v is None else GF + (v - fr["GF"]) * K
    placed = {}  # index -> (x, y, s, z) in absolute stage units, for nested ("in") children
    order = sorted(range(len(cast)), key=lambda j: "in" in cast[j])  # parents before children
    expr = mood(say)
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
            focus.append(x)
            continue
        if kind in PEOPLE:
            s *= SIZES.get(kind, 1.0)
        beats, extra = act_beats(c, kind, t0, t1, x, y, s, to_world)
        item = {"id": f"{sid}-c{j}-{kind}", "asset": kind, "flip": bool(c.get("flip")), "z": z}
        if "enter_frame" in extra:
            item["enter_frame"] = min(max(extra["enter_frame"], start_f), end_f)
            item["animation"] = "fade"
        if "exit_frame" in extra:
            item["exit_frame"] = min(max(extra["exit_frame"], start_f), end_f)
        beats = [b for b in beats if start_f <= b["frame"] <= end_f]
        scale0 = extra.get("scale0", s)
        if kind in PEOPLE:
            if expr != "neutral":
                beats.insert(0, {"frame": start_f, "expression": expr})
            item.update(rig={"transform": {"x": x, "y": y, "scale": scale0}}, beats=beats)
            if "enter_frame" not in item:
                item["animation"] = "none"
            characters.append(item)
        else:
            item.update(transform={"x": x, "y": y, "scale": scale0}, beats=beats,
                        animation=item.get("animation", "none"), idle=extra.get("idle", "flicker" if kind in FLICKER else None))
            props.append(item)
        if kind not in SKY_OBJECTS:
            focus += [x] + [b["transform"]["x"] for b in beats if "x" in b.get("transform", {})]
    return characters, props, focus


def camera(focus: list[float], i: int, fr: dict) -> tuple[dict, dict]:
    W, H, base = fr["W"], fr["H"], 1 / fr["K"]  # shorts: zoom 1/K shows exactly the paper frame's 1080 width
    if focus:
        lo, hi = min(focus), max(focus)
        z = base if fr["K"] < 1 else max(1.0, min(1.45, 1920 / (hi - lo + 560)))
        cx = (lo + hi) / 2 - 960
    else:
        z, cx = base, 0.0
    z0, z1 = (z, z * 1.07) if i % 2 == 0 else (z * 1.07, z)  # alternate slow push-in / pull-out

    def clamp(zz: float) -> dict:
        # keep the 2400x1080 backdrop covering the frame (margin absorbs rounding)
        mx, my = max(0.0, 1200 - W / (2 * zz) - 0.5), max(0.0, 540 - H / (2 * zz) - 0.5)
        return {"x": round(max(-mx, min(mx, cx)), 1), "y": round(max(-my, min(my, 150)), 1), "zoom": round(zz, 3),
                "easing": "easeInOutCubic"}
    return clamp(z0), clamp(z1)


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
                    "exit_frame": exit_, "style": "cc", "animation": "none"})
    return out


def build(video: str) -> dict:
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
    scenes = []
    for i, ((ci, bi, beat), t) in enumerate(zip(flat, spoken)):
        s0 = starts[i]
        s1 = starts[i + 1] if i + 1 < len(flat) else timing["duration"]
        sf, ef = F(s0), F(s1)
        sid = f"c{ci + 1:02d}b{bi + 1:02d}"
        chars, props, focus = build_cast(beat, t["start"], s1, sf, ef, beat["say"], sid, fr)
        cam0, cam1 = camera(focus, i, fr)
        heard = [w for w in words if t["start"] - 0.3 <= w["start"] < t["end"] + 0.3]
        texts = captions(align(beat["say"], heard, t["start"], t["end"]), s0, s1, fr)
        if bi == 0:
            ch = src["chapters"][ci]
            title, sub = (src["title"], ch["title"] if ch["title"] != src["title"] else ch.get("ref", "")) if ci == 0 \
                else (ch["title"], ch.get("ref", ""))
            card_end = min(F(t["start"] + 0.8), ef)
            texts.insert(0, {"text": title, "x": fr["W"] / 2, "y": fr["title_y"], "enter_frame": sf, "exit_frame": card_end, "style": "title", "animation": "slam" if sf else "none"})
            if sub:
                texts.insert(1, {"text": sub, "x": fr["W"] / 2, "y": fr["title_y"] + 100, "enter_frame": sf, "exit_frame": card_end, "style": "subtitle", "animation": "fade" if sf else "none"})
        scenes.append({"id": sid, "start_frame": sf, "end_frame": ef, "background": beat["land"], "sky": beat.get("sky"),
                       "fx": beat.get("fx", []), "camera": cam0, "camera_end": cam1, "characters": chars,
                       "props": props, "text": texts})
    return {"title": src["title"], "fps": FPS, "width": fr["W"], "height": fr["H"], "lipsync": None, "scenes": scenes}


def main() -> int:
    if len(sys.argv) != 2 or not re.fullmatch(r"[a-z0-9-]+", sys.argv[1]):
        print("usage: python engine/adapt.py <video_id>", file=sys.stderr)
        return 2
    manifest = build(sys.argv[1])
    unknown = sorted({c["asset"] for s in manifest["scenes"] for c in s["characters"] if not (ROOT / f"assets/characters/{c['asset']}.svg").exists()}
                     | {p["asset"] for s in manifest["scenes"] for p in s["props"] if not (ROOT / f"assets/props/{p['asset']}.svg").exists()}
                     | {s["background"] for s in manifest["scenes"] if not (ROOT / f"assets/backgrounds/{s['background']}").is_dir()})
    if unknown:
        print(f"art missing for: {', '.join(unknown)} (add them to assets/build_cutout.py)", file=sys.stderr)
        return 1
    out = ROOT / "videos" / sys.argv[1] / "manifest.json"
    out.write_text(json.dumps(manifest, indent=1) + "\n", encoding="utf-8")
    sc = manifest["scenes"]
    print(f"{out.relative_to(ROOT)}: {len(sc)} scenes, {sc[-1]['end_frame']} frames ({sc[-1]['end_frame'] / FPS / 60:.1f} min)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
