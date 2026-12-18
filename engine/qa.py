"""Animation QA on a built manifest: catches the mechanical failures a render would show, before paying for one.

python engine/qa.py <video_id>      prints a report; exit 1 if any ERROR

ERROR  breaks the video (empty frame, caption timing that cannot render)
WARN   reads as automated (figures sliding without walking, gestures in lockstep, the same camera move again and
       again, the subject out of frame, a long shot with nothing happening), or a line whose speaker, actors or
       props are off screen / cut at the head while it is heard
It checks the plan, not pixels: look at the contact sheet (workflow 2, preview) for composition and style.
"""
from __future__ import annotations

import json
import math
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FLYERS = {"angel"}  # move through the air on purpose: no legs needed


IDLE_S = 9  # seconds without a body move before a figure reads as frozen
SEEN = 0.34  # share of a line its speaker / actors must be in frame (head included): the rest of it may be on who hears it


def camera_at(s: dict, f: int) -> tuple[dict, str | None]:  # the scene camera at frame f (smoothstep: close to the stage easings)
    shots = s.get("shots") or [{k: s.get(k) for k in ("start_frame", "camera", "camera_end", "shot")} | ({"camera_frames": s["camera_frames"]} if "camera_frames" in s else {})]
    k = max([i for i, sh in enumerate(shots) if sh["start_frame"] <= f] or [0])
    sh, end = shots[k], shots[k + 1]["start_frame"] if k + 1 < len(shots) else s["end_frame"]
    a, b = sh.get("camera_frames") or [sh["start_frame"], end]
    t = min(1, max(0, (f - a) / max(1, b - a)))
    t = t * t * (3 - 2 * t)
    c0, c1 = sh["camera"], sh.get("camera_end") or sh["camera"]
    return {q: c0[q] + (c1[q] - c0[q]) * t for q in ("x", "y", "zoom")}, sh.get("shot")


def framed(it: dict, f: int, s: dict, W: int, H: int) -> str:  # in / out / headcut / gone
    if not (it.get("enter_frame") or s["start_frame"]) <= f < (it.get("exit_frame") or s["end_frame"]):
        return "gone"
    x, y, sc, rot = pose_at(it, f)  # where they are on their way, not where they are going
    cam, _ = camera_at(s, f)
    z = cam["zoom"]
    r, up = math.radians(rot), (138 if "rig" in it else 40) * sc  # the head, also when lying down
    sx = W / 2 + z * (x + up * math.sin(r) - 960 - cam["x"])
    hy = H / 2 + z * (y - up * math.cos(r) - 540 - cam["y"])
    half = z * 46 * sc
    return "out" if not -half < sx < W + half else "headcut" if hy - half < -10 else "in"


def composition(m: dict) -> dict:
    """How the shots are framed, sampled at each shot's middle: the share with someone sliced by the frame's edge, the
    share (establishing shots aside) whose biggest whole figure is under 40% of the frame, and shots showing nobody and
    nothing. Lists the worst by scene and frame."""
    W, H = m["width"], m["height"]
    out = {"shots": 0, "sliced": [], "small": [], "empty": []}
    for s in m["scenes"]:
        shots = s.get("shots") or [s]
        for k, sh in enumerate(shots):
            if sh.get("shot") == "cutaway":
                continue
            b = shots[k + 1]["start_frame"] if k + 1 < len(shots) else s["end_frame"]
            f = (sh["start_frame"] + b) // 2
            cam, kind = camera_at(s, f)
            z, big, seen, cut = cam["zoom"], 0.0, 0, None
            for it in s["characters"] + s["props"]:
                if not (it.get("enter_frame") or s["start_frame"]) <= f < (it.get("exit_frame") or s["end_frame"]):
                    continue
                x, y, sc, r = pose_at(it, f)
                sx = W / 2 + z * (x - 960 - cam["x"])
                if "rig" not in it:
                    seen += 0 <= sx <= W and -0.2 * H < H / 2 + z * (y - 540 - cam["y"]) < 1.5 * H
                    continue
                half = 54 * sc * z if abs(r) < 45 else 100 * sc * z
                v = max(0.0, min(sx + half, W) - max(sx - half, 0)) / (2 * half)
                seen += v > 0.3
                walks = any(b.get("gait") and b["frame"] <= f < b["frame"] + (b.get("ease") or 8) for b in it["beats"])  # (across the edge: coming on, or leaving)
                if 0.12 < v < 0.85 and not walks and not (it["asset"].startswith("crowd") and kind != "full"):
                    cut = it["id"]
                elif v >= 0.85:
                    big = max(big, 212 * sc * z / H * (0.5 if abs(r) > 45 else 1))
            out["shots"] += 1
            if cut:
                out["sliced"].append((s["id"], f, kind, cut))
            if not seen:
                out["empty"].append((s["id"], f, kind, None))
            elif kind not in ("establishing", "insert", "pan", "drift-in") and s["characters"] and big < 0.4:
                out["small"].append((s["id"], f, kind, round(big, 2)))
    return out


