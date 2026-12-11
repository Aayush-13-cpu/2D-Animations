"""Review council: three AIs make one video better. Claude builds, Codex and agy (Antigravity) check and instruct.

python review/council.py <video-id> <final.mp4> [--ref <reference.mp4>] [--only codex|agy]

1. evidence   review/out/<id>/: audit.json (review/audit.py: what the words name that the picture lacks),
              shots.json (each sampled still: time, scene, shot, subject, the words spoken) and sheet_*.jpg
              (4x3 numbered stills from the finished video), ref_*.jpg (the same from the reference)
2. codex      reads script, manifest notes, audit and engine code: is the script fully staged? (props, interaction,
              places, time) -> codex.md, findings with exact engine/script edits for Claude
3. agy        looks at the sheets beside the reference sheets: is it as good as the reference? (staging, depth,
              camera, interaction, environment, clarity) -> agy.md, findings with exact edits for Claude
Claude reads both, implements, re-renders, and runs the council again on the new video.
Stills are fast seeks into a finished file (decode only): nothing is rendered locally.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "engine"), str(ROOT / "schemas"), str(ROOT / "review")]
import adapt  # noqa: E402
import audit  # noqa: E402

# headless agy auto-denies every tool; allow only looking (shell commands and writes stay denied). Not --mode plan:
# that mode answers with a plan file instead of the review.
AGY_READ_ONLY = json.dumps({"permissions": {"allow": ["read_file(*)", "view_file(*)", "list_dir(*)", "grep_search(*)", "find_by_name(*)"]}})
TILE, COLS, ROWS = (480, 270), 4, 3
ASK = """Answer as a ranked list of at most {n} findings, most harmful to the viewer first. Each finding:
### <n>. <short title>  [severity: high|medium|low]
- where: <tile numbers / scene ids / line ids>
- evidence: <what you see or read>
- instruction for Claude: <one exact, implementable change: file, function or script line, and what to set>
Prefer fixes in the engine (engine/adapt.py, engine/stage.html) that fix every video over one-off edits; say when a
script.json edit is the right fix (the scripts are authored, every line labels speaker, actors, emotion, action).
Do not modify any file."""


def stills(mp4: Path, times: list[float], out: Path, stem: str) -> list[Path]:
    """One frame per time (fast seek), tiled 4x3 with its number burned in."""
    out.mkdir(parents=True, exist_ok=True)
    frames = []
    font = ROOT / "assets" / "fonts" / "Inter.ttf"
    for k, t in enumerate(times):
        f = out / f"_{stem}_{k:03d}.jpg"
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", f"{t:.2f}", "-i", str(mp4), "-frames:v", "1",
                        "-vf", f"scale={TILE[0]}:{TILE[1]},drawtext=fontfile='{font}':text='{k}':x=8:y=6:fontsize=28:"
                        "fontcolor=white:box=1:boxcolor=black@0.6", "-q:v", "4", str(f)], check=True)
        frames.append(f)
    sheets = []
    per = COLS * ROWS
    for s in range(0, len(frames), per):
        sheet = out / f"{stem}_{s // per + 1}.jpg"
        lst = out / "_list.txt"
        lst.write_text("".join(f"file '{p}'\n" for p in frames[s:s + per]))
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst),
                        "-vf", f"tile={COLS}x{ROWS}", "-frames:v", "1", "-q:v", "4", str(sheet)], check=True)
        sheets.append(sheet)
    for p in frames:
        p.unlink()
    (out / "_list.txt").unlink(missing_ok=True)
    return sheets


def evidence(video: str, mp4: Path, ref: Path | None, out: Path, n: int = 48) -> dict:
    m, notes = adapt.build(video)
    pick = notes[:: max(1, len(notes) // n)][:n]  # spread over the whole film
    shots = [{"tile": k, "time": round((s["start"] + s["end"]) / 2, 2), "shot": s["shot"], "subject": s.get("subject"),
              "why": s.get("why"), "say": s.get("say", "")} for k, s in enumerate(pick)]
    (out / "shots.json").write_text(json.dumps(shots, indent=1), encoding="utf-8")
    (out / "audit.json").write_text(json.dumps(audit.audit(video), indent=1), encoding="utf-8")
    (out / "notes.json").write_text(json.dumps(notes, indent=1), encoding="utf-8")  # every shot: kind, why, words
    sheets = stills(mp4, [s["time"] for s in shots], out, "sheet")
    refs = []
    if ref:
        dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(ref)],
                                   capture_output=True, text=True).stdout)
        refs = stills(ref, [30 + k * (dur - 60) / 23 for k in range(24)], out, "ref")
    return {"sheets": sheets, "refs": refs}


def run_codex(video: str, out: Path) -> None:
    prompt = f"""You are the script-fidelity checker in a three-AI animation pipeline (Claude implements; you and
Antigravity review). Repo: a deterministic 2D explainer engine. <genre>/videos/{video}/script.json is the authored script
(chapters -> scenes with place/sky/cast/props -> lines with say/by/actors/emotion/action). engine/adapt.py turns it
into a manifest (shots, staging); engine/stage.html draws it. Read CLAUDE.md first.
Evidence in {out}: audit.json (automatic gaps: missing prop / missing place / no interaction / time shift; it has
false positives, judge each), notes.json (every shot: kind, why, words spoken), shots.json.
The user's demands: every script line perfectly represented; no prop the words name is missing; characters interact
when the script demands it; the environment changes with the story and with time ("years later", night, a new place);
storytelling dynamic, like a top explainer channel (cuts every ~2 s, a visual for every sentence).
Judge how far this video is from that, and what the ENGINE lacks to get there (e.g. cutaway shots that show a named
place or thing, interaction staging, time-of-day changes), plus the script edits it needs.
{ASK.format(n=15)}"""
    with open(out / "codex.log", "w") as log:
        subprocess.run(["codex", "exec", "-s", "read-only", "-C", str(ROOT), "-o", str(out / "codex.md"), prompt],
                       stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT, check=False)


def run_agy(video: str, out: Path, ev: dict) -> None:
    sheets = ", ".join(p.name for p in ev["sheets"])
    refs = ", ".join(p.name for p in ev["refs"])
    prompt = f"""You are the visual checker in a three-AI animation pipeline (Claude implements; you and Codex
review). In this folder: {sheets} are numbered stills (4x3 per sheet, number top-left) sampled across our finished
video "{video}"; shots.json says, per number, the shot kind, its subject and the words being spoken. {refs} are stills
from the REFERENCE video the user wants to match (a top 2D explainer channel). Our three channels deliberately have
their own looks (gospel = gilded illumination, zen = Chinese ink wash, lore = halftone comic): do not ask to copy the
reference's art style, but match its craft: how fully each sentence is shown on screen, staging and interaction
between characters, sets that change with the story, depth (foreground / midground / background), camera framing and
motion, props, clarity of what each shot is about.
Open the .jpg and .json files with your file-viewing tool; do not run any shell command or write any file;
your final answer is the review itself.
Compare tile by tile with what is being said. Where does our video fail to show what the words say, look static or
empty, stage people without interaction, or fall short of the reference?
{ASK.format(n=15)}"""
    r = subprocess.run(["agy", "-p", prompt, "--add-dir", str(out), "--settings", AGY_READ_ONLY, "--print-timeout", "1200s"],
                       cwd=out, stdin=subprocess.DEVNULL, capture_output=True, text=True, check=False)
    (out / "agy.log").write_text(r.stderr, encoding="utf-8")
    (out / "agy.md").write_text(r.stdout, encoding="utf-8")


def main() -> int:
    args = sys.argv[1:]
    if len(args) < 2:
        print(__doc__, file=sys.stderr)
        return 2
    video, mp4 = args[0], Path(args[1])
    ref = Path(args[args.index("--ref") + 1]) if "--ref" in args else None
    only = args[args.index("--only") + 1] if "--only" in args else None
    out = ROOT / "review" / "out" / video
    out.mkdir(parents=True, exist_ok=True)
    ev = evidence(video, mp4, ref, out)
    print(f"evidence: {len(ev['sheets'])} sheets, {len(ev['refs'])} reference sheets in {out}", flush=True)
    if only in (None, "codex"):
        run_codex(video, out)
        print(f"codex -> {out / 'codex.md'}", flush=True)
    if only in (None, "agy"):
        run_agy(video, out, ev)
        print(f"agy -> {out / 'agy.md'}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
