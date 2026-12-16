# HANDOFF — read this first (updated 2026-12-16)

The previous Claude account expired. This file says where the project stands and how to carry on.
Read `CLAUDE.md` next (the rules), then the memory index the harness loads (`~/.claude/projects/-home-sisyphus-Music-live-2D-animation/memory/MEMORY.md`, same machine).

## What this is
A free, cloud-rendered 2D explainer pipeline: one hand-labelled `<genre>/videos/<id>/script.json` per video -> narration
(Kokoro + Whisper) and rendering (Playwright + FFmpeg) on GitHub Actions -> a GitHub release of mp4s.
Three channels: `jesus` (genre `gospel`, 10 scripts), `osho` (`zen`, 10), `lore` (superheroes, 2).
Goal: lift quality from ~6/10 to 10/10.

## Hard rules (the user's, never break)
- No paid APIs or tools. No heavy local compute: no local rendering, TTS, Whisper or FFmpeg. Heavy work runs on runners.
  Local headless Chrome is killed for lack of memory on this machine: preview on the runner (workflow 2 `preview=true`).
- `retention-days: 1` on every artifact. Never commit mp4/wav/png/manifest.json/storyboard.json.
- Scratch files in `~/.cache/2d-anim-scratch` (not /tmp). The user's email is private: never send it anywhere.
- Commit only when asked; commit messages end with `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.
- Ask before rendering (unless the user asked for the render). Don't depict Osho as a character (one exception the
  user approved on 2026-12-12: `zen/videos/the-life-of-osho`, an original cartoon, documented facts only).
- The user likes short, plain replies that end with what was skipped and the risks (ponytail mode).
- GateGuard hooks block the first edit of each file and destructive commands until you state the facts (importers,
  affected functions, the user's instruction verbatim). State them, then retry.

## Where things live
| What | Where |
|---|---|
| Scripts (authored) | `<genre>/videos/<id>/script.json` (validated by `schemas/script_schema.py`) |
| Script sources (DSL) | `<genre>/videos/<id>/script.s` -> `python schemas/compose.py <path>` -> `script.json` (older videos: script.json only; their old sources are in `~/.cache/2d-anim-scratch/scripts/`) |
| Python venv | `~/.cache/2d-anim-scratch/venv/bin/python` |
| Engine | `engine/adapt.py` (script + timing -> manifest), `engine/stage.html` (renderer, THEMES = looks), `engine/qa.py` |
| Tests | `tests/test_pipeline.py` (all scripts: validate, build, QA, nothing unseen, no skipped actions) |
| Style reference | `~/.cache/2d-anim-scratch/ref/lemo-opuscar/styles/{gilded-illumination,ink-wash,halftone-dossier}/STYLE.md` |
| Knowledge graph | `graphify-out/` (if present: query it before raw searching) |

DSL line tokens: `a=` actors, `d=who:act[:arg]` actions, `e=` emotions, `o=` offscreen/waiver, `m=who:walk:x` moves,
`in=`/`out=` entrances/exits, `q=ask:/pause:` prompts, `g=map:Place`, `p=` pause, `k=` intensity; `by>to` speaker/addressee.

## Verify loop (after any script or engine change)
```bash
cd "/home/sisyphus/Music/live/2D animation"
~/.cache/2d-anim-scratch/venv/bin/python tests/test_pipeline.py          # must be OK
# rebuild a narrated video's manifest on its real timing + QA (videos with beats.json):
~/.cache/2d-anim-scratch/venv/bin/python -c "import sys,json; sys.path[:0]=['engine','schemas']; import adapt,qa; v='the-prodigal-son'; m,_=adapt.build(v); json.dump(m,open(f'gospel/videos/{v}/manifest.json','w')); print([i for i in qa.check(m) if i[0]=='ERROR'][:3], len(qa.unseen(m)))"
# QA every film on synthetic timing (and 'real' for one with matching beats.json), the per-shot view of one scene:
~/.cache/2d-anim-scratch/venv/bin/python ~/.cache/2d-anim-scratch/fq.py <video> [real]
~/.cache/2d-anim-scratch/venv/bin/python ~/.cache/2d-anim-scratch/sc.py <video> <scene id> ...
# see every line as Codex will (on the runner), then have Codex judge it:
gh workflow run 2_render_video.yml --ref v2-skills -f video=<id> -f test_mode=false -f preview=true
gh run download <run> -n lines-<id> -D review/out/<id>/lines_<run>
~/.cache/2d-anim-scratch/venv/bin/python review/lines.py check <run> <id>
```

## Render and release (GitHub Actions, repo Aayush-13-cpu/2D-Animations)
```bash
gh workflow run 3_make_video.yml -f video=the-prodigal-son      # narrate + render one video (~25-40 min)
gh run list --workflow 3_make_video.yml --limit 3               # note the run ids
# poll each run by id (a "grep -v completed" loop exits early on a blank reply):
gh run view <run-id> --json status,conclusion
gh workflow run 4_release_videos.yml -f tag=videos-YYYY-MM-DD \
  -f videos="<runid>:the-prodigal-son:jesus-the-prodigal-son <runid>:the-empty-boat:osho-the-empty-boat <runid>:iron-man-is-born:lore-iron-man-is-born"
