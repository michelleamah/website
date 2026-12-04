# Pixel art pipeline

Standard library only - no Pillow, no build step.

    cd art && python3 build.py

Writes the sheets to `../assets/pixel/` and regenerates `preview.html`.

## Files

- `pixel.py` - the 36-colour palette, a `Surface` of palette-colour names,
  and an RGBA8 PNG writer with whole-number nearest-neighbour scaling.
- `character.py` - Michelle. 32x48 cells, 5 columns (idle + a 4-frame walk)
  by 4 rows (down, up, left, right), plus a 128x128 portrait sheet with
  neutral / smile / happy.
- `cat.py` - the cat. 20x16 cells, twelve poses on one row.
- `build.py` - renders everything and writes the preview page.

## How the character is built

Front, back and profile are **three separate hand-authored grids**, not one
head reused. Every feature in the profile sits on the same cell row as its
counterpart in the front view - brow 12, eyes 13-14, nose 17-18, mouth 20,
chin 21, neck 24-25 - which is what keeps the three views reading as the
same person.

The profile comes in two hair versions: `B`, a high ponytail (the default,
and what the room uses), and `A`, hair down. Left is the profile flipped;
right is the drawing as authored.

Rows are written as `(x0, chars)` pairs rather than dot-padded strings, so a
row cannot silently drift from a miscounted dot. `sym(outer, mid)` does the
same job for the symmetric front and back grids. `_check()` runs at import
and fails loudly on a bad row.

The ponytail now appears in every view: gathered at the nape and hanging
down the back in the up view, trailing behind the skull in the profile, and
just peeking past each shoulder from the front. A small bow sits in the hair
above her left ear.

Arms, legs and the bag are generated, so the walk cycle stays consistent
across all four views. The bag comes in four palettes (`tan`, `rust`,
`cream`, `rose`) and swings one frame behind the body, as does the ponytail.
