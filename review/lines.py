"""Every scripted line on trial: is it acted out on screen, on time, with its props? The runner draws, Codex judges.

python review/lines.py plan  <video>                    frames to draw, comma-separated            (runner, workflow 2 preview)
python review/lines.py strip <video> <frames> <out>     one strip a line (4 moments) + lines.json  (runner)
python review/lines.py check <run-id> <video> [at ...]  Codex judges the strips of a preview run   (local, decode only)
    -> review/out/<id>/lines.json (verdicts) and lines.md (what fails, worst first); exit 1 while any line fails.
    A line whose picture did not change keeps its verdict, so a re-check only pays for what was touched.
"""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import textwrap
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "engine"), str(ROOT / "schemas"), str(ROOT / "review")]
import adapt  # noqa: E402

SS = adapt.SS
MOMENTS = (0.12, 0.37, 0.63, 0.88)  # of a line; the nearest one moves to where a scripted action has landed
LANDED = 14  # frames from an action's first beat to its pose
LATER = {"give": 32, "throw": 26, "fall": 20, "embrace": 18, "hug": 18}  # these take longer to arrive
W, H = 480, 270
BATCH = 14  # strips per Codex call
STR = {"type": "string"}
VERDICT = {"type": "object", "additionalProperties": False, "required": ["lines"], "properties": {"lines": {"type": "array", "items": {
    "type": "object", "additionalProperties": False,
    "required": ["at", "pass", "severity", "spec", "problem", "fix"],
    "properties": {"at": STR, "pass": {"type": "boolean"}, "severity": {"type": "string", "enum": ["none", "low", "medium", "high"]},
                   "spec": {"type": "string", "enum": ["none", "acted", "timing", "props", "interaction", "place", "picture"]},
                   "problem": STR, "fix": STR}}}}}
ASK = """You are the CHECKER of a 2D explainer pipeline: nothing ships until every line carries your approval. Claude fixes what you fail.
Each attached image is one scripted line: four moments in order (start, two in the middle, end), the words being spoken
under each moment (the word at that instant in [brackets]), the line's id and full text on top. What the script asked for:
{lines}
Judge every line on these specs; the art style ({style}) is deliberate, judge craft:
- acted: the pictures show what the words say (the deed, the thing, the people, the feeling). A metaphor, a question or a
  summary may be carried by people who visibly react to it. Nobody named in the line may be missing without reason
  ("offscreen" lists what the script waives).
- timing: the deed happens at its word, not a line early or late.
- props: each rests on the ground, on furniture or in a hand, at a believable size; none floats, doubles, or hides a face.
- interaction: people in the same picture deal with each other (look, reach, touch, react); none stares away for no reason.
- place: the set, the sky and the dress fit the words and the period.
- picture: no broken or crossed limb, no head cut by the frame edge, no one standing inside another person or a thing, the
  subject is easy to see, nothing empty.
Judge only what is in the pictures. pass=true when an ordinary viewer would follow the line from the picture and see nothing
wrong; small matters of taste pass. For a failed line: severity (high = the viewer is misled or sees a mistake, medium =
the line is not really acted, low = polish), the one spec that fails worst, the problem as seen (say which moment), and a
fix in one exact sentence (which person or prop does what, where, on which word). For a passed line use "none" and "".
Answer for exactly these ids, each once: {ids}. Do not run commands, do not read files."""


def moments(video: str) -> list[dict]:
    """Each line of a video: its id, words, what the script asks for, and the four frames that prove it."""
    m, notes = adapt.build(video)
    words = json.loads((SS.video_dir(video, ROOT) / "timestamps.json").read_text(encoding="utf-8"))["words"]
    out = []
    for b, sc in zip(SS.beats(SS.load(video)), m["scenes"]):
        for n, (ln, at) in enumerate(zip(b["lines"], sc["lines"])):
            f0, f1 = at["start_frame"], at["end_frame"]
            pick = [f0 + round(k * (f1 - f0)) for k in MOMENTS]
            done = [(a[0], a[3] + LATER.get(a[1].partition(":")[0], LANDED)) for a in adapt.ACTED] + [(i, f + LANDED) for i, f in adapt.CROWD_ACTS]
            done += [(sc["id"] + "-", t["enter_frame"] + 10) for t in sc["text"] if t.get("graphic") == "stamp"]
            done += [(sc["id"] + "-", t["marks"][-1] + 12) for t in sc["text"] if t.get("marks")]  # a card's last item, once it is up
            for id_, g in done:
                if id_.startswith(sc["id"] + "-") and f0 <= g < f1 + 20:  # (one on the last word lands just after it)
                    k = min(range(4), key=lambda k: abs(pick[k] - g))
                    pick[k] = g
            rolls = [t["enter_frame"] for t in sc["text"] if t.get("graphic") == "count"]
            pick = [next((r + 10 for r in rolls if r <= f < r + 10), f) for f in pick]  # never mid-roll (stage.html: 9 frames)
            pick = sorted(min(f, sc["end_frame"] - 1) for f in pick)
            said = []
            for f in pick:
                t = f / adapt.FPS
                k = next((k for k, w in enumerate(words) if w["end"] >= t), len(words) - 1)
                said.append(" ".join(f"[{w['word'].strip()}]" if j == k else w["word"].strip()
                                     for j, w in list(enumerate(words))[max(0, k - 4):k + 4]))
            asked = {k: ln[k] for k in ("by", "to", "actors", "emotion", "action", "move", "enter", "exit", "offscreen", "graphic", "cut") if ln.get(k)}
            out.append({"at": f"{sc['id']}l{n + 1:02d}", "say": ln["say"], "frames": pick, "said": said,
                        "script": {"place": f"{b['place']} {b['sky']}", "props": [p["art"] for p in b["props"]], **asked}})
    return out


