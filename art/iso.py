"""Isometric pastel room - the toolkit and the room, per STYLE_GUIDE.md.

    cd art && python3 iso.py

Writes ./_review/iso-room.png (the room) and ./_review/iso-sprites.png
(Michelle and the cat at 1x and 4x, beside the old flat sprites).

Everything here obeys the guide's geometry rules, and it is cheaper to obey
them in one place than in every object:

  * One tile is 32x16, so every diagonal is a 2:1 stair - two across, one
    up - because every diagonal is produced by `diamond` or `iso_edge` and
    never drawn by hand.
  * Verticals are vertical. Nothing else is allowed an angle.
  * Outlines are never black. Each object is drawn alone, on nothing, and
    `outline_by_material` wraps each material in a darker shade of itself,
    then lightens the top edge where the light falls. So "coloured,
    selective outlining" is a property of the toolkit, not of my patience.
  * Floor objects are collected with a depth and drawn back to front, so
    adding furniture never means working out by hand what covers what.

Light comes from the back walls, upper right. Tops are lightest, the
right-facing side is mid, the left-facing side is shadow.
"""

import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from pixel import Surface, write_png, register, PALETTE, RGB  # noqa: E402
from gif import write_gif  # noqa: E402

TW, TH = 16, 8                      # half-width / half-height of a tile


# ---------------------------------------------------------------- palette
# Variation B: the guide's structure with the hues shifted cool - lilac and
# periwinkle walls, a greyed mauve floor, and cream and brown neutrals.
# Each role is a four-step ramp: highlight, base, shadow, outline.
RAMPS = {
    'bg':      ('#F0ECF7', '#F0ECF7', '#E6E0F2', '#D9D2EC'),
    'wall_l':  ('#F2EEFA', '#E7E1F5', '#D3CBE9', '#B8AFD6'),
    'wall_r':  ('#DCE3F8', '#C7D1EF', '#AEB9DF', '#8F9BC5'),
    'floor':   ('#E8DCD6', '#D8C7C2', '#C0ACA9', '#A28D8D'),
    'slab':    ('#A294BA', '#8A7CA4', '#71648B', '#5F5478'),
    'plum':    ('#6B5886', '#5C4A76', '#4E3F66', '#4E3F66'),
    'pink':    ('#FFD2DC', '#F9B6C6', '#EC98AD', '#C77389'),
    'lilac':   ('#DED3F4', '#C5B5E8', '#AA98D6', '#8574B4'),
    # Periwinkle a step up in saturation from the right wall, so cushions
    # and bedding sit in the wall's own family without disappearing into
    # it; oat a cool ivory whose shadows lean lavender, far enough off the
    # cat's warm cream that the two never read as the same material;
    # greige a cooler, greyer version of the same for the rug, chosen so
    # she still lifts off it when she sits down; and wood the one brown,
    # browner and less pink than her taupe.
    'peri':    ('#CBD6FF', '#AFBCF7', '#8F9EDD', '#6F7EBC'),
    'oat':     ('#F9F6F2', '#DFDBDD', '#C2BBC5', '#9D93A6'),
    'greige':  ('#E9E5E6', '#D3CED4', '#BAB3C0', '#9C92A6'),
    'wood':    ('#E0BD95', '#C29A6B', '#9C7748', '#75562F'),
    'cream':   ('#FFF8EF', '#E4DCDA', '#C6BDC3', '#9F94A5'),
    'butter':  ('#FFF0C4', '#E1CFA6', '#C1AA85', '#9A7F5E'),
    'green':   ('#AEDCA6', '#8FCB8B', '#6BAE72', '#4E8E5E'),
    'cork':    ('#F0D8B4', '#DEBE93', '#C4A077', '#A3815C'),
    'screen':  ('#FDFCF2', '#F2F6FF', '#D9E2F7', '#AFBCDC'),
    'sky1':    ('#A08FE0', '#8E7BD6', '#7E6CC4', '#6D5CAE'),
    'sky2':    ('#D79BD6', '#C88BC9', '#B579B7', '#9C639E'),
    'sky3':    ('#FBB89C', '#F4A98A', '#E29477', '#C67C61'),
    'sky4':    ('#FFDC9C', '#FCD08A', '#F0BC73', '#D5A25D'),
    # the two of them keep ramps of their own, so their shading never has
    # to borrow a step from the furniture
    'hair':    ('#D9BC98', '#B08C6A', '#8A6B50', '#5E4937'),
    'skin':    ('#FFE8D8', '#FBD0B8', '#E8AF95', '#BE8670'),
    'sweater': ('#FFF8EC', '#F6EADB', '#E2D2BC', '#B99F85'),
    'denim':   ('#C8C2E8', '#ABA3D6', '#8E86BC', '#6D669C'),
    'cat':     ('#FFFBF4', '#F6EDE0', '#E2D3C0', '#B9A590'),
    'taupe':   ('#E8DACD', '#D3BCA9', '#B69C86', '#93796A'),
    'eye':     ('#8FCB8B', '#6BAE72', '#4E8E5E', '#3C6E4A'),
    # The warm accent. Everything else in here is a cool lavender or a
    # neutral, so a handful of peach in six or seven small places is what
    # stops the room reading as one colour at one brightness.
    'peach':   ('#FFD9C2', '#F9BC9B', '#E49877', '#BB7354'),
}

# Roles that borrow another role's ramp. Each of these sat within a step or
# two of the one it now shares, which is palette spent on nothing.
ALIAS = {
    'trim': 'cream', 'glow': 'butter', 'sun': 'butter',
    'nose': 'pink', 'shoe': 'lilac', 'ink': 'plum',
}


def snap(hexv, step=6):
    """Round a colour onto a coarse grid. Soft light is applied in layers -
    a beam, then a contact shadow, then a lamp's warmth - and each layer
    would otherwise mint a colour of its own. Snapping lets those layers
    land on each other instead, which keeps the palette small without any
    visible banding at this step size."""
    return '#%02X%02X%02X' % tuple(
        min(255, int(round(int(hexv[k:k + 2], 16) / float(step))) * step)
        for k in (1, 3, 5))


NEAR = 9                             # how close is close enough to reuse
_DERIVED = {}


def derived(hexv):
    """Name a colour made by blending. Colours that snap to the same value
    share one name, and one already in the palette is reused as it is."""
    hexv = snap(hexv)
    if hexv not in _DERIVED:
        want = [int(hexv[k:k + 2], 16) for k in (1, 3, 5)]
        near, best = None, NEAR ** 2 * 3
        for name, v in PALETTE.items():          # a colour close enough to
            d = sum((int(v[k:k + 2], 16) - c) ** 2  # one already in the
                    for k, c in zip((1, 3, 5), want))   # palette reuses it
            if d <= best:
                near, best = name, d
        _DERIVED[hexv] = near or register('lit%s' % hexv[1:], hexv)
    return _DERIVED[hexv]


def mix(a, b, t):
    """Blend two hex colours, t of the way from a to b."""
    pa = [int(a[k:k + 2], 16) for k in (1, 3, 5)]
    pb = [int(b[k:k + 2], 16) for k in (1, 3, 5)]
    return '#%02X%02X%02X' % tuple(
        int(round(x + (y - x) * t)) for x, y in zip(pa, pb))


DEEP = '#4E3F66'                     # the guide's deep plum: the darkest
WARM = '#FFE4A0'                     # and the warm cast of sunlight


class Pal(object):
    """The palette. `p('mint', 1)` names the base mint.

    Two derived steps are registered alongside each ramp:
      4  the outline a step darker - the two of them use it, so they read
         against a room of pale furniture instead of sinking into it
      5  the same colour under window light, shifted warm
    """

    def __init__(self, key, ramps):
        self.key = key
        self.out_of = {}
        self.out_dark = {}
        self.sunlit = {}
        for role, ramp in ramps.items():
            for i, hexv in enumerate(ramp):
                register('%s.%s.%d' % (key, role, i), hexv)
            deep = register('%s.%s.4' % (key, role), mix(ramp[3], DEEP, 0.5))
            for i in range(4):                      # what outlines what
                name = '%s.%s.%d' % (key, role, i)
                self.out_of[name] = '%s.%s.3' % (key, role)
                self.out_dark[name] = deep
                self.sunlit[name] = derived(mix(ramp[i], WARM, 0.42))

    def __call__(self, role, step=1):
        return '%s.%s.%d' % (self.key, ALIAS.get(role, role), step)


P = Pal('B', RAMPS)


# ---------------------------------------------------------------- outlining
def outline_by_material(s, pal=None, light=True, dark=False):
    """Wrap every material in a darker shade of itself.

    Selective: where the outline sits on the top edge of a shape - the side
    the light comes from - it is pulled back one step, so the lit edge
    reads softer than the underside.

    `dark` takes the outline one step further down, to the role's step 4.
    The two characters use it: against a room this pale they need a firmer
    edge than the furniture, or they sink into it.
    """
    pal = pal or P
    table = pal.out_dark if dark else pal.out_of
    add = {}
    for y in range(s.h):
        for x in range(s.w):
            if s.at(x, y) is not None:
                continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                o = table.get(s.at(x + dx, y + dy))
                if o:
                    add[(x, y)] = o
                    break
    for (x, y), c in add.items():
        s.put(x, y, c)
    if not light:
        return s
    for (x, y), c in add.items():                   # soften the lit edge
        if s.at(x, y - 1) is None and s.at(x, y + 1) is not None:
            bits = c.split('.')
            if len(bits) < 3:                       # a blended colour has
                continue                            # no ramp to step back
            if bits[1] != 'plum':                   # the silhouette stays
                s.put(x, y, pal(bits[1], 3 if dark else 2))
    return s


def outline_for(name):
    """Give a blended colour an outline of its own, a darker shade of
    itself, so a colour mixed at run time is wrapped like any other
    material instead of being left with no edge at all.
    Two strengths, like every ramp has: the firm one for `dark`, and a
    gentle one that only leans the colour toward the shadow, for edges
    that should stay the material's own colour rather than turn to line.
    """
    if name not in P.out_dark:
        P.out_dark[name] = derived(mix(PALETTE[name], DEEP, 0.5))
        P.out_of.setdefault(name, derived(mix(PALETTE[name], DEEP, 0.22)))
    return name


