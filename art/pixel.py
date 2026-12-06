"""Minimal pixel-art toolkit: palette, drawing surface, PNG writer.

Standard library only - no Pillow, no build step. Every sprite in this project
is built from the 43-colour palette below, so the whole room stays coherent.
"""

import zlib
import struct

# ---------------------------------------------------------------- palette
# 43 colours, grouped as shadow -> base -> highlight ramps.
# (32 approved, plus a 4th skin tone, a blush, a dark eye, a terracotta
# a three-step cream for the sweater, and a daylight set for the room.)
PALETTE = {
    'ink':    '#0c0a16',   # outlines, deepest shadow
    'paper':  '#f4f0ff',   # hover outline, brightest text

    'wall1':  '#1a1430',   # wall purple
    'wall2':  '#262046',
    'wall3':  '#342a5e',
    'wall4':  '#453878',

    'floor1': '#2b1e2e',   # floor wood
    'floor2': '#4a3642',
    'floor3': '#654c58',
    'floor4': '#8a6a76',   # the same boards with the curtains open

    'day1':   '#4e4274',   # the wall in daylight: shadow -> base ->
    'day2':   '#6f62a0',   # highlight. The night wall is wall1-4; the room
    'day3':   '#9b8fc4',   # swaps the shell to these and leaves the rest.

    'rose1':  '#5e2340',   # rug + pink sweater
    'rose2':  '#8e3a5d',
    'rose3':  '#c25f84',
    'rose4':  '#e897b0',

    'cyan1':  '#133f55',   # screens + blue sweater
    'cyan2':  '#1f6f8c',
    'cyan3':  '#35a8c4',
    'cyan4':  '#7fe3ee',

    'warm1':  '#5c3418',   # lamp, glow, wood accents
    'warm2':  '#9c6326',
    'warm3':  '#d99a46',
    'warm4':  '#ffe2a3',

    'skin0':  '#a87454',   # skin: darkest -> highlight
    'skin1':  '#d29c74',
    'skin2':  '#efc29a',
    'skin3':  '#fbe0c4',
    'blush':  '#e8a0a0',

    'hair1':  '#3b2419',   # warm medium-brown hair: shadow -> highlight
    'hair2':  '#6d4630',
    'hair3':  '#9d6a46',
    'eye':    '#241614',   # kept dark as the hair warmed, so eyes stay black

    'rust':   '#a8452e',   # terracotta accent

    'cream1': '#7e7060',   # cream sweater: shadow -> highlight. Greyed
    'cream2': '#c3b49c',   # off the warm skin ramp on purpose, so the
    'cream3': '#e8dcc6',   # hands and neck still read against it.

    'cat1':   '#a89384',   # shaded-cream cat coat
    'cat2':   '#ece0d2',
    'cat3':   '#fdf6ec',

    'leaf1':  '#2f6b4a',   # plant green (also the cat's eyes)
    'leaf2':  '#58a471',
}


def _rgb(name):
    h = PALETTE[name].lstrip('#')
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


RGB = {k: _rgb(k) for k in PALETTE}


def register(name, hexv):
    """Add a colour at run time.

    The isometric room carries a whole palette per variation, which would
    swamp the list above, so those are registered by their module instead
    and named '<variation>.<role>.<step>'.
    """
    PALETTE[name] = hexv
    RGB[name] = _rgb(name)
    return name


