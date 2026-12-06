"""Render a few pieces on their own, at 6x, on a plain ground.

A piece that reads in the room can still be wrong - the room hides a
great deal behind other furniture and behind the eye's willingness to
fill things in. On its own at six times there is nowhere for a bad join
or a floating shadow to go.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import iso                                                   # noqa: E402
from pixel import Surface, write_png                         # noqa: E402


def stage(draw, w=150, h=130, ox=70, oy=40, name='sprite', scale=6):
    s = Surface(w, h)
    s.rect(0, 0, w, h, iso.P('bg', 1))
    keep = (iso.OX, iso.OY)
    iso.OX, iso.OY = ox, oy
    try:
        draw(s)
    finally:
        iso.OX, iso.OY = keep
    p = os.path.join(HERE, '_review', name + '.png')
    write_png(p, s, scale)
    print('%s  %dx%d' % (p, w, h))


def desk_group(s):
    iso.obj(s, iso.chair, 1.1, 1.3, 'under')
    iso.contact(s, 0, 0, 3.6, 1)
    iso.obj(s, iso.desk, 0, 0, 3.6, 1)
    iso.glow(s, *iso.grid(1, 0, 6), bands=((17, 0.16), (11, 0.34)))
    iso.obj(s, iso.mug, 2, 0, 16, dy=2)
    iso.desk_shadow(s, 1, 0, 16, 10, 4, dy=-4)
    iso.obj(s, iso.computer, 1, 0, 16, dy=-4)
    iso.obj(s, iso.keyboard, 0.9, 0, 16, dy=6)
    iso.obj(s, iso.mousepad, 2.4, 0.2, 16, dy=4)
    iso.obj(s, iso.chair, 1.1, 1.3, 'back')


def sofa_group(s):
    iso.contact(s, 0, 0, 2, 3)
    iso.obj(s, iso.sofa, 0, 0, 3)


if __name__ == '__main__':
    stage(desk_group, 150, 120, 58, 44, 'sprite-desk')
    stage(sofa_group, 130, 110, 80, 46, 'sprite-sofa')