def obj(s, fn, *a, **kw):
    """Draw one object alone, wrap it in its own coloured outline, then lay
    it on the room. Drawing it alone is the whole trick: an outline can only
    be the darker shade of an object's own colour if nothing else is there
    to be outlined with it."""
    tmp = Surface(s.w, s.h)
    fn(tmp, *a, **kw)
    outline_by_material(tmp)
    s.blit(tmp, 0, 0)


# ---------------------------------------------------------------- geometry
def diamond(s, x, y, w, c):
    """A filled iso diamond, w wide and w/2 tall. Clean 2:1 edges."""
    h = w // 2
    for i in range(h):
        j = i if i < h // 2 else h - 1 - i
        half = 2 * (j + 1)
        s.rect(x + w // 2 - half, y + i, half * 2, 1, c)


def iso_edge(p0, steps, dx):
    """The pixels along one iso edge: `steps` tiles in direction dx (+1 is
    down-right, -1 is down-left). Two across, one down, every time.

    `steps` may be fractional. A tile is an even number of pixels wide, so
    walking the whole run in one loop puts the drop on the same parity it
    would have had tile by tile, and a bed can be two and a half tiles
    deep instead of two or three.
    """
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
    """A flat slab lying on the grid: a parallelogram `span` tiles along
    the down-right lines and `depth` px back along the down-left ones.

    Filled by row between its own edges, because stepping the down-left
    run two across and one down leaves a two-pixel gap between runs - the
    checkerboard you get from sweeping an iso edge sideways by hand.
    """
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
    """iso_slab's mirror: `span` tiles along the down-LEFT lines and
    `depth` px back along the down-right ones.

    The sofa runs along the left wall, so its back and its arms lie the
    other way round from everything on the right-hand side of the room,
    and a lid swept the wrong way leaves the same two-pixel checkerboard
    that filling by row is here to avoid.
    """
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


def top_face(s, p, a, b, c):
    """The a-by-b tile top of a box, filled by row between its own two
    edges rather than as a grid of tile diamonds, so a box may be a
    fraction of a tile across without leaving a seam down it."""
    rows = {}
    for x0, y0 in iso_edge(p, a, +1):
        for t in range(int(round(b * TW / 2)) + 1):
            x, y = x0 - 2 * t, y0 + t
            lo, hi = rows.get(y, (x, x))
            rows[y] = (min(lo, x), max(hi, x))
    for y, (lo, hi) in rows.items():
        s.rect(lo, y, hi - lo + 1, 1, c)


def iso_box(s, i, j, a, b, h, role, lid=None, up=0):
    """A cuboid standing on floor tile (i, j), a by b tiles, h tall, its
    base `up` pixels above the floor. Top diamond, then the two side
    faces - lightest on top, mid on the lit side, shadow on the other.

    Everything is measured off the top, because that is the surface other
    things sit on: `grid(i, j, up + h)` is the centre of its lid.

    Which side is lit is set by the room, not by the box: the left wall
    is the lighter of the two and the light on the cat comes from the
    same side, so the face turned down-right - the one on the viewer's
    left - takes the mid step, and the face turned down-left takes the
    darkest. This was the wrong way round, and every box in the room was
    quietly lit from the opposite side to the walls behind it.
    """
    px = OX + (i - j) * TW
    top = OY + (i + j) * TH - up - h
    face(s, iso_edge((px + a * TW, top + a * TH), b, -1), h, P(role, 2))
    face(s, iso_edge((px - b * TW, top + b * TH), a, +1), h, P(role, 1))
    top_face(s, (px, top), a, b, P(lid or role, 0))


# ---------------------------------------------------------------- the room
FLOOR_N = 12                         # the floor is twelve tiles square
WALL_H = 116                         # twice the bookshelf, so the room
WAINSCOT = 38                        # reads tall and the furniture low
SLAB_H = 9
CANVAS_W, CANVAS_H = 400, 344
OX, OY = 200, 132                    # the back corner, on the floor


def grid(i, j, up=0):
    """The centre of floor tile (i, j), `up` pixels above the floor.
    i runs along the right wall, j along the left wall."""
    return (OX + (i - j) * TW, OY + (i + j) * TH + TH - up)


def wall(i, side, up):
    """A point on a back wall: i tiles along it, `up` px above the floor.
    side is +1 for the right wall, -1 for the left. i may be fractional,
    so a curtain can start half a tile before its window."""
    return (OX + int(side * i * TW), OY + int(i * TH) - up)


def shell(s):
    # Boards, not tiles: the shade alternates with i only, so each run of
    # tiles reads as one long plank laid down the room.
    for i in range(FLOOR_N):
        for j in range(FLOOR_N):
            diamond(s, OX + (i - j) * TW - TW, OY + (i + j) * TH,
                    TW * 2, P('floor', i % 2))
    for i in range(FLOOR_N + 1):                    # the seams between them
        for x, y in iso_edge((OX + i * TW, OY + i * TH), FLOOR_N, -1):
            s.put(x, y, P('floor', 2))
    for i in range(FLOOR_N):                        # and a few board ends
        for j in range(0, FLOOR_N, 4):
            if (i + j) % 8 == 0:
                continue
            for x, y in iso_edge((OX + (i - j) * TW, OY + (i + j) * TH),
                                 1, +1):
                s.put(x, y, P('floor', 2))
    # Sparse grain, one step only. Two steps down reads as a dotted line
    # ruled across the boards rather than as wood.
    for n in range(22):
        tx = OX - FLOOR_N * TW + 14 + n * 19
        ty = OY + 24 + (n * 17) % (FLOOR_N * TH)
        for k in range(4):
            x, y = tx + k * 2, ty + k
            if s.at(x, y) == P('floor', 0):
                s.put(x, y, P('floor', 1))

    for d, step in ((+1, 1), (-1, 2)):              # the slab's front faces
        edge = iso_edge((OX + d * FLOOR_N * TW, OY + FLOOR_N * TH),
                        FLOOR_N, -d)
        face(s, edge, SLAB_H, P('slab', step))
        for x, y in edge:
            s.put(x, y + SLAB_H, P('plum', 2))

    for role, d in (('wall_r', +1), ('wall_l', -1)):
        edge = iso_edge((OX, OY), FLOOR_N, d)
        for n, (x, y) in enumerate(edge):
            s.rect(x, y - WALL_H, 1, WALL_H, P(role, 1))     # the field
            s.rect(x, y - WAINSCOT, 1, WAINSCOT, P(role, 0))  # panelling
            if n % 18 == 0:                         # battens between panels
                s.rect(x, y - WAINSCOT + 3, 1, WAINSCOT - 7, P(role, 2))
            s.rect(x, y - WAINSCOT - 2, 1, 3, P('trim', 0))   # the cap rail
            s.put(x, y - WAINSCOT + 1, P(role, 2))
            s.rect(x, y - 4, 1, 4, P(role, 2))      # baseboard
            s.put(x, y - 5, P('trim', 0))
            s.rect(x, y - WALL_H, 1, 3, P('trim', 1))
            s.put(x, y - WALL_H + 3, P('trim', 2))
            s.rect(x, y - WALL_H - 3, 1, 3, P('trim', 0))
            s.put(x, y - WALL_H - 3, P('plum', 2))
    s.rect(OX, OY - WALL_H, 1, WALL_H, P('wall_l', 2))   # the inner corner


def outer_line(s):
    """The deep-plum silhouette around the whole diorama, used sparingly."""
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


def tiles(p, a, b, fn):
    """Walk the pixels of an a-by-b patch of floor diamonds from p.

    Whole tiles only: the callers are the floor rug and the contact
    shadows, and a shadow half a tile out either way is not something
    you can see under the thing casting it.
    """
    for i in range(int(round(a))):
        for j in range(int(round(b))):
            tx, ty = p[0] + (i - j) * TW, p[1] + (i + j) * TH
            for row in range(TH * 2):
                k = row if row < TH else TH * 2 - 1 - row
                half = 2 * (k + 1)
                for x in range(tx - half, tx + half):
                    fn(x, ty + row, i, j)


_SHADE = {}
_SHADOWED = set()                    # pixels a contact shadow already fell
                                     # on, so two of them never compound


def shade(c, strength):
    """The colour c, pushed that far toward the deep plum. Like `tint`,
    registered once and cached."""
    key = (c, strength)
    if key not in _SHADE:
        _SHADE[key] = derived(mix(PALETTE[c], DEEP, strength))
    return _SHADE[key]


def contact(s, i, j, a, b, strength=0.17):
    """A soft shadow on the floor, solid: no dither, so a piece of
    furniture never trails a hatched patch across the boards. It darkens
    what is under it rather than painting one grey over it, so the planks
    and the rug's pattern keep showing through."""
    p = (OX + (i - j) * TW, OY + (i + j) * TH)
    cells = set()
    tiles(p, a, b, lambda x, y, _i, _j: cells.add((x, y)))
    for x, y in cells:
        c = s.at(x, y)
        if c is not None and (x, y) not in _SHADOWED:
            _SHADOWED.add((x, y))
            s.put(x, y, shade(c, strength))


def foot_shadow(s, i, j, rx, ry, strength=0.2):
    """The small pool a standing figure casts - an ellipse under the feet,
    not the whole floor tile, which on the rug reads as a grey patch."""
    cx, cy = grid(i, j)
    for y in range(cy - ry - 1, cy + ry + 2):
        for x in range(cx - rx, cx + rx + 1):
            d = ((x - cx) / float(rx)) ** 2 + ((y - cy) / float(ry)) ** 2
            c = s.at(x, y)
            if d <= 1 and c is not None and (x, y) not in _SHADOWED:
                _SHADOWED.add((x, y))
                s.put(x, y, shade(c, strength))


def LIT_ROLES(c):
    """True for the surfaces a floor beam falls on."""
    return c.startswith('B.floor.') or c.startswith('B.pink.')


def beam(s, i0, span, side, reach=4):
    """Window light falling across the floor as a solid iso parallelogram.

    It tints what is already there rather than painting one flat colour
    over it, so the boards keep showing through and the light reads as
    semi-transparent without a single dithered pixel. The band nearest the
    window is the warm tint; past that it steps back to the plain floor
    highlight, which is the whole of the falloff.
    """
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
                    # Only the floor and the rug take the beam. Light
                    # spilling up the side of every chair leg it crosses
                    # buys nothing and costs a tint per material.
                    lit = P.sunlit.get(c) if LIT_ROLES(c) else None
                    if lit:
                        s.put(x, y, lit)
                elif c == P('floor', 1):
                    s.put(x, y, P('floor', 0))
            tiles(p, 1, 1, paint)


_TINT = {}


def tint(c, strength):
    """The colour c, pushed that far toward warm lamplight. Registered on
    first use and cached, so a glow adds a handful of colours rather than
    one per pixel."""
    key = (c, strength)
    if key not in _TINT:
        _TINT[key] = derived(mix(PALETTE[c], WARM, strength))
    return _TINT[key]


def glow(s, cx, cy, bands):
    """A light pool in solid concentric bands - never a flat disc, never
    dithered. Each pixel is warmed once, by the strongest band that reaches
    it, so the rings stay distinct and nothing is tinted twice. The warmth
    is blended into what is already underneath, so the wall's panelling and
    the floor's boards still show through. Bands are (radius, strength)."""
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


def rug(s, i, j, a, b):
    """A big soft rug: a thick darker border, a diamond pattern inside."""
    p = (OX + (i - j) * TW, OY + (i + j) * TH)
    cells = set()
    tiles(p, a, b, lambda x, y, ii, jj: cells.add((x, y)))
    for x, y in cells:
        if s.at(x, y) is None:
            continue
        # A thin border: one step along the iso stair is 2 px across and
        # 1 px down, so testing exactly that far keeps the band an even
        # thickness instead of fraying out along the diagonals.
        edge = any((x + dx, y + dy) not in cells
                   for dx, dy in ((2, 0), (-2, 0), (0, 1), (0, -1)))
        s.put(x, y, P('lilac', 2) if edge else P('greige', 2))
    motif = Surface(s.w, s.h)                       # a simple iso motif,
    for ii in range(a):                             # one diamond per tile
        for jj in range(b):
            diamond(motif, p[0] + (ii - jj) * TW - 6,
                    p[1] + (ii + jj) * TH + 5, 12, P('greige', 0))
    for x, y in cells:                              # only on the field,
        if motif.at(x, y) and s.at(x, y) == P('greige', 2):  # not the border
            s.put(x, y, P('lilac', 0))
    bottom = {}                                     # a sparse fringe, only
    for x, y in cells:                              # along the two front
        bottom[x] = max(y, bottom.get(x, y))        # edges of the rug
    for x, y in bottom.items():
        if x % 6 or s.at(x, y + 1) is None:
            continue
        s.rect(x, y + 1, 1, 2, P('greige', 2))


# ---------------------------------------------------------- things on walls
def fairy_lights(s, side):
    """A string draped in gentle scallops, with 2 px bulbs and a 1 px halo."""
    edge = iso_edge((OX, OY - WALL_H + 7), FLOOR_N, side)
    bulbs = ('butter', 'cream', 'lilac', 'peri')
    for n, (x, y) in enumerate(edge):
        sag = int(6 * math.sin(math.pi * (n % 22) / 22.0))
        s.put(x, y + sag, P('cream', 3))
        if n % 22 == 11:
            c = bulbs[(n // 22) % 4]
            for dx, dy in ((0, 1), (1, 1), (0, 2), (1, 2)):
                s.put(x + dx, y + sag + dy, P(c, 0))
            for dx, dy in ((-1, 1), (2, 1), (-1, 2), (2, 2),
                           (0, 3), (1, 3), (0, 0), (1, 0)):
                s.put(x + dx, y + sag + dy, P(c, 1))


def window(s, p, side, span, h=45):
    """A window: a posterized sunset in four flat bands, a soft sun and
    rounded clouds, in a chunky cream frame.

    `h` is the glass; the head sits in the 3 px above it, so a window of
    h = 45 fills exactly the 48 px its curtains hang over.
    """
    edge = iso_edge(p, span, side)
    bands = [h // 4, h // 4, h // 4, h - 3 * (h // 4)]
    off = 0
    for role, hh in zip(('sky1', 'sky2', 'sky3', 'sky4'), bands):
        for x, y in edge:
            s.rect(x, y - h + off, 1, hh, P(role, 1))
        off += hh
    cx, cy = edge[len(edge) // 2]
    gt = cy - h                                     # the top of the glass
    for r, step in ((9, 1), (6, 0)):                # a big soft sun
        for dy in range(-r, r + 1):
            for dx in range(-r - 2, r + 3):
                if dx * dx + (dy * 2) ** 2 <= r * r + 6:
                    s.put(cx + dx, gt + h - 16 + dy, P('sun', step))
    for ox, oy, r in ((-18, 11, 4), (-13, 10, 5), (15, 15, 4), (20, 13, 3)):
        for dy in range(-r, r + 1):                 # rounded clouds
            for dx in range(-r - 2, r + 3):
                if dx * dx + (dy * 3) ** 2 <= r * r + 4:
                    s.put(cx + ox + dx, gt + oy + dy, P('trim', 0))
    for x, y in edge:                               # the sill and the head
        s.rect(x, y, 1, 3, P('cream', 1))
        s.put(x, y + 3, P('cream', 2))
        s.rect(x, y - h - 3, 1, 3, P('cream', 0))
    for k in (0, len(edge) // 2, len(edge) - 1):    # jambs and centre bar
        x, y = edge[k]
        s.rect(x - (1 if k else 0), y - h, 2, h, P('cream', 1))
    for x, y in edge:                               # one glazing bar across
        s.rect(x, y - h * 2 // 3, 1, 2, P('cream', 1))


def curtain_rod(s, p, side, npx):
    """The rod the curtains hang from: a thin bar on the wall above the
    window, with a small knob at each end."""
    edge = iso_edge(p, npx // TW + 1, side)[:npx]
    for x, y in edge:
        s.rect(x, y, 1, 2, P('taupe', 2))
        s.put(x, y, P('taupe', 1))
    for x, y in (edge[0], edge[-1]):                # the finials
        s.rect(x - 1, y - 2, 3, 6, P('taupe', 1))
        s.rect(x - 1, y - 2, 3, 2, P('taupe', 0))


def curtain(s, p, side, npx, h):
    """Folds as alternating two-tone stripes, gathered at the bottom."""
    edge = iso_edge(p, 2, side)[:npx]
    for n, (x, y) in enumerate(edge):
        s.rect(x, y - h, 1, h, P('lilac', 1 if (n // 3) % 2 else 0))
        s.put(x, y - h, P('lilac', 0))
        if (n // 3) % 2:
            s.put(x, y, P('lilac', 2))
    for n, (x, y) in enumerate(edge[-6:]):          # the gather
        s.rect(x, y, 1, 2 + n // 2, P('lilac', 2))


def corkboard(s, p, side, span):
    """A board in the room's one brown, with lavender notes and a couple
    of photos pinned on it."""
    edge = iso_edge(p, span, side)
    h = 30
    for n, (x, y) in enumerate(edge):
        s.rect(x, y - h, 1, h, P('wood', 1))
        s.rect(x, y - h - 1, 1, 3, P('wood', 0))    # the frame, standing
        s.rect(x, y - 2, 1, 2, P('wood', 3))        # a pixel off the wall
        if n < 2 or n > len(edge) - 3:
            s.rect(x, y - h, 1, h, P('wood', 2))

    def pin(ox, oy, w, hh, role, photo=False):
        if ox + w >= len(edge):
            return
        for k in range(w):
            x, y = edge[ox + k]
            s.rect(x, y - h + oy, 1, hh, P(role, 1))
            s.put(x, y - h + oy, P(role, 0))
            if photo:                               # a white border and a
                s.put(x, y - h + oy + hh - 1, P('cream', 0))
                if 0 < k < w - 1:
                    s.rect(x, y - h + oy + 2, 1, hh - 4, P(role, 2))
        x, y = edge[ox + w // 2]
        s.put(x, y - h + oy - 1, P('wood', 2))      # the pin

    pin(4, 4, 7, 8, 'lilac')
    pin(4, 15, 6, 7, 'cream')
    pin(13, 3, 8, 9, 'peri', photo=True)
    pin(14, 16, 7, 6, 'lilac')
    pin(24, 5, 8, 9, 'oat', photo=True)
    pin(25, 17, 6, 6, 'peri')


def picture(s, p, side, span, kind='sunset'):
    """A framed picture. Every frame in the room shows a different thing,
    so the walls do not read as the same print four times over."""
    edge = iso_edge(p, span, side)
    h = 22
    for x, y in edge:
        s.rect(x, y - h, 1, h, P('cream', 1))
        s.rect(x, y - h - 1, 1, 2, P('cream', 0))   # the frame's own
        s.rect(x, y - 2, 1, 2, P('cream', 3))       # thickness, lit on top
                                                     # and dark underneath
    inner = edge[3:-3]
    w = len(inner)

    def px(n, row, c, run=1):
        """One pixel of the picture, n across and row down from the top."""
        if 0 <= n < w:
            x, y = inner[n]
            s.rect(x, y - h + 3 + row, 1, run, c)

    for n in range(w):                              # the mount
        px(n, 0, P('cream', 0), h - 6)

    if kind == 'sunset':                            # a warm dusk over hills
        for n in range(w):
            for row, role, step in ((0, 'lilac', 1), (3, 'peach', 1),
                                    (6, 'butter', 0)):
                px(n, row, P(role, step), 3)
            hill = 4 + int(2 * math.sin(n / 3.5))
            px(n, h - 6 - hill, P('peri', 2), hill)
            px(n, h - 6 - hill, P('peri', 1))
        for n in range(w // 2 - 2, w // 2 + 2):     # the low sun
            px(n, 4, P('butter', 0), 3)
    elif kind == 'flower':                          # one bloom on a stem
        cx = w // 2
        px(cx, 8, P('green', 2), 7)
        px(cx - 2, 10, P('green', 1), 2)
        px(cx + 2, 11, P('green', 1), 2)
        for n, row, run in ((cx - 2, 3, 4), (cx - 1, 2, 6), (cx, 1, 8),
                            (cx + 1, 2, 6), (cx + 2, 3, 4)):
            px(n, row, P('pink', 1), run)
        px(cx - 1, 4, P('pink', 0), 2)
        px(cx, 4, P('cream', 0), 2)
    elif kind == 'cat':                             # a tiny cat drawing
        cx = w // 2
        for n, row, run in ((cx - 3, 6, 6), (cx - 2, 4, 8), (cx - 1, 4, 8),
                            (cx, 4, 8), (cx + 1, 4, 8), (cx + 2, 6, 6)):
            px(n, row, P('taupe', 1), run)
        px(cx - 3, 3, P('taupe', 2), 2)             # the two ears
        px(cx + 2, 3, P('taupe', 2), 2)
        px(cx - 2, 6, P('plum', 2))                 # eyes and nose
        px(cx + 1, 6, P('plum', 2))
        px(cx, 8, P('pink', 1))
        px(cx + 3, 9, P('taupe', 2), 3)             # and a tail
    else:                                           # a pixel heart
        cx = w // 2
        for n, row, run in ((cx - 3, 3, 4), (cx - 2, 2, 6), (cx - 1, 3, 6),
                            (cx, 3, 6), (cx + 1, 2, 6), (cx + 2, 3, 4)):
            px(n, row, P('lilac', 1), run)
        px(cx - 2, 3, P('lilac', 0), 2)
        px(cx - 1, 7, P('lilac', 2), 2)
        px(cx, 7, P('lilac', 2), 2)

    for x, y in (edge[0], edge[-1]):
        s.rect(x, y - h, 1, h, P('cream', 2))


# ------------------------------------------------------------- furniture
# Heights are a fraction of Michelle's 47 px, not chosen by eye:
#   desk   16  (her hip)      sofa seat  12      bookshelf 58  (3/4 to her
#   chair  14                 cat bed     6      head)     lamp 48
def desk(s, i, j, a, b):
    """A cream desk top on four legs, the same cream as the bookshelf.

    The legs stand just inside the four corners of the top, found in
    continuous grid coordinates rather than at tile centres: the desk is
    one tile deep, so picking legs by tile would put the front pair in
    the same place as the back pair and leave the desk standing on two.
    The legs go down before the top, so none of them pokes through it.
    """
    for di, dj in ((0.25, 0.25), (a - 0.25, 0.25),
                   (0.25, b - 0.25), (a - 0.25, b - 0.25)):
        lx, ly = grid(i + di, j + dj)
        s.rect(lx - 3, ly - 12, 3, 12, P('cream', 1))   # the lit side
        s.rect(lx, ly - 12, 3, 12, P('cream', 3))       # and the shaded
    iso_box(s, i, j, a, b, 4, 'cream', up=12)       # a 4 px slab at 16


def bed(s, i, j, length):
    """A bed along the right wall, made rather than slept in: a brown
    frame and headboard, one smooth periwinkle duvet over the whole of
    it, a cream sheet turned back along the top, two plain pillows at
    the head and a folded lavender throw across the foot.

    Every layer is one flat colour with its top lit and its near side a
    step down - no stripes, no second accent. A bed this small is read
    by its layers, and three of them in three different colours is what
    made it look slept in."""
    p = (OX + (i - j) * TW, OY + (i + j) * TH)
    for n, (x, y) in enumerate(iso_edge(p, length, +1)):     # the headboard
        hh = 36 if 2 < n < length * TW - 2 else 31
        s.rect(x, y - hh, 1, hh, P('wood', 1))
        s.put(x, y - hh, P('wood', 0))
        s.put(x, y - 12, P('wood', 2))              # a rail across it
    DEEP_ = 2.5                                     # tiles toward the rug
    iso_box(s, i, j, length, DEEP_, 9, 'wood')      # the frame
    iso_box(s, i, j, length, DEEP_, 6, 'peri', lid='peri', up=9)  # the duvet
    # The mattress showing under it, and the duvet's edge rounded off a
    # pixel at each corner so it drapes rather than ends in a hard box.
    for n, (x, y) in enumerate(iso_edge(
            (OX + int((i - j - DEEP_) * TW),
             OY + int((i + j + DEEP_) * TH) - 9), length, +1)):
        s.rect(x, y, 1, 2, P('cream', 1))
        if n < 2 or n > length * TW - 3:
            s.rect(x, y - 6, 1, 6, P('peri', 2))
    sx = OX + int((i - j - 0.52) * TW)              # the sheet, turned back
    sy = OY + int((i + j + 0.52) * TH) - 15         # across the top of it
    iso_slab(s, (sx, sy), length, 4, P('cream', 0), P('cream', 2), h=2)
    for k in range(2):                              # two plain pillows,
        px, py = grid(i + 0.15 + k * 1.35, j, 19)   # lying flat on the grid
        iso_slab(s, (px, py - 5), 1, 7, P('cream', 0), P('cream', 2), h=3)
    # The folded throw, lying across the foot. It is set a tile and a
    # sixth back along the near side rather than nearly two: six steps of
    # the down-left stair is another three eighths of a tile, and at 1.78
    # that put its far edge past the frame, hanging over the foot in air.
    tx = OX + int((i - j - 1.15) * TW)
    ty = OY + int((i + j + 1.15) * TH) - 18
    iso_slab(s, (tx, ty), length - 1, 6, P('lilac', 1), P('lilac', 2), h=3)


def bedside(s, i, j):
    """A small bedside table with a drawer, beside the bed."""
    cx, cy = grid(i, j)
    for dx, dy in ((-10, 0), (10, 0), (0, -5), (0, 5)):
        s.rect(cx + dx - 1, cy + dy - 5, 2, 5, P('cream', 1))   # lit side
        s.rect(cx + dx + 1, cy + dy - 5, 1, 5, P('cream', 3))   # and shade
    iso_box(s, i, j, 1, 1, 9, 'cream', up=5)
    for n, (x, y) in enumerate(iso_edge(           # the drawer front, set
            (grid(i, j)[0] - TW, grid(i, j)[1] + TH - 14), 1, +1)):
        if 3 < n < 2 * TW - 3:                     # back into the carcass
            s.rect(x, y, 1, 6, P('cream', 2))
            s.rect(x, y - 1, 1, 1, P('cream', 3))  # the shadow above it
            s.rect(x, y + 5, 1, 1, P('cream', 0))  # the lip below it
    s.rect(cx - 1, cy - 11, 3, 2, P('taupe', 1))    # the knob


CHAIR = (9, 5, 15, 2, 0.74)             # leg, seat, back, thickness, span


def chair(s, i, j, part='all'):
    """A wooden chair turned to the desk, so its back is the side it
    shows the room.

    It draws in two parts because it is tucked under the desk and the
    desk passes through it: the legs and the seat belong behind the
    desktop, and the back - which stands on the seat's near edge, more
    than a tile closer to us than the desk's front - belongs in front of
    it. Drawn as one piece in either slot it is wrong in half of itself,
    and drawn wholly behind the desk the back vanished altogether: the
    desk's front edge sits about eight pixels higher on the screen than
    the top of the back does.

    Within each part the order is the order the chair stands up, so
    nothing pokes through what is above it. The back hangs below an edge
    that runs down-right, so the face it turns to us points down-left and
    takes the darkest step, and the end it shows at the near corner
    points down-right and takes the mid one.
    """
    LEG, SEAT_H, BACK, THICK, SPAN = CHAIR
    if part != 'back':
        # grid() gives the tile's centre, so the four corners it stands
        # on are a half tile out from there, and each leg reaches the
        # floor at its own corner's height, not at the centre's.
        cx, cy = grid(i, j)
        for dx, dy in ((0, -6), (-13, 0), (13, 0), (0, 6)):
            s.rect(cx + dx - 2, cy + dy - LEG, 2, LEG, P('wood', 1))
            s.rect(cx + dx, cy + dy - LEG, 1, LEG, P('wood', 3))
        iso_box(s, i, j, 1, 1, SEAT_H, 'wood', up=LEG)
    if part == 'under':
        return
    # The back stands on the seat's near edge, the side away from the
    # desk, and is set in from both ends of it, so the seat shows at the
    # corners either side instead of the chair reading as one slab.
    off = (1 - SPAN) / 2
    bx = OX + int((i + off - j - 1 + off) * TW)
    by = OY + int((i + off + j + 1 - off) * TH) - LEG - SEAT_H
    iso_slab(s, (bx + 2 * THICK, by - THICK - BACK), SPAN, THICK,
             P('wood', 0), P('wood', 2), h=BACK)
    for t in range(THICK + 1):                  # the end it turns to us
        s.rect(bx + int(SPAN * TW) - 2 * t,
               by + int(SPAN * TH) + t - BACK, 2, BACK, P('wood', 1))
    for n, (x, y) in enumerate(iso_edge((bx, by), SPAN, +1)):
        if 2 < n < int(SPAN * TW * 2) - 2:
            s.put(x, y - BACK + 4, P('wood', 3))    # a rail across it


SEAT = 12


def sofa(s, i, j, length):
    """An oat sofa along the left wall: a seat two tiles deep, a back
    rising off its wall side, an arm at each end, and puffy cushions.

    Every piece is a box of its own rather than a lid with a face hung
    under it. Built out of lids the back and the two arms made one
    unbroken rim of the same colour round the seat, and the thing read
    as a tub; as boxes each gets its own top, its own lit side and its
    own dark one, and the outline pass closes a line round each of them,
    so the arms sit on the seat instead of growing out of it.
    """
    BACK, ARM, THICK, ARM_D = 24, 9, 0.42, 0.44
    iso_box(s, i, j, 2, length, SEAT, 'oat')              # the seat base
    # The shadow the back throws across the seat, laid down before the
    # back so the strip of it that is really inside the cushion is cove-
    # red by the back itself.
    p = (OX + (i - j) * TW, OY + (i + j) * TH)
    iso_slab_l(s, (p[0] + 2 * 10, p[1] + 10 - SEAT), length, 3,
               P('oat', 2))
    iso_box(s, i, j, THICK, length, BACK, 'oat', up=SEAT)   # the backrest
    # The cushions, leaning back against it: each sunk two pixels into
    # the seat, each a little wider than its share of the sofa so it
    # laps the one in front, and each tipped back by giving it a lid a
    # touch deeper than its base. Drawn far end first, so the laps fall
    # the right way without any depth sorting inside the sofa.
    roles = ('lilac', 'butter', 'peri')[:int(length)]
    room_ = length - 2 * ARM_D - 0.16                # the run between arms
    ci = i + THICK + 0.04
    for k, role in enumerate(roles):
        cj = j + ARM_D + 0.08 + k * room_ / len(roles)
        iso_box(s, ci, cj, 1.02, room_ / len(roles) + 0.12, 15, role,
                up=SEAT - 2)
        bx = OX + int((ci - cj) * TW)
        by = OY + int((ci + cj) * TH) - SEAT - 13
        iso_slab(s, (bx - 4, by - 2), 1.02, 2, P(role, 0))   # the tip back
    # The arms, one at each end, standing on the seat like the back does.
    for cj in (j, j + length - ARM_D):
        iso_box(s, i, cj, 2, ARM_D, ARM, 'oat', up=SEAT)
    # The blanket, folded in three over the near arm: a pad along the top
    # of it and a short fall down the face it turns to the room. It is
    # laid from the arm's far edge, because a slab sweeps toward us and
    # one started at the near edge hangs off the front into the air.
    ax = OX + int((i + 0.45 - j - length + ARM_D) * TW)
    ay = OY + int((i + 0.45 + j + length - ARM_D) * TH) - SEAT - ARM - 3
    iso_slab(s, (ax, ay), 1.05, int(ARM_D * TW), P('peach', 0),
             P('peach', 2), h=7)
    for n, (x, y) in enumerate(iso_edge((ax, ay), 1.05, +1)):
        if n % 11 == 5:                             # the folds across it
            for t in range(int(ARM_D * TW) + 1):
                s.put(x - 2 * t, y + t, P('peach', 1))


def bookshelf(s, i, j, length):
    """Cream carcass against the left wall, its open front facing down-right,
    with four shelves of pastel books."""
    p = (OX + (i - j) * TW, OY + (i + j) * TH)
    H = 58
    iso_box(s, i, j, 1, length, H, 'cream')
    front = iso_edge((p[0] + TW, p[1] + TH), length, -1)
    spines = ('lilac', 'peach', 'peri', 'butter', 'green', 'oat')
    for lvl in range(4):
        base = -8 - lvl * 13
        for n, (x, y) in enumerate(front):          # the recess: the back
            if 2 < n < len(front) - 3:               # panel a full step
                s.rect(x, y + base - 11, 1, 11, P('cream', 3))   # deeper
                s.rect(x, y + base - 11, 1, 2, P('cream', 2))    # than the
                                                                 # carcass,
        for n, (x, y) in enumerate(front):           # and the shelf above
            if 1 < n < len(front) - 2:               # throwing a shadow
                s.rect(x, y + base - 13, 1, 2, P('cream', 3))
        n = 4
        k = lvl * 3
        while n < len(front) - 6:
            w = 2 + (k * 7) % 3
            hh = 7 + (k * 5) % 4
            role = spines[k % len(spines)]
            if (k * 11) % 7 == 0:                   # a gap, for the clutter
                n += 4
                k += 1
                continue
            for t in range(w):
                x, y = front[n + t]
                s.rect(x, y + base - hh, 1, hh, P(role, 1))
                s.put(x, y + base - hh, P(role, 0))
            n += w + 1
            k += 1
        for n, (x, y) in enumerate(front):          # the shelf board
            if 1 < n < len(front) - 2:
                s.rect(x, y + base, 1, 2, P('cream', 0))


def collectibles(s, i, j, lvl):
    """Small vinyl figures on a shelf - each a rounded body, two dot eyes
    and a little smile. My own characters, not anybody else's."""
    p = (OX + (i - j) * TW, OY + (i + j) * TH)
    front = iso_edge((p[0] + TW, p[1] + TH), 1, -1)
    base = -8 - lvl * 13
    for n, role in ((5, 'peri'), (12, 'lilac'), (19, 'cream')):
        if n + 5 >= len(front):
            break
        for t in range(5):
            x, y = front[n + t]
            hh = 9 if 0 < t < 4 else 7
            s.rect(x, y + base - hh, 1, hh, P(role, 1))
            s.put(x, y + base - hh, P(role, 0))
        for t, dy in ((1, -6), (3, -6)):            # two dot eyes
            x, y = front[n + t]
            s.put(x, y + base + dy, P('plum', 2))
        x, y = front[n + 2]
        s.put(x, y + base - 4, P('plum', 2))        # and a little smile


def floor_lamp(s, i, j):
    """A slim lamp with a round butter shade and a warm pool of light."""
    cx, cy = grid(i, j)
    s.rect(cx - 5, cy - 3, 10, 3, P('cream', 3))    # the base, its lid
    s.rect(cx - 4, cy - 5, 8, 2, P('cream', 0))     # light and its side
    s.rect(cx - 5, cy - 4, 10, 1, P('cream', 1))    # a clear step below
    s.rect(cx - 1, cy - 44, 2, 41, P('cream', 1))
    s.put(cx + 1, cy - 40, P('cream', 2))
    for dy in range(-9, 4):                         # the round shade
        w = int(math.sqrt(max(0, 81 - dy * dy)))
        s.rect(cx - w, cy - 48 + dy, w * 2, 1,
               P('butter', 0 if dy < -2 else 1))
        s.rect(cx - w, cy - 48 + dy, w - w // 2, 1,
               P('butter', 1 if dy < -2 else 2))    # the shade's far side
    s.rect(cx - 7, cy - 45, 14, 1, P('butter', 2))


def cat_bed(s, i, j):
    """A round rose-pink bed with a raised back and a cream cushion."""
    p = (OX + (i - j) * TW, OY + (i + j) * TH)
    iso_box(s, i, j, 1, 1, 4, 'pink')
    for n, (x, y) in enumerate(iso_edge(p, 1, +1)):
        if 4 < n < 28:
            s.rect(x, y - 12, 1, 8, P('pink', 1))   # the raised back
            s.put(x, y - 12, P('pink', 0))
            s.put(x, y - 11, P('pink', 3))          # its rim, inside
    diamond(s, p[0] - 10, p[1] - 2, 20, P('pink', 3))     # the hollow,
    diamond(s, p[0] - 10, p[1] - 1, 20, P('cream', 0))    # then the cushion
    diamond(s, p[0] - 7, p[1] + 1, 14, P('cream', 2))


def bowl(s, i, j):
    """The cat's bowl: chunky enough to read beside her bed, with a rim
    that catches the light and kibble heaped in it."""
    cx, cy = grid(i, j)
    s.rect(cx - 8, cy - 7, 16, 7, P('lilac', 1))    # the body
    s.rect(cx, cy - 6, 7, 5, P('lilac', 0))         # its lit half
    s.rect(cx - 9, cy - 9, 18, 3, P('lilac', 0))    # the rim, seen round
    s.rect(cx - 8, cy - 8, 16, 1, P('lilac', 2))    # the hollow inside
    s.rect(cx - 8, cy - 1, 16, 1, P('lilac', 2))
    for dx, dy, w in ((-5, -9, 4), (-1, -10, 5), (3, -9, 4)):
        s.rect(cx + dx, cy + dy, w, 2, P('wood', 1))
        s.rect(cx + dx, cy + dy, w - 1, 1, P('wood', 0))


def yarn(s, i, j):
    """A ball of pink yarn with a loose end trailing off it."""
    cx, cy = grid(i, j)
    for dy in range(-7, 1):
        w = int(math.sqrt(max(0, 16 - (dy + 3.5) ** 2)) * 1.4) + 2
        s.rect(cx - w, cy + dy, w * 2, 1, P('pink', 1))
    for k in range(5):                              # wound strands
        s.put(cx - 4 + k * 2, cy - 6 + k, P('pink', 0))
        s.put(cx - 2 + k * 2, cy - 2 - k, P('pink', 2))
    for k in range(6):                              # the loose end
        s.put(cx + 5 + k, cy - 1 + (k % 2), P('pink', 2))


def pot_plant(s, i, j, big=True, up=0, bloom=False):
    """A chunky pot with leaves fanning out in two greens. `up` lifts it
    onto a surface - the top of the bookshelf, say; `bloom` puts a few
    small flower heads on the taller stems."""
    cx, cy = grid(i, j, up)
    w, ph = (7, 12) if big else (4, 6)
    s.rect(cx - w, cy - ph, w * 2, ph, P('lilac', 1))     # the lit side
    s.rect(cx - w, cy - ph, w, ph, P('lilac', 2))         # and the shaded
    s.rect(cx - w - 1, cy - ph - 2, w * 2 + 2, 3, P('lilac', 0))   # the rim
    s.rect(cx - w + 1, cy - ph - 1, w * 2 - 2, 1, P('lilac', 3))   # inside
    s.rect(cx - w, cy - 2, w * 2, 2, P('lilac', 3))
    scale = 1.0 if big else 0.45
    for dx, lean, hgt in ((-7, -2, 10), (-4, -1, 15), (-1, 0, 19),
                          (3, 1, 16), (6, 1, 11), (8, 2, 7)):
        dx, hgt = int(dx * scale), max(4, int(hgt * scale))
        for k in range(hgt):
            ww = 2 if 2 < k < hgt - 2 else 1
            s.rect(cx + dx + int(lean * k * 0.25), cy - ph - 2 - k, ww, 1,
                   P('green', 0 if dx >= 0 else 1))
        tx, ty = cx + dx + int(lean * hgt * 0.25), cy - ph - 2 - hgt
        s.put(tx, ty, P('green', 2))
        if bloom and hgt > 12:                      # a flower on the tall
            role = 'peach' if dx < 0 else 'butter'  # stems only
            s.rect(tx - 1, ty - 3, 3, 3, P(role, 1))
            s.rect(tx - 1, ty - 4, 3, 1, P(role, 0))
            s.put(tx, ty - 3, P(role, 0))


# --------------------------------------------------------- things on tops
def desk_shadow(s, i, j, up, w, h, dy=0):
    """The dithered shadow an object casts on the desktop it stands on."""
    cx, cy = grid(i, j, up)
    cy += dy
    for y in range(cy - h, cy + h + 1):
        for x in range(cx - w, cx + w + 1):
            d = ((x - cx) / float(w)) ** 2 + ((y - cy) / float(h)) ** 2
            if d <= 1 and s.at(x, y) is not None:
                s.put(x, y, P('cream', 2))


def computer(s, i, j, up, dy=0):
    """The monitor, standing on the desk and square to it.

    One connected solid, not a face with a lid balanced on it: the glass
    and its bezel turn to the room, a two-pixel side runs back from the
    far end to the casing behind, and the top joins the two as a single
    run, so the outline closes round the whole thing. The neck comes off
    the back of the casing, not off the screen.
    """
    x, y = grid(i, j, up)
    y += dy
    span, mh, D = 2, 22, 2
    w = int(span * TW)
    diamond(s, x - 10, y - 2, 20, P('cream', 3))    # the base: a diamond
    diamond(s, x - 10, y - 5, 20, P('cream', 1))    # with a side face
    diamond(s, x - 8, y - 6, 16, P('cream', 0))     # under its own lid
    s.rect(x - 1, y - 12, 2, 8, P('cream', 1))      # the neck, off the
    s.rect(x + 1, y - 12, 2, 8, P('cream', 2))      # back of the casing
    edge = iso_edge((x - w // 2, y - w // 4 - 10), span, +1)
    n_end = len(edge) - 1
    # The casing behind, drawn first: the same panel set D steps back up
    # the 2:1 lines, so what shows of it is the two pixels either side.
    for ex, ey in edge:
        s.rect(ex + 2 * D, ey - D - mh, 1, mh, P('cream', 3))
    iso_slab(s, (edge[0][0] + 2 * D, edge[0][1] - D - mh), span, D,
             P('cream', 0))                         # the top, front to back
    for n, (ex, ey) in enumerate(edge):             # the bezel and glass
        s.rect(ex, ey - mh, 1, mh, P('cream', 1))
        s.put(ex, ey - mh, P('cream', 0))
        s.rect(ex, ey - 2, 1, 2, P('cream', 2))     # the lip under the glass
        if n > n_end - 3:                           # and the side edge, the
            s.rect(ex, ey - mh, 1, mh, P('cream', 2))   # casing turning back
        if not 2 < n < n_end - 3:
            continue
        s.rect(ex, ey - mh + 3, 1, mh - 6, P('screen', 1))
        if n < 5:                                   # the bezel's thickness
            s.rect(ex, ey - mh + 3, 1, mh - 6, P('screen', 2))
        s.rect(ex, ey - mh + 3, 1, 1, P('screen', 2))
        s.rect(ex, ey - mh + 3, 1, 3, P('lilac', 1))     # a title bar
        if 4 < n < 11:                              # a pastel window on it
            s.rect(ex, ey - mh + 8, 1, 7, P('peri', 0))
        if 13 < n < n_end - 4:                      # and some lines of text
            for k, role in enumerate(('lilac', 'lilac', 'peri')):
                s.rect(ex, ey - mh + 8 + k * 4, 1, 2, P(role, 0))
    for n in (4, 7, 10):                            # three little dots
        ex, ey = edge[n]
        s.put(ex, ey - mh + 4, P('cream', 0))
    for n in range(4, 13):                          # a glare down one
        ex, ey = edge[n]                            # corner of the glass
        s.rect(ex, ey - mh + 4 + (n - 4) // 2, 1, 3, P('screen', 0))


def mirror(s, p, side, span):
    """A small round mirror. Its height follows a circle along the wall's
    own edge, so it reads as round lying on the 2:1 plane instead of as an
    upright oval stuck onto it."""
    edge = iso_edge(p, span, side)
    r = len(edge) // 2
    for n, (x, y) in enumerate(edge):
        k = r * r - (n - r) ** 2
        if k <= 0:
            continue
        hh = int(math.sqrt(k) * 1.45)
        if hh < 2:
            continue
        s.rect(x, y - hh, 1, hh * 2, P('taupe', 1))      # the rim
        s.put(x, y - hh, P('taupe', 0))
        if hh > 3:
            s.rect(x, y - hh + 2, 1, hh * 2 - 4, P('lilac', 0))
            if 3 < n < r:                                # a soft highlight
                s.rect(x, y - hh + 3, 1, 4, P('cream', 0))
    for n in (r - 1, r, r + 1):                          # its little hook
        x, y = edge[n]
        s.put(x, y - int(r * 1.45) - 1, P('taupe', 2))


def wall_shelf(s, p, side, span):
    """A small shelf on the wall, with a plant and two books on it."""
    edge = iso_edge(p, span, side)
    for x, y in edge:
        s.rect(x, y, 1, 3, P('cream', 1))           # the board
        s.put(x, y, P('cream', 0))
        s.put(x, y + 3, P('cream', 2))
    for n, (x, y) in enumerate(edge):               # a bracket at each end
        if n in (3, len(edge) - 4):
            s.rect(x, y + 3, 1, 4, P('cream', 2))
    for n, w, hh, role in ((4, 3, 7, 'lilac'), (7, 2, 6, 'cream'),
                           (12, 2, 8, 'peri'), (14, 3, 6, 'wood')):
        if n + w >= len(edge):
            break
        for t in range(w):
            x, y = edge[n + t]
            s.rect(x, y - hh, 1, hh, P(role, 1))
            s.put(x, y - hh, P(role, 0))


def keyboard(s, i, j, up, dy=0):
    """A small keyboard with a thickness of its own and three rows of
    keys, square to the desk and the monitor: its top is an iso
    parallelogram on the same 2:1 lines, not a flat rectangle."""
    x, y = grid(i, j, up)
    y += dy
    span, depth = 0.8, 5
    w = int(span * TW)
    p = (x - w // 2 + depth, y - w // 4 - depth // 2)
    iso_slab(s, p, span, depth, P('cream', 0), P('cream', 2), h=2)
    base = iso_edge(p, span, +1)
    for n in range(2, len(base) - 3, 3):            # three rows of keys
        ex, ey = base[n]
        for t in (1, 2, 3):
            s.rect(ex - 2 * t, ey + t, 2, 1, P('lilac', 1))


def mousepad(s, i, j, up, dy=0):
    """A small pad lying beside the keyboard. One pixel of side on it, so
    it sits on the desk rather than being printed onto it."""
    x, y = grid(i, j, up)
    y += dy
    span, depth = 0.55, 4
    w = int(span * TW)
    p = (x - w // 2 + depth, y - w // 4 - depth // 2)
    iso_slab(s, p, span, depth, P('lilac', 1), P('lilac', 2), h=1)



def mug(s, i, j, up, dy=0):
    """A chunky mug, a little oversized, handle on the lit side."""
    x, y = grid(i, j, up)
    y += dy
    s.rect(x - 4, y - 9, 8, 9, P('butter', 1))
    s.rect(x, y - 8, 4, 7, P('butter', 0))
    s.rect(x - 4, y - 10, 8, 2, P('cream', 0))      # the rim
    s.rect(x - 3, y - 9, 6, 1, P('wood', 1))        # the tea inside
    s.rect(x - 4, y - 1, 8, 1, P('butter', 2))
    for dx, dy, w, hh in ((4, -8, 2, 1), (5, -7, 2, 2), (4, -5, 2, 1)):
        s.rect(x + dx, y + dy, w, hh, P('butter', 2))


def clock(s, i, j, up, dy=0):
    """A small round desk clock on two feet."""
    x, y = grid(i, j, up)
    y += dy
    for dy in range(-13, -2):
        w = int(math.sqrt(max(0, 30 - (dy + 8) ** 2)))
        s.rect(x - w, y + dy, w * 2, 1, P('lilac', 1))
        if dy > -8:                                 # the shaded half of
            s.rect(x - w, y + dy, w - w // 2, 1, P('lilac', 2))
    for dy in range(-12, -3):
        w = int(math.sqrt(max(0, 18 - (dy + 8) ** 2)))
        s.rect(x - w, y + dy, w * 2, 1, P('cream', 0))
    s.rect(x, y - 10, 1, 3, P('plum', 2))           # the hands
    s.rect(x, y - 8, 3, 1, P('plum', 2))
    s.rect(x - 3, y - 3, 2, 3, P('lilac', 2))
    s.rect(x + 2, y - 3, 2, 3, P('lilac', 2))
    s.put(x - 1, y - 14, P('lilac', 2))

# ------------------------------------------------- the two of them, recoloured
# These are not redrawn. They are the approved flat sprites, pixel for
# pixel, with two changes the style guide asks for: the palette becomes B,
# and the hard dark outline becomes a coloured one. Stripping `ink` first
# and letting `outline_by_material` put the line back is what does the
# second: every edge pixel then takes the darker shade of whatever material
# it touches, so nothing is black and the lit edges come back softer.
HER_MAP = {
    'hair1': ('hair', 3), 'hair2': ('hair', 2), 'hair3': ('hair', 1),
    'skin1': ('skin', 2), 'skin2': ('skin', 1),
    'cream1': ('sweater', 2), 'cream2': ('sweater', 1),
    'cream3': ('sweater', 0),
    'wall1': ('denim', 2), 'wall3': ('denim', 1),
    'eye': ('ink', 2), 'paper': ('cream', 0), 'blush': ('pink', 0),
    'rose3': ('pink', 2), 'rose4': ('pink', 1),
}

# cat1 was already the darker fur the old sprite shaded her with, so it
# carries the taupe markings over by itself - ears, back and tail.
CAT_MAP = {
    'cat1': ('taupe', 1), 'cat2': ('cat', 1), 'cat3': ('cat', 0),
    'leaf2': ('eye', 1), 'rose3': ('nose', 1),
}


def recolour(src, mapping, trim=True):
    """Remap one sprite's palette names and re-outline it in colour."""
    out = Surface(src.w, src.h)
    for y in range(src.h):
        for x in range(src.w):
            c = src.at(x, y)
            if c is None or c == 'ink':             # the old dark outline
                continue                            # goes, and comes back
            if c not in mapping:                    # in colour below
                raise KeyError('%s is not in the map' % c)
            out.put(x, y, P(*mapping[c]))
    outline_by_material(out, dark=True)
    if trim:
        x0, y0, x1, y1 = out.bounds()
        return out.sub(x0, y0, x1 - x0 + 1, y1 - y0 + 1)
    return out


def from_map(rows, legend, dark=False):
    """Build a sprite from a picture of it: one character per pixel, each
    one a palette role. Drawn this way rather than from rectangles because
    a face at this size is decided pixel by pixel.

    The outline is the gentle one by default. A hard plum-grey edge drawn
    straight down a fluffy animal turns her sides into ruled lines; a
    darker shade of her own cream lets the silhouette stay fur.
    """
    w = max(len(r) for r in rows)
    out = Surface(w, len(rows))
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch == '.':
                continue
            c = legend[ch]
            out.put(x, y, c if isinstance(c, str) else P(*c))
    outline_by_material(out, dark=dark)
    x0, y0, x1, y1 = out.bounds()
    return out.sub(x0, y0, x1 - x0 + 1, y1 - y0 + 1)


# ------------------------------------------------ the cat, drawn by hand
# She sits turned three quarters toward the down-right: chest and front
# paws on the near side, the haunch running back up to the left.
#
# Her markings are a fade, not a mask - she is a British Longhair, so
# there is no edge where the taupe stops. The map is painted on a ladder
# that runs from the deepest taupe at the ear tips all the way to her
# lightest cream, and the two shades in the middle of it are mixed at run
# time, which is the only thing added to the palette. The steps are placed
# in uneven clumps rather than bands, so the change reads as fur.
#
#   1  deepest taupe, the ear tips          5  a taupe-to-cream blend
#   2  taupe                                6  cream
#   3  a taupe blend                        7  her lightest cream
#   4  pale taupe                           d  the shadow step on cream
FADE_3 = outline_for(derived(mix(RAMPS['taupe'][1], RAMPS['taupe'][0], 0.5)))
FADE_5 = outline_for(derived(mix(RAMPS['taupe'][0], RAMPS['cat'][1], 0.5)))

# The one spark in the whole sprite. It is its own entry rather than a
# step of the cream ramp because an eye highlight that is only nearly
# white disappears into the green around it at this size.
EYE_LIGHT = register('eyelight', '#FFFBF7')

CAT_LEGEND = {
    '1': ('taupe', 2), '2': ('taupe', 1), '3': FADE_3,
    '4': ('taupe', 0), '5': FADE_5, '6': ('cat', 1), '7': ('cat', 0),
    'd': ('cat', 2), 't': ('cat', 3),
    'E': ('eye', 3), 'w': EYE_LIGHT,
    'n': ('nose', 2), 'm': ('taupe', 3), 'p': ('pink', 1),
}

# Each eye is one solid 3x3 block of the darkest green with a single
# white pixel in its top-left corner, and the two are written from the
# same template, so neither can drift into a slant or a side-eye.
#
# Her head is drawn straight at the viewer and is the one part of her
# that is: the face is what she is for. Everything below the chin is
# turned down the room's diagonal, and is generated rather than written
# out, because the thing that has to be right there is a gradient and a
# gradient drawn by hand at this size comes out as stripes.
CAT_W = 21                           # her head is 18 wide, set 3 in
CAT_HEAD = [
    '...1........1.....',   # ear tips
    '..212......212....',
    '.23p32....23p32...',
    '.33445544454433...',   # crown, flowing out of both ears
    '.45566656656554...',
    '.67wEE7777wEE76...',   # eyes
    '.67EEE7777EEE76...',
    '677EEE7nn7EEE766..',   # cheek tufts, and the nose
    '.6777777n777776...',
    '..677777m77776....',   # the mouth: centre high,
    '...6777m7m776.....',   # the two corners a step below it
    '.56766dddd66765...',   # the shadow under her chin, ruff either side
]
BODY_TOP = len(CAT_HEAD)

# How far the body reaches either side of its spine, row by row. The two
# sides differ, and that difference is the whole pose: the far side
# carries the round haunch, which swells out and draws back in again,
# while the near side runs almost straight down from the shoulder to the
# paws. A silhouette does that work far better than any line drawn
# inside one. Both lists are narrow at the top, where her shoulders have
# to meet the chin, and widest where she meets the floor.
CAT_CX, CAT_CY, CAT_RY = 10.0, 17.6, 6.6
BODY_LEFT = [5.6, 6.9, 7.9, 8.6, 9.0, 9.2, 9.0, 8.6, 7.9, 7.0, 5.8]
BODY_RIGHT = [6.4, 7.1, 7.5, 7.8, 7.9, 8.0, 8.2, 8.4, 8.3, 7.7, 6.5]

# The light comes from above and from the down-right plane, the same as
# everything else in the room, so it is mostly sideways: the near flank
# keeps her lightest cream all the way down, and the haunch going away
# steps off into taupe. Her volume is this ramp and nothing else - it is
# read off the surface normal of the body it wraps, so it curves.
CAT_LIGHT = (0.80, -0.60)
CAT_BANDS = ((0.40, '7'), (0.00, '6'), (-0.40, '5'), (-0.72, '4'), (-9, '3'))

# The tail leaves her far hip and runs down the near edge of the square
# she is sitting on - two across, one down, the stair every edge in this
# room runs on - then round the front to stop beside her paws. It is the
# darkest thing on her, because it crosses her own chest and at this size
# nothing but a difference in value will separate the two.
TAIL_ROOT = [(2, 18), (4, 19), (6, 20), (8, 21)]
TAIL_LADDER = '1122233'
PAWS = (14, 19)
EYE_ROWS = (5, 6, 7)                 # the three rows both eyes sit in


def cat_body(tip):
    """The rows below her chin, with `tip` the last two steps of the tail."""
    body = [['.'] * CAT_W for _ in BODY_LEFT]
    for n, (lw, rw) in enumerate(zip(BODY_LEFT, BODY_RIGHT)):
        y = BODY_TOP + n
        for x in range(CAT_W):
            dx = x + 0.5 - CAT_CX
            nx = dx / (lw if dx < 0 else rw)
            if abs(nx) > 1.0:            # the row lists are the silhouette;
                continue                 # the ellipse only bends the light
            ny = (y + 0.5 - CAT_CY) / CAT_RY
            m = math.sqrt(min(1.0, nx * nx + ny * ny)) or 1e-6
            t = ((nx / m) * CAT_LIGHT[0] + (ny / m) * CAT_LIGHT[1])
            t *= min(1.0, m * 1.5)
            for edge, ch in CAT_BANDS:
                if t > edge:
                    body[n][x] = ch
                    break

    def put(x, y, ch):
        if 0 <= x < CAT_W and BODY_TOP <= y < BODY_TOP + len(body):
            body[y - BODY_TOP][x] = ch

    for n, (x, y) in enumerate(TAIL_ROOT + list(tip)):
        ch = TAIL_LADDER[min(len(TAIL_LADDER) - 1, n)]
        for dx in (0, 1):
            for dy in (0, 1):
                put(x + dx, y + dy, ch)

    # Both front paws as one block with a seam down it, rather than two
    # shapes with a hole between them: at this size the gap between a
    # cat's paws is the seam, and a real gap just punches the silhouette.
    px, py = PAWS
    for t in range(5):
        put(px + t, py, '3')             # the ruff's shadow falling on them
        put(px + t, py + 1, '7')
        put(px + t, py + 2, 'm' if t in (1, 3) else '6')
    for dy in range(3):
        put(px + 2, py + dy, '3')        # the seam between the two

    for r in body:                       # close any hole the overlays leave
        for x in range(1, CAT_W - 1):
            if r[x] == '.' and r[x - 1] != '.' and r[x + 1] != '.':
                r[x] = r[x - 1]
    return [''.join(r) for r in body]


def _blink(row, y):
    """Close both eyes: the sockets go back to cream and the middle row
    becomes the soft taupe the mouth is drawn in, which is the only line
    on her face already and so needs no colour of its own."""
    lid = 'm' if y == EYE_ROWS[1] else '7'
    return ''.join(lid if c in 'Ew' else c for c in row)


def cream(swish=0, blink=False):
    """`swish` picks how far the tail's tip is laid out along the floor;
    `blink` shuts her eyes. Nothing else about her moves in either case."""
    rows = ['...' + r for r in CAT_HEAD]
    if blink:
        rows = [_blink(r, y) if y in EYE_ROWS else r
                for y, r in enumerate(rows)]
    return from_map(rows + cat_body(SWISH[swish]), CAT_LEGEND)


# Her idle loop. The tail sweeps between the two ends and rests at each
# of them, and the rest of her holds still. The holds are what keep it
# from reading as a metronome: the sweep itself is four quick steps, and
# nearly all the time is spent stopped. The second sweep rests about
# twice as long and she blinks in the middle of it, so the loop as a
# whole never repeats itself at the same beat.
# The rest pose is the tail wrapped in, tip lifted beside her paws, which
# is where she sits when nothing is happening; the sweep lays the tip down
# and out along the floor and brings it back. Only the last two steps of
# the tail move, so the root stays where it leaves her hip and the sweep
# reads as the tip travelling rather than the whole tail sliding.
SWISH = (
    [(10, 21), (12, 20)],                   # wrapped, the tip lifted
    [(11, 21), (13, 20)],
    [(11, 21), (13, 21)],
    [(12, 21), (14, 21)],
    [(12, 21), (15, 21)],                   # laid out along the floor
)
SWEEP, WRAPPED, REACHED, SETTLED = 100, 700, 420, 1300
BLINK = 110


def cat_idle():
    """The frames of her idle loop, with how long each one is held.

    Two sweeps, not one, because a single sweep on repeat is a
    metronome. The second rests about twice as long at the wrapped end
    and she blinks part way through coming back, so the shortest thing
    that repeats is a little under five seconds.
    """
    frames, delays = [], []

    def add(swish, ms, blink=False):
        frames.append(cream(swish, blink))
        delays.append(ms)

    for n, rest in enumerate((WRAPPED, SETTLED)):
        add(0, rest)                            # wrapped round her paws
        for k in (1, 2, 3):
            add(k, SWEEP)
        add(4, REACHED)                     # reached out along the floor
        for k in (3, 2, 1):
            add(k, BLINK if n and k == 2 else SWEEP, blink=n and k == 2)
    return frames, delays



# ---------------------------------------------------------------- the room
# (i, j): i runs along the right wall, j along the left wall.
CAT_AT = (6, 6)


def room(cat=None):
    # The room is built on nothing, not on the background. Half the helpers
    # here only paint where something already is - the light beams, the
    # contact shadows, the floor grain - and on a filled canvas that test
    # passes everywhere, so they would spray across the page behind it.
    s = Surface(CANVAS_W, CANVAS_H)
    shell(s)
    beam(s, 2, 4, +1, 6)                  # the two windows, on the floor
    beam(s, 7, 4, -1, 6)
    rug(s, 4, 4, 5, 5)

    # The walls carry the detail, so the floor can stay open.
    obj(s, fairy_lights, +1)
    obj(s, fairy_lights, -1)
    obj(s, window, wall(2, +1, 44), +1, 3)
    obj(s, curtain, wall(1.45, +1, 44), +1, 18, 48)
    obj(s, curtain, wall(4.95, +1, 44), +1, 18, 48)
    obj(s, curtain_rod, wall(1.3, +1, 94), +1, 78)
    obj(s, wall_shelf, wall(6.2, +1, 60), +1, 1)
    obj(s, picture, wall(0.3, +1, 64), +1, 1, 'sunset')
    obj(s, picture, wall(8, +1, 68), +1, 1, 'flower')
    obj(s, picture, wall(9.8, +1, 58), +1, 1, 'heart')
    obj(s, window, wall(7, -1, 44), -1, 3)
    obj(s, curtain, wall(6.45, -1, 44), -1, 18, 48)
    obj(s, curtain, wall(9.95, -1, 44), -1, 18, 48)
    obj(s, curtain_rod, wall(6.3, -1, 94), -1, 78)
    obj(s, corkboard, wall(3.3, -1, 58), -1, 2)
    obj(s, mirror, wall(1.6, -1, 86), -1, 1)

    # Everything that stands on the floor, with the depth it sits at. They
    # are drawn back to front, so adding a piece never means working out by
    # hand what covers what. The middle of the floor is deliberately bare.
    cat = cat or cream()
    items = [
        (3, lambda: (obj(s, bookshelf, 0, 1, 3),
                     obj(s, collectibles, 0, 1, 3),
                     obj(s, pot_plant, 0, 1, False, 58))),
        (3.5, lambda: obj(s, chair, 3.1, 1.3, 'under')),
        (4, lambda: (contact(s, 2, 0, 3.6, 1), obj(s, desk, 2, 0, 3.6, 1),
                     glow(s, *grid(3, 0, 6), bands=((17, 0.16),
                                                    (11, 0.34))),
                     obj(s, mug, 4, 0, 16, dy=2),
                     desk_shadow(s, 3, 0, 16, 10, 4, dy=-4),
                     obj(s, computer, 3, 0, 16, dy=-4),
                     obj(s, keyboard, 2.9, 0, 16, dy=6),
                     obj(s, mousepad, 4.4, 0.2, 16, dy=4))),
        (4.4, lambda: obj(s, chair, 3.1, 1.3, 'back')),
        (6, lambda: (contact(s, 6, 0, 3, 2.5), obj(s, bed, 6, 0, 3))),
        (7, lambda: (obj(s, floor_lamp, 1, 6),
                     glow(s, *grid(1, 6, 40),
                          bands=((28, 0.16), (20, 0.34),
                                 (12, 0.55))))),
        (4.5, lambda: (contact(s, 0, 4, 1, 1), obj(s, cat_bed, 0, 4))),
        (5.5, lambda: obj(s, bowl, 0, 5)),
        (9, lambda: (contact(s, 9, 0, 1, 1), obj(s, bedside, 9, 0),
                     obj(s, clock, 9, 0, 14, dy=-2))),
        (11, lambda: (contact(s, 0, 7, 2, 3), obj(s, sofa, 0, 7, 3))),
        (11, lambda: obj(s, pot_plant, 11, 0, True)),
        (13, lambda: obj(s, yarn, 6, 7)),
        # Two pools, the firm one first: the inner ellipse is where she
        # touches the floor, the wider one is the light falling off around
        # her. Both run about two across to one down, so the shadow sits
        # on the floor's own diagonal instead of across it.
        (14, lambda: (foot_shadow(s, CAT_AT[0], CAT_AT[1], 7, 3, 0.26),
                      foot_shadow(s, CAT_AT[0], CAT_AT[1], 11, 5, 0.12),
                      s.blit(cat, grid(*CAT_AT)[0] - cat.w // 2,
                             grid(*CAT_AT)[1] - cat.h + 1))),
        (22, lambda: obj(s, pot_plant, 11, 11, True, 0, True)),
    ]
    for _, fn in sorted(items, key=lambda t: t[0]):
        fn()

    outer_line(s)
    out = Surface(CANVAS_W, CANVAS_H)
    out.rect(0, 0, CANVAS_W, CANVAS_H, P('bg', 1))
    out.blit(s, 0, 0)
    return out


# ---------------------------------------------------------------- output
def cat_sheet(scale=4):
    """Her at 4x and again at 1x, so she can be judged at the size she is
    drawn and the size she is seen."""
    cats = [cream()]
    row = [(c, scale) for c in cats] + [(c, 1) for c in cats]
    pad, gap = 18, 20
    blocks = []
    for src, k in row:
        out = Surface(src.w * k, src.h * k)
        for yy in range(src.h):
            for xx in range(src.w):
                c = src.at(xx, yy)
                if c is not None:
                    out.rect(xx * k, yy * k, k, k, c)
        blocks.append(out)
    w = pad * 2 + sum(b.w for b in blocks) + gap * (len(blocks) - 1)
    h = pad * 2 + max(b.h for b in blocks)
    s = Surface(w, h)
    s.rect(0, 0, w, h, P('bg', 1))
    x = pad
    for b in blocks:
        s.blit(b, x, h - pad - b.h)                 # all sitting on a line
        x += b.w + gap
    return s


def room_idle(pad=26):
    """Her idle loop as it is actually seen: a window of the room around
    her, at the size the page shows it.

    The room is drawn once with her left out and the window cut from
    that, then each frame is laid into a copy of it. Drawing the whole
    room per frame costs about eight seconds a time and would redraw
    forty thousand pixels that never change."""
    frames, delays = cat_idle()
    base = room(cat=Surface(frames[0].w, frames[0].h))      # her, absent
    cx, cy = grid(*CAT_AT)
    x0, y0 = cx - frames[0].w // 2 - pad, cy - frames[0].h + 1 - pad
    w, h = frames[0].w + pad * 2, frames[0].h + pad * 2
    out = []
    for f in frames:
        win = base.sub(x0, y0, w, h)
        win.blit(f, pad, pad)
        out.append(win)
    return out, delays


def idle_strip():
    """The idle frames laid out left to right at 1x, as the page will use
    them: one image, stepped along with background-position, so the whole
    loop is a single request and no frame can arrive late."""
    frames, delays = cat_idle()
    w, h = frames[0].w, frames[0].h
    s = Surface(w * len(frames), h)
    for k, f in enumerate(frames):
        s.blit(f, k * w, 0)
    return s, delays, w, h


def write_grey(path, surf, scale=1):
    """The same image with every colour replaced by its own brightness.

    This is the value check. Two faces of a box can be different colours
    and still be the same brightness, in which case the box has no form -
    and in grey there is no hue left for it to hide behind.
    """
    saved = dict(RGB)                    # the writer reads RGB, not the
    for k, (r, g, b) in saved.items():   # hex strings, so swap that
        y = int(round(0.299 * r + 0.587 * g + 0.114 * b))
        RGB[k] = (y, y, y)
    try:
        write_png(path, surf, scale)
    finally:
        RGB.clear()
        RGB.update(saved)


OUT = os.path.join(HERE, '_review')
ASSETS = os.path.join(os.path.dirname(HERE), 'assets', 'pixel')

if __name__ == '__main__':
    if not os.path.isdir(OUT):
        os.makedirs(OUT)
    r = room()
    for name, scale in (('iso-room-3x.png', 3), ('iso-room-1x.png', 1)):
        p = os.path.join(OUT, name)
        write_png(p, r, scale)
        print('%s  %d B' % (p, os.path.getsize(p)))
    p = os.path.join(OUT, 'iso-room-grey.png')
    write_grey(p, r, 2)
    print('%s  %d B' % (p, os.path.getsize(p)))
    p = os.path.join(OUT, 'iso-cats.png')
    write_png(p, cat_sheet(4), 1)
    print('%s  %d B' % (p, os.path.getsize(p)))
    for name, (frames, delays), scale in (
            ('cat-tail.gif', cat_idle(), 6),
            ('room-idle.gif', room_idle(), 3)):
        p = os.path.join(OUT, name)
        write_gif(p, frames, delays, scale=scale)
        print('%s  %d B  %d frames  %.1fs' %
              (p, os.path.getsize(p), len(frames), sum(delays) / 1000.0))
    if not os.path.isdir(ASSETS):
        os.makedirs(ASSETS)
    strip, delays, fw, fh = idle_strip()
    p = os.path.join(ASSETS, 'cat-idle.png')
    write_png(p, strip, 1)
    meta = os.path.join(ASSETS, 'cat-idle.json')
    with open(meta, 'w') as fh_:
        fh_.write('{"frame": [%d, %d], "count": %d, "delays": [%s]}\n'
                  % (fw, fh, len(delays), ', '.join(str(d) for d in delays)))
    print('%s  %d B' % (p, os.path.getsize(p)))
    print('%s' % meta)
