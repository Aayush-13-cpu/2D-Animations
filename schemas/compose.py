"""Compile a story source into the fully labelled script.json:  python schemas/compose.py <genre>/videos/<id>/script.s

The source is what a person writes; script.json is what the pipeline reads (schemas/script_schema.py validates it).
  @id x / @title x / @channel jesus|osho|lore / @order n / @logline x
  #cid art emotion [voice=v:speed] | Name | alias, alias | role | description | look | personality | acting | g1 | g2 [| g3 | g4]
      gospel: scripture | era     zen: archetype | teaching     lore: universe | first appearance | power; power | balloon shape,fill,border,color
  == Chapter title | ref
  -- place sky [fx=a,b] [era=levant]
  cast: cid@x[,y[,s]][<][!move] ... crowd~crowd_modern@x*n      ('<' faces left; !lie / !sit / !kneel: so from the start)
  props: [id=]art@x[,y[,s]][:WORDS_ON_IT][<] ...
  [by>to a=ids e=id:emotion k=1-3 d=id:act,id:act in=id:how out=id:how m=id:walk:x g=year:1931 cut=sea/night q=ask:Why?
   dl=soft v=Luke_1:2 p=1.5 t s=KRAK! f o=ids] text        (no tag: narration by the people named in it)
      d: act | act:x | act:person | act:prop[:person], each [@word it lands on], several in a row with +   (script_schema.steps)
      in, out, m: [@word] too      g: explainer graphics, several with +, each [~word]                     (script_schema.graphics)
Every line is written out with its speaker, actors and every actor's current feeling (carried from line to line)."""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from script_schema import CHANNELS as GENRE, STYLES, WPM  # noqa: E402


