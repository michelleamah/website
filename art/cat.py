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
    for n, g in (('SIT', SIT), ('CURL', CURL)):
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


# ---------------------------------------------------------------- side head
# The side-view head, facing right: 8 columns (0 = back of the skull, 7 = the
# nose) by 8 rows. Head 1, rebuilt to the breed - a broad round skull, full
# cheeks, a blunt snout with almost no muzzle in front of the face, small
# rounded ears set wide and sunk into the fur with a one-pixel tuft at each
# tip, and a big round eye two rows tall.
HEAD_W, HEAD_H = 8, 8

HEADS = {
    '1': dict(
        note='1 - British Longhair: round skull, chubby cheeks, blunt snout',
        rows=['.t.cc.t.',        # ear tufts, set wide, crown fur between them
              '.ttcctt.',        # small rounded ears, sunk into the fur
              'ttcccctt',        # and merging into the crown
              'tcccccct',        # broad, round skull
              'ccccEEcc',        # the eye, as the front view has it: dark on
              'cccceecc',        # top, green under, two wide, two rows tall
              'tccccCCn',        # full cheek, blunt snout, nose at the tip
              '.tccccC.']),      # rounded jaw, no pointed chin
}

# (row, col) inside the head grid: the lit inside of the near ear, which the
# shading pass would otherwise flatten.
EAR_LIGHT = (1, 5)


def side_head(key, variant='A', pad=1):
    """Render one head shape on its own, shaded and outlined, for review."""
    g = HEADS[key]['rows']
    s = Surface(HEAD_W + pad * 2, HEAD_H + pad * 2)
    for y, row in enumerate(g):
        for x, ch in enumerate(row):
            if ch != '.':
                s.put(x + pad, y + pad, INK[ch])
    _shade(s, VARIANTS[variant])
    s.put(pad + EAR_LIGHT[1], pad + EAR_LIGHT[0], 'cat3')
    s.outline('ink')
    return s


# ---------------------------------------------------------------- side poses
# The walk and the stretch are composed, not hand-gridded, so they share one
# head, one body shape and one set of fur rules and cannot drift apart.
# Everything below is in cell columns before OX is added; the ground is row 15.
#
# She is a British Longhair, so the silhouette does the work: a cobby barrel
# of a body, legs about half the length they would be on a moggy and half
# buried in belly fur, a ruff that puffs forward under the chin, fluffy pants
# behind the hind legs, and a plumed tail at least as thick as a leg. The
# outline is never a clean curve - single-pixel tufts are hung off the chest,
# belly, rump, pants and tail so the edge reads as fur.
SIDE_HEAD = '1'


def _blit_head(s, hx, hy, blink=False, yawn=False):
    for y, row in enumerate(HEADS[SIDE_HEAD]['rows']):
        for x, ch in enumerate(row):
            if ch == '.':
                continue
            c = ch
            if blink and c in 'eE':
                c = 'c'
            s.put(OX + hx + x, hy + y, INK[c])
    if blink:                                   # one dark lid across the eye
        for x in (4, 5):
            s.put(OX + hx + x, hy + 5, 'ink')
    if yawn:                                    # mouth open under the snout
        for x in (5, 6):
            s.put(OX + hx + x, hy + 7, 'ink')


def _ear_light(s, hx, hy):
    """Put the inner ear back after _shade, which would flatten it."""
    r, c = EAR_LIGHT
    s.put(OX + hx + c, hy + r, 'cat3')


def _fill(s, spans, c='cat2'):
    for row, x0, x1 in spans:
        for x in range(x0, x1 + 1):
            s.put(OX + x, row, c)


def _tufts(s, pts, c='cat2'):
    """Single pixels hung off the silhouette, to break the outline up."""
    for row, x in pts:
        s.put(OX + x, row, c)


def _patch(s, spans, c):
    """Recolour a rounded area of coat, after the shading pass.

    Only pixels that are already coat change, so a patch can be written as a
    few spans without spilling past the silhouette. Patches, never strokes:
    a one-row run inside the body reads as a tabby stripe, not as fur.
    """
    for row, x0, x1 in spans:
        for x in range(x0, x1 + 1):
            if s.at(OX + x, row) in COAT:
                s.put(OX + x, row, c)