def strip(video: str, frames: Path, out: Path) -> None:
    from PIL import Image, ImageDraw, ImageFont
    font = {s: ImageFont.truetype(str(ROOT / "assets" / "fonts" / "Inter.ttf"), s) for s in (15, 19)}
    out.mkdir(parents=True, exist_ok=True)
    lines = moments(video)
    for ln in lines:
        head = textwrap.wrap(f"{ln['at']}   {ln['say']}", 190)[:3]
        top = 8 + 24 * len(head)
        im = Image.new("RGB", (4 * W, top + H + 26), "#16161a")
        d = ImageDraw.Draw(im)
        for k, row in enumerate(head):
            d.text((8, 4 + 24 * k), row, "#ffffff", font[19])
        for k, f in enumerate(ln["frames"]):
            with Image.open(frames / f"frame_{f:06d}.png") as png:
                im.paste(png.convert("RGB").resize((W, H), Image.LANCZOS), (k * W, top))
            d.text((k * W + 6, top + H + 4), ln["said"][k][:62], "#ffd24a", font[15])
        im.save(out / f"{ln['at']}.jpg", quality=86)
    (out / "lines.json").write_text(json.dumps(lines, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"{len(lines)} lines -> {out}")


def judge(batch: list[dict], d: Path, out: Path, style: str) -> list[dict]:
    ids = [ln["at"] for ln in batch]
    asked = "\n".join(json.dumps({"at": ln["at"], "words": ln["say"], **ln["script"]}, ensure_ascii=False) for ln in batch)
    answer = out / f"_{ids[0]}.json"
    answer.unlink(missing_ok=True)
    cmd = ["codex", "exec", "-s", "read-only", "-C", str(d), "--skip-git-repo-check",
           "--output-schema", str(out / "_schema.json"), "-o", str(answer)]
    for i in ids:
        cmd += ["-i", str(d / f"{i}.jpg")]
    for _ in range(2):  # a dropped connection or a missing id: ask once more
        r = subprocess.run([*cmd, "-"], input=ASK.format(lines=asked, style=style, ids=", ".join(ids)), capture_output=True, text=True)
        try:
            got = {v["at"]: v for v in json.loads(answer.read_text(encoding="utf-8"))["lines"]}
        except (OSError, ValueError, KeyError):
            got = {}
        if set(ids) <= set(got):
            answer.unlink()
            return [got[i] for i in ids]
    raise RuntimeError(f"Codex gave no full verdict for {ids[0]}..{ids[-1]}: {r.stderr[-400:]}")


def check(run: str, video: str, only: list[str]) -> int:
    out = ROOT / "review" / "out" / video
    d = out / f"lines_{run}"
    if not (d / "lines.json").exists():
        subprocess.run(["gh", "run", "download", run, "-n", f"lines-{video}", "-D", str(d)], cwd=ROOT, check=True)
    (out / "_schema.json").write_text(json.dumps(VERDICT))
    lines = json.loads((d / "lines.json").read_text(encoding="utf-8"))
    style = adapt.SS.load(video).style
    book = out / "lines.json"
    old = {v["at"]: v for v in json.loads(book.read_text(encoding="utf-8"))} if book.exists() else {}
    sha = {ln["at"]: hashlib.sha1((d / f"{ln['at']}.jpg").read_bytes()).hexdigest()[:16] for ln in lines}
    todo = [ln for ln in lines if (ln["at"] in only if only else old.get(ln["at"], {}).get("sha") != sha[ln["at"]])]
    done = {at: v for at, v in old.items() if v.get("sha") == sha.get(at)}  # a verdict on an older picture counts for nothing
    batches = [todo[k:k + BATCH] for k in range(0, len(todo), BATCH)]
    with ThreadPoolExecutor(3) as pool:
        for got in pool.map(lambda b: judge(b, d, out, style), batches):
            done.update({v["at"]: {**v, "sha": sha[v["at"]]} for v in got})
            book.write_text(json.dumps([done[a] for a in sha if a in done], indent=1, ensure_ascii=False), encoding="utf-8")
            print(f"  judged {got[0]['at']}-{got[-1]['at']}: {sum(not v['pass'] for v in got)} of {len(got)} fail", flush=True)
    say = {ln["at"]: ln["say"] for ln in lines}
    bad = sorted((v for v in done.values() if not v["pass"]), key=lambda v: (["high", "medium", "low", "none"].index(v["severity"]), v["at"]))
    report = [f"# {video}: {len(done) - len(bad)} of {len(say)} lines approved by Codex (preview run {run})", ""]
    report += [f"- **{v['at']}** {v['severity']} / {v['spec']}: {v['problem']}\n  - words: {say[v['at']]}\n  - fix: {v['fix']}" for v in bad]
    (out / "lines.md").write_text("\n".join(report) + "\n", encoding="utf-8")
    print(report[0][2:], "->", (out / "lines.md").relative_to(ROOT))
    return 1 if bad or len(done) < len(say) else 0


def main() -> int:
    mode, *a = sys.argv[1:] or [""]
    if mode == "plan" and len(a) == 1:
        print(",".join(map(str, sorted({f for ln in moments(a[0]) for f in ln["frames"]}))))
    elif mode == "strip" and len(a) == 3:
        strip(a[0], Path(a[1]), Path(a[2]))
    elif mode == "check" and len(a) >= 2:
        return check(a[0], a[1], a[2:])
    else:
        print(__doc__, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
