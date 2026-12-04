"""The cat: an original British Longhair in a shell-chinchilla coat.

Not a blue cat - a pale cream body with soft grey-cream tipping along the back,
ears, face edges and tail, which is what the colour actually looks like.
Hand-authored grids, 18x16 inside a 20x16 cell.

Legend
    .  transparent   c  cream base     t  grey-cream tipping
    C  cream light   e  green eye      E  dark eyeliner / pupil
    n  nose          m  mouth          p  paw pad
"""

from pixel import Surface

CELL_W, CELL_H = 20, 16
OX = 1

INK = {
    '.': None, 'c': 'cat2', 'C': 'cat3', 't': 'cat1',
    'e': 'leaf2', 'E': 'ink', 'n': 'rose3', 'm': 'ink', 'p': 'rose2',
}

SIT = [
    '..tt.......tt.....',   # 0  ear tips
    '..tct.....tct.....',   # 1  tipped ear interiors
    '.ttttcccctttt.....',   # 2  tipping across the crown
    '.tcccCCCCccct.....',   # 3
    '.tccEEccEEcct.....',   # 4  upper liner
    '.tcceeCCeecct.....',   # 5  green eyes
    '.tccEEccEEcct.....',   # 6  lower liner
    '.tccccnnccct......',   # 7  short nose
    '.tcccmccmccct.....',   # 8  mouth
    '.ttccccccccttttt..',   # 9  body, tail joins at the hip
    '.tcccccccccccttcc.',   # 10
    '.tcccccccccccttcc.',   # 11
    '.tcccccccccccttcc.',   # 12
    '.tcccccccccccttcc.',   # 13
    '.tcCCccccCCcctttc.',   # 14 front paws
    '.ttcccccccctt.ttc.',   # 15
]

CURL = [
    '..................',   # 0
    '..................',   # 1
    '...tt........tt...',   # 2  folded ears
    '...tct......tct...',   # 3
    '..tcccttttttccct..',   # 4  tipping along the back
    '.tccEEccccccccctt.',   # 5  eyes shut
    '.tccncccccccccccCt',   # 6  nose
    '.tcccccccccccccccT',   # 7
    '.tccccccccccccccct',   # 8
    '.ttccccccccccccccT',   # 9
    '..tccccccccccccCt.',   # 10 tail wraps round the front
    '..ttccccccccccCtt.',   # 11
    '...tttcccccctttt..',   # 12
    '.....tttttttt.....',   # 13
    '..................',   # 14
    '..................',   # 15
]

STRETCH = [
    '..................',   # 0
    '...............tt.',   # 1  tail straight up
    '...............tc.',   # 2
    '...............tc.',   # 3
    '...............tc.',   # 4
    '..tt...........tc.',   # 5  ears, head down low
    '..tcc..........tc.',   # 6
    '.tccccttttttttttc.',   # 7  long back
    '.tcEEcccccccccccct',   # 8
    '.tceecccccccccccct',   # 9
    '.tccncccccccccccct',   # 10
    '.tccccccccccccccct',   # 11
    '.ttcccccccccccccct',   # 12
    '..tCCccccccccCCct.',   # 13 front legs reaching
    '..tCCtt....ttCCt..',   # 14
    '..................',   # 15
]

WALK_A = [
    '..................',   # 0
    '..............tt..',   # 1  ears
    '.tt..........tcc..',   # 2  tail
    '.tc.........tccccT',   # 3  head
    '.tc.......tccEEcct',   # 4
    '..tc......tcceecct',   # 5
    '..tcttttttcccnccct',   # 6
    '..tcccccccccmcccct',   # 7  body
    '.tcccccccccccccct.',   # 8
    '.tccccccccccccct..',   # 9
    '.ttccccccccccct...',   # 10
    '..tcccccccccct....',   # 11
    '..tCct....tCcct...',   # 12 legs
    '..tCt......tCct...',   # 13
    '..CC........CC....',   # 14 paws
    '..................',   # 15
]

WALK_B = [
    '..................',   # 0
    '..............tt..',   # 1
    '..tt.........tcc..',   # 2
    '..tc........tccccT',   # 3
    '..tc......tccEEcct',   # 4
    '..tc......tcceecct',   # 5
    '..tcttttttcccnccct',   # 6
    '..tcccccccccmcccct',   # 7
    '.tcccccccccccccct.',   # 8
    '.tccccccccccccct..',   # 9
    '.ttccccccccccct...',   # 10
    '..tcccccccccct....',   # 11
    '...tCcct..tCct....',   # 12 legs mid-stride
    '...tCct....tCt....',   # 13
    '...CC.......CC....',   # 14
    '..................',   # 15
]

