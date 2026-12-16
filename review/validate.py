"""Codex as checker and validator: is a finished render as near the reference as it can be, and what must change?

python review/validate.py <render-run-id> <video-id> [--no-codex]

1. fetches the render's stills-<id> artifact (stills, study.json, study_motion.jpg: workflow 2 makes them)
2. review/gate.py: every metric against the reference bars (<genre>/reference/target.json) -> gate.json
3. Codex (read-only) reads the gate, the study numbers, our motion sheet beside the reference's, a still tile and the
   engine code, and returns a verdict: PASS, or the ranked engine changes that close each failing gap
   -> review/out/<id>/verdict.md. Claude implements them, re-renders, and runs this again until Codex says PASS.
Decode only: nothing is rendered locally.
"""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "review"))
import gate  # noqa: E402


def fetch(run: str, video: str, out: Path) -> Path:
    d = out / f"run_{run}"
    if not (d / "study.json").exists():
        shutil.rmtree(d, ignore_errors=True)
        subprocess.run(["gh", "run", "download", run, "-n", f"stills-{video}", "-D", str(d)], cwd=ROOT, check=True)
    return d


def tile(stills: Path, out: Path) -> Path:  # 30 stills in a 6x5 sheet
    pngs = sorted(stills.glob("still_*.png"))
    pick = pngs[:: max(1, len(pngs) // 30)][:30]
    lst = out / "_tile.txt"
    lst.write_text("".join(f"file '{p}'\n" for p in pick))
    sheet = out / "stills_sheet.jpg"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst),
                    "-vf", "scale=320:180,tile=6x5", "-frames:v", "1", "-q:v", "4", str(sheet)], check=True)
    lst.unlink()
    return sheet


def main() -> int:
    a = sys.argv[1:]
    if len(a) < 2:
        print(__doc__, file=sys.stderr)
        return 2
    run, video = a[0], a[1]
    out = ROOT / "review" / "out" / video
    out.mkdir(parents=True, exist_ok=True)
    genre = json.loads((next(ROOT.glob(f"*/videos/{video}")) / "script.json").read_text())["format"].split("/")[0]
    d = fetch(run, video, out)
    g = gate.gate(json.loads((d / "study.json").read_text()), genre)
    (out / "gate.json").write_text(json.dumps(g, indent=1))
    print(gate.table(g), flush=True)
    if "--no-codex" in a:
        return 0
    images = [d / "study_motion.jpg", tile(d, out)]
    ref_motion = ROOT / "review" / "out" / "study" / f"ref_{genre}_motion.jpg"  # study.py on <genre>/reference/*.mp4 --name ref_<genre>
    if ref_motion.exists():
        images.append(ref_motion)
    prompt = f"""You are the CHECKER and VALIDATOR of a 2D explainer pipeline; Claude implements what you decide.
Goal: every future video as near as possible to the reference (a top 2D explainer channel), measured and seen.
Read CLAUDE.md, then engine/adapt.py (plan_coverage, drift, perform, talk_pose, stresses) and engine/stage.html.
Measured (review/study.py, same code on both): the gate for "{video}" ({genre}) is
{gate.table(g)}
Full numbers: {json.dumps(json.loads((d / 'study.json').read_text()))}
Attached images: 1) our motion sheet (8 moments x 8 frames 1/8 s apart), 2) 30 stills across our video,
3) the reference's motion sheet. Our genres keep their own art style (gospel gilded, zen ink wash, lore halftone
comic): judge craft, not style - motion inside the frame, acting, camera, cut rhythm, frame use, staging, clarity.
Answer in this form:
VERDICT: PASS or FAIL
Then at most 8 ranked findings, biggest gap first:
### <n>. <title>  [metric it moves, expected effect]
- evidence: <number or image detail>
- instruction for Claude: <one exact change: file, function, constant and value; engine changes that lift every video
  first, script edits only when a script is wrong>
Say PASS only when every gate metric passes AND the stills show nothing a viewer would find worse than the reference.
Do not modify any file."""
    cmd = ["codex", "exec", "-s", "read-only", "-C", str(ROOT), "-o", str(out / "verdict.md")]
    for p in images:
        cmd += ["-i", str(p)]
    (out / "verdict.md").unlink(missing_ok=True)  # an earlier run's verdict must never pass for this one
    with open(out / "verdict.log", "w") as log:
        subprocess.run(cmd + ["--", prompt], stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT, check=False)
    v = out / "verdict.md"
    print(v.read_text() if v.exists() and v.stat().st_size else f"codex gave no verdict: see {out / 'verdict.log'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