# ---------------------------------------------------------------- surface
class Surface(object):
    """A grid of palette-colour names. None means transparent."""

    def __init__(self, w, h):
        self.w = int(w)
        self.h = int(h)
        self.px = [None] * (self.w * self.h)

    # -- basics ---------------------------------------------------------
    def put(self, x, y, c):
        x = int(x); y = int(y)
        if c is None or x < 0 or y < 0 or x >= self.w or y >= self.h:
            return
        self.px[y * self.w + x] = c

    def at(self, x, y):
        x = int(x); y = int(y)
        if x < 0 or y < 0 or x >= self.w or y >= self.h:
            return None
        return self.px[y * self.w + x]

    def rect(self, x, y, w, h, c):
        for j in range(int(h)):
            for i in range(int(w)):
                self.put(x + i, y + j, c)

    def hline(self, x, y, w, c):
        self.rect(x, y, w, 1, c)

    def vline(self, x, y, h, c):
        self.rect(x, y, 1, h, c)

    def row(self, cx, y, half, c):
        """Fill a horizontal span centred on cx: cx-half .. cx+half."""
        for x in range(int(cx - half), int(cx + half) + 1):
            self.put(x, y, c)

    # -- compositing ----------------------------------------------------
    def blit(self, src, ox, oy, flip=False):
        for y in range(src.h):
            for x in range(src.w):
                c = src.at(x, y)
                if c is None:
                    continue
                sx = (src.w - 1 - x) if flip else x
                self.put(ox + sx, oy + y, c)

    def sub(self, x, y, w, h):
        s = Surface(w, h)
        for j in range(h):
            for i in range(w):
                s.put(i, j, self.at(x + i, y + j))
        return s

    def flipped(self):
        s = Surface(self.w, self.h)
        s.blit(self, 0, 0, flip=True)
        return s

    def shifted(self, dx, dy):
        s = Surface(self.w, self.h)
        s.blit(self, dx, dy)
        return s

    # -- effects --------------------------------------------------------
    def outline(self, c='ink'):
        """Wrap the silhouette in a 1px outline (4-neighbour)."""
        edge = []
        for y in range(self.h):
            for x in range(self.w):
                if self.at(x, y) is not None:
                    continue
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    n = self.at(x + dx, y + dy)
                    if n is not None and n != c:
                        edge.append((x, y))
                        break
        for x, y in edge:
            self.put(x, y, c)
        return self

    def replace(self, old, new):
        for i, v in enumerate(self.px):
            if v == old:
                self.px[i] = new
        return self

    def bounds(self):
        xs, ys = [], []
        for y in range(self.h):
            for x in range(self.w):
                if self.at(x, y) is not None:
                    xs.append(x); ys.append(y)
        if not xs:
            return None
        return (min(xs), min(ys), max(xs), max(ys))


# ---------------------------------------------------------------- PNG out
def _chunk(tag, data):
    return (struct.pack('>I', len(data)) + tag + data +
            struct.pack('>I', zlib.crc32(tag + data) & 0xffffffff))


def write_png(path, surf, scale=1):
    """Write an RGBA8 PNG. scale must be a whole number (nearest-neighbour)."""
    scale = int(scale)
    w, h = surf.w * scale, surf.h * scale
    raw = bytearray()
    for y in range(h):
        raw.append(0)                      # filter: none
        sy = y // scale
        for x in range(w):
            c = surf.at(x // scale, sy)
            if c is None:
                raw += b'\x00\x00\x00\x00'
            else:
                r, g, b = RGB[c]
                raw += bytes((r, g, b, 255))
    out = b'\x89PNG\r\n\x1a\n'
    out += _chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 6, 0, 0, 0))
    out += _chunk(b'IDAT', zlib.compress(bytes(raw), 9))
    out += _chunk(b'IEND', b'')
    with open(path, 'wb') as f:
        f.write(out)
    return len(out)


def sheet(frames, cols=None):
    """Pack equal-sized frames into one surface, left to right."""
    if not frames:
        raise ValueError('no frames')
    cw, ch = frames[0].w, frames[0].h
    cols = cols or len(frames)
    rows = (len(frames) + cols - 1) // cols
    s = Surface(cw * cols, ch * rows)
    for i, f in enumerate(frames):
        if f.w != cw or f.h != ch:
            raise ValueError('frame %d is %dx%d, expected %dx%d'
                             % (i, f.w, f.h, cw, ch))
        s.blit(f, (i % cols) * cw, (i // cols) * ch)
    return s
