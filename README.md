# 2D Animations

Turns hand-written, fully labelled video scripts into 2D animated videos (1920×1080), each channel in its own
animation style. Everything heavy runs on GitHub Actions; your computer only starts runs. Finished videos are
published as a GitHub release (H.264 High, AAC stereo, faststart: they play on iPhone).

| Channel | Genre | Style |
|---|---|---|
| `jesus` | `gospel` | gilded illumination: flat pigment in firm ink lines, white-lead edges, ultramarine sky with gold stars, gold-leaf sun and border |
| `osho` | `zen` | philosophical ink and paper: ink wash on rice paper, one vermilion sun and seal, stillness, held silences |
| `lore` | `lore` | motion comic: inked outlines, halftone, panel borders, caption boxes, speech balloons, sound effects |

## Make videos

```bash
./generate.py --status           # what has been made, what is next
./generate.py --dry-run          # show the picks, start nothing
./generate.py --per-channel 5    # up to 5 videos per channel
./generate.py                    # the next video of each channel
```

It picks each channel's next scripts (by `order`) not yet listed in `generated.txt`, starts one **3 - Make Video**
run per pick, waits, publishes the MP4s as the release `videos-<date>` (workflow 4; nothing is downloaded) and
records them in `generated.txt`. A failed run is not recorded, so running it again retries. To remake a video,
delete its line. Needs `git` and the GitHub CLI (`gh auth login`) with push access.

## The script: `<genre>/videos/<id>/script.json`

The only file a writer authors; the format is `schemas/script_schema.py` (`gospel/1`, `zen/1`, `lore/1`).

- **Characters**: a bible entry per character: name, aliases, role, description, look, personality, how they act,
  the art they use, their voice (Kokoro voice + speed) and default emotion; plus per genre: `scripture`/`era`
  (gospel), `archetype`/`teaching` (zen), `universe`/`first_appearance`/`powers`/`balloon` (lore).
- **Story**: chapters → scenes (place, sky, fx, cast with positions, props) → lines. Every line is one sentence
  or one spoken utterance and says who speaks it (`by`, or `narrator`), who acts it out (`actors`), how each of them
  feels (`emotion`, 26 feelings, `intensity` 1–3) and what they do (`action`), plus optional `delivery`, `to`,
  `offscreen`; gospel adds `verse`, zen adds `pause` and `teaching` (quote card), lore adds `balloon`, `sfx`, `focus`.

`python schemas/script_schema.py <id>` validates a script and prints its running time.

## What happens on GitHub

| Workflow | Does |
|---|---|
| `3 - Make Video` | runs 1 then 2 for one video (what `generate.py` starts) |
| `1 - Audio and Sync` | validates the script, voices every line in its speaker's Kokoro voice (`engine/narrate.py`), times every word with faster-whisper, commits `beats.json` + `timestamps.json`, uploads `voiceover-<id>` |
| `2 - Render Video` | builds `manifest.json` + `storyboard.json` (`engine/adapt.py`), validates and QAs it, renders chunks in parallel (Playwright + FFmpeg), joins them with the voice, uploads `final-<id>` |
| `4 - Release Videos` | publishes finished videos as the release `videos-<date>` |

Artifacts are kept 1 day. To redo only the picture after changing the engine or art, run **2 - Render Video**
with the video id (the voiceover from the last day is reused).

## How a script becomes animation

- **`engine/adapt.py`** stages each line: the speaker lip-syncs and the listener turns to them, every actor's face
  and body show their labelled emotion at its intensity (`EMOTION_BODY`), actions play on the line's first word,
  and each beat is cut into shots (`plan_coverage`: speech = close-up, object = insert, action = medium,
  emotion = push; pace per genre in `PACE`). The shot plan goes to `storyboard.json` for review.
- **`engine/stage.html`** draws any frame on demand (`window.renderFrame(frame)`), in the genre's look (`THEMES`).
  Open `engine/stage.html?video=<genre>/<id>&frame=300` through `python3 -m http.server` to inspect a frame.
- **`engine/qa.py`** flags sliding figures, lockstep gestures, repeated camera moves and framing problems
  (ERROR fails the render).

## Quality loop

1. `python -m unittest discover tests`: every script validates, builds on synthetic timing, passes QA, and draws
   every labelled person (also run by workflow 2).
2. **2 - Render Video** with *preview*: four moments of every scripted line (`python review/lines.py check <run id> <video>` has Codex judge each); then *test_mode* for 10 s; then the
   full render.

## Art

`assets/build_cutout.py` generates every character, prop and landscape (original designs) and the character
registry in `style_guide.json`. Edit it, run `python3 assets/build_cutout.py`, and look at
`assets/preview_assets.html`. Figures are ~190 units tall at scale 1 with the ground at y=850. A script that uses
art not drawn yet fails validation. Fonts are OFL, in `assets/fonts/`.