def _leg(s, x, top, near):
    """A short, thick leg: two columns, with a paw a pixel wider either side."""
    c = 'cat2' if near else 'cat1'
    for y in range(top, 15):
        s.put(OX + x, y, c)
        s.put(OX + x + 1, y, c)
    for i in range(-1, 2):                      # the paw, tufted at the toes
        s.put(OX + x + i, 15, 'cat3' if near else 'cat1')


# ---- walk -----------------------------------------------------------------
# A deep, round barrel: the topline is level with a slight rise over the
# shoulders and the belly hangs low, so there is very little daylight under
# her. The head sits straight on the shoulders with no visible neck.
WALK_BODY = [
    (5,  4, 10),       # topline, rising a little over the shoulder
    (6,  2, 11),
    (7,  1, 12),       # deep chest
    (8,  1, 12),
    (9,  1, 12),
    (10, 1, 12),       # round belly, hanging low over the legs
    (11, 1, 12),
    (12, 2, 11),
]

# The ruff: it puffs out forward and down from under the chin, in front of
# the chest, and is drawn after the head so it sits over the jaw.
WALK_RUFF = [
    (10, 10, 15),
    (11, 10, 15),
    (12, 10, 13),
]

# A plumed tail, three px thick the whole way, held up in a gentle curve that
# rounds over at the tip. It never narrows to a wire.
WALK_TAIL = [
    (9, 0, 2),         # the base, buried in the fur of the rump
    (8, 0, 2),
    (7, 0, 2),
    (6, 0, 2),
    (5, 0, 3),         # it thickens as it rises, never narrows
    (4, 0, 3),
    (3, 0, 3),
    (2, 1, 4),         # and leans gently forward at the plumed tip
    (1, 1, 4),
]
WALK_TAIL_TUFTS = [(8, 3), (6, 3), (4, 4), (2, 0), (1, 0), (3, 4)]

# Fluff along the body: rump and pants at the back, tufts under the belly.
WALK_PANTS = [(9, 0), (10, 0), (13, 0), (13, 1), (14, 1)]
WALK_BELLY = [(13, 3), (13, 9), (12, 13)]
# Depth comes from two rounded patches, not from strokes: a shadow curving
# along the underside of the belly, and the lightest cream over the ruff.
WALK_BELLY_SHADE = [(12, 3, 10), (11, 5, 8)]
WALK_RUFF_LIGHT = [(10, 12, 15), (11, 11, 15), (12, 11, 13)]

# (base x, near?, which diagonal pair). Near-front swings with far-back, so
# the two legs at one end start together and the stride pushes them apart.
WALK_LEGS = [
    (2, False, 0),       # far back
    (2, True,  1),       # near back
    (9, False, 1),       # far front
    (9, True,  0),       # near front
]


def walk(key, frame=0):
    f = frame % 4
    bob = (0, -1, 0, -1)[f]                     # up on the passing frames
    sway = (0, 1, 0, -1)[f]                     # the plume lags behind
    fluff = (0, 1, 0, 1)[f]                     # belly and tail fur bounce
    # The passing frames still split the pair by a pixel, so four legs read
    # as four legs instead of two.
    stride = ((2, -2), (1, -1), (-2, 2), (-1, 1))[f]

    s = Surface(CELL_W, CELL_H)
    for x, near, pair in WALK_LEGS:             # the far pair goes in first,
        if not near:                            # so the belly hides its tops
            _leg(s, x + stride[pair], 12 + bob, near)
    _fill(s, [(r + bob, a + (sway if r < 4 else 0), b + (sway if r < 4 else 0))
              for r, a, b in WALK_TAIL])
    _fill(s, [(r + bob, a, b) for r, a, b in WALK_BODY])
    for x, near, pair in WALK_LEGS:
        if near:
            _leg(s, x + stride[pair], 12 + bob, near)
    _blit_head(s, 10, 2 + bob)
    _fill(s, [(r + bob, a, b) for r, a, b in WALK_RUFF])
    _tufts(s, [(r + bob, x) for r, x in WALK_PANTS])
    _tufts(s, [(r + bob + fluff, x) for r, x in WALK_BELLY])
    _tufts(s, [(r + bob, x + (sway if r < 4 else 0))
               for r, x in WALK_TAIL_TUFTS])

    _shade(s, VARIANTS[key])
    for x, near, pair in WALK_LEGS:             # the near pair goes back in
        if near:                                # light: the shading pass runs
            _leg(s, x + stride[pair], 12 + bob, near)    # down the front leg
    _patch(s, [(r + bob, a, b) for r, a, b in WALK_BELLY_SHADE], 'cat1')
    _patch(s, [(r + bob, a, b) for r, a, b in WALK_RUFF_LIGHT], 'cat3')
    _ear_light(s, 10, 2 + bob)
    s.outline('ink')
    return s


