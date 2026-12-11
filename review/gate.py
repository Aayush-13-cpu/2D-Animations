"""The reference gate: how near a render is to its genre's target video, metric by metric (<genre>/reference/target.json).

python review/gate.py <study.json> <genre> [--strict]   -> a table on stdout + gate.json beside study.json
A metric passes at reference x min (or under reference x max); `allowance` scales a bar for a calmer genre
(zen: a min bar x allowance < 1, a max bar x allowance > 1). --strict exits 1 when any metric fails (workflow 2 does not use it).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GENRES = ("gospel", "zen", "lore")


def target(genre: str) -> dict:
    return json.loads((ROOT / genre / "reference" / "target.json").read_text())


def gate(study: dict, genre: str) -> dict:
    t = target(genre)
    ref, allow = t["reference"], t.get("allowance", {})
    rows = []
    for k, rule in t["gate"].items():
        a, v = allow.get(k, 1.0), study.get(k)
        if "min" in rule:
            bar = ref[k] * rule["min"] * a
            ok = v is not None and v >= bar
        else:
            bar = ref[k] * rule["max"] * a
            ok = v is not None and v <= bar
        rows.append({"metric": k, "ours": v, "reference": ref[k], "bar": round(bar, 3), "need": "min" if "min" in rule else "max", "pass": ok})
    return {"genre": genre, "pass": all(r["pass"] for r in rows), "rows": rows}


def table(g: dict) -> str:
    out = [f"reference gate ({g['genre']}): {'PASS' if g['pass'] else 'FAIL'}",
           f"{'metric':38} {'ours':>8} {'bar':>8} {'ref':>8}"]
    for r in g["rows"]:
        out.append(f"{r['metric']:38} {r['ours']!s:>8} {('>=' if r['need'] == 'min' else '<=') + str(r['bar']):>8} {r['reference']!s:>8}  {'ok' if r['pass'] else 'FAIL'}")
    return "\n".join(out)


if __name__ == "__main__":
    a = sys.argv[1:]
    p = Path(a[0])
    g = gate(json.loads(p.read_text()), a[1])
    p.with_name("gate.json").write_text(json.dumps(g, indent=1))
    print(table(g))
    raise SystemExit(1 if "--strict" in a and not g["pass"] else 0)
