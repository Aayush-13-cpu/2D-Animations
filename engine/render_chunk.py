"""Render frames [start, end) of engine/stage.html to an MP4 (runs on GitHub Actions, not locally).

python engine/render_chunk.py --video the-life-of-jesus --start-frame 0 --end-frame 300 --fps 30 --output chunk_0.mp4
python engine/render_chunk.py --video the-life-of-jesus --frames 15,400,910 --output stills/   (one PNG per frame)
"""
from __future__ import annotations

import argparse
import base64
import functools
import http.server
import json
import os
import re
import resource
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args) -> None:  # one line per asset request would flood the Actions log
        pass


def serve_repo() -> http.server.ThreadingHTTPServer:
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(QuietHandler, directory=str(ROOT)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server


def shot_at(m: dict, f: int) -> str:
    """Scene id and shot (kind, subject) at frame f of a manifest: names a flagged frame in QA reports."""
    s = next((s for s in m["scenes"] if f < s["end_frame"]), m["scenes"][-1])
    k = max((k for k in s.get("shots") or [] if k["start_frame"] <= f), key=lambda k: k["start_frame"], default={})
    return f"scene {s['id']}, {k.get('shot', '-')} shot from frame {k.get('start_frame', s['start_frame'])}" + (f" on {k['subject']}" if k.get("subject") else "")


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--video", required=True, help="video id (<genre>/videos/<id> holds manifest.json)")
    parser.add_argument("--start-frame", type=int, default=0)
    parser.add_argument("--end-frame", type=int, default=0, help="exclusive")
    parser.add_argument("--frames", default="", help="comma-separated frames: write PNG stills into --output (a folder)")
    parser.add_argument("--fps", type=int, default=30)
    parser.add_argument("--output", required=True)
    parser.add_argument("--layers", action="store_true", help="also write <output>_bg.mp4 (the set alone) and <output>_fg.webm "
                        "(people, props and words on transparency, VP9 alpha) for compositing b-roll and effects")
    args = parser.parse_args(argv)
    if not args.frames and (args.start_frame < 0 or args.end_frame <= args.start_frame or args.fps <= 0):
        parser.error("need 0 <= start-frame < end-frame and fps > 0, or --frames")
    args.dir = next((d for d in ROOT.glob(f"*/videos/{args.video}") if (d / "manifest.json").is_file()), None)
    if args.dir is None:
        parser.error(f"<genre>/videos/{args.video}/manifest.json not found")
    return args


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    server = serve_repo()
    url = f"http://127.0.0.1:{server.server_address[1]}/engine/stage.html?video={args.dir.parent.parent.name}/{args.video}"
    stills = [int(f) for f in args.frames.split(",") if f.strip()]
    ffmpeg = None if stills else subprocess.Popen(
        ["ffmpeg", "-y", "-loglevel", "error",
         "-f", "image2pipe", "-vcodec", "png", "-r", str(args.fps), "-i", "-",
         "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-r", str(args.fps),
         "-profile:v", "high", "-level:v", "4.1", "-g", str(2 * args.fps), "-movflags", "+faststart",
         args.output],
        stdin=subprocess.PIPE,
    )
    base = str(Path(args.output).with_suffix(""))
    enc = lambda out, codec: subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-vcodec", "png", "-r", str(args.fps), "-i", "-",
                                               *codec, "-r", str(args.fps), out], stdin=subprocess.PIPE)
    layers = {} if stills or not args.layers else {  # mode -> encoder
        "bg": enc(f"{base}_bg.mp4", ["-c:v", "libx264", "-crf", "20", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-g", str(2 * args.fps)]),
        "fg": enc(f"{base}_fg.webm", ["-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p", "-b:v", "0", "-crf", "34", "-deadline", "realtime", "-cpu-used", "8", "-row-mt", "1"]),
    }
    errors: list[str] = []
    frames = stills or list(range(args.start_frame, args.end_frame))
    started = time.time()
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch()
            size = json.loads((args.dir / "manifest.json").read_text(encoding="utf-8"))
            page = browser.new_page(viewport={"width": size["width"], "height": size["height"]}, device_scale_factor=1)
            page.on("pageerror", lambda exc: errors.append(f"page error: {exc}"))
            page.on("console", lambda msg: errors.append(f"console {msg.type}: {msg.text}") if msg.type == "error" else None)
            page.on("requestfailed", lambda req: errors.append(f"request failed: {req.url}"))
            local = f"http://127.0.0.1:{server.server_address[1]}/"  # rendering needs no network: anything else fails the chunk
            page.route("**/*", lambda route: route.continue_() if route.request.url.startswith((local, "data:", "blob:")) else route.abort())
            page.goto(url, wait_until="load")
            page.evaluate("window.stageReady")
            cdp = page.context.new_cdp_session(page)
            if layers:  # where nothing is drawn the capture stays transparent (the full frame is covered by #base anyway)
                cdp.send("Emulation.setDefaultBackgroundColorOverride", {"color": {"r": 0, "g": 0, "b": 0, "a": 0}})

            def shoot(frame: int) -> bytes:
                page.evaluate("([f, fps]) => window.renderFrame(f, fps)", [frame, args.fps])
                if errors:
                    raise RuntimeError("; ".join(errors))
                # the capture Playwright's page.screenshot() makes, minus its per-call setup; fast PNG encoder (lossless)
                return base64.b64decode(cdp.send("Page.captureScreenshot", {"format": "png", "optimizeForSpeed": True})["data"])

            first = prev = None
            holds: list[int] = []  # first frame of each run of identical frames
            dups, run, hold = 0, 0, (0, 0)  # identical consecutive frames (same PNG bytes = same pixels), longest hold
            for k, frame in enumerate(frames):
                png = shoot(frame)
                first = first or png
                if not stills:
                    run = run + 1 if png == prev else 0
                    dups += run > 0
                    if run == 1:
                        holds.append(frame - 1)
                    hold = max(hold, (run + 1, frame - run))
                    prev = png
                if stills:
                    Path(args.output).mkdir(parents=True, exist_ok=True)
                    (Path(args.output) / f"frame_{frame:06d}.png").write_bytes(png)
                else:
                    ffmpeg.stdin.write(png)
                    for mode, proc in layers.items():  # the same frame again, one layer at a time
                        page.evaluate("m => window.setLayer(m)", mode)
                        proc.stdin.write(base64.b64decode(cdp.send("Page.captureScreenshot", {"format": "png", "optimizeForSpeed": True})["data"]))
                    if layers:
                        page.evaluate("() => window.setLayer(null)")
                if (k + 1) % 150 == 0 or k + 1 == len(frames):
                    print(f"{k + 1}/{len(frames)} frames ({(k + 1) / (time.time() - started):.1f} fps)", flush=True)
            again = shoot(frames[0])
            if again != first:  # same frame after hundreds of others: identical DOM, so how far apart are the pixels?
                with tempfile.TemporaryDirectory() as tmp:
                    (Path(tmp) / "a.png").write_bytes(first); (Path(tmp) / "b.png").write_bytes(again)
                    log = subprocess.run(["ffmpeg", "-hide_banner", "-i", f"{tmp}/a.png", "-i", f"{tmp}/b.png", "-lavfi", "psnr", "-f", "null", "-"],
                                         capture_output=True, text=True).stderr
                psnr = (re.findall(r"average:(\S+)", log) or ["?"])[-1]  # 50+ dB: rasteriser noise nobody can see
                print(f"::warning::frame {frames[0]} rendered differently the second time: PSNR {psnr} dB", flush=True)
            browser.close()
        if not stills:
            took = time.time() - started
            peak = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss // 1024  # largest single browser/driver process
            line = (f"frames {frames[0]}-{frames[-1]}: {dups} identical to the frame before (longest hold {hold[0]} frames"
                    f" from {hold[1]}); {len(frames) / took:.1f} fps, {took:.0f} s; peak process {peak} MB")
            line += "".join(f"\n  identical from frame {f}: {shot_at(size, f)}" for f in holds[:20])
            print(("::warning::" if dups else "") + line, flush=True)
            if os.environ.get("GITHUB_STEP_SUMMARY"):
                with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as summary:
                    summary.write(line + "\n")
    finally:
        code = 0
        for proc in layers.values():
            proc.stdin.close()
            code = proc.wait() or code
        if ffmpeg:
            ffmpeg.stdin.close()
            code = ffmpeg.wait() or code
        server.shutdown()
    if code != 0:
        print(f"ffmpeg exited with {code}", file=sys.stderr)
        return code
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
