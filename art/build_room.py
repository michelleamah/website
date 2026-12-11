"""Render the room and export everything the page needs to make it live.

    cd art && python3 build_room.py

Writes to ../assets/room/. Standard library only, no build step.

The point of this file is that **nothing downstream ever types a pixel
coordinate**. Every hit area, every hover outline and every toggle layer
is measured from the same `room()` draw that paints the picture:

  * `iso2.obj(..., tag='mug')` files the surface it drew under that tag,
    so the mug's click area is the mug's own pixels - not a rectangle
    somebody eyeballed off a screenshot.
  * A toggle (the lamp off, a curtain drawn) is rendered as a whole room
    and then differenced against the base. What changed becomes a small
    transparent PNG the page lays over the top. Move the lamp and the
    layer moves with it.

So the loop is: edit `iso2.py`, re-run this, reload the page.

Output
------
    room-<hour>.png       the room as it loads, at each hour of the day
    backdrop-<hour>.png   the same with nothing standing in it
    sprite/<hour>/<id>.png  one object's own pixels, cropped
    layers/<hour>-<n>.png what changes when a switch is thrown
    layers/stars1-2.png   the night sky's stars, in two interleaved
                          fields so they twinkle out of step
    outline/<id>.png      the 1px hover outline, cropped to the object
    heart-<colour>.png    the little heart a click pops
    regions.json          ids, labels, boxes, hit masks, layer offsets,
                          the alarm clock's digit slots

The backdrop and the sprites are what let a clicked object hop. The room
is one flat picture, so an object cannot be lifted out of it - but given
a backdrop and each object's own pixels, the page can rebuild any patch
of the room from scratch: lay down the backdrop, put back the objects
that were behind this one, animate this one, put back the ones in front.
No hole, and nothing hand-positioned.

The backdrop is not simply the room with everything hidden. Shadows,
light beams and lamp glow darken or tint pixels that are already there,
so hiding the desk sends the desk's own shadow onto the floor instead
and the whole patch comes back subtly wrong. Instead the backdrop is the
real room everywhere, with only the objects' own pixels replaced by what
the hidden render put there. For the same reason a sprite is cut out of
the finished room rather than taken from the surface the object was
drawn on: the surface has the mug before the desk lamp's glow reached
it. Between them the rebuilt patch is pixel for pixel identical to the
room while nothing is moving; the approximation only ever shows through
the few pixels a hop actually vacates, for a third of a second.
"""

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from pixel import Surface, write_png            # noqa: E402
import iso2 as R                                # noqa: E402

OUT = os.path.normpath(os.path.join(HERE, '..', 'assets', 'room'))

# The outline colour. Warm and light, so it reads over the cream desk,
# the lavender wall and the dark floor alike; it is a palette colour
# rather than white, because the style guide has no pure white in it.
GLOW = 'B.butter.0'

# id -> (label, hint, what clicking does). The ids are the tags in
# room(); anything tagged there but missing here is exported as a region
# with no label, which is the signal that it needs one.
MEANING = {
    'lamp':       ('Floor lamp', 'click to switch it off', 'toggle'),
    'curtain_r':  ('Curtains', 'click to draw them', 'toggle'),
    'curtain_l':  ('Curtains', 'click to draw them', 'toggle'),
    'computer':   ('Computer', 'the portfolio lives in here', None),
    'alarm_clock': ('Alarm clock', 'your time', None),
    'bookshelf':  ('Bookshelf', 'about me', None),
    'bed':        ('Bed', 'unmade, as usual', None),
    'sofa':       ('Sofa', 'sit down a minute', None),
    'desk':       ('Desk', 'where the work happens', None),
    'chair':      ('Chair', 'it swivels', None),
    'keyboard':   ('Keyboard', 'mechanical, obviously', None),
    'mug':        ('Mug', 'still warm', None),
    'mousepad':   ('Mouse', 'click to click', None),
    'bowl':       ('Food bowl', 'click to refill', None),
    'cat_bed':    ('Cat bed', "Cream's spot", None),
    'yarn':       ('Ball of yarn', 'click to roll it', None),
    'monstera':   ('Monstera', 'click to water it', None),
    'peonies':    ('Peonies', 'from the market', None),
    'corkboard':  ('Cork board', 'bits and pieces', None),
    'picture':    ('Picture', 'a sunset', None),
    'picture2':   ('Picture', 'a flower', None),
    'picture3':   ('Picture', 'a heart', None),
    'wall_shelf': ('Shelf', 'more books', None),
    'bedside':    ('Nightstand', None, None),
    'fairy':      ('Fairy lights', 'click to change colour', None),
    'window_r':   ('Window', None, None),
    'window_l':   ('Window', None, None),
    'desk_clock': ('Desk clock', 'click to change the hour', 'toggle'),
    'cat':        ('Cream', 'she is unimpressed', None),
}

