"""lore-engine's sheet (content/lore_content.xlsx) -> the normalised source.json shape the 2D engine animates.

Only `method = legend` videos are animated (every picture of them is drawn, none comes from comic scans); famous and
public_domain videos stay in lore-engine's own comic format. Standard library only (fetch_source.py runs it locally
and on runners).

A Scenes row is one narration line plus a `visual` prompt and a `characters` list. The 2D engine needs a staged
beat (land, sky, fx, cast), so `stage()` reads the visual prompt: place words pick the land, light words the sky,
the characters column and people words the cast, object words a few props. The narration itself is kept word for
word, but each row is split into its sentences (`split()`), one beat each, so every sentence gets its own shot
design: the props and weather that sentence names join the row's staging. adapt.py's script_motion then times
gestures to it as for the other channels.
"""
from __future__ import annotations

import io
import re
import zipfile
import xml.etree.ElementTree as ET

NS = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
REL = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"
ANIMATED = {"legend"}  # Videos.method values made as 2D animation
ART = {"SHJACK": "jack", "HEROJACK": "herojack", "JANE": "jane", "RABBI": "rabbi", "GOLEM": "golem"}  # char_id -> asset

# first match wins; checked against the visual prompt (lower case)
LANDS = [(r"river|bank|vltava|thames", "river"), (r"\bsea\b|ship|harbou?r|coast", "sea"), (r"forest|woods", "forest"),
         (r"mountain|cliff", "mountain"), (r"common|heath|moor|meadow|field|countryside|lane outside", "hills"),
         (r"garden", "garden")]
SKIES = [(r"storm|lightning|thunder", "storm"), (r"night|moon|midnight|dark|lantern|torch|candle|gas ?lamp", "night"),
         (r"dusk|sunset|evening|twilight", "dusk"), (r"dawn|sunrise|morning", "dawn")]
FX = {"rain": "rain", "dust": "mist", "fog": "mist", "smoke": "mist", "embers": "fireflies", "stars": "sparkle"}
VISUAL_FX = [(r"\brain", "rain"), (r"mist|fog", "mist"), (r"lightning", "lightning")]
PROPS = [(r"candle", "candle"), (r"lantern|lamp", "lamp"), (r"scroll|parchment", "scroll"), (r"torch|fire|flames", "fire"),
         (r"\bdesk\b|\btable\b", "table"), (r"\btrees?\b", "tree"), (r"\bbooks?\b", "scroll")]
CROWD = r"mob|crowd|townspeople|townsfolk|families|congregation|people|audience|villagers|workmen|onlookers|hall full|cheering"
# unnamed people a visual describes (first matches first, up to three figures). A cloaked/caped figure in these
# legends is the legend's own monster: Spring-heeled Jack in the London videos.
EXTRAS = [(r"(?:cloaked|caped|devilish|shadowy) figure", ["jack"]),
          (r"three (?:robed )?men|two helpers|helpers|aristocrats|gentlemen|friends", ["man", "man"]),
          (r"sisters|two (?:young )?(?:women|girls)", ["woman", "woman"]), (r"\bboy\b|\bchild\b|children", ["child"]),
          (r"\bwoman|girl|lady\b", ["woman"]),
          (r"young man|writer|printer|scholar|sage|emperor|constable|gentleman|aristocrat|mayor|clerk|lamplighter|"
           r"coachman|policem[ae]n|watchman|magistrate|\bman\b", ["man"])]


def read_xlsx(data: bytes) -> dict[str, list[dict]]:
    """Every sheet as a list of row dicts keyed by the header row (cell values as strings, '' when empty)."""
    z = zipfile.ZipFile(io.BytesIO(data))
    shared = []
    if "xl/sharedStrings.xml" in z.namelist():
        for si in ET.fromstring(z.read("xl/sharedStrings.xml")).findall("m:si", NS):
            shared.append("".join(t.text or "" for t in si.iter(f"{{{NS['m']}}}t")))
    rels = {r.get("Id"): r.get("Target") for r in ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))}
    out = {}
    for sh in ET.fromstring(z.read("xl/workbook.xml")).find("m:sheets", NS):
        target = rels[sh.get(REL)].lstrip("/")
        root = ET.fromstring(z.read(target if target.startswith("xl/") else "xl/" + target))
        rows = []
        for row in root.iter(f"{{{NS['m']}}}row"):
            cells = {}
            for c in row.findall("m:c", NS):
                col = re.match(r"[A-Z]+", c.get("r")).group()
                v, t = c.find("m:v", NS), c.get("t")
                if t == "s":
                    val = shared[int(v.text)]
                elif t == "inlineStr":
                    val = "".join(x.text or "" for x in c.iter(f"{{{NS['m']}}}t"))
                else:
                    val = v.text if v is not None else ""
                cells[col] = val if not re.fullmatch(r"-?\d+\.0", val or "") else val[:-2]  # 26.0 -> 26
            rows.append(cells)
        if rows:
            cols = sorted({c for r in rows for c in r}, key=lambda c: (len(c), c))
            head = [rows[0].get(c, "") for c in cols]
            out[sh.get("name")] = [{h: r.get(c, "") or "" for h, c in zip(head, cols) if h} for r in rows[1:]]
    return out