VARIANTS = {
    'A': dict(name='A - round',
              note='Lightest tipping and a wide face. Reads youngest.',
              tip='cat1', light=True, eye=None, tail=0),
    'B': dict(name='B - classic',
              note='Truest to the breed: clear tipping down the back and tail.',
              tip='cat1', light=False, eye=None, tail=1),
    'C': dict(name='C - fluffiest',
              note='Softest tipping, biggest eyes and the thickest tail.',
              tip='cat2', light=True, eye='big', tail=2),
}


def _check():
    for n, g in (('SIT', SIT), ('CURL', CURL), ('STRETCH', STRETCH),
                 ('WALK_A', WALK_A), ('WALK_B', WALK_B)):
        if len(g) != 16:
            raise ValueError('%s has %d rows, expected 16' % (n, len(g)))
        for i, r in enumerate(g):
            if len(r) != 18:
                raise ValueError('%s row %d is %d wide, expected 18: %r'
                                 % (n, i, len(r), r))


_check()


def _draw(key, rows, blink=False, dy=0, tailshift=0):
    V = VARIANTS[key]
    s = Surface(CELL_W, CELL_H)
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch == '.':
                continue
            c = ch
            if c == 't':
                c = 'T' if V['tip'] == 'cat2' else 't'
            if blink and c in 'eE':
                c = 'E' if c == 'E' else 'c'
            if c == 'C' and not V['light']:
                c = 'c'
            col = 'cat2' if c == 'T' else INK[c]
            dx = tailshift if x >= 14 else 0
            s.put(OX + x + dx, y + dy, col)
    if blink:                                   # one dark lid across each eye
        for y, row in enumerate(rows):
            if 'e' not in row:
                continue
            for x, ch in enumerate(row):
                if ch == 'e':
                    s.put(OX + x, y + dy, 'ink')
            break
    if V['eye'] == 'big':                       # widen the eyes by a pixel
        for y, row in enumerate(rows):
            for x, ch in enumerate(row):
                if ch == 'e' and not blink:
                    s.put(OX + x - 1, y + dy, 'leaf1')
    _shade(s, V)
    s.outline('ink')
    return s


COAT = ('cat1', 'cat2', 'cat3')


def _shade(s, V):
    """Three-tone the coat by region.

    The real shell-chinchilla colour is very low contrast, so the tipping only
    reads if it covers a whole region rather than a single edge pixel: darker
    cream over the crown, back and tail, lighter cream down the chest.
    """
    depth = 2 if V['tip'] == 'cat1' else 1
    body = [(x, y) for y in range(s.h) for x in range(s.w)
            if s.at(x, y) in COAT]
    if not body:
        return
    xs = [p[0] for p in body]
    lo_x, hi_x = min(xs), max(xs)

    for x in range(lo_x, hi_x + 1):             # tipping over the top
        run = 0
        for y in range(s.h):
            if s.at(x, y) in COAT:
                s.put(x, y, 'cat1')
                run += 1
                if run >= depth:
                    break
            elif s.at(x, y) is not None:
                break

    for y in range(s.h):                        # and down the back
        run = 0
        for x in range(hi_x, lo_x - 1, -1):
            if s.at(x, y) in COAT:
                s.put(x, y, 'cat1')
                run += 1
                if run >= depth:
                    break
            elif s.at(x, y) is not None:
                break

    for y in range(s.h):                        # chest catches the light
        run = 0
        for x in range(lo_x, hi_x + 1):
            c = s.at(x, y)
            if c == 'cat2':
                s.put(x, y, 'cat3')
                run += 1
                if run >= 2:
                    break
            elif c is not None and c != 'cat1':
                break


def sit(key, frame=0, expr='open', tail=0):
    V = VARIANTS[key]
    return _draw(key, SIT, blink=(expr == 'closed'),
                 dy=(1 if frame == 1 else 0),
                 tailshift=tail + (V['tail'] and 0))


def curl(key, frame=0):
    return _draw(key, CURL, dy=(1 if frame == 1 else 0))


def stretch(key, frame=0):
    return _draw(key, STRETCH, dy=frame)


def walk(key, frame=0):
    g = (WALK_A, WALK_B, WALK_A, WALK_B)[frame % 4]
    return _draw(key, g, dy=(0 if frame % 2 == 0 else 1))


def sheet(key):
    frames = [
        sit(key, 0), sit(key, 1), sit(key, 0, expr='closed'), sit(key, 0, tail=1),
        curl(key, 0), curl(key, 1),
        stretch(key, 0), stretch(key, 1),
        walk(key, 0), walk(key, 1), walk(key, 2), walk(key, 3),
    ]
    out = Surface(CELL_W * len(frames), CELL_H)
    for i, f in enumerate(frames):
        out.blit(f, i * CELL_W, 0)
    return out


LABELS = ['sit', 'breathe', 'blink', 'tail flick', 'curl', 'curl 2',
          'stretch', 'stretch 2', 'walk 1', 'walk 2', 'walk 3', 'walk 4']
