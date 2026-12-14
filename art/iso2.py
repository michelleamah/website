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


def add_role(name, ramp):
    """Register a ramp of my own alongside the imported ones. Pal builds
    its tables once at import, so putting a ramp into RAMPS afterwards
    gets the colours but none of the outlining - every step has to be
    entered into out_of, out_dark and sunlit by hand or the material
    draws with no edge at all."""
    RAMPS[name] = ramp
    for n, hexv in enumerate(ramp):
        register('B.%s.%d' % (name, n), hexv)
    deep = register('B.%s.4' % name, mix(ramp[3], DEEP, 0.5))
    for n in range(4):
        k = 'B.%s.%d' % (name, n)
        P.out_of[k] = 'B.%s.3' % name
        P.out_dark[k] = deep
        P.sunlit[k] = derived(mix(ramp[n], iso.WARM, 0.42))


# The sofa's own oat: the imported one is a cool ivory a couple of steps
# off the cream walls and the cream desk, and at twice the size the sofa
# is the largest single area in the room, so it was reading as a piece of
# the wall. This one is warmer and its steps are further apart - 22 from
# top to lit side, 54 to the shadow side, against 21 and 45 for the rest.
add_role('oatw', ('#F7EFDF', '#E6D8C2', '#C9B79E', '#A08C75'))

# The chair's blush. The imported pink is the cat's bed and her bowls -
# a saturated bubblegum that would pull the eye straight to the desk and
# away from everything else in the room. This one is the same hue washed
# out toward the cream walls, so the chair reads as upholstery.
add_role('blush', ('#FBE0E4', '#F3C7CE', '#DCA4AF', '#B07E8B'))

# The sofa's whites. Two of them, because one white for the frame and
# the cushions both would collapse the thing into a single soft lump -
# the frame's job is to draw the structure, so it keeps the darker of
# the pair and the cushions keep the brighter, which is the order the
# wood and the oat were in. Both step toward lavender rather than grey,
# so the shading stays in the room's own family.
#
# The pair started only 18 points of luminance apart at the top rung,
# which is inside the outline's own contrast - so the frame was being
# drawn by its outline and almost nothing else, and at 6x the sofa went
# flat. The frame drops to about 30 points clear, which reads as a
# painted frame against white cushions without taking it out of the
# pastel range or making it a grey.
add_role('snowf', ('#E2DAF2', '#CEC5E4', '#ADA2CB', '#897DA8'))
add_role('snowc', ('#FDFBFF', '#F0ECF9', '#DAD3EB', '#B4ABCD'))

# --------------------------------------------------------- times of day
# The same room at four hours. Each one is a sky, a cast over everything
# in the room, how far the window light reaches across the floor, and
# whether the fairy lights are lit. Changing the hour is one argument to
# room(), not a second room: every object follows the cast, so a thing
# drawn once is correctly lit at all four without knowing they exist.
TIMES = ('morning', 'afternoon', 'sunset', 'night')

# The window's four bands, top of the sky down to the horizon. Sunset is
# the one the room was drawn for and keeps the original four roles.
SKY = {
    'morning':   ('#BFD9F2', '#D6E4F3', '#F3DCE2', '#FCE5CD'),
    'afternoon': ('#8FC4EE', '#A4D0F1', '#BADCF5', '#D0E8F9'),
    'night':     ('#2F2851', '#393163', '#443B74', '#524888'),
}

for _t, _bands in SKY.items():
    for _n, _c in enumerate(_bands):
        add_role('%s%d' % (_t, _n + 1),
                 (mix(_c, '#FFFFFF', 0.20), _c,
                  mix(_c, DEEP, 0.20), mix(_c, DEEP, 0.38)))

SKY['sunset'] = None            # drawn in the original sky1..sky4 roles

# What the hour does to the room: a colour everything is mixed toward,
# and how far. Afternoon is the neutral one and does nothing. Night is
# a dusty purple-blue and stops well short of black - the guide has no
# near-black in it, and a room you cannot see is not cosy.
CAST = {
    'morning':   ('#CBDEF7', 0.15),
    'afternoon': (None, 0.0),
    'sunset':    ('#FFD79A', 0.15),
    'night':     ('#443F78', 0.40),
}

# How far the window light runs across the floor. Low morning sun comes
# in long and flat, the afternoon is more overhead, and at night there
# is nothing to come in.
REACH = {'morning': 9, 'afternoon': 4, 'sunset': 7, 'night': 0}

# And what the clock on the desk reads at each of them. The minute
# matters as much as the hour: on a face this small two hands within
# about 20 degrees of each other merge into one, and the clock stops
# reading as a clock. 6:30 did exactly that - both hands pointing very
# nearly straight down - so the evening is 6:20, which separates them
# by seventy degrees and still says early evening.
HOUR = {'morning': (8, 0), 'afternoon': (13, 0),
        'sunset': (18, 20), 'night': (22, 0)}


def sky_roles(time):
    return (('sky1', 'sky2', 'sky3', 'sky4') if time == 'sunset'
            else tuple('%s%d' % (time, n) for n in (1, 2, 3, 4)))


def cast_light(s, time):
    """The whole room under one light, applied last of all: every pixel
    mixed toward the hour's own colour by the same amount. Doing it here
    rather than per object is the point - it means an object drawn once
    is lit correctly at all four hours, and a new one is too, without
    anybody remembering to light it."""
    col, t = CAST[time]
    if not col:
        return
    seen = {}
    for n, c in enumerate(s.px):
        if c is None:
            continue
        if c not in seen:
            seen[c] = derived(mix(PALETTE[c], col, t))
        s.px[n] = seen[c]


def ellipse(s, cx, cy, rx, ry, c):
    """A filled ellipse. Round props - a seat, a mug, a pot - are round,
    and a diamond is not; at this size the difference shows."""
    for y in range(int(cy - ry), int(cy + ry) + 1):
        dy = (y - cy) / float(ry)
        if abs(dy) > 1:
            continue
        half = rx * math.sqrt(max(0.0, 1 - dy * dy))
        s.rect(int(round(cx - half)), y, max(1, int(round(half * 2))), 1, c)


HEART = ('..XX...XX..',
         '.XXXX.XXXX.',
         'XXXXXXXXXXX',
         'XXXXXXXXXXX',
         '.XXXXXXXXX.',
         '..XXXXXXX..',
         '...XXXXX...',
         '....XXX....',
         '.....X.....')


def pillow(s, cx, cy, w, h, role, heart=None):
    """A soft throw pillow, drawn face-on in screen space rather than as a
    little box on the grid.

    A cushion built out of iso_box is a block with a stair-stepped top,
    and no amount of shading makes a block soft. This is a superellipse -
    a square with its corners pinched in - shaded from a highlight set
    off to the lit side so it reads round, with a seam run inside the
    rim and the rim itself a step darker.

    `heart` prints a heart on it in that role. Drawn AS a heart, from the
    implicit curve, it came out a ring with two ears: at twenty pixels
    across the lobes and the point want more rows than the shading needs
    to read round, and the two cannot both have them. A heart printed on
    a square pillow is legible at 1x, which the heart-shaped one was not.
    """
    for yy in range(-h - 2, h + 3):
        for xx in range(-w - 2, w + 3):
            nx, ny = xx / float(w), yy / float(h)
            k = abs(nx) ** 2.8 + abs(ny) ** 2.8
            if k > 0.96:
                continue                 # 0.96, not 1: at exactly 1 the
            d = math.sqrt((nx - 0.26) ** 2 + (ny - 0.20) ** 2) / 1.3
            if k > 0.88:                 # four axis points stick out one
                c = H(role, 2, 3)        # pixel each and read as spikes
            elif 0.58 < k < 0.70:
                c = P(role, 2)                          # the seam
            elif d < 0.28:
                c = P(role, 0)                          # the puffy middle
            elif d < 0.50:
                c = H(role, 0, 1)
            elif d < 0.74:
                c = P(role, 1)
            else:
                c = H(role, 1, 2)
            s.put(cx + xx, cy + yy, c)
    if not heart:
        return
    hw, hh = len(HEART[0]), len(HEART)
    for n, row in enumerate(HEART):
        for m, ch in enumerate(row):
            if ch == 'X':
                x, y = cx - hw // 2 + m, cy - hh // 2 + n
                s.put(x, y, P(heart, 1) if n else P(heart, 0))
                if n > 1 and m < hw // 2 - 1:           # lit from the same
                    s.put(x, y, H(heart, 1, 2))         # side as the pillow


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
    # A pixel of lighter colour along the arris where each face meets
    # the top. Every edge in the room that turns up toward the light
    # catches one, and without them a box's top and its sides run
    # together into one shape at a glance - which is exactly what the
    # squint test shows.
    lit = h > foot + 1
    face(s, r_edge, h, P(role, 2), H(role, 1, 2) if lit else None)
    face(s, l_edge, h, P(role, 1), H(role, 0, 1) if lit else None)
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


def dim(s, x, y, strength, once=None):
    """Darken one pixel a step toward the deep plum, never twice."""
    if strength <= 0:
        return
    c = s.at(x, y)
    if c is None:
        return
    if once is not None:
        if (x, y) in once:
            return
        once.add((x, y))
    s.put(x, y, shade(c, strength))


def lift(s, x, y, role, step=0):
    """A one-pixel highlight along an edge that faces the light."""
    if s.at(x, y) is not None:
        s.put(x, y, P(role, step))


