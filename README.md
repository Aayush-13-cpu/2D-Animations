# 2D Animations

Turns the scripts in [life-of-jesus-video](https://github.com/Aayush-13-cpu/life-of-jesus-video),
[osho-video](https://github.com/Aayush-13-cpu/osho-video) and the legend videos of
[lore-engine](https://github.com/Aayush-13-cpu/lore-engine) into 2D cutout-style animated videos: long videos
(1920×1080) and Shorts (1080×1920), each channel in its own look. How the four repos fit together, and prompts
to keep the content repos compatible: [docs/CONTENT_REPOS.md](docs/CONTENT_REPOS.md). Everything heavy runs on GitHub Actions; your computer only starts runs and
downloads the results.

## Make videos

```bash
./generate.py              # next long video + next Short for each channel (6 videos)
./generate.py --status     # what has been made, what is next
./generate.py --dry-run    # show the picks, start nothing
./generate.py --long 2 --shorts 3
```

It picks the next topics not yet listed in `generated.txt` (custom scripts in `videos/<id>/source.json` with `"custom": true` first, then library order of the content repos), starts one
**3 - Make Video** run per topic, waits, publishes the MP4s as the GitHub release `videos-<date>` (workflow 4, nothing is downloaded), and records them in `generated.txt`.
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

- **`engine/fetch_source.py`** reads `longform/videos/*.json` or `shorts/stories*.json` and normalises them;
  for lore-engine, **`engine/lore_source.py`** reads the Excel sheet (standard library) and stages each legend
  scene from its visual prompt (place, light, cast, props), one beat per sentence (each sentence adds the props
  and weather it names). Legends are cast in their period's dress (Victorian London or Prague c. 1580: gentlemen,
  ladies, maids, constables, redcoats, the Lord Mayor, Wellington, Emperor Rudolf, period crowds) and indoor
  scenes use a panelled room or the timbered attic.
- **Script demands** (`adapt.script_cast`, every channel): a person the narration makes act ("the soldiers fired")
  or an object it names ("she lit a candle") that the staging lacks is brought into the shot on that word.
- **`engine/narrate.py`** voices each beat and records when it is spoken. Quoted speech is spoken in the
  character's own Kokoro voice (`VOICES`): marked quotes, "X said: …", King James *thou/thee/ye* lines and
  "I …, he says." Who speaks comes from `adapt.quote_speakers` (names, he/she, the dialogue so far), the same
  function that picks whose mouth moves, so voice and lips always agree. Off-screen speakers (a voice from
  heaven, the tempter) and the mute golem stay with the narrator.
- **`engine/adapt.py`** turns each beat into a scene: its `land`/`sky`/`fx`, the `cast` at the repo's x/y/s, the
  cast's `acts` (walk, kneel, sit, bless, …) as eased motion, plus motion read from the narration itself: verbs
  like *knelt, prayed, wept, laughed, pointed, said, leapt, struck, shaped, read, fell, cowered, screamed, carried*
  make the character the sentence names do it on that word (the one struck recoils), quoted lines lip-sync on the
  speaker while listeners turn to them and nod or start, Spring-heeled Jack breathes blue fire when the words say
  so, and everyone keeps small idle movements. It also adds chapter title cards
  and captions (the script's own words, timed by Whisper).
- It also **directs** each beat like an editor (`plan_coverage`): the beat is cut into shots at its sentences and
  quotes (shot length per genre), and each shot is picked from its words: a new place opens wide with a slow
  pull-back, a walk gets a tracking shot, speech a close-up on the speaker (a long one cuts to the listener), a
  named object an insert, an emotional word a push-in, an action a medium on whoever does it, else a still full
  shot; never the same size on the same subject twice running.
  The plan is written to `videos/<id>/storyboard.json` (shot, why, subject, narration, cast, transition) for review.
- Characters perform to a **profile**: Jesus, the Master and elders gesture smaller and slower, a child bigger and
  quicker, and every figure gets its own seeded variation, so no two move in lockstep.
- The **look follows the genre** (`theme` in the manifest, from the content repo), with letterboxed long videos,
  a colour grade and an ambience bed under the voice (workflow 2): `gospel` (Cinzel titles between gold rules,
  warm golden grade, motes of light, warm pad), `lore` (IM Fell broadsheet type, blood-red rules, cold drained
  moonlight, old-film flicker and specks, a breathing handheld camera, wind and a low drone), `zen` (Cormorant
  titles over an ink ensō, muted rice-paper grade, slow cutting, quiet drone), `war` (the prototype). Fonts are
  OFL, in `assets/fonts/`.
- **`engine/stage.html`** draws any frame on demand (`window.renderFrame(frame)`); open
  `engine/stage.html?video=<id>&frame=300` through `python3 -m http.server` to inspect a frame locally.

## Motion (stage.html)

Walks and runs are a procedural gait (legs, arm swing, body bob, lean into the move, strength following the actual
speed); gestures use an anticipation-and-overshoot curve while legs and camera ease plainly; forearms and the head
trail their parent joint by 2 frames (follow-through); blinks are irregular with occasional double blinks; pupils
look where a figure walks or at the nearest other figure, with glances to camera; every figure has a contact shadow
that stays on the ground and fades as it rises; the world layer casts a soft cut-paper shadow on the scenery.
Captions light up each word as it is spoken. Everything is computed from the frame number (deterministic).

## Quality loop

1. `python engine/qa.py <id>`: flags figures sliding without walking, gestures in lockstep, repeated camera moves,
   subjects out of frame, empty or dead shots, broken caption timing (ERROR fails the render).
2. `python -m unittest discover tests`: regression tests on every committed video (both run in workflow 2 first).
3. **2 - Render Video** with *preview* ticked: one frame per shot tiled into contact sheets + `storyboard.json`
   (artifact `storyboard-<id>`, no audio needed). Then *test_mode* for 10 s of motion, then the full render.

## Art

`assets/build_cutout.py` generates every character, prop and landscape (original designs in a flat
construction-paper cutout style, cel-shaded heads and robes, catchlights, blush). It also writes the character
registry (`style_guide.json` → `cutout.characters`: version hash, palette, joints and pivots, expressions,
mouths); a test fails if any character file drifts from it. Edit it and run `python3 assets/build_cutout.py`, then look at
`assets/preview_assets.html`. Units match the content repos' paper engine (figure ~190 units tall at scale 1,
ground at y=850), so their coordinates place this art directly. `adapt.py` stops with
"art missing for: …" if a script uses something not drawn yet.

## Other files

- `videos/monroe-doctrine/`: the first prototype (war explainer with a talking host), choreographed by its own
  `build_manifest.py`.
- `schemas/manifest_schema.py`: the manifest format (Pydantic).
- `CLAUDE.md`: rules and layout for AI assistants working in this repo.
