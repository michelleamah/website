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
- **Monitor sits right of the chair's line.** The keyboard moved on to
  the chair's centre line, the monitor did not, so the workstation is
  no longer one column. Deliberate — moving the monitor was out of
  scope. `art/iso2.py`, `room()` and `desk_corner()`.
- **Keyboard's near-left corner runs close to the desk's front edge.**
  On the desk, but with little margin. `art/iso2.py`, `keyboard` at
  `(2.0, 1.55)`.

## How to add to this list

One bullet: what looks wrong, the file and the function or constant that
controls it, and whether it shows at 1× or only when zoomed. No fixes
here — this file is a list, not a patch.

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
