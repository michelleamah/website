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

- **The cat bed and the cat bowls have no contact shadow.** Both call
  `pool()` as their first line — `pool(s, cx, cy, 50, 25, 0.16)` in
  `bowl()`, `pool(s, cx, cy, 28, 14, 0.2)` in `cat_bed()` — but `pool`
  only darkens pixels that are already down and `obj()` hands its
  function a blank surface, so neither paints anything. The same bug
  was fixed for the yarn, the keyboard, the mouse and the mug by moving
  the call out into `room()`; these two are a one-line move each.
  Parked because the cat, her bed and her bowls are not to be changed.
  Shows at 1×. `art/iso2.py`, `bowl()` and `cat_bed()`.
- **`floor_lamp()` has the same dead `pool()` call.** Harmless here —
  `room()` already draws the lamp a `contact()` and a `cast()`, so the
  lamp does have its shadow. The line inside the function is simply
  dead, and reads as though the lamp were handling its own. Costs
  nothing visually; delete it next time the lamp is open.
  `art/iso2.py`, `floor_lamp()`.

## Done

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
