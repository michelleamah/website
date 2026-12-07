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