def compile_(src: str) -> tuple[dict, list[str]]:
    meta, chars, chapters, notes = {}, {}, [], []
    feel, scene, prev_actors = {}, None, []
    names = {}
    for raw in src.splitlines():
        line = raw.strip()
        if not line or line.startswith("//"):
            continue
        if line.startswith("@"):
            k, v = line[1:].split(" ", 1)
            meta[k] = int(v) if k == "order" else v
        elif line.startswith("#"):
            head, *f = [x.strip() for x in line[1:].split("|")]
            cid, art, emo, *opt = head.split()
            genre = GENRE[meta["channel"]]
            c = {"name": f[0], "art": art, "role": f[2], "description": f[3], "look": f[4], "personality": f[5],
                 "acting": f[6], "aliases": [a.strip() for a in f[1].split(",") if a.strip()], "default_emotion": emo}
            for o in opt:
                if o.startswith("voice="):
                    v, sp = o[6:].split(":")
                    c["voice"], c["speed"] = v, float(sp)
                elif o.startswith("fx="):
                    c["fx"] = o[3:]
                elif o.startswith("beam="):
                    c["beam_from"] = o[5:]
            if genre == "gospel":
                c.update(scripture=f[7], era=f[8])
            elif genre == "zen":
                c.update(archetype=f[7], teaching=f[8])
            else:
                c.update(universe=f[7], first_appearance=f[8], powers=[p.strip() for p in f[9].split(";") if p.strip()])
                if len(f) > 10 and f[10]:
                    b = [x.strip() for x in f[10].split(",")]
                    c["balloon"] = dict(zip(("shape", "fill", "border", "color"), b))
            chars[cid] = c
            names[cid] = [c["name"].split()[0]] + c["aliases"]
        elif line.startswith("=="):
            t, _, ref = line[2:].partition("|")
            chapters.append({"title": t.strip(), "ref": ref.strip(), "scenes": []})
        elif line.startswith("--"):
            parts = line[2:].split()
            scene = {"place": parts[0], "sky": parts[1], "fx": [], "cast": [], "props": [], "lines": []}
            for p in parts[2:]:
                k, v = p.split("=")
                scene[k] = v.split(",") if k == "fx" else v
            chapters[-1]["scenes"].append(scene)
            prev_actors = []
        elif line.startswith("cast:") or line.startswith("props:"):
            key = "cast" if line.startswith("cast:") else "props"
            for tok in line.split(":", 1)[1].split():
                tok, *moves = tok.split("!")  # who@x!lie: starts the scene lying (a timed move at 0 s)
                pid = None
                if key == "props" and "=" in tok.split("@")[0]:  # stray=sheep@1300: a prop the lines can name
                    pid, tok = tok.split("=", 1)
                flip = tok.endswith("<")
                tok = tok.rstrip("<")
                who, pos = tok.split("@")
                pos, _, label = pos.partition(":")  # townsign@1640:ANTELOPE
                costume = None
                if "~" in who:  # younger~man_ragged@400: wears other art in this scene
                    who, costume = who.split("~")
                n = None
                if "*" in pos:
                    pos, n = pos.split("*")
                xs = [float(v) if v else None for v in pos.split(",")]
                m = {("who" if key == "cast" else "art"): who, "x": xs[0]}
                if pid:
                    m["id"] = pid
                if label:
                    m["text"] = label.replace("_", " ")
                if costume:
                    m["art"] = costume
                if len(xs) > 1 and xs[1] is not None:
                    m["y"] = xs[1]
                if len(xs) > 2:
                    m["s"] = xs[2]
                if flip:
                    m["flip"] = True
                if n:
                    m["n"] = int(n)
                if moves:
                    m["acts"] = [{"do": mv, "at": 0} for mv in moves]
                scene[key].append(m)
        else:
            attrs, text = {}, line
            if line.startswith("["):
                a, text = line[1:].split("]", 1)
                for i, tok in enumerate(a.split()):
                    if "=" in tok:
                        k, v = tok.split("=", 1)
                        if k in attrs:
                            raise SystemExit(f"duplicate {k}= in: {line[:80]}")
                        attrs[k] = v
                    elif tok in ("t", "f"):
                        attrs[tok] = True
                    elif i == 0:
                        attrs["by"] = tok
            text = text.strip()
            here = {m["who"] for m in scene["cast"]} - {"crowd"}
            for k, key in (("in", "enter"), ("out", "exit")):  # in=a,b:run  out=stray:walk
                if k in attrs:
                    ln_extra = attrs[k].split(",")
                    attrs[key] = ln_extra
            ln = {"say": text, "by": "narrator"}
            by = attrs.get("by", "narrator")
            if ">" in by:
                by, to = by.split(">")
                ln["to"] = to
            ln["by"] = by
            named = [cid for cid in here if any(re.search(rf"\b{re.escape(w)}\b", text, re.I) for w in names[cid])]
            actors = attrs["a"].split(",") if "a" in attrs else []
            if by != "narrator":
                actors = [by] + actors
            else:
                actors = actors or named or [a for a in prev_actors if a in here]
            if ln.get("to") and ln["to"] not in actors:
                actors.append(ln["to"])
            emo = dict(kv.split(":") for kv in attrs["e"].split(",")) if "e" in attrs else {}
            act = dict(kv.split(":", 1) for kv in attrs["d"].split(",")) if "d" in attrs else {}
            actors = list(dict.fromkeys(actors + list(emo) + list(act)))
            for cid, e in emo.items():
                feel[cid] = e
            ln["actors"] = actors
            ln["emotion"] = {cid: feel.get(cid, chars.get(cid, {}).get("default_emotion", "neutral")) for cid in actors}
            strong = any(e in ("rage", "shocked", "despair", "joy", "fear", "grief") for e in emo.values())
            ln["intensity"] = int(attrs.get("k", 3 if strong else 2))
            if act:
                ln["action"] = act
            if "dl" in attrs:
                ln["delivery"] = attrs["dl"]
            for key in ("enter", "exit"):
                if key in attrs:
                    ln[key] = attrs[key]
            if "m" in attrs:  # m=stray:walk:1900,flock:hop
                ln["move"] = dict(kv.split(":", 1) for kv in attrs["m"].split(","))
            if "v" in attrs:
                ln["verse"] = attrs["v"].replace("_", " ")
            if "p" in attrs and meta["channel"] == "osho":  # a held silence is the zen format's
                ln["pause"] = float(attrs["p"])
            if attrs.get("t"):
                ln["teaching"] = True
            if "cut" in attrs:
                ln["cut"] = attrs["cut"]
            if "q" in attrs:  # q=ask:Which_son_are_you_more_like? / q=pause:Where_is_your_boat_still_full?
                ln["prompt"] = attrs["q"].replace("_", " ")
            if "g" in attrs:  # g=map:Gulmira / g=year:30_AD / g=count:5000_fed / g=tv:Breaking_news
                keep = lambda q: q if re.fullmatch(r"@?[a-z0-9_]+", q) and (Path(__file__).parent.parent / "assets" / ("characters/lore" if q[0] == "@" else "props") / f"{q.lstrip('@')}.svg").exists() \
                    else q.replace("_", " ")  # _ is a space, except in the name of a piece of art
                ln["graphic"] = re.sub(r"[^:/=+~>]+", lambda m: keep(m.group(0)), attrs["g"])
            if "b" in attrs and meta["channel"] == "lore":
                ln["balloon"] = attrs["b"]
            if "s" in attrs and meta["channel"] == "lore":
                ln["sfx"] = attrs["s"].replace("_", " ")
            if attrs.get("f") and meta["channel"] == "lore":
                ln["focus"] = True
            off = attrs["o"].split(",") if "o" in attrs else []
            if by == "narrator":
                for cid, ws in names.items():
                    if cid not in here and cid not in off and any(re.search(rf"\b{re.escape(w)}\b", text) for w in ws):
                        off.append(cid)
                        notes.append(f"offscreen {cid}: {text[:60]}")
            if off:
                ln["offscreen"] = off
            scene["lines"].append(ln)
            if by == "narrator":
                prev_actors = actors
    genre = GENRE[meta["channel"]]
    script = {"format": f"{genre}/1", "id": meta["id"], "title": meta["title"], "channel": meta["channel"],
              "order": meta.get("order", 0), "logline": meta["logline"], "style": STYLES[genre], "standard": 2, "characters": chars,
              "chapters": chapters}
    return script, notes


if __name__ == "__main__":
    for path in sys.argv[1:]:
        script, notes = compile_(Path(path).read_text(encoding="utf-8"))
        out = Path(path).with_name("script.json")
        out.write_text(json.dumps(script, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        words = sum(len(ln["say"].split()) for ch in script["chapters"] for sc in ch["scenes"] for ln in sc["lines"])
        print(f"{out}: {words} words (~{words / WPM:.1f} min); {len(notes)} offscreen mentions")
        for n in notes[:8]:
            print("   ", n)
