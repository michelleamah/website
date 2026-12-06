"""Write an animated GIF.

There is no GIF writer in the standard library and nothing else here uses
a third-party one, so this is the format by hand: a palette, one image
per frame, and the LZW stream each image is packed into. It is small
because everything drawn here is already palette-indexed - a `Surface`
holds colour *names*, so the colour table is the names in order and the
pixels are their indices, with no quantising to do.

Per-frame delays are in milliseconds and rounded to the hundredths of a
second the format counts in. A delay the file cannot express (under
20 ms) is left at the caller's value and simply runs as fast as the
viewer allows.
"""

import struct

from pixel import PALETTE


def _lzw(data, bits):
    """Pack indices into GIF's variable-width LZW stream.

    Codes start one bit wider than the pixel depth and grow each time the
    dictionary fills, which is why the writer has to carry the current
    width rather than pack at a fixed size.
    """
    clear, end = 1 << bits, (1 << bits) + 1
    out, cur, nbits = bytearray(), 0, 0

    def emit(code, width):
        nonlocal cur, nbits
        cur |= code << nbits
        nbits += width
        while nbits >= 8:
            out.append(cur & 0xFF)
            cur >>= 8
            nbits -= 8

    table = {bytes([i]): i for i in range(1 << bits)}
    nxt, width = end + 1, bits + 1
    emit(clear, width)
    run = b''
    for px in data:
        nrun = run + bytes([px])
        if nrun in table:
            run = nrun
            continue
        emit(table[run], width)
        if nxt < 4096:
            table[nrun] = nxt
            nxt += 1
            if nxt > (1 << width) and width < 12:
                width += 1
        else:                               # the dictionary is full: start
            emit(clear, width)              # it over, as the format expects
            table = {bytes([i]): i for i in range(1 << bits)}
            nxt, width = end + 1, bits + 1
        run = bytes([px])
    if run:
        emit(table[run], width)
    emit(end, width)
    if nbits:
        out.append(cur & 0xFF)
    return bytes(out)


def _blocks(payload):
    """Cut a byte string into the 255-byte sub-blocks GIF stores it in."""
    out = bytearray()
    for k in range(0, len(payload), 255):
        chunk = payload[k:k + 255]
        out.append(len(chunk))
        out += chunk
    out.append(0)
    return bytes(out)


def write_gif(path, frames, delays, scale=1, bg=None):
    """`frames` are Surfaces of one size; `delays` their times in ms.

    Every colour name used across all the frames goes into one global
    table, so the frames differ only in their pixels. Anything a frame
    leaves empty is filled with `bg` - the first frame's own background
    if none is given - because a transparent index would let the frames
    show through one another.
    """
    w, h = frames[0].w * scale, frames[0].h * scale
    bg = bg or 'B.bg.1'
    names = [bg]
    for f in frames:
        for y in range(f.h):
            for x in range(f.w):
                c = f.at(x, y)
                if c is not None and c not in names:
                    names.append(c)
    bits = max(2, (len(names) - 1).bit_length())
    table = bytearray()
    for n in names:
        v = PALETTE[n]
        table += bytes(int(v[k:k + 2], 16) for k in (1, 3, 5))
    table += bytes(3 * ((1 << bits) - len(names)))
    idx = {n: i for i, n in enumerate(names)}

    out = bytearray(b'GIF89a')
    out += struct.pack('<HHBBB', w, h, 0xF0 | (bits - 1), 0, 0)
    out += table
    out += b'\x21\xFF\x0BNETSCAPE2.0\x03\x01\x00\x00\x00'   # loop forever
    for f, ms in zip(frames, delays):
        out += b'\x21\xF9\x04\x00' + struct.pack('<HB', int(round(ms / 10.0)),
                                                 0) + b'\x00'
        out += b'\x2C' + struct.pack('<HHHHB', 0, 0, w, h, 0)
        px = bytearray()
        for y in range(h):
            row = y // scale
            for x in range(w):
                c = f.at(x // scale, row)
                px.append(idx[c] if c is not None else 0)
        out += bytes([bits]) + _blocks(_lzw(px, bits))
    out += b'\x3B'
    with open(path, 'wb') as fh:
        fh.write(bytes(out))
    return path