# An object big enough that jumping would look silly gets a squish
# instead. The number is an area in pixels and it is the only judgement
# in this file: everything else is measured. It sits well clear of both
# groups - the largest hopper is the chair at about 7,500 and the
# smallest squisher is the sofa at about 20,000 - so redrawing something
# a little bigger or smaller will not flip it by accident.
BIG = 15000

# How much room to leave round an object while it is moving: the hop
# needs headroom above, the squash a pixel either side.
PAD_T, PAD_X, PAD_B = 10, 3, 3

# The heart a click pops, in the two palette colours the brief asks for.
HEARTS = (('pink', 'pink'), ('lilac', 'lilac'))

# Each switch: the state that makes the layer, and the state the base
# was rendered in. The page turns a layer on when the switch leaves its
# base value.
LAYERS = (
    ('lamp-off',         {'lamp': False}),
    ('curtain_r-closed', {'curtain_r': 'closed'}),
    ('curtain_l-closed', {'curtain_l': 'closed'}),
)


# ------------------------------------------------------------ small tools
def merge(surfaces):
    """One mask from however many surfaces an object was drawn in - the
    chair goes down in two passes, the curtains in two panels."""
    out = set()
    for s in surfaces:
        for y in range(s.h):
            row = y * s.w
            for x in range(s.w):
                if s.px[row + x] is not None:
                    out.add((x, y))
    return out


def bbox(pts):
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    return min(xs), min(ys), max(xs) - min(xs) + 1, max(ys) - min(ys) + 1


def rle(pts, x0, y0, w, h):
    """The mask as runs, one list per row: [start, length, start, ...].
    Small enough to ship as JSON and quick enough to hit-test against on
    every mousemove without touching a canvas."""
    rows = []
    for y in range(h):
        row, run = [], None
        for x in range(w):
            on = (x0 + x, y0 + y) in pts
            if on and run is None:
                run = x
            elif not on and run is not None:
                row += [run, x - run]
                run = None
        if run is not None:
            row += [run, w - run]
        rows.append(row)
    return rows


def outline(pts):
    """The ring one pixel outside the mask: every empty pixel with a set
    one beside it. Taken from the mask, so it is the object's true
    silhouette and not a rounded rectangle."""
    ring = set()
    for x, y in pts:
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1),
                       (1, 1), (1, -1), (-1, 1), (-1, -1)):
            p = (x + dx, y + dy)
            if p not in pts:
                ring.add(p)
    return ring


def crop(src, x0, y0, w, h):
    out = Surface(w, h)
    for y in range(h):
        for x in range(w):
            out.put(x, y, src.at(x0 + x, y0 + y))
    return out


def diff(base, other):
    """The pixels `other` has that `base` does not have the same of."""
    out = Surface(base.w, base.h)
    pts = []
    for y in range(base.h):
        row = y * base.w
        for x in range(base.w):
            c = other.px[row + x]
            if c != base.px[row + x]:
                out.px[row + x] = c
                pts.append((x, y))
    return out, pts


