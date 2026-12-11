# gospel reference: the video this channel (jesus) is made to match

| File | What it is | In git |
|---|---|---|
| `<any name>.mp4` | the target video: the look and pacing every gospel video aims at | no (`*.mp4` is ignored) |
| `script.txt` | the target's narration, to study how it is written | no (someone else's text) |
| `brief.md` | how to write our gospel scripts like the target: length, structure, sentences, staging | yes |
| `target.json` | the target's measured numbers and the bars a render must reach (the gate) | yes |

## Changing the target
1. Put the new video here (any `.mp4` name).
2. Its narration: `yt-dlp --skip-download --write-auto-subs --sub-langs en --sub-format vtt <url>` (captions only),
   cleaned to plain text in `script.txt`. If the video has no captions, transcribe it on a runner, never locally.
3. Measure it (decode only): `python review/study.py <video.mp4> review/out/study --name reference`, then copy its
   numbers into `reference` in `target.json`. `gate` holds how close a render must come (x min / x max) and
   `allowance` scales that for this genre.
4. Update `brief.md` from the new script and change the engine (`engine/adapt.py`: PACE, DRIFT, MOVE for "gospel")
   until workflow 2's gate table passes on a full render.

Every full render is graded against `target.json` (`review/gate.py`, in workflow 2's summary).
The best gospel script so far, a model for new ones: `gospel/videos/the-good-samaritan/script.json`.
