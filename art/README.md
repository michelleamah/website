# Pixel art pipeline

Standard library only - no Pillow, no build step.

    cd art && python3 build.py          # the character and cat sheets
    cd art && python3 build_room.py     # the room, and its interaction data

`build.py` writes the sheets to `../assets/pixel/` and regenerates
`preview.html`.

`build_room.py` writes `../assets/room/`: the room PNG, one small PNG per
switchable state, a hover outline per object, and `regions.json`. Every
one of those is **measured from the drawing code**, not typed in: an
`obj(..., tag='mug')` call in `iso2.room()` files the surface it painted,
and the mug's click area is those pixels. Move something in `iso2.py`,
re-run `build_room.py`, and its hover outline and click area move with
it. `room.html` reads the JSON and never names a coordinate.

It takes a couple of minutes - it renders the room four times over and
walks every pixel - so run it when the art changes, not on every reload.

## Files

- `pixel.py` - the 36-colour palette, a `Surface` of palette-colour names,
  and an RGBA8 PNG writer with whole-number nearest-neighbour scaling.
- `character.py` - Michelle. 32x48 cells, 5 columns (idle + a 4-frame walk)
  by 4 rows (down, up, left, right).
- `cat.py` - the cat, a British Longhair. 20x16 cells, twelve poses on one
  row: the front poses are hand-gridded, the side poses composed from one
  head, one body and one set of fur rules.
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

The hair is loose in every view, from a centre part, falling to row 35 in
all four directions. Curtain bangs are swept back off the face; in profile
they run from the top of the forehead back and down into the hair tucked
behind a small ear. A clip sits above her ear, on the matching side in each
view.

The profile and the back view are derived from the front view's own
measurements - head 20 px wide across cell columns 6-25, 22 rows tall, eyes
on rows 13-16, chin bottom 22, shoulders 26 - so a ruler laid across all
three lands on the same features.

Arms and legs are generated, so the walk cycle stays consistent across all
four views.
