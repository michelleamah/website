"""The room at twice the pixels: a 32x16 tile instead of 16x8.

    cd art && python3 iso2.py

This is not an upscale of iso.py. The palette, the layout, the lighting
and the style rules are the same ones - `iso` is imported for them - but
every object is drawn again, and the second pixel in each direction is
spent on detail that could not be drawn before: an office chair with a
five-spoke base, a monitor with a bezel that has a thickness, a keyboard
with keys, fur that fades instead of stepping.

Two things change in the toolkit to make that possible:

  * `H` mints the half-step between two rungs of a ramp, so a material
    has five or six shades to curve through instead of three. Palette B
    itself is untouched: every original step keeps its name and value,
    and the new shades sit between them.
  * The geometry helpers are the same algorithms as in iso.py with this
    module's own TW/TH, because those are module globals there and a
    tile here is twice the size.
"""

import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import iso                                                   # noqa: E402
from iso import (P, RAMPS, DEEP, mix, derived, outline_for,   # noqa: E402
                 outline_by_material, from_map)
from pixel import Surface, write_png, register, PALETTE, RGB  # noqa: E402
from gif import write_gif                                     # noqa: E402

TW, TH = 32, 16                     # half-width / half-height of a tile


# ------------------------------------------------------- the half shades
_HALF = {}


def H(role, a, b=None):
    """The shade half way between two rungs of a ramp.

    Three steps are enough to tell a box's faces apart and not enough to
    turn a cushion. These are registered rather than passed through
    `derived`, which would snap a half-step onto the rung it sits
    between wherever a ramp is tight, which is exactly where the extra
    shade is needed.
    """
    b = a + 1 if b is None else b
    role = iso.ALIAS.get(role, role)
    key = 'B.%s.%d%d' % (role, a, b)
    if key not in PALETTE:
        register(key, mix(RAMPS[role][a], RAMPS[role][b], 0.5))
        outline_for(key)
    return key