def stage(row: dict, prev: dict | None = None) -> dict:
    """One narrated Scenes row -> a beat: say + land/sky/fx/cast read from its visual prompt.
    A row with no visual of its own holds on the previous shot (same place and cast) instead of cutting away."""
    v = (row.get("visual") or "").lower()
    if not v and prev:
        return {**prev, "say": row["narration"].strip()}
    land = next((l for rx, l in LANDS if re.search(rx, v)), "town")  # Prague lanes, London streets, rooms
    sky = next((s for rx, s in SKIES if re.search(rx, v)), "day" if v else "night")
    fx = [FX[row["fx"]]] if row.get("fx") in FX else []
    fx += [f for rx, f in VISUAL_FX if re.search(rx, v) and f not in fx]
    if sky == "storm" and "lightning" not in fx:
        fx.append("lightning")
    leads = [ART.get(c.strip().upper(), c.strip().lower()) for c in (row.get("characters") or "").split(",") if c.strip()]
    leads = list(dict.fromkeys(leads))
    for rx, kinds in EXTRAS:  # unnamed people the shot describes, up to three figures in all
        if re.search(rx, v):
            kinds = [k for k in kinds if k not in ART.values() or k not in leads]  # one Jack, one golem
            leads += kinds[: max(0, 3 - len(leads))]
    xs = {1: [960], 2: [700, 1220], 3: [600, 960, 1320]}.get(len(leads[:3]), [])
    cast = [{"k": k, "x": x, **({"flip": True} if x > 960 else {})} for k, x in zip(leads[:3], xs)]
    if re.search(CROWD, v):
        cast.insert(0, {"k": "crowd", "x": 960, "n": 10})
    props = [p for rx, p in PROPS if re.search(rx, v)]
    for k, p in enumerate(dict.fromkeys(props)):  # beside the action, never on top of the leads
        cast.append({"k": p, "x": 300 + 1320 * (k % 2), "s": 1.2})
    return {"say": row["narration"].strip(), "land": land, "sky": sky, "fx": fx, "cast": cast}


ABBREV = re.compile(r"^(?:Mr|Mrs|Ms|Dr|St|Rev|Capt|Col|Gen|Lt|Sgt|No|vs|etc)\.$")


def sentences(text: str, min_words: int = 4) -> list[str]:
    """Split narration at sentence ends, never inside a quotation; a very short sentence joins the one before."""
    out, cur, open_q = [], [], False
    for w in text.split():
        cur.append(w)
        open_q ^= (w.count('"') % 2 == 1) or ("“" in w) != ("”" in w)
        if not open_q and w.rstrip('"”\')').endswith((".", "?", "!")) and not ABBREV.match(w):
            out.append(cur)
            cur = []
    if cur:
        out.append(cur)
    merged = []
    for s in out:
        if merged and len(s) < min_words:
            merged[-1] += s
        else:
            merged.append(s)
    if len(merged) > 1 and len(merged[0]) < min_words:  # a short opener joins the sentence after it
        first = merged.pop(0)
        merged[0] = first + merged[0]
    return [" ".join(s) for s in merged]


def split(beat: dict) -> list[dict]:
    """One staged row -> one beat per sentence; each keeps the row's place and cast and adds what it names."""
    parts = sentences(beat["say"])
    out = []
    for k, say in enumerate(parts):
        b = {**beat, "say": say, "cast": list(beat["cast"]), "fx": list(beat["fx"])}
        low = say.lower()
        have = {c["k"] for c in b["cast"]}
        for rx, prop in PROPS:
            if prop not in have and re.search(rx, low) and prop != "tree":
                b["cast"].append({"k": prop, "x": 300 + 1320 * (len(b["cast"]) % 2), "s": 1.2})
                have.add(prop)
        for rx, f in VISUAL_FX:
            if f not in b["fx"] and re.search(rx, low):
                b["fx"].append(f)
        if k:
            b["cont"] = True  # same shot continues: narrate.py leaves only a short breath before it
        out.append(b)
    return out