def pose_at(it: dict, f: int) -> tuple[float, float, float, float]:
    """x, y, scale and rotation of a figure or a thing at frame f, part way through any move."""
    tr = (it["rig"] if "rig" in it else it)["transform"]
    v = {"x": tr["x"], "y": tr["y"], "scale": tr.get("scale", 1), "rotation": tr.get("rotation", 0)}
    for b in sorted((b for b in it.get("beats", []) if b.get("transform")), key=lambda b: b["frame"]):
        if b["frame"] > f:
            break
        t = min(1.0, (f - b["frame"]) / (b.get("ease") or 8))
        for q, x in b["transform"].items():
            if q in v:
                v[q] += (x - v[q]) * t
    return v["x"], v["y"], v["scale"], v["rotation"]


def arms_at(c: dict, f: int) -> dict:
    """The arm joints of a figure at frame f, part way through any pose."""
    v = dict.fromkeys(("arm_left", "forearm_left", "arm_right", "forearm_right"), 0.0)
    for b in sorted((b for b in c.get("beats", []) if b.get("pose")), key=lambda b: b["frame"]):
        if b["frame"] > f:
            break
        t = min(1.0, (f - b["frame"]) / (b.get("ease") or 8))
        for j, x in b["pose"].items():
            if j in v:
                v[j] += (x - v[j]) * t
    return v


def trampled(m: dict) -> list[tuple[str, str, str, int]]:
    """(scene, who stands, on whom, frames): someone on their feet in the same place as someone lying down."""
    n: Counter = Counter()
    for s in m["scenes"]:
        people = [c for c in s["characters"] if not c["asset"].startswith("crowd")]
        for f in range(s["start_frame"], s["end_frame"], 10):
            at = [(c, *pose_at(c, f)) for c in people if (c.get("enter_frame") or s["start_frame"]) <= f < (c.get("exit_frame") or s["end_frame"])]
            for a, x, y, z, r in at:
                if abs(r) <= 60:
                    continue
                lo, hi = sorted((x + 30 * z * (1 if r > 0 else -1), x + 195 * z * math.sin(math.radians(r))))
                for b, x2, y2, _, r2 in at:
                    if b is not a and abs(r2) <= 45 and lo < x2 < hi and abs(y2 - y - 28 * z) < 30:  # (a body on the ground is drawn 28 above it; riders sit higher)
                        n[s["id"], b["id"].split("-", 1)[-1], a["id"].split("-", 1)[-1]] += 10
    return [(*k, v) for k, v in n.items()]


def unseen(m: dict) -> list[tuple[str, str, str]]:
    """Lines whose speaker, actors or props are off screen (or cut at the head) for most of the line. A reaction
    shot inside a speech may leave the speaker off screen: that is the point of it (and a cutaway, to another set)."""
    out = []
    for s in m["scenes"]:
        items = {c["id"]: c for c in s["characters"] + s["props"]}
        for ln in s.get("lines") or []:
            fs = range(ln["start_frame"], max(ln["start_frame"] + 1, ln["end_frame"]), 8)
            for i in ln["show"]:
                r = ["in" if camera_at(s, f)[1] in ("reaction", "cutaway", "insert") else framed(items[i], f, s, m["width"], m["height"]) for f in fs]
                r = [x for x in r if x != "gone"] or r  # arriving (or leaving) on a word mid-line: judged while it is there
                if sum(x == "in" for x in r) < SEEN * len(r):
                    out.append(("WARN", s["id"], f"{i} {max(set(r), key=r.count)} while '{ln['say']}'"))
    return out