def depth_bands(s):
    """A stepped gradient over the floor: the boards go a little darker
    as they run back toward the corner where the two walls meet, in
    small flat steps rather than a blur.

    Without it the floor is one even field from the back corner to the
    front point, and a field that even reads as a flat shape no matter
    what is standing on it. The steps have to be small and several: two
    big ones put a visible edge across the middle of the floor, and an
    edge across the floor reads as a stain on the boards rather than as
    distance.

    The walls used to get the same treatment, and it was a mistake. A
    floor is lit from above, so it genuinely falls off with distance;
    a flat wall facing the room does not, and five stepped bands across
    it read as patches of a different paint rather than as depth. Each
    wall is now one colour from the wainscot to the ceiling, and what
    breaks it up is what should: the shadows objects throw on it, the
    light out of the window, and the lamp.
    """
    once = set()
    for i in range(FLOOR_N):
        for j in range(FLOOR_N):
            d = i + j                       # five small steps, not two:
            k = max(0.0, 0.095 - 0.019 * (d // 3))
            if not k:
                continue
            p = (OX + (i - j) * TW, OY + (i + j) * TH)
            tiles(p, 1, 1,
                  lambda x, y, _i, _j, k=k: dim(s, x, y, k, once))


def seam_ao(s):
    """The dark line where the floor meets a wall, and the deeper one
    down the corner where the two walls meet. Light cannot get into a
    join, so every join in the room is a step darker than either of the
    surfaces that make it - it is the cheapest thing in the whole pass
    and the one that does most to stop the room reading as flat."""
    once = set()
    for d in (+1, -1):
        for x, y in iso_edge((OX, OY), FLOOR_N, d):
            for t in range(8):
                dim(s, x, y + t, 0.24 - t * 0.028, once)
    # The corner itself, kept narrow. It ran nine pixels on to each wall
    # and faded out over them, which on an otherwise flat wall is not a
    # join any more - it is a strip of darker paint down the back of the
    # room. Three pixels reads as the corner and nothing else.
    for n in range(3):
        k = 0.20 - n * 0.055
        for yy in range(OY - WALL_H - 6, OY):
            dim(s, OX - 1 - n, yy, k, once)
            dim(s, OX + 2 + n, yy, k, once)


def wall_ao(s, d, side, span, up, h, strength=0.15):
    """What a tall thing standing against a wall throws on to it: a band
    up the wall behind it, darkest at its back and falling off above."""
    once = set()
    for x, y in iso_edge(wall(d, side, 0), span, side):
        for t in range(h):
            dim(s, x, y - up - t, strength * (1.0 - t / float(max(1, h))),
                once)


def cast(s, i, j, a, b, strength=0.10, reach=0.5):
    """The shadow a piece of furniture throws forward on to the floor.

    The room's light comes from the two windows, which are high on the
    back walls, so every shadow falls toward the viewer - the one
    direction in an isometric room where a shadow is not hidden behind
    the thing casting it."""
    contact(s, i + reach, j + reach, a, b, strength)


def contact(s, i, j, a, b, strength=0.17):
    """A soft shadow on the floor under a piece of furniture."""
    p = (OX + int((i - j) * TW), OY + int((i + j) * TH))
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


# When this is a dict, every tagged obj() call files the surface it drew
# under its tag. That is how the page gets its hit areas: they are
# measured from the very draw that paints the object, so moving a thing
# in room() moves its hover outline and its click area with it. Nothing
# downstream ever types a pixel coordinate.
_CAPTURE = None

# Tags listed here are drawn as usual and then NOT laid down. Rendering
# the room with every tag hidden gives the backdrop: the walls, the
# floor, the rug, the shadows and the light, with nothing standing on
# them. The page rebuilds any patch of the room from that backdrop plus
# the sprites, which is what lets an object hop without leaving a hole
# where it was.
_HIDE = frozenset()


def obj(s, fn, *a, **kw):
    """Draw one object alone, outline it in its own colours, lay it down."""
    tag = kw.pop('tag', None)
    tmp = Surface(s.w, s.h)
    fn(tmp, *a, **kw)
    outline_by_material(tmp)
    if not (tag and tag in _HIDE):
        s.blit(tmp, 0, 0)
    if _CAPTURE is not None and tag:
        _CAPTURE.setdefault(tag, []).append(tmp)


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
    span, MH, D = 1.9, 46, 5
    BEZ, CHIN = 4, 7                    # thin all round, heavier underneath
    w = int(span * TW)
    edge = iso_edge((x - w // 2, y - w // 4 - 20), span, +1)
    n_end = len(edge) - 1

    def inset(n):                       # how far the rounded corner eats
        d = min(n, n_end - n)           # into this column, top and bottom
        return (4 if d == 0 else
                3 if d < 3 else
                2 if d < 5 else
                1 if d < 8 else 0)

    # Three faces and no fourth. The monitor is a thin box standing on
    # the desk, and from here only its front, its top and its down-right
    # end can be seen - the back points away. The depth is carried by
    # the end and the top, swept back up-right along the 2:1 lines, D
    # pixels deep: a slim casing, not a box.
    # Each step back is two pixels across and one up, so a one-pixel
    # stamp per step leaves a gap at every odd column - the checkerboard
    # you get from sweeping an iso edge by hand. Two wide exactly tiles
    # it, and the faces come out solid.
    # EVERY column goes into the lip, the rounded corners included. Left
    # to the columns whose corner is barely cut, the top face stopped
    # seven columns short of the end and its swept back edge therefore
    # stopped fourteen pixels short of the end panel's - which is the
    # notch at the top right where the top overhung the side and the
    # side started lower down.
    lip = [(ex, ey - MH + inset(n)) for n, (ex, ey) in enumerate(edge)]
    sweep_up(s, lip, D, H('cream', 0, 1))        # the top, back to front
    sweep_up(s, [p for p in lip if lip[4][0] < p[0] < lip[-5][0]], 2,
             P('cream', 0))
    ex, ey = edge[n_end]                         # the thick end, likewise
    kb = inset(n_end)                            # the bevel carries round
    for t in range(D, -1, -1):                   # the corner unchanged, so
        # the end panel and the top face share one edge all the way back
        s.rect(ex + 2 * t, ey - t - MH + kb, 2, MH - 2 * kb,
               P('cream', 2) if t else H('cream', 1, 2))
    gl_top = MH - BEZ                   # the glass, measured from the foot
    gl_bot = CHIN
    for n, (ex, ey) in enumerate(edge):
        k = inset(n)
        s.rect(ex, ey - MH + k, 1, MH - 2 * k, H('cream', 0, 1))
        s.rect(ex, ey - MH + k, 1, 1, P('cream', 0))
        s.rect(ex, ey - k - 1, 1, 1, P('cream', 2))
        if not BEZ - 1 < n < n_end - (BEZ - 1):
            continue
        u = (n - BEZ) / float(n_end - 2 * BEZ)   # across the screen, 0..1
        g = ey - gl_top                          # the top of the glass
        s.rect(ex, g, 1, gl_top - gl_bot, P('cream', 0))    # the page
        s.rect(ex, g, 1, 6, H('peri', 0, 1))                # its tab strip
        s.rect(ex, g + 6, 1, 1, P('peri', 2))
        for k2, (du, role) in enumerate(((0.04, 'pink'), (0.09, 'peach'),
                                         (0.14, 'green'))):
            if du < u < du + 0.035:                         # three dots
                s.rect(ex, g + 2, 1, 2, P(role, 0))
        if 0.06 < u < 0.46:                      # a big picture block down
            s.rect(ex, g + 9, 1, 17, H('peri', 0, 1))       # the left half
            s.rect(ex, g + 9, 1, 2, P('peri', 0))
        if 0.52 < u < 0.94:                      # and lines of writing
            for k2, hgt in enumerate((2, 2, 2, 2)):         # down the right
                s.rect(ex, g + 10 + k2 * 6, 1, hgt,
                       P('pink', 1) if k2 else P('lilac', 2))
        if 0.86 < u < 0.95:                      # a note pinned top right
            s.rect(ex, g + 9, 1, 6, P('butter', 1))
            s.rect(ex, g + 9, 1, 1, P('butter', 0))
        if 0.80 < u < 0.90:                      # and a chip at the foot
            s.rect(ex, g + 29, 1, 4, P('green', 1))
            s.rect(ex, g + 29, 1, 1, P('green', 0))
    for n in range(BEZ + 1, BEZ + 8):            # a short glare, top corner
        ex, ey = edge[n]
        s.rect(ex, ey - gl_top + 1 + (n - BEZ) // 2, 1, 3, P('screen', 0))
    ex, ey = edge[n_end // 2]                    # a webcam in the top bezel
    s.rect(ex, ey - MH + 1, 1, 2, P('slab', 1))
    ex, ey = edge[n_end // 2]                    # and a power light below
    s.rect(ex, ey - 4, 1, 1, P('green', 0))
    # The cable, before the neck so the neck covers where it leaves the
    # back of the casing: down behind the post, then a loose turn across
    # the desk, which is the one line on the whole piece that is allowed
    # not to be on the 2:1 stair, because a cable is not architecture.
    for t in range(14):
        u = t / 13.0
        s.rect(int(round(x + 5 + 3 * u * u)), y - 18 + t, 2, 1, P('slab', 1))
    for t in range(8):
        s.rect(x + 8 + t * 2, y - 5 + (t * t) // 5, 2, 2, P('slab', 1))
    s.rect(x - 4, y - 19, 4, 14, H('cream', 0, 1))      # a short, broad neck
    s.rect(x, y - 19, 4, 14, P('cream', 2))
    ellipse(s, x, y - 3, 12, 5, P('cream', 3))          # the foot: a flat
    ellipse(s, x, y - 4, 12, 5, P('cream', 2))          # oval, its edge in
    ellipse(s, x, y - 6, 12, 5, H('cream', 0, 1))       # shade under the lip
    ellipse(s, x + 2, y - 7, 7, 3, P('cream', 0))       # and a few more


# --------------------------------------------------------------- the chair
def chair(s, i, j, part='all'):
    """A desk chair drawn on the floor grid rather than in the picture
    plane: it faces the monitor, straight out from the wall.

    Everything about it used to be face-on - a round seat drawn as a
    stack of screen ellipses and a backrest drawn as a flat rectangle
    standing square to the viewer - so it sat at a diagonal to the desk
    it belongs to and the three pieces on one line read as three pieces
    on three. Now the backrest is a box along the i lines, parallel to
    the desk's front edge and foreshortened with it; the seat is a
    superellipse laid on the grid, flat on top with a lip round its rim;
    and the spokes run out along their own directions in (i, j) and are
    squashed 2:1 on the way to the screen, so the base lies down.

    It draws in two parts because it tucks under the desk and the desk
    passes through it - the base, the post and the seat behind the
    desktop, the back in front of it.
    """
    # Sized against the room rather than against itself: the seat's
    # diamond comes out 69 px across, which is the keyboard's own width,
    # and the top of the back lands at 66 against a 54 px desktop - a
    # little over it, the way a real chair stands at a real desk. At
    # four fifths of this it was a stool pushed up to a table.
    SA, SB = 1.08, 1.08                 # the seat's footprint, in tiles
    POST, SEAT_T, BACK_H = 24, 8, 28
    R = 'blush'
    cx = OX + int((i + SA / 2 - j - SB / 2) * TW)
    cy = OY + int((i + SA / 2 + j + SB / 2) * TH)
    if part != 'back':
        spokes = []
        for k in range(5):
            ang = math.pi / 2 + k * 2 * math.pi / 5
            di, dj = math.cos(ang) * 0.84, math.sin(ang) * 0.84
            spokes.append((int(round((di - dj) * TW)),
                           int(round((di + dj) * TH))))
        for ex, ey in sorted(spokes, key=lambda p: p[1]):
            for t in range(15):         # the arm, tapering to the wheel
                u = t / 14.0
                px = int(round(cx + ex * u))
                py = int(round(cy - 4 + ey * u))
                wdt = 8 - int(u * 4)
                s.rect(px - wdt // 2, py - 3, wdt, 3, H('slab', 0, 1))
                s.rect(px - wdt // 2, py, wdt, 3, P('slab', 1))
            ellipse(s, cx + ex, cy - 4 + ey + 1, 4, 4, P('slab', 2))
            ellipse(s, cx + ex, cy - 4 + ey - 1, 4, 3, H('slab', 0, 1))
        s.rect(cx - 5, cy - 9 - POST, 5, POST, H('slab', 0, 1))  # the post
        s.rect(cx, cy - 9 - POST, 5, POST, P('slab', 1))
        # The seat: a rounded diamond on the grid with a flat top, its
        # rim dropping a lip - mid on the side that turns down-left,
        # dark on the side that turns down-right, which is what every
        # box in the room does and what makes it sit in the same light.
        px = OX + int((i - j) * TW)
        py = OY + int((i + j) * TH) - POST - SEAT_T
        NA, NB = int(SA * TW), int(SB * TW / 2)
        outer = _iso_super(px, py, NA, NB, 1.0)
        foot_of = {}
        for y, (lo, hi) in outer.items():
            for x in range(lo, hi + 1):
                if y > foot_of.get(x, -10 ** 9):
                    foot_of[x] = y
        for x, y in foot_of.items():
            s.rect(x, y, 1, SEAT_T + 1, P(R, 1) if x < cx else P(R, 2))
        for y, (lo, hi) in outer.items():               # the flat top
            s.rect(lo, y, hi - lo + 1, 1, P(R, 0))
        for y, (lo, hi) in _iso_super(px, py, NA, NB, 0.80).items():
            s.rect(lo, y, hi - lo + 1, 1, H(R, 0, 1))   # a seam inside it
        for y, (lo, hi) in _iso_super(px + 1, py - 1, NA, NB, 0.62).items():
            s.rect(lo, y, hi - lo + 1, 1, P(R, 0))
    if part == 'under':
        return
    # The back, parallel to the desk's front edge: a box 0.7 of a tile
    # along i and a sixth of one through, so what we see of it is the
    # long face turned down-left - an iso parallelogram with the top
    # face and its lit arris above and the short end darker at the right.
    up = POST + SEAT_T
    BA, BJ = 0.98, SB - 0.26                            # its span and line
    # The stems sit INSIDE the backrest's own run of j, so the only part
    # of them that shows is the few pixels below it, and they are the
    # backrest's own colour: in lavender, what showed was two lit top
    # faces reading as chips of something else dropped on the seat.
    for di in (0.26, 0.73):                             # two short stems
        iso_box(s, i + di, j + BJ + 0.04, 0.09, 0.09, 6, R, up=up)
    iso_box(s, i + 0.05, j + BJ, BA, 0.19, BACK_H, R, up=up + 6)
    bx = OX + int((i + 0.05 - j - BJ - 0.19) * TW)
    by = OY + int((i + 0.05 + j + BJ + 0.19) * TH) - up - 6 - BACK_H
    for n, (x, y) in enumerate(iso_edge((bx, by), BA, +1)):
        if 5 < n < int(BA * TW) - 5 and n % 2 == 0:     # a seam down it
            s.rect(x, y + 7, 1, BACK_H - 14, H(R, 1, 2))


# ------------------------------------------------------- things on the desk
def keyboard(s, i, j, up, dy=0):
    """Keys on the 2:1 lines, in rows, with the board's own lip around."""
    x, y = grid(i, j, up)
    y += dy
    span, depth = 1.5, 11
    w = int(span * TW)
    p = (x - w // 2 + depth, y - w // 4 - depth // 2)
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
    # 11 deep, not 9, so the pad's front and back edges fall on the same
    # two lines as the keyboard's beside it. See WORKSTATION_COLUMN.
    span, depth = 0.8, 11
    w = int(span * TW)
    p = (x - w // 2 + depth, y - w // 4 - depth // 2)
    iso_slab(s, p, span, depth, H('lilac', 0, 1), P('lilac', 2), h=2)
    mx, my = x + 6, y - 2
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


# ----------------------------------------------------------- the shell
def wall(i, side, up):
    """A point on a back wall: i tiles along it, `up` px above the floor.
    side is +1 for the right wall, -1 for the left."""
    return (OX + int(side * i * TW), OY + int(i * TH) - up)


def shell(s):
    """Floor, two walls and the slab the whole thing stands on."""
    for i in range(FLOOR_N):                    # boards, not tiles: the
        for j in range(FLOOR_N):                # shade alternates with i
            diamond(s, OX + (i - j) * TW - TW, OY + (i + j) * TH,
                    TW * 2, P('floor', i % 2))  # only, so a run of tiles
    for i in range(FLOOR_N + 1):                # reads as one long plank
        for x, y in iso_edge((OX + i * TW, OY + i * TH), FLOOR_N, -1):
            s.put(x, y, P('floor', 2))          # the seams between them
    for i in range(FLOOR_N):                    # and a few board ends
        for j in range(0, FLOOR_N, 4):
            if (i + j) % 8 == 0:
                continue
            for x, y in iso_edge((OX + (i - j) * TW, OY + (i + j) * TH),
                                 1, +1):
                s.put(x, y, P('floor', 2))
    # The grain. At the old size this was 22 four-pixel ticks, because
    # more than that read as a dotted line ruled across the boards. With
    # twice the pixels a tick can be a real run that follows the board's
    # own 2:1 line, and there is room for ten times as many of them.
    for n in range(210):
        tx = OX - FLOOR_N * TW + 20 + (n * 53) % (FLOOR_N * TW * 2)
        ty = OY + 30 + (n * 37) % (FLOOR_N * TH * 2 - 40)
        run = 6 + (n * 7) % 14
        step = H('floor', 0, 1) if n % 3 else H('floor', 1, 2)
        for k in range(run):
            x, y = tx + k * 2, ty + k
            if s.at(x, y) in (P('floor', 0), P('floor', 1)):
                s.put(x, y, step if s.at(x, y) == P('floor', 0)
                      else H('floor', 1, 2))

    for d, step in ((+1, 1), (-1, 2)):          # the slab's front faces
        edge = iso_edge((OX + d * FLOOR_N * TW, OY + FLOOR_N * TH),
                        FLOOR_N, -d)
        face(s, edge, SLAB_H, P('slab', step))
        for n, (x, y) in enumerate(edge):
            s.rect(x, y + SLAB_H - 2, 1, 2, P('plum', 1))
            s.rect(x, y + SLAB_H, 1, 2, P('plum', 2))
            if n % 2 == 0:                      # a thin chamfer along the
                s.put(x, y, H('slab', 0, 1))    # top of the slab

    for role, d in (('wall_r', +1), ('wall_l', -1)):
        edge = iso_edge((OX, OY), FLOOR_N, d)
        for n, (x, y) in enumerate(edge):
            s.rect(x, y - WALL_H, 1, WALL_H, P(role, 1))      # the field
            s.rect(x, y - WAINSCOT, 1, WAINSCOT, P(role, 0))  # panelling
            if n % 36 < 2:                      # battens between panels
                s.rect(x, y - WAINSCOT + 6, 1, WAINSCOT - 14, P(role, 2))
            elif n % 36 == 2:
                s.rect(x, y - WAINSCOT + 6, 1, WAINSCOT - 14,
                       H(role, 0, 1))
            s.rect(x, y - WAINSCOT - 5, 1, 6, P('trim', 0))   # the cap rail
            s.rect(x, y - WAINSCOT + 1, 1, 2, P(role, 2))
            s.rect(x, y - 8, 1, 8, P(role, 2))                # baseboard
            s.rect(x, y - 11, 1, 3, P('trim', 0))
            s.rect(x, y - WALL_H, 1, 6, P('trim', 1))
            s.rect(x, y - WALL_H + 6, 1, 2, P('trim', 2))
            s.rect(x, y - WALL_H - 6, 1, 6, P('trim', 0))
            s.rect(x, y - WALL_H - 6, 1, 2, P('plum', 2))
    s.rect(OX, OY - WALL_H, 2, WALL_H, P('wall_l', 2))   # the inner corner


def outer_line(s):
    """The deep-plum silhouette around the whole diorama."""
    edge = []
    for y in range(s.h):
        for x in range(s.w):
            if s.at(x, y) is not None:
                continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                if s.at(x + dx, y + dy) is not None:
                    edge.append((x, y))
                    break
    for x, y in edge:
        s.put(x, y, P('plum', 2))


def LIT_ROLES(c):
    return c.startswith('B.floor.') or c.startswith('B.pink.')


def beam(s, i0, span, side, reach=4):
    """Window light falling across the floor as a solid iso parallelogram,
    tinting what is already there rather than painting over it."""
    for n in range(span):
        i = i0 + n
        for k in range(reach):
            a, b = (i, k) if side > 0 else (k, i)
            p = (OX + (a - b) * TW, OY + (a + b) * TH)

            def paint(x, y, _i, _j, k=k):
                c = s.at(x, y)
                if c is None:
                    return
                if k < reach - 1:
                    lit = P.sunlit.get(c) if LIT_ROLES(c) else None
                    if lit:
                        s.put(x, y, lit)
                elif c == P('floor', 1):
                    s.put(x, y, P('floor', 0))
            tiles(p, 1, 1, paint)


_TINT = {}


def tint(c, strength):
    key = (c, strength)
    if key not in _TINT:
        _TINT[key] = derived(mix(PALETTE[c], iso.WARM, strength))
    return _TINT[key]


def glow(s, cx, cy, bands):
    cx, cy = int(cx), int(cy)   # grid() is continuous; a band is not
    """A light pool in solid concentric bands, each pixel warmed once by
    the strongest band that reaches it."""
    best = {}
    for r, strength in bands:
        for y in range(cy - r // 2 - 1, cy + r // 2 + 2):
            for x in range(cx - r, cx + r + 1):
                d = ((x - cx) / float(r)) ** 2 + ((y - cy) / (r / 2.0)) ** 2
                if d <= 1 and strength > best.get((x, y), 0):
                    best[(x, y)] = strength
    for (x, y), strength in best.items():
        c = s.at(x, y)
        if c is not None:
            s.put(x, y, tint(c, strength))


def foot_shadow(s, i, j, rx, ry, strength=0.2):
    cx, cy = grid(i, j)
    pool(s, cx, cy, rx, ry, strength)


def rug(s, i, j, a, b):
    """A big soft rug: a thick darker border, a diamond pattern inside,
    and a fringe along the two front edges."""
    p = (OX + (i - j) * TW, OY + (i + j) * TH)
    cells = set()
    tiles(p, a, b, lambda x, y, ii, jj: cells.add((x, y)))
    for x, y in cells:
        if s.at(x, y) is None:
            continue
        # One step along the iso stair is two across and one down, so
        # testing exactly that far keeps the border an even thickness
        # rather than fraying out along the diagonals.
        d = min(2 if (x + dx, y + dy) in cells else 0
                for dx, dy in ((2, 0), (-2, 0), (0, 1), (0, -1)))
        d2 = min(2 if (x + dx, y + dy) in cells else 0
                 for dx, dy in ((8, 0), (-8, 0), (0, 4), (0, -4)))
        s.put(x, y, P('lilac', 2) if not d2
              else (H('lilac', 2, 3) if not d else P('greige', 2)))
    motif = Surface(s.w, s.h)                   # one diamond per tile
    for ii in range(a):
        for jj in range(b):
            diamond(motif, p[0] + (ii - jj) * TW - 13,
                    p[1] + (ii + jj) * TH + 10, 26, P('greige', 0))
            diamond(motif, p[0] + (ii - jj) * TW - 5,
                    p[1] + (ii + jj) * TH + 14, 10, P('greige', 1))
    for x, y in cells:                          # only on the field
        m = motif.at(x, y)
        if m and s.at(x, y) == P('greige', 2):
            s.put(x, y, P('lilac', 0) if m == P('greige', 0)
                  else H('lilac', 0, 1))
    bottom = {}
    for x, y in cells:
        bottom[x] = max(y, bottom.get(x, y))
    # The pile has a thickness. Two pixels of darker edge along the two
    # front sides, and the shadow it drops on the boards under them, is
    # the difference between a rug and a pattern painted on the floor.
    for x, y in sorted(bottom.items()):
        if s.at(x, y + 1) is None:
            continue
        s.rect(x, y + 1, 1, 2, P('lilac', 2))
        dim(s, x, y + 3, 0.16)
        dim(s, x, y + 4, 0.09)
    for x, y in bottom.items():
        if x % 5 or s.at(x, y + 1) is None:
            continue
        s.rect(x, y + 3, 1, 3 + (x // 5) % 2, P('greige', 2))


# ---------------------------------------------------------- things on walls
def fairy_lights(s, side, lit=True):
    """A string draped in scallops, with 4 px bulbs and a soft halo.
    Unlit, the bulbs keep their colours but go two steps down the ramp
    and lose the halo: a daylit bulb is a little coloured glass bead,
    not a light."""
    edge = iso_edge((OX, OY - WALL_H + 15), FLOOR_N, side)
    bulbs = ('butter', 'cream', 'lilac', 'peri')
    for n, (x, y) in enumerate(edge):
        sag = int(12 * math.sin(math.pi * (n % 44) / 44.0))
        s.rect(x, y + sag, 1, 2, P('cream', 3))
        if n % 44 == 22:
            c = bulbs[(n // 44) % 4]
            for dy in range(2, 7):              # the bulb itself
                w = 4 if 2 < dy < 6 else 2
                s.rect(x - w // 2 + 1, y + sag + dy, w,
                       1, P(c, 0 if lit else 2))
            if lit:
                for dy in range(1, 8):          # and its halo
                    w = 6 if 1 < dy < 7 else 4
                    for dx in range(-w // 2 + 1, w // 2 + 1):
                        if s.at(x + dx, y + sag + dy) is None:
                            s.put(x + dx, y + sag + dy, P(c, 1))
            s.rect(x - 1, y + sag, 3, 3, P('taupe', 1))      # the cap


# Where the clouds sit in each sky, and how big: small and few in the
# morning, big and puffy in the afternoon, the sunset's own four kept as
# they were, and none at night, where the stars want the room.
CLOUDS = {
    'morning':   ((-34, 26, 6), (-24, 24, 7), (32, 32, 5)),
    'afternoon': ((-36, 22, 8), (-26, 20, 10), (30, 30, 8), (40, 26, 6)),
    'sunset':    ((-36, 22, 8), (-26, 20, 10), (30, 30, 8), (40, 26, 6)),
    'night':     (),
}

# Fixed, not random: the same stars have to come out in both windows
# every time the room is built, or two renders of the same night would
# not match.
STARS = ((-44, 14), (-31, 28), (-20, 9), (-8, 34), (4, 18), (14, 41),
         (23, 12), (34, 30), (45, 20), (-38, 44), (-14, 52), (9, 56),
         (29, 48), (41, 58), (-27, 63), (17, 68), (-48, 33), (49, 38))


def window(s, p, side, span, h=90, time='sunset'):
    """Four flat bands of sky behind a chunky frame, and whatever that
    hour hangs in them: the sunset's big low sun, a moon and stars at
    night, clouds the rest of the time."""
    edge = iso_edge(p, span, side)
    bands = [h // 4, h // 4, h // 4, h - 3 * (h // 4)]
    off = 0
    for role, hh in zip(sky_roles(time), bands):
        for x, y in edge:
            s.rect(x, y - h + off, 1, hh, P(role, 1))
        for x, y in edge:                       # a soft seam between bands
            s.rect(x, y - h + off, 1, 2, H(role, 0, 1))
        off += hh
    cx, cy = edge[len(edge) // 2]
    gt = cy - h
    if time == 'night':
        for ox, oy in STARS:                    # the stars, two sizes
            s.put(cx + ox, gt + oy,
                  P('cream', 0 if (ox + oy) % 3 else 1))
            if (ox + oy) % 4 == 0:
                s.put(cx + ox + 1, gt + oy, P('cream', 1))
        for r, step in ((11, 1), (9, 0)):       # and a moon, high and
            for dy in range(-r, r + 1):         # small, bitten on one
                for dx in range(-r, r + 1):     # side so it is a
                    if (dx * dx + dy * dy <= r * r and               # crescent
                            (dx + 7) ** 2 + dy * dy > (r + 1) ** 2):
                        s.put(cx + 28 + dx, gt + 26 + dy, P('cream', step))
    elif time == 'sunset':
        for r, step in ((18, 1), (12, 0)):      # a big soft sun
            for dy in range(-r, r + 1):
                for dx in range(-r - 4, r + 5):
                    if dx * dx + (dy * 2) ** 2 <= r * r + 24:
                        s.put(cx + dx, gt + h - 32 + dy, P('sun', step))
    for ox, oy, r in CLOUDS[time]:
        for dy in range(-r, r + 1):             # rounded clouds
            for dx in range(-r - 4, r + 5):
                if dx * dx + (dy * 3) ** 2 <= r * r + 16:
                    s.put(cx + ox + dx, gt + oy + dy, P('trim', 0))
                elif dx * dx + (dy * 3) ** 2 <= r * r + 40:
                    s.put(cx + ox + dx, gt + oy + dy, P('trim', 1))
    # The glass is set INTO the wall, so the wall's own thickness shows
    # as a reveal round it: a lit strip down the jamb the light reaches
    # and a shadowed one under the head, which is what tells you the
    # opening is a hole and not a picture hung flat.
    wrole = 'wall_r' if side > 0 else 'wall_l'
    for n, (x, y) in enumerate(edge):
        s.rect(x, y - h, 1, 3, P(wrole, 2))             # under the head
        s.rect(x, y - h + 3, 1, 2, H(wrole, 1, 2))
        if n < 4:                                       # and down one jamb
            s.rect(x, y - h, 1, h, P(wrole, 2) if n < 2 else H(wrole, 1, 2))
        elif n > len(edge) - 5:
            s.rect(x, y - h, 1, h, P(wrole, 0))
    for x, y in edge:                           # the sill and the head
        s.rect(x, y, 1, 6, P('cream', 1))
        s.rect(x, y + 6, 1, 2, P('cream', 2))
        s.rect(x, y - h - 6, 1, 6, P('cream', 0))
    # The sill stands proud of the wall - four pixels of board swept
    # forward into the room, its front edge lit and a shadow on the wall
    # underneath it. A sill flush with the wall is a painted line.
    PR = 4
    sweep_up(s, [(x, y) for x, y in edge], PR, P('cream', 0),
             dx=-side * 2, dy=1)
    front = iso_edge((edge[0][0] - side * 2 * PR, edge[0][1] + PR),
                     span, side)
    for x, y in front:
        s.put(x, y, H('cream', 0, 1))                   # the lit arris
        s.rect(x, y + 1, 1, 3, P('cream', 2))           # the board's edge
        s.rect(x, y + 4, 1, 2, P('cream', 3))           # its underside
        s.rect(x, y + 6, 1, 4, P(wrole, 2))             # and its shadow
        s.rect(x, y + 10, 1, 2, H(wrole, 1, 2))
    for k in (0, len(edge) // 2, len(edge) - 1):     # jambs and centre bar
        x, y = edge[k]
        s.rect(x - (2 if k else 0), y - h, 4, h, P('cream', 1))
        s.rect(x - (2 if k else 0), y - h, 1, h, P('cream', 0))
    for x, y in edge:                           # one glazing bar across
        s.rect(x, y - h * 2 // 3, 1, 4, P('cream', 1))
        s.rect(x, y - h * 2 // 3, 1, 1, P('cream', 0))


def curtain_rod(s, p, side, npx):
    edge = iso_edge(p, npx // TW + 1, side)[:npx]
    for x, y in edge:
        s.rect(x, y, 1, 4, P('taupe', 2))
        s.rect(x, y, 1, 2, P('taupe', 1))
    for x, y in (edge[0], edge[-1]):            # the finials
        s.rect(x - 2, y - 4, 5, 12, P('taupe', 1))
        s.rect(x - 2, y - 4, 5, 4, P('taupe', 0))


def curtain(s, p, side, npx, h):
    """Folds that are real folds now: each one has a lit face, a turn and
    a shadowed face, so the cloth has a section instead of being two
    colours of stripe."""
    edge = iso_edge(p, 4, side)[:npx]
    for n, (x, y) in enumerate(edge):
        k = n % 11
        if k < 4:
            c, cap = P('lilac', 0), P('lilac', 0)
        elif k < 6:
            c, cap = H('lilac', 0, 1), P('lilac', 0)
        elif k < 9:
            c, cap = P('lilac', 1), H('lilac', 0, 1)
        else:
            c, cap = P('lilac', 2), P('lilac', 1)
        s.rect(x, y - h, 1, h, c)
        s.rect(x, y - h, 1, 3, cap)
        for t in range(3):                      # creases across the fall
            yy = y - h + int(h * (0.3 + 0.22 * t)) + (k - 5) // 2
            s.put(x, yy, P('lilac', 2) if k > 5 else H('lilac', 0, 1))
    for n, (x, y) in enumerate(edge[-12:]):     # the gather at the bottom
        s.rect(x, y, 1, 3 + n // 2, P('lilac', 2))


def corkboard(s, p, side, span):
    """A cork board standing two pixels off the wall, with a frame that
    has its own lit top and shaded underside, and a board full of pinned
    things: notes in five colours at slight angles, two polaroids, a
    heart sticky, and a coloured pin on every one of them."""
    edge = iso_edge(p, span, side)
    h, N = 62, len(edge)
    for x, y in edge:                               # the wall shadow it
        s.rect(x - 3, y - h + 3, 1, h, P('wall_l', 2))      # casts
    for n, (x, y) in enumerate(edge):
        s.rect(x, y - h, 1, h, P('cork', 1))
        s.rect(x, y - h - 3, 1, 6, P('cork', 0))    # the frame's lit top
        s.rect(x, y - 5, 1, 5, P('cork', 3))        # and shaded underside
        if n < 5 or n > N - 6:
            s.rect(x, y - h, 1, h, P('cork', 2))    # the frame's two ends
        for t in range(5):                          # the cork's speckle
            yy = y - h + 7 + ((n * 13 + t * 29) % (h - 14))
            if (n + t) % 6 == 0:
                s.put(x, yy, P('cork', 2))

    def note(ox, oy, w, hh, role, lean=0):
        """A pinned square of paper. `lean` drops the far end a pixel or
        two, which at this size is as much of a tilt as a sheet can take
        before the outline turns into a staircase."""
        if ox < 0 or ox + w >= N:
            return
        for k in range(w):
            x, y = edge[ox + k]
            d = (lean * k) // max(1, w - 1)
            s.rect(x, y - h + oy + d, 1, hh, P(role, 1))
            s.rect(x, y - h + oy + d, 1, 2, P(role, 0))
            s.rect(x, y - h + oy + d + hh - 2, 1, 2, P(role, 2))
            if k < 2:
                s.rect(x, y - h + oy + d, 1, hh, H(role, 0, 1))
            if k > w - 3:
                s.rect(x, y - h + oy + d, 1, hh, P(role, 2))
            elif 1 < k < w - 2 and k % 3 == 2:      # a line of writing
                for t in range(2, hh // 5):
                    s.rect(x, y - h + oy + d + t * 4, 1, 1, P(role, 2))
        x, y = edge[ox + w // 2]                    # and its pin
        pin(ox + w // 2, oy + (lean // 2) - 3)

    def polaroid(ox, oy, w, hh, role, lean=0):
        """White card, a thicker lip along the bottom, a small coloured
        picture in the window."""
        if ox < 0 or ox + w >= N:
            return
        for k in range(w):
            x, y = edge[ox + k]
            d = (lean * k) // max(1, w - 1)
            top = y - h + oy + d
            s.rect(x, top, 1, hh, P('cream', 0))
            s.rect(x, top + hh - 7, 1, 7, P('cream', 1))    # the lip
            s.rect(x, top + hh - 2, 1, 2, P('cream', 2))
            if 1 < k < w - 2:
                s.rect(x, top + 2, 1, hh - 11, P(role, 1))  # the picture
                s.rect(x, top + 2, 1, 3, P(role, 0))
                if k > w - 5:
                    s.rect(x, top + 2, 1, hh - 11, P(role, 2))
            if k > w - 3:
                s.rect(x, top, 1, hh, P('cream', 2))
        pin(ox + w // 2, oy + (lean // 2) - 3)

    HEART_N = ('.XX.XX.', 'XXXXXXX', 'XXXXXXX', '.XXXXX.',
               '..XXX..', '...X...')

    def heart(ox, oy):
        for n, row in enumerate(HEART_N):
            for m, ch in enumerate(row):
                if ch != 'X' or ox + m * 2 >= N:
                    continue
                x, y = edge[ox + m * 2]
                c = P('pink', 0) if n < 2 else (
                    P('pink', 2) if m < 2 else P('pink', 1))
                s.rect(x, y - h + oy + n * 2, 2, 2, c)
        pin(ox + 6, oy - 3)

    def pin(ox, oy):
        if not 0 <= ox < N:
            return
        x, y = edge[ox]
        c = ('butter', 'pink', 'peri', 'green')[(ox * 7) % 4]
        s.rect(x - 1, y - h + oy, 3, 3, P(c, 1))
        s.put(x - 1, y - h + oy, P(c, 0))

    # Two tiles of wall is sixty-five columns, not a hundred and thirty:
    # anything pinned past that is silently dropped, which is where the
    # second polaroid went the first time round.
    note(3, 7, 15, 18, 'lilac', lean=2)
    polaroid(17, 5, 17, 23, 'peri', lean=1)
    note(37, 8, 14, 17, 'butter', lean=-2)
    note(2, 33, 14, 16, 'peach', lean=1)
    polaroid(17, 32, 16, 22, 'green', lean=-1)
    heart(40, 35)


def picture(s, p, side, span, kind='sunset'):
    """A framed picture, the frame standing two pixels off the wall."""
    edge = iso_edge(p, span, side)
    h = 44
    for x, y in edge:
        s.rect(x, y - h, 1, h, P('cream', 1))
        s.rect(x, y - h - 2, 1, 4, P('cream', 0))   # the frame's own
        s.rect(x, y - 4, 1, 4, P('cream', 3))       # thickness
    inner = edge[6:-6]
    w = len(inner)

    def px(n, row, c, run=1):
        if 0 <= n < w:
            x, y = inner[n]
            s.rect(x, y - h + 6 + row, 1, run, c)

    for n in range(w):                              # the mount
        px(n, 0, P('cream', 0), h - 12)

    if kind == 'sunset':
        for n in range(w):
            for row, role, step in ((0, 'lilac', 1), (6, 'peach', 1),
                                    (12, 'butter', 0)):
                px(n, row, P(role, step), 6)
            px(n, 5, H('lilac', 1, 2))
            px(n, 11, H('peach', 0, 1))
            hill = 8 + int(4 * math.sin(n / 7.0))
            px(n, h - 12 - hill, P('peri', 2), hill)
            px(n, h - 12 - hill, P('peri', 1), 2)
        for n in range(w // 2 - 4, w // 2 + 4):     # the low sun
            px(n, 8, P('butter', 0), 6)
    elif kind == 'flower':
        cx = w // 2
        px(cx, 16, P('green', 2), 14)
        px(cx + 1, 16, H('green', 1, 2), 14)
        px(cx - 4, 20, P('green', 1), 4)
        px(cx - 3, 19, P('green', 1), 3)
        px(cx + 4, 22, P('green', 1), 4)
        px(cx + 5, 21, P('green', 1), 3)
        for n, row, run in ((cx - 5, 7, 7), (cx - 3, 5, 11), (cx - 1, 3, 15),
                            (cx + 1, 3, 15), (cx + 3, 5, 11),
                            (cx + 5, 7, 7)):
            px(n, row, P('pink', 1), run)
            px(n + 1, row, P('pink', 1), run)
        px(cx - 3, 8, P('pink', 0), 4)
        px(cx - 2, 7, P('pink', 0), 5)
        px(cx, 8, P('cream', 0), 4)
        px(cx + 1, 8, P('butter', 0), 4)
    else:                                           # a pixel heart
        cx = w // 2
        for n, row, run in ((cx - 6, 6, 8), (cx - 4, 4, 12),
                            (cx - 2, 6, 12), (cx, 6, 12),
                            (cx + 2, 4, 12), (cx + 4, 6, 8)):
            for t in (0, 1):
                px(n + t, row, P('lilac', 1), run)
        px(cx - 4, 6, P('lilac', 0), 4)
        px(cx - 3, 5, P('lilac', 0), 4)
        px(cx - 2, 14, P('lilac', 2), 4)
        px(cx, 14, P('lilac', 2), 4)

    for x, y in (edge[0], edge[-1]):
        s.rect(x, y - h, 1, h, P('cream', 2))


def wall_shelf(s, p, side, span):
    """A shelf on the wall drawn as a shelf and not as a stripe: a slab
    whose top face you can see, a front edge with real thickness, a
    shaded underside, a bracket under each end, and a few things
    standing on it with three faces and a contact shadow apiece.

    Flat it was a band of colour painted on the wall. What says shelf is
    the top face - the plane you look down on - and the shadow the board
    throws on the wall under it.
    """
    DEP, TT = 7, 3                              # how far it stands out
    slab = iso_slab if side > 0 else iso_slab_l
    slab(s, p, span, DEP, P('cream', 0), P('cream', 1), h=TT)
    fp = (p[0] - side * 2 * DEP, p[1] + DEP)    # its front top edge
    fedge = iso_edge(fp, span, side)
    for x, y in fedge:
        s.put(x, y, H('cream', 0, 1))           # the lit front arris
        s.rect(x, y + TT, 1, 2, P('cream', 3))  # and the shaded underside
    for frac in (0.16, 0.78):                   # a bracket at each end
        bx, by = fedge[int(frac * (len(fedge) - 1))]
        for t in range(DEP):
            hgt = 8 - t * 8 // DEP
            x = bx + side * 2 * t
            s.rect(x, by + TT + 1 - t, 2, hgt, P('cream', 2))
            s.rect(x, by + TT + 1 - t, 2, 1, H('cream', 0, 1))
    # What stands on it. Each book is three faces drawn from one line
    # on the board - the spine toward the room, the end turned the other
    # way, and the top swept back between them - so no part of it is
    # left to be guessed at. Before this they were a spine and a two
    # pixel cap, with the ends only shaded in, and books at the ends of
    # the row came out looking sliced off.
    #
    # They stand on the line two pixels in from the front edge and run
    # BDEP back from it, which keeps every book between the front arris
    # and the wall: drawn from the middle of the board they ran out past
    # the back of it and into the wall behind.
    BDEP = 4
    stand = iso_edge((p[0] - side * 2 * (DEP - 2), p[1] + DEP - 2),
                     span, side)

    def item(n0, w, hh, role, top=None):
        """One thing standing on the shelf, drawn end, spine then top."""
        if n0 < 1 or n0 + w + 1 >= len(stand):
            return False
        ex, ey = stand[n0 + w - 1]              # the end turned down-right
        # Every column, not every other one: stepping two across and
        # one up per step gives face() a comb with gaps in it, and what
        # it draws from a comb is a row of stripes down the book.
        face(s, [(ex + side * k, ey - hh - k // 2)    # its TOP edge: a
                 for k in range(2 * BDEP + 1)],       # face hangs down
             hh, P(role, 2), H(role, 1, 2))           # from the one given
        pts, base = [], []
        for t in range(w):
            x, y = stand[n0 + t]
            pts.append((x, y - hh))
            s.rect(x, y - hh, 1, hh, P(role, 1))        # the spine
            if t == 0:
                s.rect(x, y - hh + 1, 1, hh - 1, H(role, 0, 1))
            elif 1 < t < w - 2 and hh > 11:
                s.rect(x, y - hh + 4, 1, 2, P(role, 3))  # a band on it
            base.append((x, y))
        sweep_up(s, pts, BDEP, P(role, top if top is not None else 0),
                 dx=side * 2, dy=-1)
        # What it drops on the board: the board darkened a step rather
        # than a band of colour laid over it, and swept row by row -
        # a pixel per column at a fixed offset comes out dotted, because
        # the offset is off the 2:1 stair.
        once = set()
        for k, deep in ((2, 0.17), (1, 0.12)):
            rows = {}
            for x0, y0 in base:
                for t in range(k + 1):
                    x, y = x0 - side * 2 * t, y0 + t
                    lo, hi = rows.get(y, (x, x))
                    rows[y] = (min(lo, x), max(hi, x))
            for y, (lo, hi) in rows.items():
                for x in range(min(lo, hi), max(lo, hi) + 1):
                    dim(s, x, y, deep, once)
        return True

    for n0, w, hh, role in ((3, 5, 16, 'lilac'), (9, 4, 13, 'peri'),
                            (14, 5, 15, 'peach'), (20, 4, 11, 'butter')):
        item(n0, w, hh, role)
    n0 = 27                                     # and a candle at the end
    if item(n0, 3, 10, 'cream', top=0):
        # On the middle of its TOP face, which the sweep puts BDEP steps
        # back and half that up - set on the spine instead, the flame
        # floated off the candle's near corner.
        cx, cy = stand[n0 + 1]
        cx, cy = cx + side * BDEP, cy - 10 - BDEP // 2
        s.rect(cx, cy - 3, 1, 3, P('taupe', 2))         # the wick
        s.rect(cx - 1, cy - 8, 3, 5, P('peach', 1))     # and its flame
        s.rect(cx, cy - 7, 1, 3, P('butter', 0))


# ------------------------------------------------------------- furniture
def book(s, bi, bj, a, b, h, role, up, lean=0):
    """One book, spine-on: the spine is nearly the whole of it, with two
    pixels of top edge swept back for thickness, a lit edge down the side
    it turns toward the light and a dark one down the other.

    Drawn as a proper box it was a crate - the top face of a box a by b
    tiles is (a + b) * 8 pixels deep on screen, so even a thin book wore
    a lid half as tall as itself, and the lid's back corner climbed over
    the shelf board above and out past the side of the frame. At this
    size a book is a spine.
    """
    px = OX + (bi - bj) * TW
    ty = OY + (bi + bj) * TH - up - h
    spine = iso_edge((px + a * TW, ty + a * TH), b, -1)
    n_end = max(1, len(spine) - 1)
    pts = []
    for n, (x, y) in enumerate(spine):
        d = (lean * n) // n_end                     # a book may lean
        top = y + d
        pts.append((x, top))
        s.rect(x, top, 1, h - d, P(role, 1))
        s.rect(x, top, 1, 2, P(role, 0))            # its thin top edge
        if n == 0:
            s.rect(x, top + 2, 1, h - d - 2, H(role, 0, 1))
        elif n == n_end:
            s.rect(x, top + 2, 1, h - d - 2, P(role, 2))
        elif 1 < n < n_end - 1 and n_end > 5:
            s.rect(x, top + 5, 1, 2, P(role, 3))    # title lines
            if h > 16:
                s.rect(x, top + 10, 1, 1, P(role, 3))
    sweep_up(s, pts, int(a * TW), P(role, 0), dx=-2, dy=-1)


def bookshelf(s, i, j, length):
    """Cream carcass against the left wall, its open front facing
    down-right. The near end is drawn as a panel in its own right - a
    lit top edge, a shaded face and a plinth - so the whole thing reads
    as a box rather than a wall of books with a pale strip beside it."""
    p = (OX + (i - j) * TW, OY + (i + j) * TH)
    SH = 154
    # The front frame, thin: everything inside the case is drawn only
    # between STILE and the same distance from the other end, so what is
    # left of the carcass's own front face IS the frame, already shaded
    # as that face. Four pixels, not eight - the case should read as a
    # case, not as a picture mount round the books.
    STILE = 5
    iso_box(s, i, j, 1, length, SH, 'cream', foot=3)
    end = iso_edge((p[0] - length * TW, p[1] + length * TH - SH), 1, +1)
    for n, (x, y) in enumerate(end):                # the side panel
        s.rect(x, y, 1, SH, H('cream', 1, 2))
        s.rect(x, y, 1, 2, P('cream', 0))           # its lit top edge
        if n > len(end) - 7:                        # and the corner post
            s.rect(x, y, 1, SH, P('cream', 2))
        s.rect(x, y + SH - 9, 1, 9, P('cream', 2))  # the plinth
        s.rect(x, y + SH - 9, 1, 2, P('cream', 3))

    front = iso_edge((p[0] + TW, p[1] + TH), length, -1)
    lo, hi = STILE, len(front) - STILE              # inside the frame
    # How deep a book is, and how far the row stands back from the case's
    # own front plane. The depth is what buys the top face; much more
    # than this and the face runs up into the shelf above, because a
    # tile of depth is sixteen pixels of rise and a compartment is only
    # twenty-two tall.
    # How deep a book stands and how far back from the case's own front
    # plane. The top edge rises up-left as it goes back, so the corner
    # that threatens the shelf above - and the side of the frame - is the
    # back one, and a book fits only while
    #     height <= compartment - 32 * (setback + depth).
    # Two pixels of depth is what buys a top edge you can see without
    # buying a lid, and it leaves room for books twenty-odd tall.
    BD, FI = 0.08, 0.03
    bi = i + 1 - FI - BD
    spines = ('lilac', 'peri', 'peach', 'butter', 'green', 'pink',
              'cream', 'wood')
    for lvl in range(4):
        base = -18 - lvl * 34
        up = -base
        for n, (x, y) in enumerate(front):          # the recessed back
            if lo <= n < hi:
                s.rect(x, y + base - 30, 1, 30, P('cream', 3))
                s.rect(x, y + base - 30, 1, 4, H('cream', 2, 3))
        for n, (x, y) in enumerate(front):          # the shelf's shadow
            if lo <= n < hi:
                s.rect(x, y + base - 34, 1, 5, P('cream', 4))
        # Before the books, not after: they stand four pixels back from
        # the case's front plane, so the board's own lip belongs in front
        # of them, and drawn last it cut a pale line across the row.
        for n, (x, y) in enumerate(front):          # the shelf board, which
            if lo <= n < hi:                        # ends at the side panel
                s.rect(x, y + base, 1, 2, P('cream', 0))
                s.rect(x, y + base + 2, 1, 1, P('cream', 2))
        n, k = lo, lvl * 5
        flat_at = lo + (hi - lo) * (2 + lvl) // 6   # one stack per shelf
        flat_done = False
        while n < hi - 7:
            role = spines[k % len(spines)]
            if not flat_done and n >= flat_at and n + 28 <= hi:
                sy = 0                              # three lying flat,
                for t in range(3):                  # each narrower AND
                    wid = 22 - t * 4                # shallower than the
                    r2 = spines[(k + t * 3) % len(spines)]
                    book(s, bi, j + (n + 2 * t) / float(TW),
                         BD, wid / float(TW), 5, r2, up + sy)
                    sy += 5
                n += 26
                k += 1
                flat_done = True
                continue
            w = 6 + (k * 7) % 4                     # 6 to 9 wide
            hh = 18 + (k * 11) % 7                  # 18 to 24 tall
            if n + w + 4 > hi:                      # room for the top edge
                break                               # to lean back inside
            lean = 3 if (k * 13) % 7 == 0 and n + w + 9 < hi else 0
            book(s, bi, j + n / float(TW), BD, w / float(TW), hh, role,
                 up, lean)
            # A little air after every third or fourth book, the way a
            # shelf anybody uses has it - not a gap between every pair.
            n += w + (3 if (k * 5) % 4 == 0 else 0)
            k += 1


def collectibles(s, i, j, lvl):
    """Small vinyl figures on a shelf - a rounded body, two dot eyes and a
    little smile each. My own characters, not anybody else's."""
    p = (OX + (i - j) * TW, OY + (i + j) * TH)
    front = iso_edge((p[0] + TW, p[1] + TH), 1, -1)
    base = -16 - lvl * 26
    for n, role in ((10, 'peri'), (24, 'lilac'), (38, 'cream')):
        if n + 10 >= len(front):
            break
        for t in range(10):
            x, y = front[n + t]
            hh = 19 if 1 < t < 8 else (16 if t in (1, 8) else 12)
            s.rect(x, y + base - hh, 1, hh, P(role, 1))
            s.rect(x, y + base - hh, 1, 3, P(role, 0))
            if t < 3:
                s.rect(x, y + base - hh + 3, 1, hh - 3, H(role, 0, 1))
            if t > 7:
                s.rect(x, y + base - hh + 3, 1, hh - 3, P(role, 2))
        for t in (2, 7):                            # two dot eyes
            x, y = front[n + t]
            s.rect(x, y + base - 13, 2, 3, P('plum', 2))
        for t in (4, 5):                            # and a little smile
            x, y = front[n + t]
            s.rect(x, y + base - 8, 1, 2, P('plum', 2))
        for t in (3, 6):
            x, y = front[n + t]
            s.put(x, y + base - 9, P('plum', 2))


def bed(s, i, j, length):
    """A bed along the right wall, made rather than slept in. It is built
    in layers off the mattress, each one shorter than the last toward the
    head: frame, mattress, duvet, the sheet turned back over the duvet,
    then the pillows on the bare mattress above it.

    The mattress is oat rather than cream so the cream pillows have
    something to be seen against; cream on cream, the outline pass has
    nothing to draw and both vanish into one slab.
    """
    DEEP_ = 3.1                 # a quarter longer than it was, toward the rug
    p = (OX + (i - j) * TW, OY + (i + j) * TH)
    hb = iso_edge(p, length, +1)
    for n, (x, y) in enumerate(hb):                          # headboard
        hh = 72 if 5 < n < len(hb) - 6 else 62
        s.rect(x, y - hh, 1, hh, P('wood', 1))
        s.rect(x, y - hh, 1, 3, P('wood', 0))
        s.rect(x, y - 30, 1, 3, P('wood', 2))       # a rail across it
        if n % 9 < 2:                               # the grain
            s.rect(x, y - hh + 8, 1, hh - 40, H('wood', 1, 2))
        elif n % 13 == 0:
            s.rect(x, y - hh + 14, 1, hh - 50, P('wood', 0))
    iso_box(s, i, j, length, DEEP_, 18, 'wood', foot=3)       # the frame
    far = (OX + int((i - j - DEEP_) * TW), OY + int((i + j + DEEP_) * TH))
    for n, (x, y) in enumerate(iso_edge((far[0], far[1] - 18), length, +1)):
        if n % 19 == 9:                             # grain on the side rail
            s.rect(x, y + 4, 1, 9, H('wood', 1, 2))
    iso_box(s, i, j, length, DEEP_, 10, 'oat', up=18)         # the mattress

    # --- the bedding -------------------------------------------------
    #
    # All of it mirrors about the mattress's own middle, CI. The old
    # layout had no shared centre: the pillows stepped along i from a
    # margin of their own, the duvet started at a fixed j and took the
    # mattress's exact width, and the sheet took a third rule again. So
    # the headboard, the pillows and the duvet each sat a little
    # differently, and the duvet, being exactly as wide as what it was
    # lying on, read as a lid rather than as bedding.
    CI = i + length / 2.0
    OVER = 0.12                             # 4px of overhang each side

    # The duvet, wider than the mattress on both long sides and past its
    # foot, hung far enough to drop below the mattress top so it drapes
    # over the edge. Its own top still lands at 41, where the throw
    # folded across the foot expects to find it.
    dj = j + 1.30
    duvet(s, CI - (length / 2.0 + OVER), dj, length + 2 * OVER,
          DEEP_ + OVER - 1.30, 18, 'peri', up=23)

    # The sheet turned back over the duvet's head: a band the full width
    # of the mattress, rounded the same way, with no quilting - seven
    # pixels deep leaves a pattern nowhere to go and it only muddles
    # the fold.
    sj = j + 0.95
    duvet(s, CI - (length / 2.0 + OVER), sj, length + 2 * OVER, 0.40, 7,
          'cream', up=34, quilt=False, creases=False, pw=5)
    sx = OX + int((CI - length / 2.0 - OVER - sj) * TW)
    sy = OY + int((CI - length / 2.0 - OVER + sj) * TH) - 41
    for n, (x, y) in enumerate(iso_edge((sx, sy), length, +1)):
        if 6 < n < length * TW - 7 and n % 29 == 13:
            for t in range(4):                      # a crease or two in it
                s.put(x - 2 * t, y + t, H('cream', 0, 1))

    # Two pillows of one size, side by side against the headboard, the
    # pair centred on CI with a small gap down the middle.
    PA, PB, GAP = 1.35, 0.80, 0.08
    for k in range(2):
        pi = CI - PA - GAP / 2.0 + k * (PA + GAP)
        pj = j + 0.12
        px = OX + int((pi - pj) * TW)
        py = OY + int((pi + pj) * TH) - 28
        # Its shadow is its own shape, not a rectangle, and it darkens
        # the mattress rather than painting a flat colour on to it - a
        # solid plate of cream laid under a cream pillow reads as a tray
        # the pillow is sitting in. Two rings, the outer one half as
        # deep, and both a step or two toward the viewer, which is where
        # light from windows high on the back walls puts them.
        for k2, (ox, oy, grow, deep) in enumerate(((-3, 3, 2, 0.17),
                                                   (-5, 5, 4, 0.09))):
            once = set()
            for y, (lo, hi) in _iso_super(px + ox, py + oy,
                                          int(PA * TW) + grow,
                                          int(PB * TW / 2) + grow // 2,
                                          1.0).items():
                for x in range(lo, hi + 1):
                    dim(s, x, y, deep, once)
        bed_pillow(s, pi, pj, PA, PB, 12, 'cream', up=28)

    tj = j + DEEP_ - 0.78                           # the throw, folded
    tx = OX + int((i - tj) * TW)                    # across the foot
    ty = OY + int((i + tj) * TH) - 41
    iso_slab(s, (tx, ty), length, 11, P('lilac', 1), P('lilac', 2), h=7)
    for n, (x, y) in enumerate(iso_edge((tx, ty), length, +1)):
        if n % 19 == 9:                             # folds across it
            for t in range(12):
                s.put(x - 2 * t, y + t, H('lilac', 1, 2))


def _iso_super(px, py, NA, NB, lim, pw=3):
    """The pixels of a superellipse laid on the grid - a slab with its
    corners taken off - collected row by row.

    Row by row is the whole trick: stepping the two axes a pixel at a
    time leaves a gap at every other column, so each band is gathered as
    the extent of its own rows and then filled, the way iso_slab does.

    pw sets how much of the corner comes off: 3 is a cushion, 6 or 8 a
    big soft rectangle like a duvet, which wants its corners eased
    rather than rounded away.
    """
    rows = {}
    for n in range(NA + 1):
        u = 2.0 * n / NA - 1
        for t in range(NB + 1):
            v = 2.0 * t / NB - 1
            if abs(u) ** pw + abs(v) ** pw > lim:
                continue
            x, y = px + n - 2 * t, py + n // 2 + t
            lo, hi = rows.get(y, (x, x))
            rows[y] = (min(lo, x), max(hi, x))
    return rows


def _iso_rows(px, py, NA, NB, pw, vmax):
    """The superellipse again, but clipped to a strip |v| <= vmax down
    its middle, gathered row by row so it can be filled.

    The strip and the superellipse are both convex and the grid map is
    linear, so the overlap is convex too - which is what makes filling
    between each row's ends exact rather than a guess.
    """
    rows = {}
    for n in range(NA + 1):
        u = 2.0 * n / NA - 1
        for t in range(NB + 1):
            v = 2.0 * t / NB - 1
            if abs(v) > vmax or abs(u) ** pw + abs(v) ** pw > 1.0:
                continue
            x, y = px + n - 2 * t, py + n // 2 + t
            lo, hi = rows.get(y, (x, x))
            rows[y] = (min(lo, x), max(hi, x))
    return rows


def duvet(s, i, j, length, depth, h, role, up=0, quilt=True,
          creases=True, pw=7):
    """A duvet, built the way the pillows are rather than as a box.

    A box has three flat faces meeting at hard edges, which is right for
    a drawer and wrong for bedding: it read as a slab of painted wood
    laid on the mattress. This is a superellipse with its corners eased,
    a top shaded from the middle outward so it domes, and a side rolled
    off the bottom of each column so the edge turns over instead of
    being cut. Then the things that say 'quilt': a grid of stitch marks
    on the iso axes, and a few soft creases running the length of it.
    """
    px = OX + int((i - j) * TW)
    py = OY + int((i + j) * TH) - up - h
    NA, NB = int(length * TW), int(depth * TW / 2)
    PW = pw                                 # eased corners, not round ones

    # The side, dropped from each column's lowest row so the roll
    # follows the duvet's own outline rather than smearing downward.
    outer = _iso_super(px, py, NA, NB, 1.0, PW)
    foot_of = {}
    for y, (lo, hi) in outer.items():
        for x in range(lo, hi + 1):
            if y > foot_of.get(x, -10 ** 9):
                foot_of[x] = y
    for x, y in foot_of.items():
        s.rect(x, y, 1, 2, H(role, 1, 2))           # the turn of the roll
        s.rect(x, y + 2, 1, h - 3, P(role, 2))      # the hanging face
        s.rect(x, y + h - 1, 1, 2, P(role, 3))      # and its own shadow

    # The top. Not concentric rings: on a shape this close to a
    # rectangle a ring hugs the rim all the way round, so nested rings
    # paint a picture frame and the middle stays one flat field. A
    # duvet thrown over a mattress is a roll - high down its length,
    # falling away to both long edges - so it is shaded across its
    # depth only, in bands that run the length of the bed.
    for vmax, dy, c in ((1.00, 0, P(role, 2)),
                        (0.82, 0, H(role, 1, 2)),
                        (0.58, 0, P(role, 1)),
                        (0.30, -1, H(role, 0, 1))):
        for y, (lo, hi) in _iso_rows(px, py + dy, NA, NB, PW, vmax).items():
            s.rect(lo, y, hi - lo + 1, 1, c)

    # Quilting: a stitch every few steps along both iso axes, inside the
    # rim so the pattern never runs off the edge it is sewn into.
    inner = _iso_super(px, py, NA, NB, 0.72, PW)
    for n in range(0, NA + 1, 9) if quilt else ():
        for t in range(0, NB + 1, 5):
            x, y = px + n - 2 * t, py + n // 2 + t
            lo_hi = inner.get(y)
            if lo_hi and lo_hi[0] <= x <= lo_hi[1]:
                s.put(x, y, H(role, 1, 2))
                s.put(x + 1, y, H(role, 1, 2))

    # And a couple of creases down its length.
    for n, (x, y) in (enumerate(iso_edge((px, py), length, +1))
                      if creases else ()):
        if n % 47 == 21:
            for t in range(min(NB, 14)):
                xx, yy = x - 2 * t, y + t
                lo_hi = inner.get(yy)
                if lo_hi and lo_hi[0] <= xx <= lo_hi[1]:
                    s.put(xx, yy, H(role, 1, 2))
                    s.put(xx + 1, yy, P(role, 1))


def bed_pillow(s, i, j, a, b, h, role, up=0):
    """A pillow lying on the bed: rounded corners, a seam run inside the
    rim, and a middle that is lighter than its edges, so it is plump
    instead of a box with a stair-stepped top."""
    px = OX + int((i - j) * TW)
    py = OY + int((i + j) * TH) - up - h     # up: the surface it lies on
    NA, NB = int(a * TW), int(b * TW / 2)
    outer = _iso_super(px, py, NA, NB, 1.0)
    # The side hangs off the BOTTOM of each column, not off every row of
    # the silhouette: painting h pixels down from every row smeared the
    # side colour across everything below the pillow, which is what made
    # two tidy pillows read as one staggered grey block overhanging the
    # mattress. Take each column's lowest row and drop the side from there.
    foot_of = {}
    for y, (lo, hi) in outer.items():
        for x in range(lo, hi + 1):
            if y > foot_of.get(x, -10 ** 9):
                foot_of[x] = y
    for x, y in foot_of.items():                    # the side of it
        s.rect(x, y, 1, h + 1, P(role, 2))
    for lim, dx, dy, c in ((1.0, 0, 0, P(role, 2)),
                           (0.84, 0, 0, H(role, 1, 2)),
                           (0.76, 1, 0, P(role, 1)),
                           (0.46, 2, -1, H(role, 0, 1)),
                           (0.18, 3, -1, P(role, 0))):
        for y, (lo, hi) in _iso_super(px + dx, py + dy, NA, NB,
                                      lim).items():
            s.rect(lo, y, hi - lo + 1, 1, c)
    # The seam, run just inside the rim: only the two ends of each row,
    # so it draws the piping round the edge rather than filling another
    # band over the face. It is what tells the eye the pillow has a
    # cover on it, and with it the same shape stops reading as a blob.
    for y, (lo, hi) in _iso_super(px + 1, py, NA, NB, 0.90).items():
        s.put(lo, y, H(role, 1, 2))
        s.put(hi, y, H(role, 1, 2))


def bedside(s, i, j):
    """A clean box on four short legs with one drawer: a lit top, a mid
    face toward the room and a dark one on the other side."""
    cx, cy = corner(i + 0.5, j + 0.5)
    for dx, dy in ((-22, 0), (22, 0), (0, -11), (0, 11)):
        s.rect(cx + dx - 3, cy + dy - 12, 3, 12, H('cream', 1, 2))
        s.rect(cx + dx, cy + dy - 12, 3, 12, P('cream', 3))
    iso_box(s, i, j, 1, 1, 34, 'cream', up=12, foot=3)
    # The drawer, set into the face that turns toward the room: the
    # down-left one, which is the face at j + 1.
    fx = OX + int((i - j - 1) * TW)
    fy = OY + int((i + j + 1) * TH) - 46
    edge = iso_edge((fx, fy), 1, +1)
    for n, (x, y) in enumerate(edge):
        if 5 < n < len(edge) - 6:
            s.rect(x, y + 5, 1, 20, P('cream', 2))
            s.rect(x, y + 3, 1, 2, P('cream', 3))   # the shadow above it
            s.rect(x, y + 25, 1, 2, P('cream', 0))  # and the lip below
    hx, hy = edge[len(edge) // 2]
    s.rect(hx - 5, hy + 13, 10, 3, P('taupe', 1))   # the handle
    s.rect(hx - 5, hy + 13, 10, 1, P('taupe', 0))


SEAT = 24


def back_panel(s, i, j, span, h, up, role, heart=None, e=3.2):
    """One back cushion set into the sofa's frame: a rounded panel on the
    back rail's front face, plump in the middle, with a seam round its
    rim. Drawn column by column down that face - it is a flat plane
    standing on the grid, not a box, so it takes no top and no end."""
    p = (OX + int((i - j) * TW), OY + int((i + j) * TH) - up - h)
    edge = iso_edge(p, span, -1)
    n_end = max(1, len(edge) - 1)
    for n, (x, y) in enumerate(edge):
        nx = 2.0 * n / n_end - 1
        for r in range(h):
            ny = 2.0 * r / (h - 1.0) - 1
            k = abs(nx) ** e + abs(ny) ** e
            if k > 1.0:                     # the corners, taken off
                continue
            if k > 0.70:
                c = P(role, 2)              # the seam round the rim
            elif k > 0.48:
                c = H(role, 1, 2)
            else:                           # lit from down-right, as every
                d = math.sqrt((nx - 0.28) ** 2 + (ny - 0.22) ** 2)
                c = (P(role, 0) if d < 0.26 else
                     H(role, 0, 1) if d < 0.56 else P(role, 1))
            s.put(x, y + r, c)
    if not heart:
        return
    hw, hh = len(HEART[0]), len(HEART)
    cx, cy = edge[n_end // 2]
    for n, row in enumerate(HEART):             # printed on the panel, not
        for m, ch in enumerate(row):            # cut out of its silhouette
            if ch != 'X':
                continue
            x, y = cx - hw // 2 + m, cy + h // 2 - hh // 2 + n
            s.put(x, y, P(heart, 1) if n else P(heart, 0))
            if n > 1 and m < hw // 2 - 1:
                s.put(x, y, H(heart, 1, 2))


SMALL_HEART = ('.XX.XX.',
               'XXXXXXX',
               'XXXXXXX',
               '.XXXXX.',
               '..XXX..',
               '...X...')


def throw_pillow(s, i, j, role, up, heart=None, W=26, PH=24, CUT=3,
                 SIDE=3):
    """A pillow built as a parallelogram on the backrest's own angle.

    Top and bottom edges run on the 2:1 lines, the left and right edges
    are vertical, three pixels come off each corner, and every edge is
    pushed out through its middle so the sides bow. That is the whole
    outline - no superellipse, no circle sheared on to a plane. A curve
    fitted to twenty-odd pixels is read as the pixels it lands on, so
    the pixels get placed rather than sampled.

    Scale: the brief said fifteen by thirteen, which is right on a 16px
    grid. This room is on a 32, so the whole thing is doubled - at
    fifteen across, against a back cushion thirty-eight tall, it was a
    doll's pillow.

    The side face is offset straight left rather than down: a sheared
    quad with nothing but a drop shadow under it reads as a plate lying
    on the floor, and a vertical wall of thickness down one side is what
    says the thing is standing up. There is a sliver of top face on it
    for the same reason.

    (i, j, up) names the right-hand end of the bottom edge, and `up` is
    the height of the seat: the pillow's foot sits ON it, and because
    the seat falls at the same 2:1 angle as the pillow's bottom edge, it
    touches along its whole length, with no gap to shadow.
    """
    base = iso_edge((OX + int((i - j) * TW),
                     OY + int((i + j) * TH) - up), W / float(TW), -1)
    mid = (W - 1) / 2.0

    def columns():
        """(x, y of the bottom row, rows cut off the top and bottom)."""
        for n in range(-1, W + 1):
            if n < 0 or n >= W:             # the puff off each vertical
                m = 0 if n < 0 else W - 1   # edge, over the middle rows
                yield (base[m][0] - (n - m), base[m][1], CUT + 3)
                continue
            d = min(n, W - 1 - n)
            x, y = base[n]
            yield (x, y, max(0, CUT - d) - (2 if abs(n - mid) < W * 0.30
                                            else 0))

    def body(ox, oy, shade):
        for x, y, k in columns():
            for t in range(k, PH - k):
                s.put(x + ox, y - PH + 1 + t + oy, shade(x, t))

    # The side face, straight out to the shadow side: thick through the
    # middle of the edge and gone at the corners, because the corner
    # cuts take it away there - which is how a stuffed pillow's side
    # behaves and what a box's parallel side never does.
    body(-SIDE, 1, lambda x, t: P(role, 2))

    cx = (base[0][0] + base[W - 1][0]) / 2.0
    half = max(1.0, (W - 1) / 2.0)

    def lit(x, t):
        nx = (x - cx) / half
        ny = (t - (PH - 1) / 2.0) / ((PH - 1) / 2.0)
        # A soft oval highlight falls across the stuffed centre. The
        # cubic contour rounds the transition toward the rim, where
        # max(|nx|, |ny|) put a square patch of light on what is
        # supposed to be a plump cushion, not a flat panel.
        r = (abs(nx) ** 3 + abs(ny) ** 3) ** (1.0 / 3.0)
        # Four steps, not three, and the outermost a half-step darker
        # than the body: with the rim the same tone as the field around
        # the highlight, the whole pillow was two flat shapes and read
        # as a sticker. The dark rim is what gives it an edge to turn.
        return (P(role, 0) if r < 0.34 else
                H(role, 0, 1) if r < 0.62 else
                P(role, 1) if r < 0.87 else H(role, 1, 2))

    body(0, 0, lit)
    for n in range(CUT + 1, W - CUT - 1):   # a sliver of top face, so it
        x, y = base[n]                      # reads as a form standing up
        k = -2 if abs(n - mid) < W * 0.30 else 0
        s.put(x, y - PH + 1 + k, H(role, 0, 1))
        if k:                               # only where the puff has
            s.put(x + 2, y - PH + k, P(role, 0))   # left room for it
    if not heart:
        return
    mw, mh = len(HEART[0]), len(HEART)
    hx, hy = base[W // 2]
    for n, row in enumerate(HEART):
        for m, ch in enumerate(row):
            if ch != 'X':
                continue
            s.put(hx - mw // 2 + m, hy - PH + (PH - mh) // 2 + n,
                  P(heart, 0) if n < 2 else P(heart, 1))


def sofa(s, i, j, length):
    """An open-framed two-seater: four splayed legs, a rail round the
    seat, a thin arm bar at each end on its own post, a back rail, and
    the cushions doing all the work - two to sit on, two to lean back
    against, with three throw pillows in front of those. No blanket: the frame is
    the point, and a throw over that thin arm bar hides it.

    A frame, not a block. Drawn as one solid mass it is a crate; what
    makes a sofa read is the light under it between the legs and the gap
    between the arm bar and the seat. The frame takes the room's wood,
    which is the bed's wood, and every cushion stays oat.
    """
    DEPTH = 1.7
    LEG, FRAME, SEAT_C, BACK_C = 13, 6, 10, 38
    AT = 0.16                                   # how thick a rail is
    W, R = 'snowf', 'snowc'
    SEAT_Y = LEG + FRAME                        # the top of the seat rail
    ARM_Y = SEAT_Y + 20                         # the arm bar's underside
    inner_j, inner_len = j + AT, length - 2 * AT

    for di in (0.16, DEPTH - 0.32):             # the four legs, set in
        for dj in (0.14, length - 0.30):        # from the corners
            iso_box(s, i + di, j + dj, 0.16, 0.16, LEG, W, foot=2)
    iso_box(s, i, j, DEPTH, length, FRAME, W, up=LEG)      # the seat rail

    # The far arm goes in BEFORE the cushions and the near one after:
    # along j, the larger value is the nearer, so the two arms are on
    # opposite sides of everything between them in the painter's order.
    def arm(dj):
        iso_box(s, i + DEPTH - 0.26, dj, 0.26, AT, ARM_Y - SEAT_Y, W,
                up=SEAT_Y)                      # the post under its front
        iso_box(s, i, dj, DEPTH, AT, 6, W, up=ARM_Y)       # and the bar
    arm(j)

    iso_box(s, i, j, AT, length, BACK_C + 5, W, up=SEAT_Y)  # the back rail
    BD = 0.20
    for k in range(2):                          # two cushions to lean on
        cj = inner_j + 0.07 + k * inner_len / 2.0
        cdep = inner_len / 2.0 - 0.14
        # A shallow box first, for its top face and its lit end, then the
        # rounded front over it: the panel alone is a flat plane, and two
        # flat planes side by side on the rail read as one cream wash
        # rather than as two cushions standing against it.
        iso_box(s, i + AT, cj, BD, cdep, BACK_C, R, up=SEAT_Y)
        back_panel(s, i + AT + BD, cj, cdep, BACK_C, SEAT_Y, R)

    ci = i + AT
    cd = DEPTH - AT - 0.12
    for k in range(2):                          # and two to sit on
        cj = inner_j + 0.07 + k * inner_len / 2.0
        cdep = inner_len / 2.0 - 0.14   # a four-pixel seam between them
        # Built like the duvet rather than as a box with an inset lid.
        # A box gives a flat top, a flat front and a hard edge where
        # they meet, and no amount of inset slab on top of that reads as
        # stuffing - the corner is still a corner. This rounds the front
        # edge over, domes the top across the cushion's depth, and lets
        # the seam between the two cushions do the rest.
        duvet(s, ci, cj, cdep, cd, SEAT_C, R, up=SEAT_Y,
              quilt=False, creases=False, pw=4)
    # What the back cushions drop onto the seat, along the line where the
    # two meet. Without it the seat's top face runs straight into the back
    # and the four cushions read as one cream mass.
    bx0 = OX + int((i + AT + BD - inner_j) * TW)
    by0 = OY + int((i + AT + BD + inner_j) * TH) - SEAT_Y - SEAT_C
    for n, (x, y) in enumerate(iso_edge((bx0, by0), inner_len, -1)):
        s.rect(x, y, 1, 4, P(R, 2))

    # Three throw pillows along the back, all cut the same way: the
    # bottom edge resting on the seat, the back against the back
    # cushions, and no gap under either.
    PW = 26 / float(TW)
    for frac, role, heart in ((0.18, 'peri', None),
                              (0.50, 'peach', 'pink'),
                              (0.82, 'lilac', None)):
        cj = inner_j + inner_len * frac - PW / 2
        pi = i + AT + BD
        # What the pillow throws on to the back cushion it leans against.
        # Drawn before the pillow, so the pillow covers the near half of
        # it and only the fringe shows - which is what a contact shadow
        # is. Two passes, the outer one half as deep.
        lean = iso_edge((OX + int((pi - cj) * TW),
                         OY + int((pi + cj) * TH) - SEAT_Y - SEAT_C - 4),
                        PW, -1)
        for x, y in lean:
            for t in range(22):
                dim(s, x + 1, y - t, 0.11 * (1.0 - t / 22.0))
                dim(s, x + 2, y - t, 0.06 * (1.0 - t / 22.0))
        throw_pillow(s, pi, cj, role, SEAT_Y + SEAT_C, heart)
        # And the shadow at its base - right at the foot, run forward
        # along the grid rather than dropped down the screen.
        foot = iso_edge((OX + int((pi - cj) * TW),
                         OY + int((pi + cj) * TH) - SEAT_Y - SEAT_C),
                        PW, -1)
        sweep_up(s, foot, 3, P(R, 2), dx=2, dy=1)
        sweep_up(s, foot, 2, H(R, 2, 3), dx=2, dy=1)

    arm(j + length - AT)                        # the near arm, last


def floor_lamp(s, i, j, lit=True):
    """A slim lamp with a round weighted base, a pole with a highlight
    down one side, and a tapered butter shade: light along its top, mid
    tone across the front, a darker face on the shaded side, and the
    inner rim glowing at the mouth.

    Switched off, the shade keeps its shape and loses its colour: it
    goes to the room's own cream, which is what a paper shade looks
    like with nothing behind it. Dimming the butter instead left it
    looking like a lamp seen at dusk rather than a lamp that is off.
    """
    B = 'butter' if lit else 'cream'
    cx, cy = grid(i, j)
    pool(s, cx, cy, 22, 11, 0.22)
    for t in range(9):                              # the weighted base
        r = 17 - t * 4 // 5
        ellipse(s, cx, cy - 2 - t, r, max(2, r // 2),
                P('cream', 2) if t < 4 else P('cream', 1))
    ellipse(s, cx, cy - 11, 13, 6, H('cream', 0, 1))
    ellipse(s, cx + 3, cy - 12, 8, 4, P('cream', 0))
    s.rect(cx - 2, cy - 100, 2, 90, P('cream', 2))  # the pole
    s.rect(cx, cy - 100, 1, 90, H('cream', 0, 1))
    s.rect(cx + 1, cy - 100, 1, 90, P('cream', 0))

    TOPR, BOTR, SH, TY = 13, 21, 30, 132
    for n in range(SH):                             # the shade, tapered
        r = int(TOPR + (BOTR - TOPR) * n / float(SH - 1))
        y = cy - TY + n
        s.rect(cx - r, y, 2 * r, 1, P(B, 1))                # the front
        s.rect(cx - r, y, (2 * r) // 3, 1, P(B, 2))         # the dark side
        s.rect(cx + r - (2 * r) // 4, y, (2 * r) // 4, 1, H(B, 0, 1))
    ellipse(s, cx, cy - TY + 1, TOPR, TOPR // 2, P(B, 0))
    ellipse(s, cx, cy - TY + SH - 1, BOTR, BOTR // 3, P(B, 2))
    ellipse(s, cx, cy - TY + SH - 2, BOTR - 3, (BOTR - 3) // 4,
            P(B, 0) if lit else P(B, 3))            # the rim, lit inside


def cat_bed(s, i, j):
    """A round plush bed: a thick puffy rim like a doughnut, shaded
    darker round the inside of it, with a cream cushion sunk in the
    middle. It used to be a square tray with a wall at the back."""
    cx, cy = grid(i, j)
    pool(s, cx, cy, 28, 14, 0.2)
    RX, RY, RIM = 26, 13, 9
    for t in range(RIM + 1):                        # the side of the rim
        ellipse(s, cx, cy - 3 - t, RX, RY,
                P('pink', 2) if t < RIM - 2 else P('pink', 1))
    ty = cy - 3 - RIM
    ellipse(s, cx, ty, RX, RY, P('pink', 1))        # its top, and the
    ellipse(s, cx + 6, ty - 1, RX - 9, RY - 4, H('pink', 0, 1))  # lit half
    ellipse(s, cx + 11, ty - 1, RX - 17, RY - 7, P('pink', 0))
    ellipse(s, cx, ty + 1, RX - 11, RY - 5, P('pink', 3))   # the hollow
    ellipse(s, cx, ty + 3, RX - 13, RY - 6, P('cream', 1))  # the cushion
    ellipse(s, cx + 2, ty + 3, RX - 16, RY - 7, P('cream', 0))
    for t in range(4):                              # a dent down it
        s.put(cx - 7 + t * 2, ty + 4 + t // 2, H('cream', 0, 1))


def bowl(s, i, j):
    """Two small round bowls on a mat - kibble in one, water in the
    other. Both are ellipses with a rim that catches the light, not
    boxes."""
    cx, cy = grid(i, j)
    pool(s, cx, cy, 50, 25, 0.16)
    # Wide enough that a bowl set back from the middle is still on it: a
    # diamond narrows fast toward its top vertex, and at the first size
    # the food bowl hung off the corner.
    diamond(s, cx - 50, cy - 25, 100, P('greige', 2))       # the mat
    diamond(s, cx - 47, cy - 23, 94, P('greige', 1))
    diamond(s, cx - 40, cy - 19, 80, P('greige', 0))
    for dx, dy, fill in ((-13, -6, 'wood'), (13, 6, 'peri')):
        bx, by = cx + dx, cy + dy
        for t in range(7):                          # the bowl's side
            ellipse(s, bx, by - 2 - t, 12 - t // 3, 6 - t // 3,
                    P('lilac', 2) if t < 4 else P('lilac', 1))
        ellipse(s, bx, by - 9, 13, 6, P('lilac', 1))        # the rim
        ellipse(s, bx + 3, by - 10, 9, 4, H('lilac', 0, 1))
        ellipse(s, bx, by - 8, 9, 4, P('lilac', 3))         # the hollow
        if fill == 'peri':
            ellipse(s, bx, by - 8, 8, 3, P('peri', 1))      # water
            ellipse(s, bx + 2, by - 9, 4, 2, P('peri', 0))
        else:
            for ox, oy in ((-4, -1), (0, -2), (3, 0), (-1, 1), (4, -3)):
                s.rect(bx + ox, by - 9 + oy, 3, 2, P('wood', 1))
                s.put(bx + ox, by - 9 + oy, P('wood', 0))


def yarn(s, i, j):
    """A round ball of yarn, wrapped in curved strands, with a loose end."""
    cx, cy = grid(i, j)
    rx, ry = 11, 10
    sy = cy - ry
    # A compact sphere silhouette: the highlight rolls toward the lit
    # upper-right, then steps through pink into a lavender-tinted shade.
    for dy in range(-ry, ry + 1):
        ny = dy / float(ry)
        half = int(round(rx * math.sqrt(max(0.0, 1.0 - ny * ny))))
        for dx in range(-half, half + 1):
            nx = dx / float(rx)
            edge = (nx * nx + ny * ny) ** 0.5
            if edge > 0.91:
                c = P('pink', 2)
            elif nx < -0.58:
                c = P('pink', 2)
            elif nx < -0.18:
                c = H('pink', 1, 2)
            elif nx < 0.30:
                c = P('pink', 1)
            elif nx < 0.70:
                c = H('pink', 0, 1)
            else:
                c = P('pink', 0)
            s.put(cx + dx, sy + dy, c)

    # Curved wraps bow across the visible face. Every point is kept
    # inside the sphere, so the strands follow its surface instead of
    # reading as straight stripes laid over a disc.
    for offset in (-5, 0, 5):
        for dx in range(-rx, rx + 1):
            dy = offset + int(round(0.48 * dx * dx / rx))
            if dx * dx / float(rx * rx) + dy * dy / float(ry * ry) <= 0.82:
                s.put(cx + dx, sy + dy, P('pink', 3))
    for offset in (-5, 3):
        for dy in range(-ry + 2, ry):
            dx = offset + int(round(0.30 * dy * dy / ry))
            if dx * dx / float(rx * rx) + dy * dy / float(ry * ry) <= 0.82:
                s.put(cx + dx, sy + dy, H('pink', 2, 3))

    # The strand leaves the lower-right edge, curls once, then trails
    # along the rug in stepped pixel clusters.
    trail = ((9, -3), (11, -2), (12, 0), (13, 2), (15, 3),
             (17, 3), (19, 2), (21, 1), (23, 1), (25, 2),
             (27, 3), (29, 3))
    for (ax, ay), (bx, by) in zip(trail, trail[1:]):
        steps = max(abs(bx - ax), abs(by - ay))
        for step in range(steps + 1):
            u = step / float(max(1, steps))
            x = int(round(ax + (bx - ax) * u))
            y = int(round(ay + (by - ay) * u))
            s.put(cx + x, cy + y, P('pink', 2 if x < 16 else 1))


def pot(s, cx, cy, w, ph, role, taper=0.76, soil='wood', on=None):
    """A plant pot as a cylinder standing on the grid, not a rectangle
    with a lid: a mouth that is a 2:1 ellipse with a rim of real
    thickness and a darker wall inside it, a body that narrows toward
    the foot, a foot whose near edge is the front half of an ellipse
    rather than a straight line, and the whole body shaded across the
    curve in bands.

    Every pot in the room used to be three s.rects and two ellipses: a
    flat slab with an oval balanced on top. What makes a cylinder read
    is that its bottom is curved - a straight bottom edge says the thing
    is a box however well the top is drawn - and that the shading runs
    across the barrel rather than down one half of it.

    `on` draws a soft contact shadow in that role before the pot, for
    pots that stand on something drawn by another call and so cannot
    darken it.
    """
    # Snap to whole pixels first. grid() gives a fraction back for a
    # fractional tile, and the mouth is drawn by two things that have to
    # agree on where it is: the soil ellipse here, and pot_lip() later,
    # whose loop counts whole rows. Half a pixel of disagreement left
    # the soil's bottom row sitting one row BELOW the near lip - a bar
    # of earth across the front of the pot.
    cx, cy = int(round(cx)), int(round(cy))
    ry = max(2, w // 2)                         # twice as wide as tall
    my = cy - ph                                # the plane of the mouth
    rb = max(2, int(round(w * taper)))          # the foot
    ryb = max(3, rb // 2 + 2)       # the foot's curve, worth seeing
    if on:
        ellipse(s, cx - 1, cy - ryb + 1, rb + 3, (rb + 3) // 2 + 1,
                P(on, 1))
        ellipse(s, cx - 1, cy - ryb + 1, rb + 1, (rb + 1) // 2 + 1,
                P(on, 2))
    for dx in range(-w, w + 1):
        nx = dx / float(w)
        ytop = my + int(round(ry * math.sqrt(max(0.0, 1 - nx * nx))))
        if abs(dx) <= rb:                       # down to the foot's curve
            nb = dx / float(rb)
            ybot = cy - ryb + int(round(ryb * math.sqrt(1 - nb * nb)))
        else:                                   # or to where the taper
            u = (w - abs(dx)) / float(max(1, w - rb))   # runs out
            ybot = my + int(round(u * ph))
        if ybot <= ytop:
            continue
        # Lit from the right, as every round thing in the room is. The
        # last band is the reflected edge: a cylinder's shadow side is
        # never its darkest point, because the room bounces light back
        # into it, and without that step it reads as a flat cut-out.
        c = (P(role, 1) if nx >= 0.88 else      # the lit edge rolls away
             P(role, 0) if nx >= 0.52 else      # the highlight stripe
             H(role, 0, 1) if nx >= 0.10 else
             P(role, 1) if nx >= -0.30 else
             P(role, 2) if nx >= -0.62 else
             P(role, 3) if nx >= -0.88 else H(role, 2, 3))
        s.rect(cx + dx, ytop, 1, ybot - ytop + 1, c)
    ellipse(s, cx, my, w, ry, P(role, 0))               # the rim,
    ellipse(s, cx, my - 1, w - 1, ry - 1, H(role, 0, 1))  # two px of it
    ellipse(s, cx, my, w - 3, ry - 1, P(role, 3))       # the wall inside
    # The soil has to end no lower than that inner wall. One row deeper
    # and it falls past the near lip, and a bar of earth appears across
    # the front of the pot where there should be nothing but pot.
    ellipse(s, cx, my + 1, w - 5, max(1, ry - 2), P(soil, 3))
    ellipse(s, cx + 1, my, w - 7, max(1, ry - 3), H(soil, 2, 3))
    return my


def pot_lip(s, cx, my, w, role):
    """The near half of a pot's rim, painted again after whatever grows
    out of it, so the stems come out of the pot and not from behind it."""
    cx, my = int(round(cx)), int(round(my))     # same plane as pot()
    ry = max(2, w // 2)
    for dy in range(0, ry + 1):
        half = w * math.sqrt(max(0.0, 1 - (dy / float(ry)) ** 2))
        if half < 1:
            continue
        s.rect(int(round(cx - half)), my + dy, int(round(half * 2)), 1,
               P(role, 0) if dy < 2 else
               (H(role, 0, 1) if dy < ry - 1 else P(role, 1)))


def pot_plant(s, i, j, big=True, up=0, bloom=False):
    """A chunky pot with leaves fanning out of it.

    Painted in three passes, which is the whole point: the pot, then the
    stems rising from inside its mouth, then the pot's near lip again on
    top of them. Drawn in one pass the stems started above the rim and
    the plant read as standing behind the pot rather than in it.
    """
    cx, cy = grid(i, j, up)
    w, ph = (15, 25) if big else (8, 13)
    my = pot(s, cx, cy, w, ph, 'lilac', on='cream' if up else None)
    ry = max(2, w // 2)

    scale = 1.0 if big else 0.45
    for dx, lean, hgt in ((-14, -2, 20), (-8, -1, 30), (-2, 0, 38),
                          (6, 1, 32), (12, 1, 22), (16, 2, 14)):
        dx, hgt = int(dx * scale), max(8, int(hgt * scale))
        dark = dx < 0
        for k in range(hgt + 4):                            # the stem,
            ww = 2 if 4 < k < hgt - 4 else 1                # from the soil
            s.rect(cx + dx + int(lean * k * 0.25), my + 1 - k, ww, 1,
                   P('green', 0 if not dark else 1))
        for n in range(3 if hgt > 20 else 2):               # and its leaves
            k = int(hgt * (0.35 + 0.26 * n)) + 4
            lx = cx + dx + int(lean * k * 0.25)
            ly = my + 1 - k
            side = -1 if (n + dark) % 2 else 1
            ln = max(3, int((hgt + 4 - k) * 0.55))
            for t in range(ln):
                u = t / float(ln)
                hh = max(1, int(3 * math.sin(math.pi * (0.15 + 0.85 * u))))
                s.rect(lx + side * t, ly - int(t * 0.7) - hh // 2, 1, hh,
                       P('green', 1 if dark else 0))
                if t == ln - 1:
                    s.put(lx + side * t, ly - int(t * 0.7), P('green', 2))
        tx = cx + dx + int(lean * (hgt + 3) * 0.25)
        ty = my - hgt - 2
        s.rect(tx, ty, 1, 2, P('green', 2))
        if bloom and hgt > 24:                      # a flower on the tall
            role = 'peach' if dark else 'butter'    # stems only
            s.rect(tx - 3, ty - 6, 7, 6, P(role, 1))
            s.rect(tx - 2, ty - 8, 5, 3, P(role, 0))
            s.rect(tx - 1, ty - 5, 3, 3, P(role, 0))
            s.rect(tx - 3, ty - 2, 7, 2, P(role, 2))

    # The near lip, last: the stems pass behind it, so they are in the
    # pot instead of standing on the table behind it.
    pot_lip(s, cx, my, w, 'lilac')


def mleaf(s, bx, by, L, ca, sa, lit):
    """One monstera leaf: a broad blade on a midrib, notched where the
    stalk meets it and slit three times down each side.

    Drawn face-on in screen space rather than on the floor grid, because
    a leaf is a thin plane turned toward the light, not a box standing on
    the floor. Each sample lays a two-pixel block: the midrib and rim
    directions step by less than two pixels a time, so one pixel a sample
    would leave the blade full of holes.
    """
    for n in range(L + 1):
        u = n / float(L)
        # Broad early and held broad, rather than a long taper: a
        # monstera leaf is nearly as wide as it is long, and a blade that
        # narrows from the base reads as a frond.
        half = L * 0.50 * math.sin(math.pi * (u ** 0.62))
        if half < 1.2:
            continue
        for m in range(-int(half), int(half) + 1):
            t = abs(m) / half
            if u < 0.20 and t < (0.20 - u) / 0.20:       # the basal notch
                continue
            slit = False
            for k, su in enumerate((0.34, 0.54, 0.74)):  # and the slits,
                if abs(u - su) * L < 1.9 and t > 0.40 + 0.07 * k:
                    slit = True                          # cut in from the
                    break                                # rim, not to it
            if slit:
                continue
            c = P('green', lit if m > 0 else lit + 1)
            if t > 0.92 or (abs(m) < 1 and half > 4):    # rim and midrib
                c = P('green', 2)
            s.rect(int(round(bx + ca * n - sa * m)),
                   int(round(by + sa * n + ca * m)), 2, 2, c)


# dx of the stalk's foot, its height, the blade's length, and the unit
# direction the blade runs in. Back and tall first, low and near last, so
# the front leaves overlap the ones behind them. Six leaves, growing up
# more than out: it has to stand in the gap between the nightstand and
# the front-right edge of the room, and eight leaves fanning sideways
# needed nearly two tiles of floor.
MONSTERA = ((-2, 34, 32, -0.18, -0.98, 0), (-13, 26, 28, -0.55, -0.84, 1),
            (12, 28, 28, 0.48, -0.88, 0), (-12, 14, 22, -0.70, -0.71, 1),
            (12, 12, 22, 0.72, -0.69, 0), (-5, 7, 20, -0.35, -0.94, 1))


def monstera(s, i, j):
    """A monstera in a floor pot: six broad slit leaves, each on its own
    stalk out of the soil, growing upward rather than outward, the
    tallest about level with the top of the wainscoting."""
    cx, cy = grid(i, j)
    w, ph = 15, 28
    my = pot(s, cx, cy, w, ph, 'lilac')
    ry = max(2, w // 2)
    for dx, hgt, L, ca, sa, lit in MONSTERA:
        for k in range(hgt + 1):                    # the stalk, leaning
            u = k / float(hgt)                      # out of the soil
            s.rect(int(round(cx + dx * u * u)), my + 1 - k, 2, 1,
                   P('green', 1 + lit))
        mleaf(s, cx + dx, my + 1 - hgt, L, ca, sa, lit)
    pot_lip(s, cx, my, w, 'lilac')                  # the near lip last, so



def peonies(s, i, j, up=0):
    """A small vase of pink and cream peonies for the top of the
    bookshelf: round ruffled heads with a darker eye, a few leaves, in a
    pale lavender vase."""
    cx, cy = grid(i, j, up)
    VW, VH = 9, 18
    # The same cylinder as the floor pots, a size down: a vase is a pot
    # with a narrower waist, so it takes a harder taper.
    my = pot(s, cx, cy, VW, VH, 'lilac', taper=0.62, soil='green',
             on='cream')
    for dx, hgt, side in ((-6, 9, -1), (5, 11, 1), (-1, 15, 1),
                          (2, 7, -1)):                      # the stems
        for k in range(hgt):
            s.rect(cx + dx, my - k, 1, 1, P('green', 1))
        for t in range(4):                                  # a leaf each
            s.rect(cx + dx + side * (t + 1), my - hgt // 2 + t // 2,
                   1, max(1, 3 - t // 2),
                   P('green', 0 if side > 0 else 1))
    for dx, dy, r, role in ((-7, -11, 6, 'pink'), (6, -13, 6, 'cream'),
                            (-1, -19, 7, 'pink'), (2, -9, 5, 'cream')):
        bx, by = cx + dx, my + dy
        ellipse(s, bx, by, r, r - 1, P(role, 1))            # the head
        ellipse(s, bx + 1, by - 1, r - 2, r - 3, H(role, 0, 1))
        ellipse(s, bx + 2, by - 1, r - 4, max(1, r - 5), P(role, 0))
        for t in range(5):                                  # its ruffles
            ang = t * 2 * math.pi / 5 + dx
            s.put(int(bx + math.cos(ang) * (r - 1)),
                  int(by + math.sin(ang) * (r - 2)), P(role, 2))
        s.rect(bx - 1, by, 2, 2, P(role, 2))                # and its eye
    pot_lip(s, cx, my, VW, 'lilac')             # the vase's near lip last


DIGITS = {
    '0': ('###', '# #', '# #', '# #', '###'),
    '1': (' ##', '  #', '  #', '  #', '  #'),
    '2': ('###', '  #', '###', '#  ', '###'),
    '3': ('###', '  #', '###', '  #', '###'),
    '4': ('# #', '# #', '###', '  #', '  #'),
    '5': ('###', '#  ', '###', '  #', '###'),
    '6': ('###', '#  ', '###', '# #', '###'),
    '7': ('###', '  #', '  #', '  #', '  #'),
    '8': ('###', '# #', '###', '# #', '###'),
    '9': ('###', '# #', '###', '  #', '###'),
    ' ': ('   ', '   ', '   ', '   ', '   '),
}

# When this is a dict, clock() files the pixel positions of its digit
# slots in it. The page needs them because the alarm clock shows the
# visitor's own time, which the art cannot know: it draws the digits
# itself, into these slots, with this glyph grid. They come off the same
# iso edge the art would have drawn them along, so moving or redrawing
# the clock moves the live digits with it and they stay in register.
_CLOCK = None


def desk_clock(s, i, j, up, time='sunset', dy=0):
    """The little round clock on the desk, the one thing in the room
    that says what hour it thinks it is. It is analog on purpose: a face
    with two hands reads as a clock at a glance, where a second set of
    digits a few feet from the nightstand's would only read as more
    digits. Clicking it is what moves the room through the day."""
    cx = OX + int((i - j) * TW)
    cy = OY + int((i + j) * TH) - up + dy
    R, LIFT = 9, 11

    s.rect(cx - 5, cy - 3, 10, 3, P('slab', 2))         # the little foot
    s.rect(cx - 5, cy - 3, 10, 1, H('slab', 1, 2))
    s.rect(cx - 2, cy - 7, 4, 5, P('slab', 1))          # and its stem

    fy = cy - LIFT - R
    ellipse(s, cx, fy, R + 2, R + 2, P('blush', 2))     # the case
    ellipse(s, cx, fy, R + 2, R + 1, P('blush', 1))     # lit from above
    ellipse(s, cx, fy, R, R, P('cream', 0))             # and the face
    ellipse(s, cx - 1, fy + 1, R - 2, R - 2, H('cream', 0, 1))

    for n in range(12):                                 # twelve ticks,
        a = n * math.pi / 6.0                           # the quarters
        d = R - 1 if n % 3 else R - 2                   # a pixel longer
        s.put(cx + int(round(math.sin(a) * d)),
              fy - int(round(math.cos(a) * d)),
              P('plum', 1 if n % 3 else 0))

    hh, mm = HOUR[time]
    for turns, reach, role in (((hh % 12 + mm / 60.0) / 12.0, R - 4, 0),
                               (mm / 60.0, R - 2, 1)):
        a = turns * 2 * math.pi
        for t in range(reach + 1):                      # a hand, stepped
            s.put(cx + int(round(math.sin(a) * t)),
                  fy - int(round(math.cos(a) * t)), P('plum', role))
    s.rect(cx - 1, fy - 1, 2, 2, P('blush', 2))         # the centre pin


def clock(s, i, j, up, dy=0):
    """A digital alarm clock, square to the wall: a flat box with a dark
    face and glowing pixel digits, standing along the wall's own lines
    rather than cornerwise to them."""
    # Trimmed from 0.85 so there is visible nightstand to either side.
    # At 0.85 on a one-tile top it left 1.6px of margin on one side and
    # 3.2 on the other, and a box that nearly fills what it stands on
    # reads as overhanging it - which is what made it look turned.
    A, B, HH = 0.78, 0.3, 15
    iso_box(s, i, j, A, B, HH, 'slab', up=up)
    fx = OX + int((i - j - B) * TW)                 # the face that turns
    fy = OY + int((i + j + B) * TH) - up            # toward the room
    edge = iso_edge((fx, fy - HH), A, +1)
    for n, (x, y) in enumerate(edge):
        if 3 < n < len(edge) - 4:
            s.rect(x, y + 3, 1, HH - 6, P('plum', 2))       # the glass
            s.rect(x, y + 3, 1, 1, P('plum', 1))
    # No digits are drawn here. They are the visitor's own time, so the
    # page draws them; all this does is record where they go. The clock
    # in the picture is simply a clock with its face dark, which is what
    # it looks like with nothing driving it.
    if _CLOCK is not None:
        slots, n0 = [], 6
        for ch in 'HH:MM':
            if ch == ':':
                slots.append({'kind': 'colon', 'at': [list(edge[n0])]})
                n0 += 2
            else:
                slots.append({'kind': 'digit',
                              'at': [list(edge[n0 + c]) for c in range(3)
                                     if n0 + c < len(edge)]})
                n0 += 4
        _CLOCK.update({'slots': slots, 'glyphs': DIGITS,
                       'top': 5, 'rowh': 2, 'colon': [6, 10, 2]})
    top = iso_edge((OX + int((i - j) * TW),
                    OY + int((i + j) * TH) - up - HH), A, +1)
    for n, (x, y) in enumerate(top):                # two little bells
        if n in (4, 5, len(top) - 6, len(top) - 5):
            s.rect(x, y - 4, 1, 5, P('slab', 1))
            s.rect(x, y - 4, 1, 2, H('slab', 0, 1))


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


def cream(swish=0, blink=False):
    return _x2(iso.cream(swish, blink))


def cat_idle():
    """Her idle loop, frames and all, doubled. The tail's tip travels six
    pixels and lifts two here, because the loop it comes from moved three
    and one - so the sweep stays as visible at this 1x as it was at the
    old one."""
    frames, delays = iso.cat_idle()
    return [_x2(f) for f in frames], delays



# -------------------------------------------------------------- the room
SILL = 88                  # just clear of the wainscot's cap rail, which
GLASS = 112                # tops out at 81. The monitor stands in front of
                           # the right-hand window at this height, which is
                           # what a monitor on a desk under a window does.
CAT_AT = (6, 6)


def drape(s, side, d_near, d_far, d_meet, mode, tag):
    """One window's pair of curtains, open or drawn.

    Open, each panel is a 36px bunch standing clear of the glass at its
    own end. Drawn, the near panel runs on until it reaches the middle
    and the far one starts from there, so the two meet over the glass
    instead of one of them sliding through the other. Both are the same
    curtain() - a drawn curtain is a wider bunch of the same cloth, not
    a second sprite - so the folds, the creases and the gather at the
    hem all carry over.
    """
    h, up = GLASS + 16, SILL - 10
    if mode == 'closed':
        near = int((d_meet - d_near) * TW) + 2
        far = int((d_near + 36 / float(TW) + 3.5 - d_meet) * TW)
        obj(s, curtain, wall(d_near, side, up), side, near, h, tag=tag)
        obj(s, curtain, wall(d_meet, side, up), side,
            max(36, far), h, tag=tag)
    else:
        obj(s, curtain, wall(d_near, side, up), side, 36, h, tag=tag)
        obj(s, curtain, wall(d_far, side, up), side, 36, h, tag=tag)


# The room's switchable state. The page sends one of these back when
# something is toggled; room() is the only place that reads it, so a new
# switch means a new key here and a branch below, not a second copy of
# the room.
STATE = {'lamp': True, 'curtain_r': 'open', 'curtain_l': 'open',
         'time': 'sunset'}


# --- WORKSTATION_COLUMN ---------------------------------------------
#
# The desk's centre line runs from the middle of its back edge, at the
# wall, straight out into the room. On SCREEN that line is a diagonal,
# not a vertical: coming one tile forward moves a thing 32px left and
# 16px down. An earlier pass here reasoned the other way round - that a
# screen vertical is a line of constant (i - j) - and put the monitor,
# the keyboard and the chair on one such vertical, all three at x=462.
# That is a line across the desk, not along it. It crosses the desk's
# own centre line in the middle, so the monitor read as pushed left and
# the chair as pushed right, which is exactly how it looked.
#
# The axis to share is
#
#   d = y + x/2
#
# which depends only on how far along the desk's length a thing stands,
# and not at all on how far out from the wall it is. (Its partner,
# c = y - x/2, is the depth, and depends only on j.) The desk's drawn
# top face runs d 444.5..575.0, so its centre line is d = 509.75.
#
# Each piece below is placed by solving for the anchor i that puts the
# patch it actually STANDS ON at d = 509.75. The anchors come out far
# apart, from 0.95 to 4.79, because every one of these functions draws
# its shape at a different offset from the point it is handed.
#
# What counts as standing on it has to be read per shape, and getting
# that wrong is how the monitor drifted in the first place. A bounding
# box is no use: these are skewed parallelograms, so a box centre and a
# contact centre disagree by up to 23px. The lowest pixel of each
# column is no use either on a tall thing - on the monitor that traces
# the bottom of the screen for most of its width and the foot only in
# the middle, and the two average out 17px right of the foot. So:
#
#   monitor   its foot, the oval at grid(i, j, DESK_H) + dy - 3, whose
#             d works out at 417 + 32i
#   keyboard  the whole slab, which is flat, so its drawn d-centre is
#             its footprint's
#   mousepad  likewise
#   chair     centred on its own anchor, d = 480 + 32i on the floor
#
# j is the depth out from the wall. It moves nothing across the desk,
# so the two can be set independently.
DESK_MID_D = 509.75                     # the desk's own centre line

MONI  = (2.8984, 0.4282)                # near the back, on the line
KEYB  = (2.4500, 0.8000)                # on the line, mid-depth
# Not tucked all the way under: the seat stands 8px proud of the desk's
# near edge, which separates the two and leaves the keys in view.
CHAIR = (0.9505, 1.1570)                # on the line, on the floor
# Hard right of the keyboard in the keyboard's own depth band: 3px of
# desktop between their footprints, and the same c-centre, so their
# front and back edges run on one pair of lines.
PAD   = (3.8000, 0.8625)
# Immediately right of the monitor and back against the wall, 3px clear
# of the monitor's footprint. Centring the monitor leaves only 29.5px
# of desktop to its right, and the clock takes 23.5 of it.
CLOCK_AT = (4.7906, 0.2719)
# Which leaves the mug the one gap at the right end that is clear of
# everything: in front of the clock, behind the mouse, hard against the
# desk's right edge with a pixel to spare.
MUG_AT = (4.5000, 0.4000)


def desk_pool(s, at, rx, ry, strength, dx=0, dy=0):
    """The little shadow under a thing on the desk.

    It has to be drawn out here, on the room itself: pool() darkens
    pixels that are already laid down, and obj() hands its function a
    blank surface, so the same call from inside keyboard() or mug()
    silently painted nothing at all."""
    x, y = grid(at[0], at[1], DESK_H)
    pool(s, x + dx, y + dy, rx, ry, strength)


def room(cat=None, state=None):
    """The whole room, built on nothing rather than on a filled canvas:
    the beams, the contact shadows and the floor grain only paint where
    something already is, and on a filled page that test passes
    everywhere, so they would spray across the background."""
    st = dict(STATE, **(state or {}))
    s = Surface(CANVAS_W, CANVAS_H)
    _SHADOWED.clear()
    shell(s)
    # The depth pass, in the order light actually works: first the two
    # big surfaces step back toward the corner, then every join between
    # them goes dark, then the windows throw their light back over it.
    depth_bands(s)
    seam_ao(s)
    now = st['time']
    reach = REACH[now]                          # how far the window
    if reach:                                   # light runs: long and
        if st['curtain_r'] == 'open':           # flat at a low morning
            beam(s, 2, 4, +1, reach)            # sun, shorter overhead
        if st['curtain_l'] == 'open':           # in the afternoon, and
            beam(s, 7, 4, -1, reach)            # none at all at night
    wall_ao(s, 0, -1, 2.9, 0, 164, 0.17)        # behind the bookshelf
    wall_ao(s, 0.1, +1, 1.0, 0, 70, 0.12)       # and behind the lamp
    wall_ao(s, 10.9, +1, 1.4, 0, 96, 0.13)      # and behind the monstera
    rug(s, 4, 4, 5, 5)

    obj(s, window, wall(2, +1, SILL), +1, 3, GLASS, now, tag='window_r')
    drape(s, +1, 1.45, 4.95, 3.5, st['curtain_r'], 'curtain_r')
    obj(s, curtain_rod, wall(1.3, +1, SILL + GLASS + 10), +1, 156)
    obj(s, wall_shelf, wall(6.1, +1, 118), +1, 1.3, tag='wall_shelf')
    obj(s, picture, wall(0.3, +1, 128), +1, 1, 'sunset', tag='picture')
    obj(s, picture, wall(8, +1, 136), +1, 1, 'flower', tag='picture2')
    obj(s, picture, wall(9.8, +1, 116), +1, 1, 'heart', tag='picture3')
    obj(s, window, wall(7, -1, SILL), -1, 3, GLASS, now, tag='window_l')
    drape(s, -1, 6.45, 9.95, 8.5, st['curtain_l'], 'curtain_l')
    obj(s, curtain_rod, wall(6.3, -1, SILL + GLASS + 10), -1, 156)
    # Both of these used to sit behind the bookshelf, which is now twice
    # as tall in pixels. They go up the wall into the band between the
    # top of the shelf and the fairy lights, which is the only clear
    # stretch of that wall.
    obj(s, corkboard, wall(4.3, -1, 132), -1, 2, tag='corkboard')
    # Last of the wall, not first: the string hangs in front of the
    # glass, so it has to be painted over the windows and their rods
    # rather than under them.
    glad = now in ('sunset', 'night')           # lit when it is worth it
    obj(s, fairy_lights, +1, glad, tag='fairy')
    obj(s, fairy_lights, -1, glad, tag='fairy')

    dark = 1.0 if now == 'night' else 0.0
    cat = cat or cream()
    items = [
        (3, lambda: (contact(s, 0, 1, 1, 2.8),
                     cast(s, 0, 1, 1.3, 3.0),
                     obj(s, bookshelf, 0, 1, 2.8, tag='bookshelf'),
                     obj(s, peonies, 0, 1.1, 154, tag='peonies'))),
        # Shorter along the wall and deeper into the room: it ends just
        # past the mug now instead of running on to the bed, and the top
        # is nearly square, so the keyboard, mouse and mug sit on it with
        # room round them and the chair tucks under the front edge.
        (4, lambda: (contact(s, 1.1, 0, 4.1, 2.4),
                     cast(s, 1.1, 0, 4.3, 2.6),
                     obj(s, desk, 1.1, 0, 4.1, 2.4, tag='desk'),
                     # The monitor throws more light when there is
                     # less of it about.
                     glow(s, *grid(3, 1, 44),
                          bands=((34, 0.12 + 0.10 * dark),
                                 (20, 0.26 + 0.16 * dark))),
                     # WORKSTATION_COLUMN says where these sit and why.
                     # The pools go here rather than inside the objects:
                     # pool() darkens pixels that are already down, and
                     # obj() hands its function a blank surface, so a
                     # shadow called from in there paints nothing at all.
                     # Back of the desk first, front last, as everywhere
                     # else: the monitor and the mug stand behind the
                     # keyboard now, so they go down before it, and the
                     # clock is the nearest thing on the desk, so last.
                     desk_shadow(s, *MONI, DESK_H, 18, 8, dy=-6),
                     obj(s, computer, *MONI, DESK_H, dy=-6, tag='computer'),
                     desk_pool(s, MUG_AT, 8, 4, 0.15, dy=2),
                     obj(s, mug, *MUG_AT, DESK_H, dy=2, tag='mug'),
                     obj(s, steam, *MUG_AT, DESK_H, 0, dy=2),
                     desk_shadow(s, *CLOCK_AT, DESK_H, 12, 6, dy=2),
                     obj(s, desk_clock, *CLOCK_AT, DESK_H, now, dy=2,
                         tag='desk_clock'),
                     desk_pool(s, KEYB, 26, 11, 0.12, dy=5),
                     obj(s, keyboard, *KEYB, DESK_H, dy=2, tag='keyboard'),
                     obj(s, mousepad, *PAD, DESK_H, dy=2, tag='mousepad'),
                     desk_pool(s, PAD, 7, 4, 0.12, dx=6, dy=3))),
        # The seat goes in BEFORE the desk and the back after it, so the
        # desktop laps over the front of the seat and the chair reads as
        # tucked under rather than parked in front of the desk.
        (3.9, lambda: (contact(s, *CHAIR, 1.2, 1.2, 0.2),
                       cast(s, *CHAIR, 1.3, 1.3, 0.10, 0.3),
                       obj(s, chair, *CHAIR, 'under', tag='chair'))),
        (4.6, lambda: obj(s, chair, *CHAIR, 'back', tag='chair')),
        (6, lambda: (contact(s, 6.7, 0, 3, 3.1), cast(s, 6.7, 0, 3.2, 3.3),
                     obj(s, bed, 6.7, 0, 3, tag='bed'))),
        # The lamp pushes back harder the darker the room is. It has
        # to: the hour's cast falls on the glow as well as on
        # everything else, so a pool of warm light mixed a third of the
        # way toward night purple stops looking like a lamp that is on.
        # The lamp lights two surfaces: the wall behind its shade and the
        # floor around its base. Both are centred on the lamp itself -
        # the wall patch used to sit 25px to the left of the shade, far
        # enough that it read as a bright mark on the wall rather than
        # as the lamp lighting it. Three bands each instead of two, so
        # the falloff steps down rather than ending on an edge.
        # The food bowls and their mat, beside Cream's bed and a little
        # to its left, shifted toward the floor's near corner by the
        # same three quarters of a tile as the bed. Three quarters is
        # as far as the pair can go together: at a whole tile the mat's
        # near corner leaves the drawn floorboards. Their shadow is
        # drawn here rather than inside bowl(): pool() darkens pixels
        # that are already down, and obj() hands its function a blank
        # surface, so the call bowl() makes for itself paints nothing.
        (20.0, lambda: (pool(s, *grid(8.47, 11.05), 34, 17, 0.17),
                        obj(s, bowl, 8.47, 11.05, tag='bowl'))),
        (5.2, lambda: (st['lamp'] and glow(s, *wall(5.103, -1, 100),
                                           bands=((74, 0.09 + 0.09 * dark),
                                                  (50, 0.17 + 0.15 * dark),
                                                  (28, 0.27 + 0.23 * dark))),
                       contact(s, -0.2, 4.9, 0.9, 0.9, 0.2),
                       cast(s, -0.2, 4.9, 1.0, 1.0, 0.11, 0.35),
                       obj(s, floor_lamp, 0.25, 5.3, st['lamp'],
                           tag='lamp'),
                       st['lamp'] and glow(s, *grid(0.25, 5.3),
                                           bands=((62, 0.08 + 0.08 * dark),
                                                  (42, 0.16 + 0.15 * dark),
                                                  (24, 0.27 + 0.23 * dark))))),
        (9, lambda: (contact(s, 9.8, 0, 1, 1), cast(s, 9.8, 0, 1.2, 1.2),
                     obj(s, bedside, 9.8, 0, tag='bedside'),
                     obj(s, clock, 9.91, 0.18, 46, tag='alarm_clock'))),
        (11, lambda: (contact(s, 0, 7, 2, 3), cast(s, 0, 7, 2.2, 3.2),
                      obj(s, sofa, 0, 7, 3, tag='sofa'))),
        # Cream's bed takes the front right corner, beside the nightstand,
        # where the monstera used to stand, nudged three quarters of a
        # tile further toward the floor's near corner. Each keeps its own
        # contact shadow and its own offset from its anchor.
        (21.2, lambda: (contact(s, 10.09, 10.09, 1.1, 1.1, 0.19),
                        cast(s, 10.09, 10.09, 1.2, 1.2, 0.10, 0.35),
                        obj(s, cat_bed, 10.59, 10.59, tag='cat_bed'))),
        # And the monstera goes to the near end of the sofa. It spreads
        # nearly two tiles across, which is why it never sat against a
        # wall: at j = 0 its leaves ran clean off the canvas.
        (12.5, lambda: (contact(s, -0.65, 10.5, 0.9, 0.9, 0.2),
                        cast(s, -0.65, 10.5, 1.0, 1.0, 0.11, 0.35),
                        obj(s, monstera, -0.35, 10.75, tag='monstera'))),
        (13.5, lambda: (pool(s, *grid(6, 7), 12, 6, 0.34),
                         obj(s, yarn, 6, 7, tag='yarn'))),
        (14, lambda: (foot_shadow(s, CAT_AT[0], CAT_AT[1], 14, 6, 0.26),
                      foot_shadow(s, CAT_AT[0], CAT_AT[1], 22, 10, 0.12),
                      # Through obj() like everything else, so she is
                      # captured, hideable and clickable on the same
                      # terms. She is already drawn and outlined, so the
                      # function it calls only has to put her down.
                      obj(s, lambda t: t.blit(
                          cat, grid(*CAT_AT)[0] - cat.w // 2,
                          grid(*CAT_AT)[1] - cat.h + 1), tag='cat'))),
    ]
    for _, fn in sorted(items, key=lambda t: t[0]):
        fn()
    outer_line(s)
    # Last of all, so it falls on everything equally.
    cast_light(s, now)
    return s


# ------------------------------------------------------------------ output
def desk_corner(s, phase=0):
    """The desk, its chair and everything on it, in the room's own grid
    coordinates. Step 1's whole test: if this reads at 1x, the rest of
    the room can be drawn the same way."""
    contact(s, 1.1, 0, 4.1, 2.4)
    contact(s, *CHAIR, 1.2, 1.2, 0.2)
    obj(s, chair, *CHAIR, 'under', tag='chair')
    obj(s, desk, 1.1, 0, 4.1, 2.4, tag='desk')
    desk_shadow(s, *MONI, DESK_H, 18, 8, dy=-6)
    obj(s, computer, *MONI, DESK_H, dy=-6, tag='computer')
    desk_pool(s, MUG_AT, 8, 4, 0.15, dy=2)
    obj(s, mug, *MUG_AT, DESK_H, dy=2, tag='mug')
    obj(s, steam, *MUG_AT, DESK_H, phase, dy=2)
    desk_shadow(s, *CLOCK_AT, DESK_H, 12, 6, dy=2)
    obj(s, desk_clock, *CLOCK_AT, DESK_H, 'sunset', dy=2, tag='desk_clock')
    desk_pool(s, KEYB, 26, 11, 0.12, dy=5)
    obj(s, keyboard, *KEYB, DESK_H, dy=2, tag='keyboard')
    obj(s, mousepad, *PAD, DESK_H, dy=2, tag='mousepad')
    desk_pool(s, PAD, 7, 4, 0.12, dx=6, dy=3)
    obj(s, chair, *CHAIR, 'back', tag='chair')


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
    c, oc = cream(), iso.cream()
    write_png(os.path.join(OUT, 'r2-cat-6x.png'), c, 6)
    for k in (1, 3):
        pair(oc, c, k, 'r2-cat-vs-%dx' % k)
    frames, delays = cat_idle()
    write_gif(os.path.join(OUT, 'r2-cat-tail.gif'), frames, delays, scale=3)
    r = room()
    write_png(os.path.join(OUT, 'r2-room-1x.png'), r, 1)
    write_png(os.path.join(OUT, 'r2-room-3x.png'), r, 3)
    write_grey(os.path.join(OUT, 'r2-room-grey.png'), r, 1)
    print('room %dx%d (was %dx%d)' % (r.w, r.h, iso.CANVAS_W, iso.CANVAS_H))
    print('desk %dx%d (was %dx%d)   cat %dx%d (was %dx%d)'
          % (d.w, d.h, old.w, old.h, c.w, c.h, oc.w, oc.h))
    print('%d colours in the palette' % len(PALETTE))
