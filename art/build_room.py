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
    room.png              the room as it loads
    layers/<name>.png     what changes when a switch is thrown
    outline/<id>.png      the 1px hover outline, cropped to the object
    regions.json          ids, labels, boxes, hit masks, layer offsets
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
}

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
def build():
    for sub in ('', 'layers', 'outline'):
        d = os.path.join(OUT, sub)
        if not os.path.isdir(d):
            os.makedirs(d)

    cat = R.cream()                      # one cat, so every render matches

    R._CAPTURE = {}
    base = R.room(cat=cat)
    captured = R._CAPTURE
    R._CAPTURE = None
    write_png(os.path.join(OUT, 'room.png'), base)

    objects = []
    for tag, surfaces in sorted(captured.items()):
        pts = merge(surfaces)
        if not pts:
            continue
        x0, y0, w, h = bbox(pts)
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
            'outline': {'src': 'outline/%s.png' % tag,
                        'x': x0 - 1, 'y': y0 - 1},
            'rle': rle(pts, x0, y0, w, h),
        })

    # Painter's order decides what the pointer hits when two objects
    # overlap: the one drawn last is the one in front, so the hit test
    # walks this list backwards. captured preserves draw order in
    # Python 3.7+, so take it from there rather than sorting by depth.
    order = list(captured.keys())
    objects.sort(key=lambda o: order.index(o['id']))

    layers = {}
    for name, state in LAYERS:
        d, pts = diff(base, R.room(cat=cat, state=state))
        if not pts:
            continue
        x0, y0, w, h = bbox(pts)
        write_png(os.path.join(OUT, 'layers', name + '.png'),
                  crop(d, x0, y0, w, h))
        layers[name] = {'src': 'layers/%s.png' % name,
                        'x': x0, 'y': y0, 'w': w, 'h': h}

    data = {
        'canvas': {'w': base.w, 'h': base.h},
        'base': 'room.png',
        'state': dict(R.STATE),
        'layers': layers,
        'objects': objects,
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
    print('%d objects, %d layers' % (len(d['objects']), len(d['layers'])))
    for o in d['objects']:
        print('  %-12s %4d,%-4d %3dx%-3d  %s'
              % (o['id'], o['x'], o['y'], o['w'], o['h'], o['label']))