def check(m: dict) -> list[tuple[str, str, str]]:
    out, fps, W = [], m["fps"], m["width"]
    moves = []
    for s in m["scenes"]:
        sid, dur = s["id"], (s["end_frame"] - s["start_frame"]) / fps
        people = [c for c in s["characters"] if not c["asset"].startswith("crowd")]
        if not (s["characters"] or s["props"] or s["text"]):
            out.append(("ERROR", sid, "empty frame: no characters, props or text"))
        for c in s["characters"] + s["props"]:
            if c.get("exit_frame") is not None and c["exit_frame"] <= c.get("enter_frame", s["start_frame"]):
                out.append(("ERROR", sid, f"{c['id']} leaves (frame {c['exit_frame']}) before it arrives: never seen"))
        for t in s["text"]:
            if t.get("words") and len(t["words"]) != len(t["text"].split(" ")):
                out.append(("ERROR", sid, f"caption '{t['text'][:30]}': {len(t['words'])} word times for {len(t['text'].split(' '))} words"))
        for c in people:
            x0 = c["rig"]["transform"].get("x", 0)
            for b in c["beats"]:  # (a lunge or a blow taken throws the body further than a lean: those beats carry a pose)
                x = (b.get("transform") or {}).get("x")
                if x is not None and abs(x - x0) > (70 if b.get("pose") else 36) * c["rig"]["transform"].get("scale", 1) and not b.get("gait") \
                        and c["asset"] not in FLYERS:
                    out.append(("WARN", sid, f"{c['id']} slides {abs(x - x0):.0f} units without walking (frame {b['frame']})"))
                if x is not None:
                    x0 = x
        for c in people:  # idle: no body move (arms, legs, position) for a long stretch while on screen
            fs = sorted({c.get("enter_frame", s["start_frame"]), *(b["frame"] for b in c["beats"] if set(b.get("pose") or {}) - {"head", "torso"} or b.get("transform")),
                         min(c.get("exit_frame") or s["end_frame"], s["end_frame"])})
            gap = max((b - a for a, b in zip(fs, fs[1:])), default=0) / fps
            if gap > IDLE_S:
                out.append(("WARN", sid, f"{c['id']} holds still for {gap:.0f} s"))
        poses = Counter((b["frame"], json.dumps(b["pose"], sort_keys=True)) for c in people for b in c["beats"]
                        if b.get("pose") and len(b["pose"]) > 2)
        for (f, _), n in poses.items():
            if n > 1:
                out.append(("WARN", sid, f"{n} figures hit the same pose on the same frame {f} (lockstep)"))
        shots = s.get("shots") or [{"shot": s.get("shot"), "camera": s["camera"], "camera_end": s.get("camera_end")}]
        for k in shots:
            cam, end = k["camera"], k.get("camera_end") or k["camera"]
            moving = tuple((end[a] > cam[a] + 1e-3) - (end[a] < cam[a] - 1e-3) for a in ("x", "y", "zoom"))  # direction
            moving = moving if any(moving) else None
            moves.append((k.get("shot"), k.get("subject"), moving, sid))
        wide = [k for k in shots if k.get("shot") in (None, "full", "establishing", "tracking")]  # singles leave others out
        for c in people if wide else []:
            if c.get("shadow") is False:  # flying or perched figures may sit outside a ground-level frame
                continue
            x = (c.get("mark") or [c["rig"]["transform"].get("x", 0)])[0]  # where they stand, not the wing they come from
            seen = [abs(x - 960 - cam["x"]) <= W / (2 * cam["zoom"]) for k in wide for cam in (k["camera"], k.get("camera_end") or k["camera"])]
            if not any(seen):
                out.append(("WARN", sid, f"{c['id']} stays out of frame in every wide shot"))
        moving = any(m for *_, m, sid_ in moves if sid_ == sid)
        if not moving and not s["characters"] and dur > 8:
            out.append(("WARN", sid, f"{dur:.0f} s static shot with no one in it"))
    for k in range(2, len(moves)):  # the same framing of the same subject three times running reads as automated
        shot, subject, moving, sid = moves[k]
        if moving and moves[k - 1][:3] == moves[k - 2][:3] == moves[k][:3] and shot not in ("tracking", "establishing"):
            out.append(("WARN", sid, f"third '{shot}' camera move in a row" + (f" on {subject}" if subject else "")))
    return out + unseen(m)


