"""Render frames [start, end) of engine/stage.html to an MP4 (runs on GitHub Actions, not locally).

python engine/render_chunk.py --video the-life-of-jesus --start-frame 0 --end-frame 300 --fps 30 --output chunk_0.mp4
"""
from __future__ import annotations

import argparse
import functools
import http.server
import json
import subprocess
import sys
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


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--video", required=True, help="folder under videos/ holding manifest.json")
    parser.add_argument("--start-frame", type=int, required=True)
    parser.add_argument("--end-frame", type=int, required=True, help="exclusive")
    parser.add_argument("--fps", type=int, default=30)
    parser.add_argument("--output", required=True)
    args = parser.parse_args(argv)
    if args.start_frame < 0 or args.end_frame <= args.start_frame or args.fps <= 0:
        parser.error("need 0 <= start-frame < end-frame and fps > 0")
    if not (ROOT / "videos" / args.video / "manifest.json").is_file():
        parser.error(f"videos/{args.video}/manifest.json not found")
    return args


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    server = serve_repo()
    url = f"http://127.0.0.1:{server.server_address[1]}/engine/stage.html?video={args.video}"
    ffmpeg = subprocess.Popen(
        ["ffmpeg", "-y", "-loglevel", "error",
         "-f", "image2pipe", "-vcodec", "png", "-r", str(args.fps), "-i", "-",
         "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-r", str(args.fps),
         args.output],
        stdin=subprocess.PIPE,
    )
    errors: list[str] = []
    total = args.end_frame - args.start_frame
    started = time.time()
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch()
            size = json.loads((ROOT / "videos" / args.video / "manifest.json").read_text(encoding="utf-8"))
            page = browser.new_page(viewport={"width": size["width"], "height": size["height"]}, device_scale_factor=1)
            page.on("pageerror", lambda exc: errors.append(f"page error: {exc}"))
            page.on("console", lambda msg: errors.append(f"console {msg.type}: {msg.text}") if msg.type == "error" else None)
            page.on("requestfailed", lambda req: errors.append(f"request failed: {req.url}"))
            page.goto(url, wait_until="load")
            page.evaluate("window.stageReady")
            for frame in range(args.start_frame, args.end_frame):
                page.evaluate("([f, fps]) => window.renderFrame(f, fps)", [frame, args.fps])
                if errors:
                    raise RuntimeError("; ".join(errors))
                ffmpeg.stdin.write(page.screenshot(type="png"))
                done = frame - args.start_frame + 1
                if done % 150 == 0 or done == total:
                    print(f"{done}/{total} frames ({done / (time.time() - started):.1f} fps)", flush=True)
            browser.close()
    finally:
        ffmpeg.stdin.close()
        code = ffmpeg.wait()
        server.shutdown()
    if code != 0:
        print(f"ffmpeg exited with {code}", file=sys.stderr)
        return code
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
