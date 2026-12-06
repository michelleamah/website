"""The room: one wall seen straight on, drawn from the same palette.

    cd art && python3 room.py

Writes room-night.png, room-day.png and room-fx.png to ../assets/pixel/,
and prints the hotspot table (as the JS literal the page uses) so the
buttons can never drift away from the things they sit on.

Scale
-----
Every height below is derived from the character, not chosen by eye. She is
47 px tall standing, so:

    her height          H  = 47
    wardrobe            H / 0.75   = 63   (her head reaches 3/4 of it)
    bookcase                       = 64
    desk surface        0.49 * H   = 23   (about her hip)
    kitchen counter     0.53 * H   = 25
    side table          0.38 * H   = 18
    cat, sitting                   = 16   (about her knee)

The room is 320x144 at 1x: a wall of 116 px is just under two and a half of
her, which is a normal ceiling rather than a hall. Furniture stands on the
floor line at y=116; she and the cat stand four rows in front of it, so they
read as being in the room rather than pressed against the wall.
"""

import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from pixel import Surface, write_png          # noqa: E402

ROOM_W, ROOM_H = 320, 144
FLOOR_Y = 116                                 # first row of floor
BASE_Y = 110                                  # top of the baseboard
H = 47                                        # her height, for reference

FX_FRAMES = 3                                 # fairy lights + steam


# ------------------------------------------------------------------ helpers
def box(s, x, y, w, h, fill, edge=None):
    s.rect(x, y, w, h, fill)
    if edge:
        s.hline(x, y, w, edge)
        s.hline(x, y + h - 1, w, edge)
        s.vline(x, y, h, edge)
        s.vline(x + w - 1, y, h, edge)


def dots(s, pts, c):
    for x, y in pts:
        s.put(x, y, c)


def dither(s, x0, y0, x1, y1, c, over, phase=0):
    """Checkerboard c over any colour in `over`. The cheap way to make a
    gradient out of a palette that has no in-between tones."""
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if (x + y + phase) % 2:
                continue
            if s.at(x, y) in over:
                s.put(x, y, c)


WALLS = ('wall1', 'wall2', 'wall3', 'wall4')
FLOORS = ('floor1', 'floor2', 'floor3', 'floor4')


def lamp_glow(s, cx, cy, r, inner, outer):
    """A round wash that goes solid, then dithered, then nothing - so the
    edge fades instead of stopping at a hard circle."""
    for y in range(cy - r, cy + r + 1):
        for x in range(cx - r, cx + r + 1):
            dx, dy = x - cx, y - cy
            d = math.hypot(dx, dy * 1.4)
            if d > r:
                continue
            c = s.at(x, y)
            if c not in WALLS and c not in FLOORS:
                continue
            if d < r * 0.45:
                s.put(x, y, inner)
            elif d < r * 0.72:
                s.put(x, y, outer)
            elif (x + y) % 2 == 0:
                s.put(x, y, outer)


def contact(s, x, w, y=None):
    """The one-pixel shadow every object casts where it meets the floor."""
    y = FLOOR_Y - 1 if y is None else y
    s.hline(x, y, w, 'ink')
    for i in range(x - 1, x + w + 1):          # a softer pixel either side
        if s.at(i, y + 1) in FLOORS:
            s.put(i, y + 1, 'floor1')


