# Art polish — parked

The art is approved as of tag `art-v1`. Nothing in this file gets built
now. It is a holding pen for small visual tweaks noticed while the
interactions get built, so they can be done in one pass later instead of
derailing a phase.

Each entry: what, where, and why it is not urgent.

## How to add to this list

One bullet: what looks wrong, the file and the function or constant that
controls it, and whether it shows at 1× or only when zoomed. No fixes
here — this file is a list, not a patch.

## Open

- **`floor_lamp()` has a dead `pool()` call.** Harmless here —
  `room()` already draws the lamp a `contact()` and a `cast()`, so the
  lamp does have its shadow. The line inside the function is simply
  dead, and reads as though the lamp were handling its own. Costs
  nothing visually; delete it next time the lamp is open.
  `art/iso2.py`, `floor_lamp()`.

## Done

- ~~**The cat bed and the cat bowls have no contact shadow.**~~ Both
  called `pool()` as their first line, where it paints nothing, because
  `obj()` hands its function a blank surface. Both were moved into
  `room()` when the two were relocated: the bed gets a `contact` and a
  `cast`, the bowls a `pool`.
- ~~**Walls carry the depth pass's stepped gradient.**~~ A floor is lit
  from above and does fall off with distance; a flat wall facing the
  room does not, and five stepped bands across it read as patches of
  different paint. The wall half of `depth_bands()` is gone, and the
  corner join is 3px wide rather than 9.
- ~~**Sofa frame and cushions are close in value.**~~ The pair sat 18
  points of luminance apart at the top rung, inside the outline's own
  contrast, so the frame was drawn by its outline and little else. The
  frame ramp now runs about 30 points clear.
- ~~**Monitor sits right of the chair's line.**~~ The three were lined
  up on `i` alone, which is not a screen column; they now share one
  `i - j`. See `WORKSTATION_COLUMN` in `art/iso2.py`.
- ~~**Keyboard's near-left corner runs close to the desk's front
  edge.**~~ Same pass: 15px clear of the front edge and 19px of the
  left.
- ~~**Desk clock at sunset.**~~ At 6:30 both hands pointed very nearly
  straight down and the face read as having one. The evening is 6:20
  now, which separates them by seventy degrees.
- ~~**A click reaction does not survive a window resize.**~~ Everything
  in a reaction records its room pixels on the element; `layout()`
  re-applies them, the `--s` the keyframes measure in included.
- ~~**The stars breathe as one field.**~~ Two interleaved fields now,
  on cycles of different lengths and out of step, so no two
  neighbouring stars stay in phase.
- ~~**Plant pots and vase read as boxes.**~~ Already done before this
  pass: `pot()` draws a real cylinder — elliptical mouth, rim with
  thickness, curved foot, shading banded across the barrel — and the
  monstera, the peonies and the shelf plant all go through it. One bug
  found and fixed while checking: the soil ellipse sat one row lower
  than the rim's inner wall, so a bar of earth showed across the front
  of every pot below the near lip.
