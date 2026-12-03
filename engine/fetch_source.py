"""Read videos from the content repos (life-of-jesus-video, osho-video, lore-engine's legend videos) via the GitHub CLI. Standard library only,
so both generate.py (on your machine) and workflow 1 (on a runner) use it.

python engine/fetch_source.py list <owner/repo>                       long and short ids, in library order
python engine/fetch_source.py get <owner/repo> <long|short> <id> <out>  normalised source.json for one video

Normalised shape: {"id", "title", "frame": "long"|"short", "channel": "<owner/repo>", "chapters": [{"title", "ref", "beats": [...]}]}, every
beat with a "land" key (Shorts call it "ground"). Long videos keep their chapters; a Short is one chapter.
"""
from __future__ import annotations

import base64
import json
import re
import subprocess
import sys

import lore_source

SHORT_SETS = ["stories_library.json", "stories.json"]  # then any other shorts/stories_*.json, by name (same order as the repos' generate.py)


def gh_api(path: str):
    out = subprocess.run(["gh", "api", path], check=True, capture_output=True, text=True).stdout
    return json.loads(out)


def read_json(repo: str, path: str):
    return json.loads(base64.b64decode(gh_api(f"repos/{repo}/contents/{path}")["content"]))


def long_files(repo: str) -> list[tuple[str, str]]:
    names = sorted(f["name"] for f in gh_api(f"repos/{repo}/contents/longform/videos") if f["name"].endswith(".json"))
    return [(n, re.sub(r"^\d+-", "", n[:-5])) for n in names]


def short_stories(repo: str) -> list[dict]:
    names = [f["name"] for f in gh_api(f"repos/{repo}/contents/shorts") if re.fullmatch(r"stories(_\w+)?\.json", f["name"])]
    ordered = [n for n in SHORT_SETS if n in names] + sorted(n for n in names if n not in SHORT_SETS)
    stories = []
    for n in ordered:
        d = read_json(repo, f"shorts/{n}")
        stories += d["stories"] if isinstance(d, dict) else d
    return stories


def lore_sheets(repo: str) -> dict:  # lore-engine keeps its scripts in an Excel sheet, not JSON
    raw = subprocess.run(["gh", "api", "-H", "Accept: application/vnd.github.raw", f"repos/{repo}/contents/content/lore_content.xlsx"],
                         check=True, capture_output=True).stdout
    return lore_source.read_xlsx(raw)


def is_lore(repo: str) -> bool:
    return repo.endswith("/lore-engine")


def library(repo: str) -> dict:
    if is_lore(repo):
        return lore_source.library(lore_sheets(repo))
    return {"long": [i for _, i in long_files(repo)], "short": [s["id"] for s in short_stories(repo)]}


def normalise_beats(beats: list[dict]) -> list[dict]:
    return [dict(b, land=b.get("land") or b.get("ground")) for b in beats]


def get(repo: str, kind: str, vid: str) -> dict:
    if is_lore(repo):
        return lore_source.get(lore_sheets(repo), repo, kind, vid)
    if kind == "long":
        name = next((n for n, i in long_files(repo) if i == vid), None)
        if not name:
            raise SystemExit(f"{repo}: no long video '{vid}'")
        src = read_json(repo, f"longform/videos/{name}")
        chapters = [dict(ch, beats=normalise_beats(ch["beats"])) for ch in src["chapters"]]
        return {"id": vid, "title": src["title"], "frame": "long", "channel": repo, "chapters": chapters}
    story = next((s for s in short_stories(repo) if s["id"] == vid), None)
    if not story:
        raise SystemExit(f"{repo}: no short '{vid}'")
    return {"id": vid, "title": story["title"], "frame": "short", "channel": repo,
            "chapters": [{"title": story["title"], "ref": story.get("ref", ""), "beats": normalise_beats(story["beats"])}]}


def main(argv: list[str]) -> int:
    if len(argv) == 2 and argv[0] == "list":
        print(json.dumps(library(argv[1])))
        return 0
    if len(argv) == 5 and argv[0] == "get" and argv[2] in ("long", "short") and re.fullmatch(r"[a-z0-9-]+", argv[3]):
        src = get(argv[1], argv[2], argv[3])
        with open(argv[4], "w", encoding="utf-8") as out:
            json.dump(src, out, indent=1)
        print(f"{argv[4]}: {src['frame']} '{src['title']}', {sum(len(c['beats']) for c in src['chapters'])} beats")
        return 0
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