# ------------------------------------------------------------------ shell
def shell(s):
    """Wall, panelling, baseboard and floor boards."""
    s.rect(0, 0, ROOM_W, FLOOR_Y, 'wall2')
    s.rect(0, 0, ROOM_W, 7, 'wall1')                   # cornice in shadow
    s.hline(0, 7, ROOM_W, 'wall3')

    for y in range(10, 74, 10):                        # wallpaper: a sparse
        for x in range((y // 10 % 2) * 6, ROOM_W, 12):  # diamond of dots
            s.put(x, y, 'wall3')
            s.put(x + 1, y - 1, 'wall1')
            s.put(x + 1, y + 1, 'wall1')

    s.hline(0, 74, ROOM_W, 'wall4')                    # the chair rail
    s.hline(0, 75, ROOM_W, 'wall1')
    s.rect(0, 76, ROOM_W, BASE_Y - 76, 'wall2')
    for x in range(0, ROOM_W, 8):                      # wainscot panelling
        s.vline(x, 76, BASE_Y - 76, 'wall1')
        s.vline(x + 1, 76, BASE_Y - 76, 'wall3')

    box(s, 0, BASE_Y, ROOM_W, FLOOR_Y - BASE_Y, 'wall3')   # baseboard trim
    s.hline(0, BASE_Y, ROOM_W, 'wall4')
    s.hline(0, BASE_Y + 1, ROOM_W, 'wall2')
    s.hline(0, FLOOR_Y - 1, ROOM_W, 'wall1')

    s.rect(0, FLOOR_Y, ROOM_W, ROOM_H - FLOOR_Y, 'floor2')
    for n, y in enumerate(range(FLOOR_Y, ROOM_H, 10)):   # wide boards: the
        s.hline(0, y, ROOM_W, 'floor1')                  # gap between two,
        s.hline(0, y + 1, ROOM_W, 'floor3')              # then a lit edge
        for x in range(n * 53 + 17, ROOM_W, 106):        # a couple of joints
            s.vline(x, y + 2, 8, 'floor1')
        for x in range(n * 19 + 5, ROOM_W, 47):          # grain: a long, low
            s.hline(x, y + 5, 11, 'floor3')              # contrast streak,
            s.put(x + 13, y + 5, 'floor3')               # feathered at one
            s.put(x + 16, y + 5, 'floor3')               # end, nothing else


DAYLIGHT = {'wall1': 'day1', 'wall2': 'day2', 'wall3': 'day3',
            'wall4': 'day3', 'floor1': 'floor2', 'floor2': 'floor3',
            'floor3': 'floor4'}


def daylight(s):
    """Open the curtains: the shell lightens, the furniture does not."""
    for i, c in enumerate(s.px):
        if c in DAYLIGHT:
            s.px[i] = DAYLIGHT[c]


def window_light(s, mode):
    """The window, printed on the floor. Leaning, with the glazing bars in
    it, so it reads as light through glass and not as a stray rectangle."""
    lit = 'floor4' if mode == 'day' else 'floor3'
    edge = 'floor3' if mode == 'day' else 'floor2'
    for y in range(FLOOR_Y, ROOM_H):
        d = y - FLOOR_Y
        x0, x1 = 176 + d, 230 + int(d * 1.9)
        for x in range(x0, x1):
            if s.at(x, y) in FLOORS:
                s.put(x, y, lit)
        for x in (x0, x0 + 1, x1 - 1, x1 - 2):         # soften both edges
            if (x + y) % 2 == 0 and s.at(x, y) in FLOORS:
                s.put(x, y, edge)
        bar = x0 + (x1 - x0) // 2                      # the vertical bar
        for x in (bar, bar + 1):
            if s.at(x, y) in FLOORS:
                s.put(x, y, edge)
    for y in (FLOOR_Y + 9, FLOOR_Y + 10):              # and the cross bar
        d = y - FLOOR_Y
        for x in range(176 + d, 230 + int(d * 1.9)):
            if s.at(x, y) in FLOORS:
                s.put(x, y, edge)


def rug(s):
    """An oval rug with a border, a simple diamond pattern and a fringe."""
    cx, cy, rx, ry = 168, 130, 80, 11
    for y in range(cy - ry, cy + ry + 1):
        for x in range(cx - rx, cx + rx + 1):
            dx = (x - cx) / float(rx)
            dy = (y - cy) / float(ry)
            d = dx * dx + dy * dy
            if d > 1.0:
                continue
            if d > 0.86:
                s.put(x, y, 'rose1')                   # outer border
            elif d > 0.74:
                s.put(x, y, 'rose2')
            else:
                s.put(x, y, 'rose3')
    for y in range(cy - ry, cy + ry + 1):              # the pattern: a row
        for x in range(cx - rx, cx + rx + 1):          # of small diamonds
            dx = (x - cx) / float(rx)
            dy = (y - cy) / float(ry)
            if dx * dx + dy * dy > 0.58:
                continue
            if (abs((x - cx) % 16 - 8) + abs((y - cy) % 8 - 4) * 2) < 5:
                s.put(x, y, 'rose4')
    for side in (-1, 1):                               # fringe, both ends
        for i in range(-8, 9):
            for out in (0, 1, 2):
                fx = cx + side * (rx + out)
                fy = cy + i
                if s.at(cx + side * (rx - 1), fy) not in ('rose1', 'rose2'):
                    continue
                if (i + out) % 2 == 0:
                    s.put(fx, fy, 'rose2')


# ------------------------------------------------------------------ wall
def fairy_wire(s):
    """The flex the bulbs hang from. The bulbs themselves live in the
    animated overlay, so they can twinkle without redrawing the room."""
    for x in range(4, ROOM_W - 4):
        s.put(x, wire_y(x), 'wall1')
        s.put(x, wire_y(x) + 1, 'ink')
    for x in BULBS:
        s.put(x, wire_y(x) + 2, 'wall1')               # the little stem


SPAN = 76


def wire_y(x):
    """A sagging swag, pinned every SPAN pixels."""
    t = ((x - 4) % SPAN) / float(SPAN)
    return 8 + int(9 * math.sin(math.pi * t))


BULBS = [x for x in range(10, ROOM_W - 8, 11)]


def poster(s, x, y, w, h, kind):
    """A framed print. Two of them, so the upper wall is not blank."""
    box(s, x, y, w, h, 'warm1', 'ink')
    box(s, x + 2, y + 2, w - 4, h - 4, 'wall1')
    if kind == 'hills':                                # layered hills + sun
        s.rect(x + 2, y + 2, w - 4, h - 4, 'cyan1')
        for dy in range(-3, 4):
            for dx in range(-3, 4):
                if dx * dx + dy * dy <= 9:
                    s.put(x + w - 9 + dx, y + 8 + dy, 'warm4')
        for i, (c, lift) in enumerate((('leaf1', 0), ('leaf2', 4))):
            for dx in range(2, w - 2):
                t = math.sin((dx + i * 5) * 0.35)
                top = y + h - 10 + lift - int(3 * t)
                s.rect(x + dx, top, 1, y + h - 2 - top, c)
    else:                                              # a pressed flower
        s.rect(x + 2, y + 2, w - 4, h - 4, 'paper')
        sx, sy = x + w // 2, y + h - 5
        s.vline(sx, sy - 9, 9, 'leaf1')
        dots(s, [(sx - 2, sy - 5), (sx + 2, sy - 7)], 'leaf2')
        for dx, dy in ((0, -2), (-2, -1), (2, -1), (-1, -3), (1, -3)):
            s.put(sx + dx, sy - 10 + dy, 'rose3')
        s.put(sx, sy - 12, 'rose4')


def collectibles(s):
    """A picture ledge of little figures, above the bookcase."""
    x, y, w = 66, 36, 40
    box(s, x, y + 10, w, 3, 'warm2', 'warm1')
    s.hline(x, y + 13, w, 'ink')
    figs = (('leaf2', 'leaf1'), ('rose4', 'rose2'), ('cyan4', 'cyan2'),
            ('warm4', 'warm2'), ('rose3', 'rose1'))
    for i, (lit, dark) in enumerate(figs):
        fx = x + 3 + i * 8
        box(s, fx, y + 3, 5, 7, dark)
        box(s, fx + 1, y + 3, 3, 4, lit)
        s.put(fx, y + 2, dark)
        s.put(fx + 4, y + 2, dark)
        s.put(fx + 1, y + 5, 'ink')
        s.put(fx + 3, y + 5, 'ink')
        s.hline(fx, y + 10, 5, 'ink')                  # shadow on the ledge


def corkboard(s):
    """Pinned notes - experience."""
    x, y, w, h = 112, 30, 42, 38
    box(s, x, y, w, h, 'warm1', 'ink')
    box(s, x + 2, y + 2, w - 4, h - 4, 'warm2')
    notes = ((4, 4, 12, 10, 'paper'), (19, 3, 14, 11, 'warm4'),
             (4, 17, 15, 11, 'cyan4'), (22, 17, 12, 13, 'rose4'))
    for nx, ny, nw, nh, c in notes:
        box(s, x + nx, y + ny, nw, nh, c)
        s.hline(x + nx, y + ny + nh, nw, 'ink')
        for ln in range(2, nh - 2, 3):
            s.hline(x + nx + 2, y + ny + ln, nw - 4, 'wall3')
        s.put(x + nx + nw // 2, y + ny + 1, 'rose2')
    s.hline(x + 1, y + h, w - 1, 'ink')                # drop shadow


def window(s, mode):
    x, y, w, h = 174, 22, 56, 44
    box(s, x - 2, y - 2, w + 4, h + 4, 'warm1', 'ink')
    if mode == 'day':
        s.rect(x, y, w, 16, 'cyan4')
        s.rect(x, y + 16, w, h - 16, 'leaf2')
        for cx, cy, r in ((12, 7, 4), (18, 6, 5), (36, 10, 4)):
            for dy in range(-r, r + 1):
                for dx in range(-r, r + 1):
                    if dx * dx + dy * dy <= r * r:
                        s.put(x + cx + dx, y + cy + dy, 'paper')
        for i in range(0, w, 3):
            s.put(x + i, y + 16, 'leaf1')
        dither(s, x, y + 20, x + w - 1, y + h - 1, 'leaf1', ('leaf2',))
    else:
        s.rect(x, y, w, h, 'wall1')
        for i in range(0, w, 4):                       # the city, far off
            s.rect(x + i, y + h - 9 - (i % 3) * 4, 3,
                   9 + (i % 3) * 4, 'floor1')
            if i % 8 == 0:
                s.put(x + i + 1, y + h - 7 - (i % 3) * 4, 'warm4')
        dots(s, [(x + 6, y + 6), (x + 15, y + 4), (x + 27, y + 9),
                 (x + 44, y + 6), (x + 21, y + 13), (x + 9, y + 16)],
             'paper')
        for dy in range(-4, 5):                        # a crescent moon
            for dx in range(-4, 5):
                if dx * dx + dy * dy <= 16:
                    s.put(x + 38 + dx, y + 9 + dy, 'warm4')
        for dy in range(-4, 5):
            for dx in range(-4, 5):
                if dx * dx + dy * dy <= 16:
                    s.put(x + 41 + dx, y + 8 + dy, 'wall1')
    s.vline(x + w // 2 - 1, y, h, 'warm1')             # glazing bars
    s.vline(x + w // 2, y, h, 'warm2')
    s.hline(x, y + h // 2 - 1, w, 'warm1')
    s.hline(x, y + h // 2, w, 'warm2')
    box(s, x - 6, y + h + 2, w + 12, 4, 'warm2', 'warm1')   # the sill
    s.hline(x - 6, y + h + 6, w + 12, 'ink')

    for side in (0, 1):                                # curtains, both sides
        cx = x - 14 if side == 0 else x + w + 2
        box(s, cx, y - 6, 12, h + 8, 'rose2', 'rose1')
        for i in range(0, 12, 3):                      # folds
            s.vline(cx + i, y - 6, h + 8, 'rose1')
            s.vline(cx + i + 1, y - 6, h + 8, 'rose3')
        s.hline(cx, y - 6, 12, 'rose4')                # the heading
        s.hline(cx, y + h + 1, 12, 'rose1')
    box(s, x - 16, y - 8, w + 32, 3, 'warm1', 'ink')   # the rail


def hanging_plant(s):
    x, y = 298, 6
    s.vline(x + 4, y, 18, 'warm1')                     # the cord
    s.vline(x + 10, y, 18, 'warm1')
    box(s, x + 2, y + 18, 11, 8, 'rust', 'ink')        # the pot
    s.hline(x + 2, y + 18, 11, 'warm3')
    for i, (dx, drop) in enumerate(((1, 14), (4, 20), (8, 11), (11, 17))):
        for j in range(drop):                          # trailing vines
            vx = x + 1 + dx + int(1.6 * math.sin(j * 0.5 + i))
            s.put(vx, y + 26 + j, 'leaf1' if j % 4 == 0 else 'leaf2')


# ------------------------------------------------------------------ floor
def wardrobe(s):
    x, y, w = 6, FLOOR_Y - 63, 44
    h = FLOOR_Y - y
    box(s, x, y, w, h, 'warm1', 'ink')
    box(s, x + 1, y + 1, w - 2, 3, 'warm2')
    box(s, x + 3, y + 6, 17, h - 10, 'warm2', 'warm1')
    box(s, x + 23, y + 6, 17, h - 10, 'warm2', 'warm1')
    box(s, x + 25, y + 8, 13, h - 14, 'cyan1', 'warm3')
    for i in range(6):
        s.put(x + 26 + i, y + 14 + i, 'cyan3')
        s.put(x + 27 + i, y + 14 + i, 'cyan4')
    s.put(x + 20, y + 26, 'warm4')
    s.put(x + 22, y + 26, 'warm4')
    contact(s, x, w)

    # on top: a stack of magazines, a jar, a little lamp
    box(s, x + 2, y - 4, 11, 4, 'cyan2', 'ink')
    box(s, x + 3, y - 6, 10, 3, 'rose3', 'ink')
    s.hline(x + 4, y - 1, 36, 'ink')                   # shadow on the top


def record_player(s):
    """Sitting on the wardrobe, where she can reach it - music."""
    x, y, w, h = 20, FLOOR_Y - 63 - 13, 26, 13
    box(s, x, y, w, h, 'warm2', 'ink')
    box(s, x + 1, y + 1, w - 2, h - 2, 'warm1')
    box(s, x + 5, y + 3, 13, 8, 'ink')
    box(s, x + 7, y + 4, 9, 6, 'wall4')
    s.put(x + 11, y + 7, 'rose3')
    dots(s, [(x + 19, y + 3), (x + 20, y + 4), (x + 21, y + 5)], 'warm4')


def bookshelf(s):
    x, y, w = 70, FLOOR_Y - 64, 44
    h = FLOOR_Y - y
    box(s, x, y, w, h, 'warm1', 'ink')
    box(s, x + 2, y + 2, w - 4, h - 4, 'floor1')
    spines = ('rose3', 'cyan3', 'warm3', 'leaf2', 'rose4', 'cyan2',
              'warm4', 'leaf1', 'rose2', 'cyan4', 'warm2', 'leaf2')
    for row in range(3):
        sy = y + 4 + row * 19
        s.hline(x + 2, sy + 16, w - 4, 'warm2')
        s.hline(x + 2, sy + 17, w - 4, 'ink')
        bx = x + 4
        i = row * 4
        while bx < x + w - 6:
            bw = 3 + ((bx + row) % 3)
            bh = 10 + ((bx // 3 + row) % 5)
            c = spines[(i + bx) % len(spines)]
            box(s, bx, sy + 16 - bh, bw, bh, c)
            s.vline(bx, sy + 16 - bh, bh, 'ink')
            s.put(bx + bw - 1, sy + 16 - bh + 2, 'paper')
            bx += bw + 1
    contact(s, x, w)


def floor_books(s):
    """A leaning stack on the floor between the wardrobe and the shelf."""
    x = 55
    for i, (c, w, off) in enumerate((('rose2', 12, 0), ('cyan2', 11, 1),
                                     ('warm3', 12, -1), ('leaf1', 10, 2))):
        y = FLOOR_Y - 4 - i * 3
        box(s, x + off, y, w, 3, c, 'ink')
        s.hline(x + off + 1, y + 1, w - 3, 'paper')
    contact(s, x - 1, 14)


def cat_corner(s):
    """A bed and a bowl, down on the near floor where she is not standing."""
    x, y = 44, 120
    box(s, x, y + 2, 28, 8, 'rose1', 'ink')            # the outer rim
    box(s, x + 3, y, 22, 6, 'rose2', 'ink')            # the raised back
    s.hline(x + 4, y + 1, 20, 'rose3')
    box(s, x + 4, y + 4, 20, 4, 'rose3')               # the cushion inside
    s.hline(x + 5, y + 5, 18, 'rose4')
    s.hline(x + 1, y + 9, 26, 'rose1')
    contact(s, x, 28, y + 10)

    bx = x + 33                                        # the food bowl
    box(s, bx, y + 5, 10, 5, 'cyan2', 'ink')
    s.hline(bx + 1, y + 5, 8, 'cyan3')
    s.rect(bx + 2, y + 6, 6, 2, 'warm2')
    s.put(bx + 3, y + 6, 'warm3')
    contact(s, bx, 10, y + 10)


def desk(s):
    """Desk, monitor, chair-side clutter - projects.

    Laid out so nothing hides anything else: drawers under the right end,
    monitor and keyboard on the right half, chair pulled out on the left.
    """
    x, y, w = 150, FLOOR_Y - 23, 84
    box(s, x, y, w, 4, 'warm2', 'ink')                 # the top
    s.hline(x, y + 1, w, 'warm3')
    for lx in (x + 3, x + w - 7):
        box(s, lx, y + 4, 4, FLOOR_Y - y - 4, 'warm1', 'ink')
    box(s, x + 54, y + 4, 26, FLOOR_Y - y - 4, 'warm1', 'ink')
    for d in range(2):
        box(s, x + 56, y + 6 + d * 7, 22, 6, 'warm2', 'warm1')
        s.hline(x + 64, y + 9 + d * 7, 6, 'warm4')
    contact(s, x + 1, w - 2)

    mx, my, mw, mh = x + 40, y - 23, 38, 23            # the monitor
    box(s, mx, my, mw, mh, 'ink')
    box(s, mx + 2, my + 2, mw - 4, mh - 7, 'cyan1')
    for ln, ind, ln_w in ((4, 0, 18), (7, 3, 12), (10, 3, 22), (13, 6, 10)):
        s.hline(mx + 4 + ind, my + ln, ln_w, 'cyan3')
        s.hline(mx + 4 + ind, my + ln + 1, ln_w // 2, 'cyan4')
    box(s, mx + mw // 2 - 3, my + mh - 5, 6, 5, 'ink')
    box(s, mx + mw // 2 - 7, y - 1, 14, 2, 'ink')
    for i, c in enumerate(('warm4', 'rose4', 'cyan4')):   # sticky notes
        box(s, mx - 6, my + 3 + i * 6, 6, 5, c, 'ink')

    box(s, x + 42, y - 3, 26, 3, 'wall4', 'ink')       # keyboard, in front
    for i in range(44, 67, 3):                         # of the monitor stand
        s.vline(x + i, y - 2, 1, 'wall3')
    box(s, x + 71, y - 2, 4, 2, 'wall4', 'ink')        # mouse

    box(s, MUG[0] - 3, MUG[1], 7, 6, 'paper', 'ink')   # the mug, with the
    s.rect(MUG[0] - 2, MUG[1] + 1, 5, 4, 'leaf2')      # steam in the overlay
    s.put(MUG[0] + 4, MUG[1] + 2, 'paper')
    s.put(MUG[0] + 4, MUG[1] + 3, 'paper')

    lx, ly = x - 5, y - 20                             # the desk lamp, on
    box(s, lx + 1, y - 2, 8, 2, 'warm1', 'ink')        # the far left corner
    s.vline(lx + 4, ly + 4, 16, 'warm1')
    s.vline(lx + 5, ly + 4, 16, 'warm2')
    box(s, lx, ly, 11, 5, 'warm3', 'ink')
    s.hline(lx + 1, ly + 4, 9, 'warm4')


def chair(s):
    """Pulled out on the left, so she can walk to it later."""
    x, y = 160, FLOOR_Y - 20
    box(s, x, y, 22, 4, 'warm2', 'ink')                # the seat
    s.hline(x + 1, y + 1, 20, 'warm3')
    box(s, x + 1, y - 18, 4, 19, 'warm1', 'ink')       # the back posts
    box(s, x + 16, y - 18, 4, 19, 'warm1', 'ink')
    for ry in (y - 16, y - 11, y - 6):                 # the back rails
        box(s, x + 3, ry, 15, 3, 'warm2', 'warm1')
    box(s, x + 3, y - 20, 16, 3, 'warm2', 'ink')
    for lx in (x + 2, x + 17):                         # legs
        box(s, lx, y + 4, 3, FLOOR_Y - y - 4, 'warm1', 'ink')
    contact(s, x + 1, 21)

    hx, hy = x + 5, y - 22                             # headphones, slung
    for i in range(9):                                 # over the top rail
        s.put(hx + i, hy + (0 if 1 < i < 7 else 1), 'ink')
    box(s, hx - 1, hy + 1, 3, 5, 'wall4', 'ink')
    box(s, hx + 7, hy + 1, 3, 5, 'wall4', 'ink')


def kitchen(s):
    x, y, w = 238, FLOOR_Y - 25, 48
    h = FLOOR_Y - y
    box(s, x, y, w, h, 'warm1', 'ink')
    box(s, x, y, w, 4, 'warm3', 'ink')
    box(s, x + 3, y + 6, 19, h - 9, 'warm2', 'warm1')
    box(s, x + 25, y + 6, 19, h - 9, 'warm2', 'warm1')
    s.put(x + 20, y + 13, 'warm4')
    s.put(x + 27, y + 13, 'warm4')
    contact(s, x, w)

    box(s, x + 4, y - 10, 10, 10, 'wall4', 'ink')      # the kettle
    s.hline(x + 6, y - 9, 6, 'paper')
    s.put(x + 14, y - 6, 'wall4')
    s.put(x + 15, y - 5, 'wall4')
    box(s, x + 6, y - 13, 5, 3, 'wall3', 'ink')
    box(s, x + 18, y - 6, 9, 6, 'paper', 'ink')        # matcha bowl
    s.rect(x + 19, y - 5, 7, 3, 'leaf2')
    s.hline(x + 20, y - 5, 5, 'leaf1')
    box(s, x + 30, y - 8, 4, 8, 'warm2', 'ink')        # the whisk
    s.hline(x + 29, y - 8, 6, 'warm4')
    box(s, x + 37, y - 7, 8, 7, 'rose3', 'ink')        # a tin
    s.hline(x + 38, y - 7, 6, 'rose4')
    s.hline(x + 4, y - 1, 42, 'ink')                   # shadow on the top

    box(s, x + 6, y - 32, 36, 3, 'warm2', 'warm1')     # a small open shelf
    s.hline(x + 6, y - 29, 36, 'ink')
    for i, c in enumerate(('rose3', 'leaf2', 'warm4', 'cyan3')):
        box(s, x + 9 + i * 8, y - 38, 6, 6, c, 'ink')
        s.hline(x + 10 + i * 8, y - 38, 4, 'paper')
        s.hline(x + 9 + i * 8, y - 32, 6, 'ink')


def mail(s):
    x, y, w = 290, FLOOR_Y - 18, 24
    box(s, x, y, w, 4, 'warm2', 'ink')
    s.hline(x, y + 1, w, 'warm3')
    for lx in (x + 2, x + w - 5):
        box(s, lx, y + 4, 3, FLOOR_Y - y - 4, 'warm1', 'ink')
    contact(s, x + 1, w - 2)
    box(s, x + 2, y - 8, 19, 8, 'warm1', 'ink')        # the tray
    box(s, x + 4, y - 11, 14, 4, 'paper', 'ink')       # envelopes
    box(s, x + 6, y - 14, 14, 4, 'paper', 'ink')
    dots(s, [(x + 11, y - 12), (x + 12, y - 12), (x + 13, y - 9)], 'rose3')


def plant(s):
    x, y = 2, 112
    box(s, x, y + 12, 13, 8, 'rust', 'ink')
    s.hline(x, y + 12, 13, 'warm3')
    contact(s, x, 13, y + 19)
    for dx, lean, hgt in ((3, -1, 12), (6, 0, 16), (9, 1, 13), (11, 1, 8)):
        for i in range(hgt):
            s.put(x + dx + int(lean * i * 0.25),
                  y + 12 - i, 'leaf1' if i < 3 else 'leaf2')
    dots(s, [(x + 2, y + 4), (x + 10, y - 1), (x + 12, y + 6)], 'leaf2')


def cat_toy(s):
    """A ball with a bell, left on the rug."""
    x, y = 108, 132
    for dy in range(-3, 4):
        for dx in range(-3, 4):
            if dx * dx + dy * dy <= 9:
                s.put(x + dx, y + dy, 'rose4')
    s.put(x - 1, y - 1, 'paper')
    s.hline(x - 2, y + 3, 5, 'rose2')
    s.hline(x - 3, y + 4, 7, 'ink')


# ------------------------------------------------------------------ hotspots
HOTSPOTS = [
    # key, x, y, w, h, label, target, note
    ('wardrobe', 6, 45, 44, 71, 'wardrobe', 'swap the sweater',
     'Uses the pink sheet that already exists.'),
    ('record', 20, 40, 26, 14, 'record player', 'play the music',
     'assets/music.mp3 - the Stardew track you already ship.'),
    ('bookshelf', 70, 52, 44, 64, 'bookcase', 'education',
     'CMU, BrainStation, Queen’s - three timeline cards.'),
    ('shelf', 66, 36, 40, 14, 'shelf of figures', 'things I collect',
     'Still needs a line of copy per figure from you.'),
    ('corkboard', 112, 30, 42, 39, 'corkboard', 'experience',
     'Organimi, Salesforce, Daebak - with the tool chips.'),
    ('window', 158, 12, 88, 60, 'window', 'day / night',
     'Switches the whole room, the light on the floor included.'),
    ('desk', 150, 70, 84, 46, 'desk', 'projects',
     'ShareBite and Bookmate, both case-study pages.'),
    ('counter', 238, 72, 48, 44, 'counter', 'about me',
     'The matcha line and the cooking line are already in your copy.'),
    ('mail', 290, 96, 24, 20, 'letter tray', 'contact',
     'Email, LinkedIn, GitHub, résumé download.'),
]

# Top-left of each sprite cell, in room pixels. She is 47 px of a 48-row
# cell, so a cell top of 74 puts her feet on row 120 - four rows in front of
# the furniture line.
MICHELLE_AT = (114, 73)
CAT_AT = (222, 113)


def sprite_shadows(s):
    for cx, cy, rx, ry in ((130, 120, 11, 2), (232, 128, 8, 2)):
        s.hline(cx - rx, cy, rx * 2, 'ink')
        for y in range(cy + 1, cy + ry + 1):
            for x in range(cx - rx + 1, cx + rx - 1):
                if (x + y) % 2 == 0 and s.at(x, y) in FLOORS + ('rose1',
                                                                'rose2',
                                                                'rose3',
                                                                'rose4'):
                    s.put(x, y, 'floor1')


def build(mode):
    s = Surface(ROOM_W, ROOM_H)
    shell(s)
    if mode == 'day':
        daylight(s)
    window_light(s, mode)
    rug(s)
    sprite_shadows(s)

    fairy_wire(s)
    poster(s, 14, 12, 32, 26, 'hills')
    poster(s, 252, 14, 30, 26, 'flower')
    collectibles(s)
    corkboard(s)
    window(s, mode)
    hanging_plant(s)

    wardrobe(s)
    record_player(s)
    bookshelf(s)
    floor_books(s)
    plant(s)
    cat_corner(s)
    kitchen(s)
    mail(s)
    desk(s)
    chair(s)
    cat_toy(s)

    if mode == 'night':                                # lamp, then monitor
        lamp_glow(s, 149, 86, 28, 'wall4', 'wall3')
        lamp_glow(s, 209, 82, 24, 'wall3', 'wall4')
    else:
        lamp_glow(s, 209, 82, 16, 'day3', 'day3')
    return s


# ------------------------------------------------------------------ overlay
# One transparent sheet of FX_FRAMES frames: the fairy-light bulbs and the
# steam off the mug. Keeping them out of the room means the room is still a
# single still image, and the only thing that animates is a few dozen pixels.
MUG = (155, 87)                   # the mug's rim, on the desk
STEAM = (MUG[0] - 1, MUG[1] - 2)  # the steam starts just above it


def fx_frame(i):
    s = Surface(ROOM_W, ROOM_H)
    for n, x in enumerate(BULBS):
        y = wire_y(x) + 3
        phase = (n + i * 2) % 3
        c = ('warm4', 'warm3', 'warm2')[phase]
        s.put(x, y, c)
        s.put(x, y + 1, 'warm3' if phase == 0 else 'warm1')
        if phase == 0:                                 # a lit bulb spills
            dots(s, [(x - 1, y), (x + 1, y)], 'warm2')
    sx, sy = STEAM
    for j in range(7):                                 # steam, rising
        wob = int(1.8 * math.sin((j + i * 1.6) * 0.8))
        c = 'paper' if j < 3 else 'wall4'
        if (j + i) % 3:
            s.put(sx + wob, sy - j, c)
        if j > 2 and (j + i) % 2:
            s.put(sx + wob + 1, sy - j, 'wall4')
    return s


def fx_sheet():
    s = Surface(ROOM_W * FX_FRAMES, ROOM_H)
    for i in range(FX_FRAMES):
        s.blit(fx_frame(i), i * ROOM_W, 0)
    return s


OUT = os.path.normpath(os.path.join(HERE, '..', 'assets', 'pixel'))

if __name__ == '__main__':
    if not os.path.isdir(OUT):
        os.makedirs(OUT)
    for mode in ('night', 'day'):
        p = os.path.join(OUT, 'room-%s.png' % mode)
        write_png(p, build(mode))
        print('%-16s %6d B' % (os.path.basename(p), os.path.getsize(p)))
    p = os.path.join(OUT, 'room-fx.png')
    write_png(p, fx_sheet())
    print('%-16s %6d B' % (os.path.basename(p), os.path.getsize(p)))

    print('\n  var ROOM_W = %d, ROOM_H = %d;' % (ROOM_W, ROOM_H))
    print('  var SPOTS = [')
    for h in HOTSPOTS:
        print("    ['%s', %d, %d, %d, %d, '%s', '%s',\n     '%s'],"
              % h)
    print('  ];')
    print('  // michelle %r  cat %r' % (MICHELLE_AT, CAT_AT))