# ---- stretch --------------------------------------------------------------
# A play bow: the fluffy rump high at the back, the chest down on the ground,
# the forelegs reaching forward flat - and the head carried up and looking
# forward, not resting on the floor.
STRETCH_BODY = [
    (4,  1,  5),       # the raised rump, as high as her head
    (5,  0,  6),
    (6,  0,  7),
    (7,  0,  8),
    (8,  0,  9),
    (9,  1, 10),       # the back slopes down from it
    (10, 2, 11),
    (11, 3, 12),
    (12, 5, 13),       # chest, low and wide on the ground
    (13, 7, 13),
    (14, 8, 13),
]
STRETCH_TAIL = [
    (6, 0, 2),
    (5, 0, 2),
    (4, 0, 3),
    (3, 0, 3),
    (2, 1, 4),
    (1, 1, 4),
]
STRETCH_TAIL_TUFTS = [(5, 3), (3, 4), (2, 0), (1, 0), (6, 8)]
STRETCH_PANTS = [(5, 7), (6, 8), (7, 9), (11, 2), (12, 2), (13, 4)]
STRETCH_RUFF = [(12, 9, 14), (13, 10, 14)]
STRETCH_BELLY_SHADE = [(14, 9, 12), (13, 10, 11), (11, 4, 5)]
STRETCH_RUFF_LIGHT = [(12, 10, 14), (13, 11, 14), (11, 10, 12)]


def stretch(key, frame=0):
    push = frame % 2                            # frame 2 reaches further
    s = Surface(CELL_W, CELL_H)
    # hind legs, short and straight under the raised rump
    _leg(s, 1, 12, False)
    _leg(s, 4, 12, True)
    _fill(s, [(r - push, a, b) for r, a, b in STRETCH_TAIL])
    _fill(s, STRETCH_BODY)
    # the head stays up and looking forward, not down on the floor
    _blit_head(s, 9, 4 + push, blink=bool(push), yawn=bool(push))
    _fill(s, STRETCH_RUFF)

    # forelegs reaching forward, flat along the ground past the chin
    for x in range(9, 16 + push):
        s.put(OX + x, 14, 'cat2')
        s.put(OX + x, 15, 'cat2')
    for x in range(14 + push, 17 + push):
        s.put(OX + x, 15, 'cat3')               # paws
    s.put(OX + 13 + push, 14, 'cat3')           # tuft over the near paw

    _tufts(s, STRETCH_PANTS)
    _tufts(s, [(r - push, x) for r, x in STRETCH_TAIL_TUFTS])
    _shade(s, VARIANTS[key])
    _leg(s, 4, 12, True)                        # keep the near hind leg light
    for x in range(14 + push, 17 + push):
        s.put(OX + x, 15, 'cat3')               # and the front paws
    _patch(s, STRETCH_BELLY_SHADE, 'cat1')
    _patch(s, STRETCH_RUFF_LIGHT, 'cat3')
    _ear_light(s, 9, 4 + push)
    s.outline('ink')
    return s
