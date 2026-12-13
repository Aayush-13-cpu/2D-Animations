"""Look at the drawn places and things before they are used:  python review/art_sheet.py <genre> [name ...]
One sheet of assets/sets_<genre>.py (every set framed as the camera frames it, two 190-tall people standing in it for scale,
then every prop beside its height in world units) -> review/out/art/<genre>_sets.png, <genre>_props.png. Needs cairosvg."""
import importlib
import io
import sys
from pathlib import Path

import cairosvg
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "assets"))
PERSON = '<g fill="#3a3a44" opacity=".85"><circle cx="{x}" cy="690" r="30"/><path d="M{l} 850 Q{l} 722 {x} 722 Q{r} 722 {r} 850Z"/></g>'


def png(body: str, box: str, w: int) -> Image.Image:
    src = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{box}">{body}</svg>'.replace("var(--line, #2b2118)", "#2b2118")
    return Image.open(io.BytesIO(cairosvg.svg2png(bytestring=src.encode(), output_width=w))).convert("RGBA")


def grid(tiles: list[tuple[str, Image.Image]], cols: int, out: Path) -> None:
    w, h = max(t.width for _, t in tiles), max(t.height for _, t in tiles)
    sheet = Image.new("RGB", (cols * (w + 6), -(-len(tiles) // cols) * (h + 6)), "#222")
    for i, (name, t) in enumerate(tiles):
        x, y = i % cols * (w + 6), i // cols * (h + 6)
        sheet.paste(t, (x, y), t)
        ImageDraw.Draw(sheet).text((x + 5, y + 3), name, fill="#ff2fd0")
    sheet.save(out)
    print(out)


def main(genre: str, only: list[str]) -> None:
    art, out = importlib.import_module(f"sets_{genre}"), ROOT / "review" / "out" / "art"
    out.mkdir(parents=True, exist_ok=True)
    people = "".join(PERSON.format(x=x, l=x - 34, r=x + 34) for x in (1040, 1360))
    sky = '<rect width="2400" height="1080" fill="#b9d3e2"/>'
    sets = [(n, png(sky + far + mid + near + people, "240 0 1920 1080", 640)) for n, (far, mid, near) in art.SETS.items() if not only or n in only]
    props = [(f"{n} {art.BOXES[n]}", png(body, vb, 200)) for n, (vb, body, _) in art.PROPS.items() if not only or n in only]
    if sets:
        grid(sets, 3, out / f"{genre}_sets.png")
    if props:
        grid([(n, t if t.height <= 260 else t.resize((max(1, t.width * 260 // t.height), 260))) for n, t in props], 7, out / f"{genre}_props.png")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])