GF = 850  # the floor (head size: adapt.HEAD_Y, adapt.HEAD_R)
FX = {"impact", "beam", "aura", "streak", "bolt"}  # effects (beam_<colour> too): they hit faces on purpose
def at(it: dict, f: int) -> dict:
    """An item's transform at frame f, eased between beats as stage.html track() does (easeInOutCubic)."""
    base = it["rig"]["transform"] if "rig" in it else it.get("transform") or {}
    e = lambda t: 4 * t ** 3 if t < 0.5 else 1 - (-2 * t + 2) ** 3 / 2
    out = {}
    for k, d in (("x", 0), ("y", 0), ("scale", 1), ("rotation", 0)):
        frm = to = base.get(k, d)
        t0, n = -10 ** 9, 8
        for b in sorted(it.get("beats") or [], key=lambda b: b["frame"]):
            if b["frame"] > f:
                break
            v = (b.get("transform") or {}).get(k)
            if v is None:
                continue
            frm = frm + (to - frm) * e(min(1, max(0, (b["frame"] - t0) / n)))
            to, t0, n = v, b["frame"], max(1, b.get("ease") or 8)
        out[k] = frm + (to - frm) * e(min(1, max(0, (f - t0) / n)))
    return out


def props(m: dict) -> list[tuple[str, str, str]]:
    """Where the props are, by the numbers: each rests where its `rest` says (the floor at GF, a support's top), a held
    one is at its holder's hand, none covers a face, nothing hand-held is giant, and no story prop is sliced by the
    frame edge. One finding per prop and kind."""
    import adapt  # noqa: PLC0415  (adapt imports this module)
    adapt.rig(m["theme"])
    out, W = [], m["width"]
    for s in m["scenes"]:
        items = {c["id"]: c for c in s["characters"] + s["props"]}
        people = [c for c in s["characters"] if not c["asset"].startswith("crowd")]
        for h in (p for p in s["props"] if p["asset"] == "hull"):  # whoever sits in a boat is in it the whole scene
            half = 0.5 * adapt.prop_box("hull")[0] * h["transform"]["scale"]
            for c in people:
                t0 = c["rig"]["transform"]
                if t0["y"] <= h["transform"]["y"] - 30 and abs(t0["x"] - h["transform"]["x"]) < half:
                    f = next((f for f in range(s["start_frame"], s["end_frame"], 10) if abs(at(c, f)["x"] - at(h, f)["x"]) > half - 40 * t0["scale"]), None)
                    out += [("WARN", s["id"], f"{c['id']} steps out of the boat {h['id']} (frame {f})")] if f is not None else []
        for p in s["props"]:
            if p["asset"].partition("_")[0] in FX or not (ROOT / "assets" / "props" / f"{p['asset']}.svg").is_file():
                continue
            l, t, r, b = adapt.art_box(p["asset"])
            f0, f1 = p.get("enter_frame") or s["start_frame"], min(p.get("exit_frame") or s["end_frame"], s["end_frame"])
            found, covered, astray = {}, {}, 0
            if (u := items.get(p.get("rest"))) and (u.get("enter_frame") or 0) > max(f0, s["start_frame"]):
                found["early"] = f"{p['id']} is there before {u['id']}, which it stands on"
            if (h := (p.get("held") or [None])[-1]) and h[2] >= s["end_frame"] and (items[h[0]].get("exit_frame") or s["end_frame"]) < f1:
                found["left"] = f"{p['id']} stays in the air after {h[0]}, who holds it, has gone"
            for f in range(f0 + 12, f1, 15):
                tr, held = at(p, f), next((h for h in p.get("held") or [] if h[1] + 4 <= f < h[2]), None)  # (the lift into the hand starts 4 frames after the grip)
                sc = tr["scale"]
                busy = any(bt["frame"] - 1 <= f < bt["frame"] + (bt.get("ease") or 8) + 2 for bt in p.get("beats") or [] if bt.get("transform"))
                if held and held[4] and abs(tr["rotation"]) < 5 and p["asset"] not in adapt.LONG_TOOLS and held[1] + 16 <= f < held[2] - 16:  # the arm that holds it is where the thing is (it once stood on a hip, the scroll left in the air)
                    arms = arms_at(items[held[0]], f)
                    hands = [adapt.hand(arms, side) for side in ("right", "left")[:held[4]]]  # (two: the thing is at their middle)
                    off = math.dist([sum(v) / len(hands) for v in zip(*hands)], adapt.HOLD_HAND if held[4] == 1 else (0, adapt.CARRY_Y))
                    astray = astray + 1 if off > 0.45 * adapt.HEAD_Y else 0
                    if astray >= 4:  # for two seconds (a sweep, a throw or a raised blade passes through)
                        found.setdefault("arm", f"{held[0]}'s hand is {off:.0f} from where they hold {p['id']} (frame {f})")
                if held and not busy and abs(tr["rotation"]) < 5:  # (tipped on purpose: pouring)
                    ht = at(items[held[0]], f)
                    dx, dy, _ = adapt.carry_spot({"art": p["asset"], "s": sc}, {"s": ht["scale"]}, held[3])
                    if abs(abs(tr["x"] - ht["x"]) - abs(dx)) > 12 or abs(tr["y"] - (ht["y"] + dy)) > 12:
                        found.setdefault("hand", f"{p['id']} is {tr['x'] - ht['x']:.0f}/{tr['y'] - ht['y']:.0f} from {held[0]}'s feet, not in the hand (frame {f})")
                rest = next((r for fr, r in reversed(p.get("rests") or []) if fr <= f), p.get("rest"))  # dropped: where it landed
                sn, cs = math.sin(math.radians(tr["rotation"])), math.cos(math.radians(tr["rotation"]))
                low = tr["y"] + (max(x * sn + y * cs for x in (l, r) for y in (t, b)) - b) * sc  # its lowest edge (a dropped broom lies on its side)
                if not held and not busy and rest == "floor" and low < GF - 2:
                    found.setdefault("float", f"{p['id']} floats {GF - low:.0f} above the floor (frame {f})")
                elif not held and not busy and rest in items:
                    u = items[rest]
                    ut = at(u, f)
                    top, half = adapt.SURFACE.get(u["asset"], (-adapt.art_box(u["asset"])[1], 30))  # a stand: its top is its height
                    if abs(low - (ut["y"] - top * ut["scale"])) > 3 or abs(tr["x"] - ut["x"]) > half * ut["scale"] + 2:
                        found.setdefault("float", f"{p['id']} is off its support {u['id']} by {ut['y'] - top * ut['scale'] - low:.0f} (frame {f})")
                if p["asset"] in adapt.HANDHELD and "-dress" not in p["id"] and (b - t) * sc > adapt.HAND_MAX:
                    found.setdefault("giant", f"{p['id']} is {(b - t) * sc:.0f} tall: a hand-held thing bigger than a person's torso")
                cos, sin = math.cos(math.radians(tr["rotation"])), math.sin(math.radians(tr["rotation"]))
                for c in people:
                    walks = any(b.get("gait") and b["frame"] <= f < b["frame"] + (b.get("ease") or 8) for b in c.get("beats") or [])  # on their way past it
                    if walks or adapt.z_at(c, f) >= adapt.z_at(p, f) or not (c.get("enter_frame") or s["start_frame"]) <= f < (c.get("exit_frame") or s["end_frame"]):
                        covered[c["id"]] = 0
                        continue
                    ct = at(c, f)
                    hx, hy, rr = ct["x"], ct["y"] - adapt.HEAD_Y * ct["scale"], 0.7 * adapt.HEAD_R * ct["scale"]
                    ux, uy = (hx - tr["x"]) * cos + (hy - tr["y"]) * sin, (hy - tr["y"]) * cos - (hx - tr["x"]) * sin  # the face as the tilted thing sees it
                    top = -adapt.BACKS[p["asset"]] * (b - t) if p["asset"] in adapt.BACKS and (-ux if p.get("flip") else ux) < 0.2 * (r - l) * sc else t  # a rider: over its back, its head is out in front
                    if abs(ct["rotation"]) <= 20 and l * sc < ux + rr and r * sc > ux - rr and top * sc < uy + rr and b * sc > uy - rr:
                        covered[c["id"]] = covered.get(c["id"], 0) + 1
                        if covered[c["id"]] >= 2:  # held over a face for a second (passing in front of a mover is fine)
                            found.setdefault("face", f"{p['id']} covers {c['id']}'s face (frame {f})")
                    else:
                        covered[c["id"]] = 0
            for k, sh in enumerate(s.get("shots") or []):  # an insert shows its subject whole (sets cut by the frame are framing)
                end = s["shots"][k + 1]["start_frame"] if k + 1 < len(s["shots"]) else s["end_frame"]
                if sh.get("shot") != "insert" or sh.get("subject") not in (p["asset"], p["id"].partition("-p")[2].partition("-")[2]):
                    continue
                for f in (sh["start_frame"] + 2, (sh["start_frame"] + end) // 2, end - 2):
                    if not f0 <= f < f1:
                        continue
                    cam, _ = camera_at(s, f)
                    tr = at(p, f)
                    x0, x1 = (W / 2 + cam["zoom"] * (tr["x"] + e * tr["scale"] - 960 - cam["x"]) for e in (l, r))
                    y0, y1 = (m["height"] / 2 + cam["zoom"] * (tr["y"] + e * tr["scale"] - 540 - cam["y"]) for e in (t, b))
                    seen = (min(x1, W) - max(x0, 0)) / max(1, x1 - x0) * (min(y1, m["height"]) - max(y0, 0)) / max(1, y1 - y0)
                    if seen < 0.9:
                        found.setdefault("edge", f"{p['id']}: the insert on it shows {max(seen, 0):.0%} of it (frame {f})")
            out += [("WARN", s["id"], v) for v in found.values()]
    return out


def camera_stats(m: dict) -> dict:
    """How much the camera moves: share of shots with any move, share that push in, mean zoom change of the moving ones."""
    n = moving = push = 0
    dz = []
    for s in m["scenes"]:
        for k in s.get("shots") or [{"camera": s["camera"], "camera_end": s.get("camera_end")}]:
            c0, c1 = k["camera"], k.get("camera_end") or k["camera"]
            z, n = c1["zoom"] / c0["zoom"], n + 1
            if abs(c1["x"] - c0["x"]) + abs(c1["y"] - c0["y"]) >= 1 or abs(z - 1) > 1e-3:
                moving, push = moving + 1, push + (z > 1.001)
                dz.append(abs(z - 1))
    return {"shots": n, "moving": moving / max(1, n), "push": push / max(1, n), "zoom": sum(dz) / max(1, len(dz))}


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__, file=sys.stderr)
        return 2
    m = json.loads((next(ROOT.glob(f"*/videos/{sys.argv[1]}")) / "manifest.json").read_text(encoding="utf-8"))
    issues = check(m)
    for sev, sid, msg in issues:
        print(f"{sev:5} {sid}  {msg}")
    n = Counter(sev for sev, _, _ in issues)
    shots = Counter(s.get("shot") or "-" for s in m["scenes"])
    print(f"{sys.argv[1]}: {n['ERROR']} errors, {n['WARN']} warnings; shots {dict(shots)}")
    c = camera_stats(m)
    print(f"camera: {c['shots']} shots, {c['moving']:.0%} move, {c['push']:.0%} push in, moving shots change zoom {c['zoom']:.0%} on average")
    return 1 if n["ERROR"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
