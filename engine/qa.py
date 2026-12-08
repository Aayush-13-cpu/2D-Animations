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
SEEN = 0.5  # share of a line its speaker / actors must be in frame (head included)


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
    tr = dict(it["rig"]["transform"] if "rig" in it else it["transform"])
    for b in sorted(it.get("beats", []), key=lambda b: b["frame"]):
        if b["frame"] > f:
            break
        tr.update(b.get("transform") or {})
    cam, _ = camera_at(s, f)
    sc, z = tr.get("scale", 1), cam["zoom"]
    r, up = math.radians(tr.get("rotation", 0)), (138 if "rig" in it else 40) * sc  # the head, also when lying down
    sx = W / 2 + z * (tr["x"] + up * math.sin(r) - 960 - cam["x"])
    hy = H / 2 + z * (tr["y"] - up * math.cos(r) - 540 - cam["y"])
    half = z * 46 * sc
    return "out" if not -half < sx < W + half else "headcut" if hy - half < -10 else "in"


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
            for b in c["beats"]:
                x = (b.get("transform") or {}).get("x")
                if x is not None and abs(x - x0) > 30 * c["rig"]["transform"].get("scale", 1) and not b.get("gait") \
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
            x = c["rig"]["transform"].get("x", 0)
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
    m = json.loads((ROOT / "videos" / sys.argv[1] / "manifest.json").read_text(encoding="utf-8"))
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
