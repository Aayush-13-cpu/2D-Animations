"""Apply a checker's script edits (review/out/<id>/edits.json, from review/fidelity.md) to <genre>/videos/<id>/script.json.

python review/apply_edits.py <video-id> [--skip i,j]   (i, j: indexes into edits.json to leave out)

Each edit sets fields on one line (ln) or one scene (ln null). A scene's "props" are merged by id/art (a checker's
partial list adds, it never deletes); null deletes a field. An edit the script validator rejects is dropped and
reported, so a bad suggestion can never break a script. Writes the script only if at least one edit applied.
"""
from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "schemas"))
import script_schema as SS  # noqa: E402


SCENE_FIELDS = {"props", "sky", "cast", "place", "fx"}  # always the scene's, whichever line the edit names


def apply(script: dict, e: dict) -> None:
    sc = script["chapters"][e["ch"]]["scenes"][e["sc"]]
    for k, v in e["set"].items():
        target = sc if e.get("ln") is None or k in SCENE_FIELDS else sc["lines"][e["ln"]]
        if v is None:
            target.pop(k, None)
        elif k == "props":
            have = {p.get("id") or p["art"]: p for p in sc.get("props", [])}
            for p in v:
                have[p.get("id") or p["art"]] = {**have.get(p.get("id") or p["art"], {}), **p}
            sc["props"] = list(have.values())
        elif k in ("action", "move", "emotion") and isinstance(v, dict):
            target[k] = {**target.get(k, {}), **v}  # one actor's new action leaves the others' in place
        else:
            target[k] = v


def main() -> int:
    a = sys.argv[1:]
    if not a:
        print(__doc__, file=sys.stderr)
        return 2
    video, skip = a[0], {int(x) for x in (a[a.index("--skip") + 1].split(",") if "--skip" in a else [])}
    path = SS.video_dir(video, ROOT) / "script.json"
    edits = json.loads((ROOT / "review" / "out" / video / "edits.json").read_text(encoding="utf-8"))
    script, done = json.loads(path.read_text(encoding="utf-8")), 0
    for i, e in enumerate(edits):
        if i in skip:
            print(f"skip {i}: {e['why']}")
            continue
        trial = copy.deepcopy(script)
        try:
            apply(trial, e)
            SS.FORMATS[trial["format"]].model_validate(trial)  # the genre's own format, as SS.load checks it
        except Exception as err:  # noqa: BLE001 - any rejection: keep the script as it was
            why = [x.strip() for x in str(err).splitlines() if x.strip() and "errors.pydantic.dev" not in x]
            print(f"REJECTED {i} ({e['ch']},{e['sc']},{e.get('ln')}) {e['why'][:60]}: {' | '.join(why[1:3])[:220]}")
            continue
        script, done = trial, done + 1
    if done:
        path.write_text(json.dumps(script, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"{video}: {done}/{len(edits)} edits applied")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
