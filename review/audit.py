"""Script fidelity audit: what each line's words name that the picture does not show.

python review/audit.py <video-id> [--json out.json]

Per line of videos/<id>/script.json (no timing or render needed):
  missing prop   the words name a thing we have art for (assets/props, adapt.PROP_WORDS synonyms) that is not in the scene
  missing place  the words name a place we have a set for (assets/backgrounds) other than the scene's own
  no interaction a line with 2+ actors where no actor does anything to another (give/embrace/... or a move toward)
  time shift     the words mark a jump in time ("years later", a year, "as a child", "that night") with no change of sky
                 or place from the scene before
Feeds the review council (review/council.py): the checkers start from these facts.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "engine"), str(ROOT / "schemas")]
import adapt  # noqa: E402

PROPS = {p.stem for p in (ROOT / "assets" / "props").glob("*.svg")}
PLACES = {p.name for p in (ROOT / "assets" / "backgrounds").iterdir() if p.is_dir()}
PLACE_WORDS = {"cave": r"caves?|caverns?", "mountain": r"mountains?|peaks?|summit", "hills": r"hills?|hillside",
               "city": r"city|cities|streets?", "sea": r"seas?|ocean|waves", "river": r"rivers?|stream|banks?",
               "desert": r"desert|wilderness|plain", "town": r"towns?|village", "palace": r"palace|court",
               "throne": r"throne ?room", "garden": r"garden|orchard", "field": r"fields?|farm", "forest": r"forest|woods",
               "room": r"room|house|home", "hall": r"hall", "lab": r"lab|laboratory", "cosmos": r"space|stars|universe|galaxy",
               "castle": r"castle|fortress", "isle": r"island|isle", "metro": r"subway|metro|station"}
TOUCH = re.compile(r"^(give|hand|take|embrace|hug|help|lift|carry|hit|strike|punch|push|pull|kneel|heal|touch|lead|bless|wash|reach|grab|fight|bandage|pour)", re.I)
TIME = re.compile(r"\b(years? later|months? later|days? later|the next (day|morning)|that night|at dawn|by evening|"
                  r"long ago|years? (before|earlier)|as a (boy|girl|child)|in (the )?(1[0-9]{3}|20[0-9]{2})|decades?|centuries)\b", re.I)


def words_hit(text: str, rx: str) -> bool:
    return any(re.fullmatch(rx, w) for w in re.findall(r"[a-z']+", text.lower()))


def audit(video: str) -> list[dict]:
    s = json.loads((ROOT / "videos" / video / "script.json").read_text(encoding="utf-8"))
    vocab = {**{p: re.escape(p) + "s?" for p in PROPS}, **adapt.PROP_WORDS}
    out, prev = [], None
    for ci, ch in enumerate(s["chapters"]):
        for si, sc in enumerate(ch["scenes"]):
            have = {p["art"] for p in sc.get("props", [])}
            here = (sc["place"], sc.get("sky"))
            for li, ln in enumerate(sc["lines"]):
                at = f"c{ci + 1:02d}s{si + 1:02d}l{li + 1:02d}"
                say = ln["say"]
                for art, rx in vocab.items():
                    if art in PROPS and art not in have and words_hit(say, rx):
                        out.append({"at": at, "kind": "missing prop", "what": art, "say": say})
                for place, rx in PLACE_WORDS.items():
                    if place in PLACES and place != sc["place"] and words_hit(say, rx):
                        out.append({"at": at, "kind": "missing place", "what": place, "say": say})
                acts = ln.get("action") or {}
                if len(ln.get("actors") or []) >= 2 and not any(TOUCH.match(str(a)) or str(a).startswith("walk") for a in acts.values()):
                    out.append({"at": at, "kind": "no interaction", "what": " + ".join(ln["actors"]), "say": say})
                if li == 0 and TIME.search(say) and prev == here:
                    out.append({"at": at, "kind": "time shift", "what": TIME.search(say).group(0), "say": say})
            prev = here
    return out


def main() -> int:
    if len(sys.argv) < 2:
        print(__doc__, file=sys.stderr)
        return 2
    found = audit(sys.argv[1])
    for f in found:
        print(f"{f['at']}  {f['kind']:14} {f['what']:12} | {f['say'][:90]}")
    kinds = {}
    for f in found:
        kinds[f["kind"]] = kinds.get(f["kind"], 0) + 1
    print(f"{sys.argv[1]}: {len(found)} gaps {kinds}")
    if "--json" in sys.argv:
        Path(sys.argv[sys.argv.index("--json") + 1]).write_text(json.dumps(found, indent=1), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