# ----------------------------------------------------------------- build
def one_hour(time, cat, shared):
    """Everything the page needs for the room at one hour of the day.

    Geometry does not change between the four - the same draws happen in
    the same places - so the masks, the outlines and the hit areas are
    worked out once, at the first hour, and handed back in `shared` for
    the rest to reuse. Only colour changes, so only the pictures are
    made four times."""
    R._CAPTURE = {}
    if shared is None:
        R._CLOCK = {}
    base = R.room(cat=cat, state={'time': time})
    captured, R._CAPTURE = R._CAPTURE, None

    masks = {}
    for tag, surfaces in captured.items():      # draw order, not sorted
        pts = merge(surfaces)
        if pts:
            masks[tag] = pts

    # The room again with every object hidden - used only to fill the
    # holes the objects leave, never for the rest of the picture.
    R._HIDE = frozenset(captured)
    hidden = R.room(cat=cat, state={'time': time})
    R._HIDE = frozenset()

    # Who owns each pixel: the last object to have drawn on it, which is
    # the one the finished room is showing there.
    owner = {}
    for tag in masks:                           # masks is in draw order
        for p in masks[tag]:
            owner[p] = tag

    backdrop = Surface(base.w, base.h)
    backdrop.px = list(base.px)
    for pts in masks.values():
        for x, y in pts:
            backdrop.put(x, y, hidden.at(x, y))

    write_png(os.path.join(OUT, 'room-%s.png' % time), base)
    write_png(os.path.join(OUT, 'backdrop-%s.png' % time), backdrop)
    sdir = os.path.join(OUT, 'sprite', time)
    if not os.path.isdir(sdir):
        os.makedirs(sdir)

    first = shared is None
    objects = []
    for tag in sorted(masks):
        surfaces, pts = captured[tag], masks[tag]
        x0, y0, w, h = bbox(pts)

        # The object on its own. Where the finished room is still
        # showing this object, the sprite takes the room's own pixel, so
        # putting it back is exact. Where something was painted over it
        # later, there is no such pixel to take and it falls back to
        # what obj() drew - those parts are hidden anyway, bar a sliver
        # while the thing is mid-hop.
        sheet = Surface(w, h)
        for one in surfaces:
            for y in range(h):
                for x in range(w):
                    if one.at(x0 + x, y0 + y) is not None:
                        p = (x0 + x, y0 + y)
                        sheet.put(x, y, base.at(*p) if owner[p] == tag
                                  else one.at(*p))
        write_png(os.path.join(sdir, tag + '.png'), sheet)

        if not first:
            continue
        ring = outline(pts)
        card = Surface(w + 2, h + 2)
        for x, y in ring:
            card.put(x - x0 + 1, y - y0 + 1, GLOW)
        write_png(os.path.join(OUT, 'outline', tag + '.png'), card)
        label, hint, action = MEANING.get(tag, (None, None, None))
        objects.append({
            'id': tag,
            'label': label or tag.replace('_', ' ').title(),
            'hint': hint,
            'action': action,
            'x': x0, 'y': y0, 'w': w, 'h': h,
            'motion': 'squish' if w * h > BIG else 'hop',
            'sprite': '%s.png' % tag,
            'outline': {'src': 'outline/%s.png' % tag,
                        'x': x0 - 1, 'y': y0 - 1},
            'rle': rle(pts, x0, y0, w, h),
        })

    if first:
        # Painter's order decides what the pointer hits when two objects
        # overlap: the one drawn last is the one in front, so the hit
        # test walks this list backwards. captured preserves draw order
        # in Python 3.7+, so take it from there rather than by depth.
        order = list(captured.keys())
        objects.sort(key=lambda o: order.index(o['id']))

        # Who overlaps whom, in draw order. While one object is moving
        # the page redraws its whole neighbourhood, so it needs to know
        # which objects share that patch of room and which side of this
        # one they were painted on.
        for n, o in enumerate(objects):
            box = (o['x'] - PAD_X, o['y'] - PAD_T,
                   o['x'] + o['w'] + PAD_X, o['y'] + o['h'] + PAD_B)
            back, front = [], []
            for m, other in enumerate(objects):
                if m == n:
                    continue
                if (other['x'] > box[2] or other['x'] + other['w'] < box[0]
                        or other['y'] > box[3]
                        or other['y'] + other['h'] < box[1]):
                    continue
                (back if m < n else front).append(other['id'])
            o['behind'], o['front'] = back, front
        shared = {'objects': objects, 'clock': R._CLOCK}
        R._CLOCK = None

    layers = {}
    for name, flip in LAYERS:
        st = dict(flip, time=time)
        d, pts = diff(base, R.room(cat=cat, state=st))
        if not pts:
            continue
        x0, y0, w, h = bbox(pts)
        write_png(os.path.join(OUT, 'layers', '%s-%s.png' % (time, name)),
                  crop(d, x0, y0, w, h))
        layers[name] = {'src': 'layers/%s-%s.png' % (time, name),
                        'x': x0, 'y': y0, 'w': w, 'h': h}

    # The stars come out as their own layers so the page can breathe
    # them in and out. Taken by rendering the same night with some of
    # the stars missing from the sky and keeping what differs, which is
    # exactly those stars.
    #
    # TWO layers, alternate stars in each, because one layer is one
    # opacity: every star in the sky then brightened and dimmed on the
    # same beat, which is not what a sky does. Two fields on offset
    # cycles read as stars twinkling independently, and still cost two
    # images rather than eighteen.
    stars = None
    if time == 'night':
        keep = R.STARS
        fields = []
        for half in (0, 1):
            R.STARS = tuple(p for n, p in enumerate(keep) if n % 2 != half)
            d, pts = diff(base, R.room(cat=cat, state={'time': time}))
            if pts:
                x0, y0, w, h = bbox(pts)
                src = 'layers/stars%d.png' % (half + 1)
                write_png(os.path.join(OUT, src), crop(d, x0, y0, w, h))
                fields.append({'src': src, 'x': x0, 'y': y0, 'w': w, 'h': h})
        R.STARS = keep
        if fields:
            stars = fields

    # The alarm clock's digits are drawn by the page, after the hour's
    # cast has already been applied to everything else, so they need the
    # cast applied to them here instead.
    col, t = R.CAST[time]
    ink = R.PALETTE[R.P('peri', 0)]
    if col:
        ink = R.mix(ink, col, t)

    # What the desk clock's hands read, as a 12-hour string, so the
    # tooltip can say it without a second copy of the hour table. It
    # had one, and the two drifted apart the moment the evening moved
    # off 6:30.
    hh, mm = R.HOUR[time]
    hour = {'face': '%d:%02d' % (hh % 12 or 12, mm),
            'base': 'room-%s.png' % time,
            'backdrop': 'backdrop-%s.png' % time,
            'sprites': 'sprite/%s/' % time,
            'layers': layers, 'ink': ink}
    if stars:
        hour['stars'] = stars
    return hour, shared