def held(rows: list[dict]) -> list[dict]:
    out, prev = [], None
    for r in rows:
        prev = stage(r, prev)
        out += split(prev)
    return out


def library(sheets: dict) -> dict:
    vids = [v["video_id"] for v in sheets["Videos"] if v.get("method") in ANIMATED and v.get("video_id")]
    have = {s["video_id"] for s in sheets["Scenes"] if s.get("narration")}
    vids = [v for v in vids if v in have]  # scripted only
    shorts = [f"{s['video_id']}-s{s['short_no']}" for s in sheets["Shorts"] if s.get("video_id") in vids]
    return {"long": [slug(v) for v in vids], "short": [slug(s) for s in shorts]}


def slug(vid: str) -> str:
    return "lore-" + vid.lower()


def get(sheets: dict, repo: str, kind: str, vid: str) -> dict:
    """vid: lore-vid026 (long) or lore-vid026-s1 (short)."""
    m = re.fullmatch(r"lore-(vid\d+)(?:-s(\d+))?", vid)
    if not m or (kind == "short") != bool(m.group(2)):
        raise SystemExit(f"{repo}: '{vid}' is not a lore {kind} id (lore-vid026 / lore-vid026-s1)")
    code = m.group(1).upper()
    video = next((v for v in sheets["Videos"] if v["video_id"] == code and v.get("method") in ANIMATED), None)
    if not video:
        raise SystemExit(f"{repo}: no animated (legend) video {code}")
    rows = sorted((s for s in sheets["Scenes"] if s["video_id"] == code), key=lambda s: int(s["scene"]))
    if kind == "short":
        sh = next(s for s in sheets["Shorts"] if s["video_id"] == code and s["short_no"] == m.group(2))
        lo, hi = int(sh["from_scene"]), int(sh["to_scene"])
        beats = held([r for r in rows if lo <= int(r["scene"]) <= hi and r.get("narration", "").strip()])
        return {"id": vid, "title": sh["title"], "frame": "short", "channel": repo,
                "chapters": [{"title": sh["title"], "ref": sh.get("hook_text", ""), "beats": beats}]}
    chapters, prev = [], None
    for r in rows:
        if not chapters or (r.get("chapter") and r["chapter"] != chapters[-1]["title"]):
            chapters.append({"title": video["title"] if not chapters else r["chapter"], "ref": "", "beats": []})
        if r.get("narration", "").strip():
            prev = stage(r, prev)
            chapters[-1]["beats"] += split(prev)
    return {"id": vid, "title": video["title"], "frame": "long", "channel": repo,
            "chapters": [c for c in chapters if c["beats"]]}


if __name__ == "__main__":  # self-check on tiny synthetic rows
    b = stage({"narration": "The golem froze.", "visual": "A clay giant crumbling in a moonlit cobbled lane, an old rabbi",
               "characters": "GOLEM,RABBI", "fx": "dust"})
    assert b["land"] == "town" and b["sky"] == "night" and b["fx"] == ["mist"], b
    assert [c["k"] for c in b["cast"]] == ["golem", "rabbi"], b
    b = stage({"narration": "x", "visual": "Three men walking down to a misty river bank at night carrying lanterns",
               "characters": "RABBI"})
    assert b["land"] == "river" and [c["k"] for c in b["cast"]][:3] == ["rabbi", "man", "man"] and "lamp" in [c["k"] for c in b["cast"]], b
    assert stage({"narration": "Then he forgot.", "visual": ""}, b) == {**b, "say": "Then he forgot."}
    assert sentences('He said: "Stop. Now." Then the clay moved. It walked.') == ['He said: "Stop. Now."', "Then the clay moved. It walked."], sentences('He said: "Stop. Now." Then the clay moved. It walked.')
    assert sentences("Then. The clay giant woke up slowly.") == ["Then. The clay giant woke up slowly."]
    s = split({**b, "say": "The rabbi worked all night. At dawn he lit a single candle and wrote the word."})
    assert len(s) == 2 and "cont" not in s[0] and s[1]["cont"] and "candle" in [c["k"] for c in s[1]["cast"]], s
    print("lore_source ok")
