# 2D Animations

Turns the scripts in [life-of-jesus-video](https://github.com/Aayush-13-cpu/life-of-jesus-video) and
[osho-video](https://github.com/Aayush-13-cpu/osho-video) into 2D cutout-style animated videos: long videos
(1920×1080) and Shorts (1080×1920). Everything heavy runs on GitHub Actions; your computer only starts runs and
downloads the results.

## Make videos

```bash
./generate.py              # next long video + next Short for each channel (4 videos)
./generate.py --status     # what has been made, what is next
./generate.py --dry-run    # show the picks, start nothing
./generate.py --long 2 --shorts 3
```

It picks the next topics not yet listed in `generated.txt` (library order of the content repos), starts one
**3 - Make Video** run per topic, waits, saves the MP4s to `output/<date>/`, and records them in `generated.txt`.
A failed run is not recorded, so running it again retries. To remake a video, delete its line in `generated.txt`.

Needs `git` and the GitHub CLI (`gh auth login`) with push access to this repo. Python standard library only.

## What happens on GitHub

| Workflow | Does |
|---|---|
| `3 - Make Video` | runs 1 then 2 for one video (what `generate.py` starts) |
| `1 - Audio and Sync` | fetches the script (`engine/fetch_source.py`), narrates it with Kokoro `am_michael` (`engine/narrate.py`), times every word with faster-whisper, commits `videos/<id>/beats.json` + `timestamps.json`, uploads `voiceover-<id>` |
| `2 - Render Video` | builds `videos/<id>/manifest.json` (`engine/adapt.py`), validates it, renders 4–8 chunks in parallel (Playwright + FFmpeg), joins them with the voice, uploads `final-<id>` and `stills-<id>` |

Artifacts are kept 1 day, so download within a day (`generate.py` does this for you).
To redo only the picture after changing the engine or art, run **2 - Render Video** with the video id
(the voiceover from the last day is reused).

## How a script becomes animation

- **`engine/fetch_source.py`** reads `longform/videos/*.json` or `shorts/stories*.json` and normalises them.
- **`engine/narrate.py`** voices each beat and records when it is spoken.
- **`engine/adapt.py`** turns each beat into a scene: its `land`/`sky`/`fx`, the `cast` at the repo's x/y/s, the
  cast's `acts` (walk, kneel, sit, bless, …) as eased motion, plus motion read from the narration itself: verbs
  like *knelt, prayed, wept, laughed, pointed, said* make the character the sentence is about do it on that word,
  quoted lines lip-sync on the speaker, and everyone keeps small idle movements. It also adds chapter title cards
  and captions (the script's own words, timed by Whisper).
- **`engine/stage.html`** draws any frame on demand (`window.renderFrame(frame)`); open
  `engine/stage.html?video=<id>&frame=300` through `python3 -m http.server` to inspect a frame locally.

## Art

`assets/build_cutout.py` generates every character, prop and landscape (original designs in a flat
construction-paper cutout style). Edit it and run `python3 assets/build_cutout.py`, then look at
`assets/preview_assets.html`. Units match the content repos' paper engine (figure ~190 units tall at scale 1,
ground at y=850), so their coordinates place this art directly. `adapt.py` stops with
"art missing for: …" if a script uses something not drawn yet.

## Other files

- `videos/monroe-doctrine/`: the first prototype (war explainer with a talking host), choreographed by its own
  `build_manifest.py`.
- `schemas/manifest_schema.py`: the manifest format (Pydantic).
- `CLAUDE.md`: rules and layout for AI assistants working in this repo.