def build():
    for sub in ('', 'layers', 'outline', 'sprite'):
        d = os.path.join(OUT, sub)
        if not os.path.isdir(d):
            os.makedirs(d)

    cat = R.cream()                      # one cat, so every render matches

    # The heart, straight off the art's own 7x6 grid and in the room's
    # own colours, so the thing that pops on a click belongs to the same
    # picture as the thing that was clicked.
    grid = R.SMALL_HEART
    hearts = {}
    for name, role in HEARTS:
        hw, hh = len(grid[0]), len(grid)
        card = Surface(hw, hh)
        for y, row in enumerate(grid):
            for x, ch in enumerate(row):
                if ch == 'X':
                    card.put(x, y, R.P(role, 0 if y < 2 else 1))
        R.outline_by_material(card)
        write_png(os.path.join(OUT, 'heart-%s.png' % name), card)
        hearts[name] = {'src': 'heart-%s.png' % name, 'w': hw, 'h': hh}

    times, shared = {}, None
    for time in R.TIMES:
        times[time], shared = one_hour(time, cat, shared)

    data = {
        'canvas': {'w': R.CANVAS_W, 'h': R.CANVAS_H},
        'pad': {'t': PAD_T, 'x': PAD_X, 'b': PAD_B},
        'hearts': hearts,
        'clock': shared['clock'],
        'state': dict(R.STATE),
        'times': times,
        'objects': shared['objects'],
    }
    blob = json.dumps(data, separators=(',', ':'))
    with open(os.path.join(OUT, 'regions.json'), 'w') as f:
        f.write(blob)
    # The same data as a plain script. The page loads this rather than
    # fetching the JSON: a fetch needs a server, so the JSON alone meant
    # the room was blank from a file:// path and at the mercy of
    # whatever connect-src policy the page was embedded under. A script
    # tag has neither problem. The .json stays for reading by eye.
    with open(os.path.join(OUT, 'regions.js'), 'w') as f:
        f.write('window.ROOM_DATA = %s;\n' % blob)
    return data


if __name__ == '__main__':
    d = build()
    print('%s  %dx%d' % (OUT, d['canvas']['w'], d['canvas']['h']))
    print('%d objects, %d hours' % (len(d['objects']), len(d['times'])))
    for o in d['objects']:
        print('  %-12s %4d,%-4d %3dx%-3d  %-7s %s'
              % (o['id'], o['x'], o['y'], o['w'], o['h'],
                 o['motion'], o['label']))
