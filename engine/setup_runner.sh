#!/usr/bin/env bash
# Runner setup without apt: apt mirrors hang for 20+ minutes on some fresh ubuntu runners, which stalled render
# chunks. ffmpeg comes from PyPI (imageio-ffmpeg's static build), Chromium from Playwright's CDN.
#   bash engine/setup_runner.sh [extra pip packages...]      BROWSER=1 also installs Chromium for rendering
set -euo pipefail
pip install --disable-pip-version-check -q imageio-ffmpeg "$@"
sudo ln -sf "$(python -c 'import imageio_ffmpeg; print(imageio_ffmpeg.get_ffmpeg_exe())')" /usr/local/bin/ffmpeg
ffmpeg -hide_banner -version | head -1
if [ "${BROWSER:-0}" = 1 ]; then
  python -m playwright install chromium
  # the runner image normally has Chromium's system libraries; only if the browser cannot start, fetch them (apt)
  if ! python -c "from playwright.sync_api import sync_playwright as s; p = s().start(); p.chromium.launch().close(); p.stop()"; then
    for i in 1 2 3; do timeout 600 python -m playwright install-deps chromium && break; sleep 10; done
  fi
fi