```
Workflow 3 calls 2 after 1; the final mp4 is the `final-<id>` artifact of that run (1-day retention), so release it the same day.

## Done so far
- 2026-12-06 `ba57fcc`: engagement layer, sound, new props, tighter pacing. Release `videos-2026-12-06` (3 videos).
- 2026-12-07 (this handoff's commit):
  - **Script fidelity:** the validator makes words that handle a named prop need a hold/give/drop, and acted verbs need
    their action. About 95 staging fixes landed across 22 scripts. Named props arrive on their word.
  - **Framing:** `reframe()` keeps every line's speaker, actor and named prop in frame (qa `unseen` 0/3776).
  - **Actions:** 696 scripted actions used to be silently dropped by the "busy" guard. Now every action happens
    (`adapt.SKIPPED` is tested). Figures walk forwards.
  - **Prop handling:** pick-up walks over, bends and lifts on the verb. Give goes hand to hand. Drop falls and bounces.
  - **Looks (stage.html THEMES):**
    - Gospel: gilded illumination.
    - Zen: ink wash, with figures on twos, ink-bloom scene changes and mist.
    - Lore: halftone print comic.
  - The three videos (the-prodigal-son, the-empty-boat, iron-man-is-born) were re-rendered with all of this. See the
    newest `videos-*` release.

- 2026-12-07 (later), engine V2: restrained camera (moves in 11-26% of shots, was 100%), scripted actions no longer
  wait for automatic gestures, eyes on the speaker, zen mist on ones, lore drifting clouds, and motion QA in workflow 2
  (identical frames, freezedetect, frame count, `frames=` benchmark windows). Release `videos-2026-12-07` holds the
  pre-V2 renders. Benchmark windows: prodigal 2394-2994, empty-boat 7861-8461, iron-man 3176-3776.

## Next (in order)
1. **Watch the new release with the user and collect notes.** Check each look in motion: the gold light band, the zen
   twos and blooms, the comic misregistration. Check give/pick-up/drop timing.
2. **2.5D camera depth (asked for, not started).**
   - Per-layer parallax scale on zoom: far layers zoom less.
   - A foreground occluder layer at about 1.4x.
   - Depth of field on `focus` shots: the planner already sets `focus` on close/reaction/insert/push.
   - A subtle roll or dolly on dramatic beats. This needs a Camera `roll` in `schemas/manifest_schema.py` plus stage.html support.
   - Zoomed SVG filters are slow on runners: keep blurs cheap.
3. **Style extras skipped so far:**
   - Line boil (comic) and brush-texture edges (zen); both are filter-heavy.
   - White-lead dot triads on gospel art; these need build_cutout.py asset changes.
   - Rubber-stamp year cards for lore.
   - Handscroll right-to-left pans for zen journeys.
4. **Render the other 19 scripts.** `./generate.py --per-channel N` queues them. Ask the user first.

## Gotchas
- `adapt.build()` returns `(manifest, notes)`, not just the manifest.
- Prop ids in a manifest are `<scene>-p<j>-<art>`; people are `<scene>-<who>`.
- Runner reruns reuse the old workflow YAML; apt can hang on runners (see memory `runner-pitfalls`).
- chrome-devtools MCP may fail to connect. The headless Chrome command above is the fallback.
