"""Measure a finished video the way the reference is measured: the numbers behind "professional" (decode only).

python review/study.py <video.mp4> <out-dir> [--name label]   -> <out>/<label>.json, <label>_trace.json, <label>_motion.jpg

cuts        cuts a minute, shot length median / p90: an abrupt change between two frames (see cuts())
camera      per pair of frames 1/6 s apart: global shift (phase correlation) = camera pan; the residual after undoing
            it = what moves inside the picture (characters, effects): camera px/s, inside motion, share of still moments
frame use   share of a 16x9 grid whose cells hold detail (edges): an empty set scores low, a furnished one high
detail      mean edge strength; colour: mean saturation, luma contrast
motion      <label>_motion.jpg: 8 moments x 8 frames 1/8 s apart, to see how things move (easing, overshoot, holds)
trace       <label>_trace.json: the detected cut times and the camera / inside motion of every sample, by time
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np

W, H, FPS = 320, 180, 6


def frames(mp4: str, fmt: str, fps: float = FPS, ss: float = 0, t: float = 0) -> np.ndarray:
    ch = 3 if fmt == "rgb24" else 1
    cmd = ["ffmpeg", "-loglevel", "error"] + (["-ss", f"{ss:.2f}"] if ss else []) + (["-t", f"{t:.2f}"] if t else [])
    raw = subprocess.run(cmd + ["-i", mp4, "-vf", f"fps={fps},scale={W}:{H}", "-pix_fmt", fmt, "-f", "rawvideo", "-"],
                         capture_output=True, check=True).stdout
    a = np.frombuffer(raw, np.uint8).reshape(-1, H, W, ch).astype(np.float32)
    return a if ch == 3 else a[..., 0]


def shift(a: np.ndarray, b: np.ndarray) -> tuple[int, int]:
    A, B = np.fft.fft2(a - a.mean()), np.fft.fft2(b - b.mean())
    X = A * B.conj()
    r = np.fft.ifft2(X / (abs(X) + 1e-9)).real
    y, x = np.unravel_index(r.argmax(), r.shape)
    return (x if x < W / 2 else x - W), (y if y < H / 2 else y - H)


def edges(g: np.ndarray) -> np.ndarray:
    return abs(np.diff(g, axis=0))[:, :-1] + abs(np.diff(g, axis=1))[:-1, :]


def cuts(mp4: str) -> list[float]:
    """Cut times (s): a change between two frames (mean |RGB difference| at 160x90) of 8 or more that is 3x the
    largest change of the 3 frames either side, so camera moves, acting and fades are not cuts. Calibrated on our
    renders, whose planned cut frames are known (2026-12-16: 55/60, 18/19 and 21/21 found, where ffmpeg's scene
    score > 0.3 found 12/60 on flat, dark lore frames); the references are measured with this same code."""
    fps = float(re.search(r"([\d.]+) fps", subprocess.run(["ffmpeg", "-hide_banner", "-i", mp4], capture_output=True, text=True).stderr).group(1))
    p = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-i", mp4, "-map", "0:v:0", "-vf", "scale=160:90", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         stdout=subprocess.PIPE)
    n, prev, d = 160 * 90 * 3, None, []
    while len(b := p.stdout.read(n)) == n:  # streamed: a long film never sits in memory
        f = np.frombuffer(b, np.uint8).astype(np.int16)
        if prev is not None:
            d.append(float(np.abs(f - prev).mean()))
        prev = f
    if p.wait():
        raise RuntimeError(f"ffmpeg could not decode {mp4}")
    return [(k + 1) / fps for k, v in enumerate(d) if v >= 8 and v >= 3 * max([1.0, *d[max(0, k - 3):k], *d[k + 1:k + 4]])]


def study(mp4: str, out: Path, name: str) -> dict:
    h, m_, sec = re.search(r"Duration: (\d+):(\d+):([\d.]+)", subprocess.run(["ffmpeg", "-hide_banner", "-i", mp4], capture_output=True, text=True).stderr).groups()
    dur = int(h) * 3600 + int(m_) * 60 + float(sec)  # ffmpeg, not ffprobe: the runners' PyPI ffmpeg has no ffprobe
    g = frames(mp4, "gray")
    c = cuts(mp4)
    shots = np.diff([0, *c, dur])
    cam, inside, ts, at = [], [], [], np.array(c)
    for k, (a, b) in enumerate(zip(g, g[1:])):
        # a cut, not motion (the sampled frames sit within half a source frame of k / FPS: 0.021 s at 24 fps)
        if ((at > k / FPS - 0.025) & (at <= (k + 1) / FPS + 0.025)).any() or abs(a - b).mean() > 40:
            continue
        ts.append(round((k + 1) / FPS, 2))
        dx, dy = shift(a, b)
        cam.append(np.hypot(dx, dy) * FPS * 1920 / W)  # in 1080p pixels a second
        bb, m = np.roll(b, (-dy, -dx), (0, 1)), 8
        inside.append(abs(a[m:-m, m:-m] - bb[m:-m, m:-m]).mean() * FPS)
    cam, inside = np.array(cam), np.array(inside)
    e = np.array([edges(f) for f in g[:: FPS * 2]])  # every 2 s
    gh, gw = (H - 1) // 9, (W - 1) // 16
    grid = e[:, : gh * 9, : gw * 16].reshape(len(e), 9, gh, 16, gw).mean((2, 4))
    rgb = frames(mp4, "rgb24", fps=0.5)
    mx, mn = rgb.max(-1), rgb.min(-1)
    sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1), 0)
    luma = rgb @ np.array([0.299, 0.587, 0.114], np.float32)
    r = {"video": name, "duration_s": round(dur, 1),
         "cuts_per_min": round(len(c) / dur * 60, 1), "shot_s_median": round(float(np.median(shots)), 2),
         "shot_s_p90": round(float(np.percentile(shots, 90)), 2),
         "camera_px_s_median": round(float(np.median(cam)), 1), "camera_moving_share": round(float((cam > 3).mean()), 2),
         "inside_motion_median": round(float(np.median(inside)), 2), "inside_motion_p90": round(float(np.percentile(inside, 90)), 2),
         "still_share (no camera, inside < 1)": round(float(((cam <= 3) & (inside < 1)).mean()), 3),
         "frame_use (grid cells with detail)": round(float((grid > 4).mean()), 2),
         "detail_mean_edge": round(float(e.mean()), 2),
         "saturation_mean": round(float(sat.mean()), 3), "luma_contrast_std": round(float(luma.std((1, 2)).mean()), 1)}
    out.mkdir(parents=True, exist_ok=True)
    (out / f"{name}.json").write_text(json.dumps(r, indent=1))
    # when a bar fails: which moments (detected cuts, motion per sample) to hold against the planned shots
    (out / f"{name}_trace.json").write_text(json.dumps({"cuts_s": [round(x, 2) for x in c], "t": ts, "camera_px_s": [round(float(x), 1) for x in cam],
                                                         "inside": [round(float(x), 1) for x in inside]}))
    rows = []  # motion strips: 8 moments, each 8 frames 1/8 s apart, side by side
    for k in range(8):
        f = frames(mp4, "rgb24", fps=8, ss=20 + k * (dur - 40) / 7, t=1.0)[:8]
        rows.append(np.concatenate(list(f), axis=1))
    sheet = np.concatenate(rows, axis=0).astype(np.uint8)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{sheet.shape[1]}x{sheet.shape[0]}",
                    "-i", "-", "-q:v", "4", str(out / f"{name}_motion.jpg")], input=sheet.tobytes(), check=True)
    return r


if __name__ == "__main__":
    a = sys.argv[1:]
    name = a[a.index("--name") + 1] if "--name" in a else Path(a[0]).stem
    print(json.dumps(study(a[0], Path(a[1]), name), indent=1))
