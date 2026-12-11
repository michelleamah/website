# Art polish — parked

The art is approved as of tag `art-v1`. Nothing in this file gets built
now. It is a holding pen for small visual tweaks noticed while the
interactions get built, so they can be done in one pass later instead of
derailing a phase.

Each entry: what, where, and why it is not urgent.

## Noticed so far

- **Sofa frame and cushions are close in value.** Both are soft white
  now; the frame reads mostly through its outline rather than its own
  tone. Fine at 1×, slightly flat at 6×+. `art/iso2.py`, roles `snowf`
  and `snowc`.
- ~~**Monitor sits right of the chair's line.**~~ Done. The three were
  lined up on `i` alone, which is not a screen column; they now share
  one `i - j`. See `WORKSTATION_COLUMN` in `art/iso2.py`.
- ~~**Keyboard's near-left corner runs close to the desk's front
  edge.**~~ Done, in the same pass: 15px clear of the front edge and
  19px of the left.

## How to add to this list

One bullet: what looks wrong, the file and the function or constant that
controls it, and whether it shows at 1× or only when zoomed. No fixes
here — this file is a list, not a patch.

## Added 2026-12-11, merging codex-art

- **The cat bowls have no contact shadow.** `bowl()` calls
  `pool(s, cx, cy, 50, 25, 0.16)` as its first line, but `pool` only
  darkens pixels that are already down and `obj()` hands it a blank
  surface, so it paints nothing. The same bug was fixed for the yarn,
  the keyboard, the mouse and the mug by moving the call out into
  `room()`. Left alone here because the bowls are not to be changed —
  it is a one-line move when they are back in scope. `art/iso2.py`,
  `bowl()`.

## Added 2026-12-07, after phase 2

- **Desk clock at sunset.** At 6:30 the hour and minute hands lie almost
  on top of each other pointing down, so the face reads as having one
  hand. Either nudge the sunset hour to something the hands separate at,
  or make the minute hand a different weight.
- **A click reaction does not survive a window resize.** The `.fx` box is
  placed in scaled pixels when it is built and nothing re-places it, so
  resizing the window during the 300 ms it exists leaves it briefly in
  the wrong spot. It removes itself immediately after, so this is only
  ever visible to somebody dragging a window edge while clicking.
- **The stars breathe as one field.** `layers/stars.png` is a single
  image whose opacity cycles, so every star brightens and dims together.
  Two interleaved star layers on offset cycles would read better.