# ---------------------------------------------------------------- geometry
def diamond(s, x, y, w, c):
    """A filled iso diamond, w wide and w/2 tall."""
    h = w // 2
    for i in range(h):
        j = i if i < h // 2 else h - 1 - i
        half = 2 * (j + 1)
        s.rect(x + w // 2 - half, y + i, half * 2, 1, c)


def ellipse(s, cx, cy, rx, ry, c):
    """A filled ellipse. Round props - a seat, a mug, a pot - are round,
    and a diamond is not; at this size the difference shows."""
    for y in range(int(cy - ry), int(cy + ry) + 1):
        dy = (y - cy) / float(ry)
        if abs(dy) > 1:
            continue
        half = rx * math.sqrt(max(0.0, 1 - dy * dy))
        s.rect(int(round(cx - half)), y, max(1, int(round(half * 2))), 1, c)


def iso_edge(p0, steps, dx):
    """The pixels along one iso edge: `steps` tiles in direction dx (+1 is
    down-right, -1 is down-left). Two across, one down, every time."""
    x, y = p0
    out = [(x, y)]
    for k in range(int(round(steps * TW))):
        x += dx
        if k % 2 == 1:
            y += 1
        out.append((x, y))
    return out


def face(s, edge, h, c, top=None):
    """A vertical face hanging h pixels below an iso edge."""
    seen = {}
    for x, y in edge:
        if x not in seen or y > seen[x]:
            seen[x] = y
    for x, y in seen.items():
        s.rect(x, y, 1, h, c)
        if top is not None:
            s.put(x, y, top)


def iso_slab(s, p, span, depth, top, side=None, h=0):
    """A flat slab: `span` tiles along the down-right lines and `depth`
    pixels back along the down-left ones. Filled by row between its own
    edges, so sweeping it leaves no checkerboard."""
    rows = {}
    for x0, y0 in iso_edge(p, span, +1):
        for t in range(depth + 1):
            x, y = x0 - 2 * t, y0 + t
            lo, hi = rows.get(y, (x, x))
            rows[y] = (min(lo, x), max(hi, x))
    for y, (lo, hi) in rows.items():
        s.rect(lo, y, hi - lo + 1, 1, top)
    if h:
        for x0, y0 in iso_edge((p[0] - 2 * depth, p[1] + depth), span, +1):
            s.rect(x0, y0 + 1, 1, h, side or top)


def iso_slab_l(s, p, span, depth, top, side=None, h=0):
    """iso_slab's mirror: `span` tiles along the down-LEFT lines."""
    rows = {}
    for x0, y0 in iso_edge(p, span, -1):
        for t in range(depth + 1):
            x, y = x0 + 2 * t, y0 + t
            lo, hi = rows.get(y, (x, x))
            rows[y] = (min(lo, x), max(hi, x))
    for y, (lo, hi) in sorted(rows.items()):
        s.rect(lo, y, hi - lo + 1, 1, top)
    if h:
        for x0, y0 in iso_edge((p[0] + 2 * depth, p[1] + depth), span, -1):
            s.rect(x0, y0 + 1, 1, h, side or top)


def sweep_up(s, pts, depth, c, dx=2, dy=-1):
    """Sweep a run of pixels back up the 2:1 lines and fill what it
    covers, row by row between its own two edges.

    Stamping each step on its own leaves a gap at every other column -
    the same checkerboard iso_slab exists to avoid - and widening the
    stamp only hides it along one axis. Collecting the extent of each
    screen row first and filling that is the only version that comes out
    solid for every combination of run length and depth.
    """
    rows = {}
    for x0, y0 in pts:
        for t in range(depth + 1):
            x, y = x0 + dx * t, y0 + dy * t
            lo, hi = rows.get(y, (x, x))
            rows[y] = (min(lo, x), max(hi, x))
    for y, (lo, hi) in rows.items():
        s.rect(lo, y, hi - lo + 1, 1, c)


def top_face(s, p, a, b, c):
    """The a-by-b tile top of a box, filled by row between its own edges."""
    rows = {}
    for x0, y0 in iso_edge(p, a, +1):
        for t in range(int(round(b * TW / 2)) + 1):
            x, y = x0 - 2 * t, y0 + t
            lo, hi = rows.get(y, (x, x))
            rows[y] = (min(lo, x), max(hi, x))
    for y, (lo, hi) in rows.items():
        s.rect(lo, y, hi - lo + 1, 1, c)


def iso_box(s, i, j, a, b, h, role, lid=None, up=0, foot=0):
    """A cuboid on floor tile (i, j), a by b tiles, h tall, its base `up`
    above the floor. Top lightest, the face turned down-right on the mid
    step, the face turned down-left the darkest - the room lights from
    the down-right and every box in it has to agree about that.

    `foot` darkens that many pixels at the bottom of both faces, which is
    what gives a desktop its darker front edge and keeps a tall box from
    reading as one flat colour down its whole height.
    """
    px = OX + (i - j) * TW
    top = OY + (i + j) * TH - up - h
    r_edge = iso_edge((px + a * TW, top + a * TH), b, -1)
    l_edge = iso_edge((px - b * TW, top + b * TH), a, +1)
    # Full steps, not half ones: the half shades are for curving a round
    # thing, and spent on a box's two faces they close the gap between
    # them to about a tenth of what the top-to-side gap is, which the
    # grey check shows at once as a slab with no form.
    face(s, r_edge, h, P(role, 2))
    face(s, l_edge, h, P(role, 1))
    if foot:
        for edge in (r_edge, l_edge):
            seen = {}
            for x, y in edge:
                if x not in seen or y > seen[x]:
                    seen[x] = y
            for x, y in seen.items():
                s.rect(x, y + h - foot, 1, foot, P(role, 3))
    top_face(s, (px, top), a, b, P(lid or role, 0))


# ---------------------------------------------------------------- the room
FLOOR_N = 12
WALL_H, WAINSCOT, SLAB_H = 232, 76, 18
CANVAS_W, CANVAS_H = 800, 688
OX, OY = 400, 264                    # the back corner, on the floor


def grid(i, j, up=0):
    """The centre of floor tile (i, j), `up` pixels above the floor."""
    return (OX + (i - j) * TW, OY + (i + j) * TH + TH - up)


def corner(i, j, up=0):
    """The top vertex of floor tile (i, j) - where a box starts."""
    return (OX + int((i - j) * TW), OY + int((i + j) * TH) - up)


def tiles(p, a, b, fn):
    for i in range(int(round(a))):
        for j in range(int(round(b))):
            tx, ty = p[0] + (i - j) * TW, p[1] + (i + j) * TH
            for row in range(TH * 2):
                k = row if row < TH else TH * 2 - 1 - row
                half = 2 * (k + 1)
                for x in range(tx - half, tx + half):
                    fn(x, ty + row, i, j)


_SHADE = {}
_SHADOWED = set()


def shade(c, strength):
    key = (c, strength)
    if key not in _SHADE:
        _SHADE[key] = derived(mix(PALETTE[c], DEEP, strength))
    return _SHADE[key]


def contact(s, i, j, a, b, strength=0.17):
    """A soft shadow on the floor under a piece of furniture."""
    p = (OX + (i - j) * TW, OY + (i + j) * TH)
    cells = set()
    tiles(p, a, b, lambda x, y, _i, _j: cells.add((x, y)))
    for x, y in cells:
        c = s.at(x, y)
        if c is not None and (x, y) not in _SHADOWED:
            _SHADOWED.add((x, y))
            s.put(x, y, shade(c, strength))


def pool(s, cx, cy, rx, ry, strength=0.2):
    """The small shadow a prop casts where it meets what it stands on -
    an ellipse, not a tile, because a mug does not sit on a tile."""
    for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
        for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
            d = ((x - cx) / float(rx)) ** 2 + ((y - cy) / float(ry)) ** 2
            c = s.at(x, y)
            if d <= 1 and c is not None and (x, y) not in _SHADOWED:
                _SHADOWED.add((x, y))
                s.put(x, y, shade(c, strength))


def obj(s, fn, *a, **kw):
    """Draw one object alone, outline it in its own colours, lay it down."""
    tmp = Surface(s.w, s.h)
    fn(tmp, *a, **kw)
    outline_by_material(tmp)
    s.blit(tmp, 0, 0)


# ---------------------------------------------------------------- the desk
DESK_H, TOP_T = 54, 7               # the desktop's surface, and its slab


def desk(s, i, j, a, b):
    """A straight cream desk along the right wall, matching the shelf.

    Four legs just inside the corners of the top, each with a lit face
    and a shadowed one and a one-pixel highlight down the lit edge, and a
    top whose front edge takes the ramp's darkest step so the slab reads
    as a slab rather than as a line under the surface.
    """
    for di, dj in ((0.2, 0.22), (a - 0.2, 0.22),
                   (0.2, b - 0.22), (a - 0.2, b - 0.22)):
        # corner, not grid: grid() is a tile's centre, half a tile down
        # the screen from the vertex iso_box measures its own height
        # from, and a leg placed by it hangs sixteen pixels clear of the
        # desk it is meant to be holding up.
        lx, ly = corner(i + di, j + dj)
        top = ly - (DESK_H - TOP_T)
        s.rect(lx - 6, top, 6, DESK_H - TOP_T, H('cream', 0, 1))
        s.rect(lx - 6, top, 1, DESK_H - TOP_T, P('cream', 0))
        s.rect(lx, top, 6, DESK_H - TOP_T, P('cream', 2))
        s.rect(lx + 5, top, 1, DESK_H - TOP_T, P('cream', 3))
        s.rect(lx - 6, ly - 3, 12, 3, P('cream', 3))        # the foot
    iso_box(s, i, j, a, b, TOP_T, 'cream', up=DESK_H - TOP_T, foot=2)


def desk_shadow(s, i, j, up, rx, ry, dy=0):
    """What a thing standing on the desk drops onto it."""
    x, y = grid(i, j, up)
    pool(s, x, y + dy, rx, ry, 0.13)


# ------------------------------------------------------------- the monitor
def computer(s, i, j, up, dy=0):
    """One connected object: no lid, no separate back.

    The bezel is even the whole way round and its corners are cut back a
    pixel at a time, so the screen is a rounded rectangle rather than a
    box. The side face is as wide as the bezel and takes the shadow step,
    and the top runs from the front corner to the back one as a single
    stair, which is what closes the outline around the whole thing
    instead of around two pieces that happen to touch.
    """
    x, y = grid(i, j, up)
    y += dy
    span, MH, D = 1.9, 46, 7
    w = int(span * TW)
    edge = iso_edge((x - w // 2, y - w // 4 - 22), span, +1)
    n_end = len(edge) - 1

    def inset(n):                       # how far the rounded corner eats
        d = min(n, n_end - n)           # into this column, top and bottom
        return 3 if d == 0 else (2 if d < 3 else (1 if d < 7 else 0))

    # Three faces and no fourth. The monitor is a thin box standing on
    # the desk, and from here only its front, its top and its down-right
    # end can be seen - the back points away. It used to be drawn as a
    # whole second plane offset up and right, which is why it stuck out
    # past the bezel on two sides and read as a second monitor behind
    # the first. The depth is now carried by the end and the top, swept
    # back up-right along the 2:1 lines, D pixels deep: the same
    # thickness, and none of it facing the wrong way.
    # Each step back is two pixels across and one up, so a one-pixel
    # stamp per step leaves a gap at every odd column - the checkerboard
    # you get from sweeping an iso edge by hand. Two wide exactly tiles
    # it, and the faces come out solid.
    lip = [(ex, ey - MH + inset(n)) for n, (ex, ey) in enumerate(edge)
           if inset(n) <= 1]
    sweep_up(s, lip, D, H('cream', 0, 1))        # the top, back to front
    sweep_up(s, [p for p in lip if lip[2][0] < p[0] < lip[-3][0]], 2,
             P('cream', 0))
    ex, ey = edge[n_end]                         # the thick end, likewise
    for t in range(D, -1, -1):
        k = 3 - min(3, t)
        s.rect(ex + 2 * t, ey - t - MH + 3 + k, 2, MH - 6 - 2 * k,
               P('cream', 2) if t else H('cream', 1, 2))
    for n, (ex, ey) in enumerate(edge):
        k = inset(n)
        s.rect(ex, ey - MH + k, 1, MH - 2 * k, H('cream', 0, 1))
        s.rect(ex, ey - MH + k, 1, 1, P('cream', 0))
        s.rect(ex, ey - k - 1, 1, 1, P('cream', 2))
        if not 5 < n < n_end - 5:
            continue
        s.rect(ex, ey - MH + 6, 1, MH - 12, P('screen', 1))     # the glass
        s.rect(ex, ey - MH + 6, 1, 4, H('lilac', 0, 1))         # a title bar
        if n < 11:                                              # a sidebar
            s.rect(ex, ey - MH + 11, 1, MH - 18, H('peri', 0, 1))
        elif 13 < n < n_end - 9:                            # and rows
            for k2, (role, hgt) in enumerate(
                    (('peri', 3), ('lilac', 3), ('peri', 2), ('lilac', 3))):
                s.rect(ex, ey - MH + 13 + k2 * 6, 1, hgt, P(role, 0))
    for n in range(6, 20):                       # the glare, down a corner
        ex, ey = edge[n]
        s.rect(ex, ey - MH + 7 + (n - 6) // 2, 1, 5, P('screen', 0))
    for t in (0, 1, 2):                          # three dots in the bar
        ex, ey = edge[7 + t * 3]
        s.rect(ex, ey - MH + 7, 1, 2, P('cream', 0))
    # The cable, before the neck so the neck covers where it leaves the
    # back of the casing: down behind the post, then a loose turn across
    # the desk, which is the one line on the whole piece that is allowed
    # not to be on the 2:1 stair, because a cable is not architecture.
    for t in range(17):
        u = t / 16.0
        s.rect(int(round(x + 5 + 3 * u * u)), y - 21 + t, 2, 1, P('slab', 1))
    for t in range(8):
        s.rect(x + 8 + t * 2, y - 5 + (t * t) // 5, 2, 2, P('slab', 1))
    s.rect(x - 3, y - 24, 3, 18, H('cream', 0, 1))      # the neck
    s.rect(x, y - 24, 3, 18, P('cream', 2))
    diamond(s, x - 20, y - 6, 40, P('cream', 2))        # the base
    diamond(s, x - 20, y - 10, 40, H('cream', 0, 1))
    diamond(s, x - 16, y - 12, 32, P('cream', 0))


# --------------------------------------------------------------- the chair
def chair(s, i, j, part='all'):
    """An office chair seen from behind: a five-spoke base on wheels, one
    post, a round seat and a rounded back.

    It draws in two parts because it is tucked under the desk and the
    desk passes through it - the base, the post and the seat behind the
    desktop, the back in front of it. The spokes are an ellipse's worth
    of directions rather than a star drawn flat: each runs out along its
    own 2:1 line, so the base lies on the floor instead of standing up
    in the picture plane.
    """
    x, y = grid(i, j)
    SEAT_H, POST, BACK_H = 7, 20, 34
    if part != 'back':
        pool(s, x, y - 1, 20, 10, 0.2)
        for k in range(5):                              # five spokes
            ang = math.pi / 2 + k * 2 * math.pi / 5
            ex, ey = x + math.cos(ang) * 21, y - 3 + math.sin(ang) * 10.5
            for t in range(11):
                u = t / 10.0
                px = int(round(x + (ex - x) * u))
                py = int(round(y - 3 + (ey - (y - 3)) * u))
                wdt = 5 - int(u * 2)
                s.rect(px - wdt // 2, py - 2, wdt, 2, H('slab', 0, 1))
                s.rect(px - wdt // 2, py, wdt, 2, P('slab', 1))
            ellipse(s, ex, ey + 1, 3, 3, P('slab', 1))   # the wheel
            ellipse(s, ex, ey - 1, 3, 2, H('slab', 0, 1))
        s.rect(x - 3, y - 7 - POST, 3, POST, H('slab', 0, 1))   # the post
        s.rect(x, y - 7 - POST, 3, POST, P('slab', 1))
        # The seat: a cushion with a FLAT top and the edge rounded off
        # only in the last couple of rows. Built as a stack of ellipses
        # that shrink all the way up it domed, and a domed seat is a
        # mushroom; the top has to be one plane with a soft lip.
        sy = y - 6 - POST
        for n in range(SEAT_H):
            back = 0 if n < SEAT_H - 2 else (SEAT_H - 1 - n) - 2
            ellipse(s, x, sy - n, 21 + back, 10 + back // 2,
                    P('wood', 2) if n < 2 else H('wood', 1, 2))
        ellipse(s, x, sy - SEAT_H, 21, 10, P('wood', 1))     # the flat top
        ellipse(s, x - 2, sy - SEAT_H - 1, 17, 8, H('wood', 0, 1))
        ellipse(s, x - 5, sy - SEAT_H - 2, 10, 4, P('wood', 0))
    if part == 'under':
        return
    # The back, seen from behind: a rounded rectangle about as wide as
    # the seat, with the corners taken off rather than a tall narrow
    # shape that tapers. It rides on a short stem so it does not merge
    # with the seat into one acorn, and it is drawn straight up rather
    # than tipped back, because tipping it means dropping a row here and
    # there and every dropped row is a white line across it.
    by = y - 6 - POST - SEAT_H - 6
    s.rect(x - 6, by, 6, 8, H('wood', 1, 2))                 # the stem
    s.rect(x, by, 6, 8, P('wood', 2))
    for n in range(BACK_H):
        t = n / float(BACK_H - 1.0)
        half = 20 - int(round(2 * (2 * t - 1) ** 4))         # barely waisted
        cap = max(0, 4 - n) + max(0, n - (BACK_H - 6))       # corners off
        half -= (0, 1, 2, 4, 7)[min(4, cap)]
        if half < 2:
            continue
        yy = by - n
        s.rect(x - half, yy, half * 2, 1, H('wood', 1, 2))
        s.rect(x - half, yy, half, 1, P('wood', 1))      # lit from the left
        s.rect(x + half - 4, yy, 4, 1, P('wood', 2))
        if n > BACK_H - 4:                               # its own top edge
            s.rect(x - half, yy, half * 2, 1, P('wood', 0))
        if 5 < n < BACK_H - 6:                           # a seam up it
            s.rect(x - 1, yy, 2, 1, P('wood', 2))


# ------------------------------------------------------- things on the desk
def keyboard(s, i, j, up, dy=0):
    """Keys on the 2:1 lines, in rows, with the board's own lip around."""
    x, y = grid(i, j, up)
    y += dy
    span, depth = 1.5, 11
    w = int(span * TW)
    p = (x - w // 2 + depth, y - w // 4 - depth // 2)
    pool(s, x, y + 3, 26, 11, 0.12)
    iso_slab(s, p, span, depth, P('cream', 0), P('cream', 2), h=4)
    base = iso_edge(p, span, +1)
    for n in range(3, len(base) - 4, 4):
        ex, ey = base[n]
        for t in (2, 4, 6, 8):
            s.rect(ex - 2 * t, ey + t, 3, 2, H('lilac', 0, 1))
            s.rect(ex - 2 * t, ey + t, 3, 1, P('lilac', 0))


def mousepad(s, i, j, up, dy=0):
    """A small pad with the mouse on it, both flat on the desk."""
    x, y = grid(i, j, up)
    y += dy
    span, depth = 0.8, 9
    w = int(span * TW)
    p = (x - w // 2 + depth, y - w // 4 - depth // 2)
    iso_slab(s, p, span, depth, H('lilac', 0, 1), P('lilac', 2), h=2)
    mx, my = x + 6, y - 2
    pool(s, mx, my + 3, 7, 4, 0.12)
    ellipse(s, mx, my + 1, 6, 4, P('cream', 2))             # the mouse
    ellipse(s, mx, my - 1, 6, 4, H('cream', 1, 2))
    ellipse(s, mx - 1, my - 2, 4, 2, H('cream', 0, 1))
    s.rect(mx - 1, my - 3, 1, 3, P('cream', 2))             # its seam


def mug(s, i, j, up, dy=0):
    """A butter mug with a handle, lit on its right like every round
    thing in the room. Mug-sized: a keyboard is about three of these
    across, and at twice this it was a canister."""
    x, y = grid(i, j, up)
    y += dy
    pool(s, x, y, 8, 4, 0.15)
    s.rect(x + 4, y - 10, 3, 2, P('butter', 2))             # the handle
    s.rect(x + 5, y - 9, 2, 5, P('butter', 2))
    s.rect(x + 4, y - 5, 3, 2, P('butter', 2))
    ellipse(s, x, y - 2, 7, 3, P('butter', 2))
    s.rect(x - 7, y - 13, 14, 11, P('butter', 1))           # the body
    s.rect(x - 7, y - 13, 4, 11, P('butter', 2))
    s.rect(x - 3, y - 13, 3, 11, H('butter', 1, 2))
    s.rect(x + 1, y - 13, 5, 11, H('butter', 0, 1))
    s.rect(x + 3, y - 13, 2, 11, P('butter', 0))
    ellipse(s, x, y - 2, 7, 3, H('butter', 1, 2))           # the base curve
    s.rect(x - 7, y - 12, 14, 1, P('butter', 0))
    ellipse(s, x, y - 13, 7, 3, P('butter', 0))             # the rim
    ellipse(s, x, y - 13, 5, 2, P('wood', 3))               # what is in it


STEAM = (                               # three rises, each a little higher
    ((0, 0), (1, -4), (-1, -8)),
    ((1, -2), (-1, -6), (1, -10)),
    ((0, -4), (2, -8), (0, -12)),
    ((-1, -6), (1, -10), (-1, -14)),
)


def steam(s, i, j, up, phase, dy=0):
    """Three or four soft pixels lifting off the mug and fading out. It is
    the only thing on the desk that moves, so it is kept to a wisp: a
    plume at this size reads as smoke."""
    x, y = grid(i, j, up)
    y += dy - 15
    for n, (dx, dyy) in enumerate(STEAM[phase % len(STEAM)]):
        if y + dyy < 0:
            continue
        c = (P('cream', 0), H('cream', 0, 1), P('cream', 1))[n]
        s.rect(x + dx - 1, y + dyy, 2, 2, c)


def pencup(s, i, j, up, dy=0):
    """A cup of pens, each a different pastel, leaning different ways."""
    x, y = grid(i, j, up)
    y += dy
    pool(s, x, y, 10, 5, 0.15)
    for k, (dx, hgt, role) in enumerate(((-4, 20, 'pink'), (-1, 25, 'peri'),
                                         (3, 22, 'green'), (5, 17, 'butter'))):
        lean = (k - 1)
        s.rect(x + dx, y - 10 - hgt, 2, hgt, P(role, 1))
        s.rect(x + dx, y - 10 - hgt, 1, hgt, H(role, 0, 1))
        s.rect(x + dx + lean, y - 10 - hgt, 2, 3, P(role, 0))
    ellipse(s, x, y - 2, 9, 5, P('lilac', 2))
    s.rect(x - 9, y - 13, 18, 11, H('lilac', 1, 2))
    s.rect(x - 9, y - 13, 6, 11, P('lilac', 2))
    s.rect(x + 4, y - 13, 4, 11, P('lilac', 1))
    ellipse(s, x, y - 2, 9, 5, H('lilac', 1, 2))
    ellipse(s, x, y - 13, 9, 5, P('lilac', 0))
    ellipse(s, x, y - 13, 6, 3, P('lilac', 2))


def stickies(s, i, j, up, dy=0):
    """Two small notes lying on the desk, one lapped over the other."""
    x, y = grid(i, j, up)
    y += dy
    for k, role in (('1', 'butter'), ('0', 'pink')):
        dx, dyy = (0, 0) if k == '1' else (-7, 3)
        p = (x + dx - 6, y + dyy - 9)
        iso_slab(s, p, 0.4, 7, P(role, 0), P(role, 2), h=2)
        for n, (ex, ey) in enumerate(iso_edge(p, 0.4, +1)):
            if n % 5 == 2:
                for t in range(2, 6):
                    s.put(ex - 2 * t, ey + t, P(role, 2))


def deskplant(s, i, j, up, dy=0):
    """A little pot of something green, for the one warm note that is not
    peach and the one thing on the desk with no straight edge."""
    x, y = grid(i, j, up)
    y += dy
    pool(s, x, y, 11, 6, 0.15)
    for ang, ln in ((-62, 17), (-38, 21), (-14, 15), (12, 20), (40, 14)):
        a = math.radians(ang - 90)
        for t in range(ln):
            u = t / float(ln - 1)
            px = x + math.cos(a) * t * 0.9
            py = y - 13 + math.sin(a) * t - u * u * 3
            wdt = 3 if u < 0.7 else 2
            s.rect(int(round(px)) - wdt // 2, int(round(py)), wdt, 2,
                   P('green', 1) if ang > -20 else H('green', 1, 2))
            if u > 0.5:
                s.put(int(round(px)), int(round(py)), P('green', 0))
    ellipse(s, x, y - 3, 10, 5, P('peach', 2))
    s.rect(x - 10, y - 14, 20, 11, H('peach', 1, 2))
    s.rect(x - 10, y - 14, 6, 11, P('peach', 2))
    s.rect(x + 5, y - 14, 4, 11, P('peach', 1))
    ellipse(s, x, y - 3, 10, 5, H('peach', 1, 2))
    ellipse(s, x, y - 14, 10, 5, P('peach', 0))
    ellipse(s, x, y - 14, 7, 3, P('peach', 2))
    ellipse(s, x, y - 14, 5, 2, H('wood', 2, 3))            # the soil


# ------------------------------------------------------------------ the cat
# She is not redrawn. Her design is settled - the ears, the eyes, the
# nose, the mouth, the ruff, the tail wrapped round her front - and the
# one thing a redraw cannot do is leave it alone. So she is her own
# sprite out of iso.py with every pixel doubled: the same picture,
# pixel for pixel, at the size the new furniture needs her to be. Her
# pixels are twice the size of everything around her, which is the price
# of not touching her, and at 1x it reads as her being drawn softer than
# the furniture rather than as a mistake.


def _x2(src):
    """One sprite at twice the size, nearest neighbour. Integer scaling,
    so no pixel is ever half a pixel and nothing is resampled."""
    out = Surface(src.w * 2, src.h * 2)
    for y in range(src.h):
        for x in range(src.w):
            c = src.at(x, y)
            if c is not None:
                out.rect(x * 2, y * 2, 2, 2, c)
    return out


def miso(swish=0, blink=False):
    return _x2(iso.miso(swish, blink))


def cat_idle():
    """Her idle loop, frames and all, doubled. The tail's tip travels six
    pixels and lifts two here, because the loop it comes from moved three
    and one - so the sweep stays as visible at this 1x as it was at the
    old one."""
    frames, delays = iso.cat_idle()
    return [_x2(f) for f in frames], delays



# ------------------------------------------------------------------ output
def desk_corner(s, phase=0):
    """The desk, its chair and everything on it, in the room's own grid
    coordinates. Step 1's whole test: if this reads at 1x, the rest of
    the room can be drawn the same way."""
    obj(s, chair, 3.15, 0.9, 'under')
    contact(s, 2, 0, 4, 1)
    obj(s, desk, 2, 0, 4, 1)
    obj(s, keyboard, 2.95, 0.15, DESK_H, dy=8)
    desk_shadow(s, 3, 0.05, DESK_H, 22, 10, dy=-6)
    obj(s, computer, 3, 0.05, DESK_H, dy=-6)
    obj(s, deskplant, 5.2, -0.35, DESK_H, dy=-2)
    obj(s, pencup, 4.8, -0.2, DESK_H, dy=-2)
    obj(s, stickies, 5.05, -0.28, DESK_H, dy=2)
    obj(s, mug, 4.1, -0.2, DESK_H, dy=2)
    obj(s, mousepad, 4.4, 0.22, DESK_H, dy=8)
    obj(s, chair, 3.15, 0.9, 'back')
    obj(s, steam, 4.1, -0.2, DESK_H, phase, dy=2)


OUT = os.path.join(HERE, '_review')


def stage(draw, w, h, ox, oy, name=None, scale=6):
    """One piece on its own, at six times, on a plain ground."""
    global OX, OY
    s = Surface(w, h)
    s.rect(0, 0, w, h, P('bg', 1))
    keep = (OX, OY)
    OX, OY = ox, oy
    _SHADOWED.clear()
    try:
        draw(s)
    finally:
        OX, OY = keep
    if name:
        write_png(os.path.join(OUT, name + '.png'), s, scale)
    return s


def old_desk_corner(s):
    """The same corner as it stands today, drawn by iso.py's own objects
    in iso.py's own grid - the thing the new one has to be worth."""
    iso._SHADOWED.clear()
    keep = (iso.OX, iso.OY)
    iso.OX, iso.OY = 14, 56
    try:
        iso.obj(s, iso.chair, 3.1, 1.3, 'under')
        iso.contact(s, 2, 0, 3.6, 1)
        iso.obj(s, iso.desk, 2, 0, 3.6, 1)
        iso.obj(s, iso.mug, 4, 0, 16, dy=2)
        iso.desk_shadow(s, 3, 0, 16, 10, 4, dy=-4)
        iso.obj(s, iso.computer, 3, 0, 16, dy=-4)
        iso.obj(s, iso.keyboard, 2.9, 0, 16, dy=6)
        iso.obj(s, iso.mousepad, 4.4, 0.2, 16, dy=4)
        iso.obj(s, iso.chair, 3.1, 1.3, 'back')
    finally:
        iso.OX, iso.OY = keep


def pair(old, new, scale, name, grey=False):
    """The old piece and the new one side by side, each at its own
    native pixels and both blown up by the same factor. They are not the
    same size on the page, and that is the comparison: the room itself
    is twice as big now, so the honest question is what the second pixel
    bought, not whether it can be made to fit the old frame."""
    gap = 8
    w = old.w + gap + new.w
    h = max(old.h, new.h)
    s = Surface(w, h)
    s.rect(0, 0, w, h, P('bg', 1))
    s.blit(old, 0, h - old.h)
    s.blit(new, old.w + gap, h - new.h)
    path = os.path.join(OUT, name + '.png')
    (write_grey if grey else write_png)(path, s, scale)
    return s


def write_grey(path, surf, scale=1):
    saved = dict(RGB)
    for k, (r, g, b) in saved.items():
        y = int(round(0.299 * r + 0.587 * g + 0.114 * b))
        RGB[k] = (y, y, y)
    try:
        write_png(path, surf, scale)
    finally:
        RGB.clear()
        RGB.update(saved)


if __name__ == '__main__':
    if not os.path.isdir(OUT):
        os.makedirs(OUT)
    d = stage(desk_corner, 300, 280, 22, 108, 'r2-desk-6x', 6)
    write_grey(os.path.join(OUT, 'r2-desk-grey.png'), d, 3)
    old = Surface(156, 148)
    old.rect(0, 0, old.w, old.h, P('bg', 1))
    old_desk_corner(old)
    for k in (1, 3):
        pair(old, d, k, 'r2-desk-vs-%dx' % k)
    pair(old, d, 3, 'r2-desk-vs-grey', grey=True)
    c, oc = miso(), iso.miso()
    write_png(os.path.join(OUT, 'r2-cat-6x.png'), c, 6)
    for k in (1, 3):
        pair(oc, c, k, 'r2-cat-vs-%dx' % k)
    frames, delays = cat_idle()
    write_gif(os.path.join(OUT, 'r2-cat-tail.gif'), frames, delays, scale=3)
    print('desk %dx%d (was %dx%d)   cat %dx%d (was %dx%d)'
          % (d.w, d.h, old.w, old.h, c.w, c.h, oc.w, oc.h))
    print('%d colours in the palette' % len(PALETTE))
