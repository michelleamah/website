"""Michelle's sprite: four separately drawn views on one walk sheet.

Each direction is its own drawing - front, back and profile are not the same
head reused. Cells are 32x48, which is what 3x4 eyes set one eye-width apart
need in order to stay readable.

The profile comes in two hair versions: A (hair down) and B (high ponytail).
Both share the same face, so they read as the same person.

Grid legend
    .  transparent      s  skin base        e  eye
    1  hair shadow      S  skin highlight   w  eye highlight
    2  hair base        h  skin shadow      m  mouth
    3  hair highlight   d  skin darkest     b  blush
                        k  hair clip
"""

from pixel import Surface

CELL_W, CELL_H = 32, 48
LEGS_TOP, SHOE_TOP = 38, 45

SWEATERS = {                      # (shadow, base, highlight)
    'cream': ('cream1', 'cream2', 'cream3'),
    'pink':  ('rose1', 'rose2', 'rose3'),
}

INK = {
    '.': None, '1': 'hair1', '2': 'hair2', '3': 'hair3',
    'd': 'skin0', 'h': 'skin1', 's': 'skin2', 'S': 'skin3',
    'e': 'eye', 'w': 'paper', 'm': 'eye', 'b': 'blush',
    'k': 'rose4',
}


def sym(outer, mid=''):
    """Left half + centre + mirrored left half, so a row cannot drift."""
    return outer + mid + outer[::-1]


def C(row):
    """Centre a row in the 32px cell."""
    pad = (CELL_W - len(row)) // 2
    return '.' * pad + row + '.' * (CELL_W - len(row) - pad)


# ---------------------------------------------------------------- front
# Face is 14 wide. Eyes are 3 wide at face columns 2-4 and 9-11 - one
# eye-width apart - each with a single highlight pixel on the lit side.
_F = [
    (2,  sym('2222')),
    (3,  sym('223333')),
    (4,  sym('22333333')),
    (5,  sym('22333333', '11')),
    (6,  sym('223333333', '11')),
    (7,  sym('223', '33333311333333')),
    (8,  sym('223', '3333ssssss3333')),      # forehead appears; the bang is
    (9,  sym('223', '333ssssssss333')),      # laid on afterwards from BANGS
    (10, sym('223', '33ssssssssss33')),
    (11, sym('223', '3ssssssssssss3')),
    (12, sym('223', 'ss111ssss111ss')),      # brows
    (13, sym('223', 'ssweessssweess')),      # eyes, 4 rows
    (14, sym('223', 'sseeesssseeess')),
    (15, sym('223', 'sseeesssseeess')),
    (16, sym('223', 'sseeesssseeess')),
    (17, sym('223', 'sshhhsssshhhss')),      # lower lids
    (18, sym('223', 'sssssshhssssss')),      # nose shadow
    (19, sym('223', 'sbbsssmmsssbbs')),      # mouth + blush, 2px a cheek
    (20, sym('223', 'hssssssssssssh')),
    (21, sym('22333', 'hhsssssshh')),        # the jaw rounds off inside a
    (22, sym('2233333', 'hhhhhh')),          # hair edge that does not step
    (23, sym('2233333333')),                 # in with it
    (24, sym('22333222', 'ssss')),           # neck; the hair carries straight
    (25, sym('2233322', 'shhhhs')),          # past it with no notch
    # Below the shoulders the hair falls straight down BEHIND the body, so
    # only its edges show either side - x6..8 and x23..25, the same columns
    # it occupies beside the face. One continuous fall, no flare, no gap.
    (26, sym('222', '.' * 14)),
    (27, sym('222', '.' * 14)),
    (28, sym('222', '.' * 14)),
    (29, sym('222', '.' * 14)),
    (30, sym('222', '.' * 14)),
    (31, sym('222', '.' * 14)),
    (32, sym('222', '.' * 14)),
    (33, sym('222', '.' * 14)),
    (34, sym('22', '.' * 14)),
    (35, sym('2', '.' * 14)),
]

# A few odd pixels so the two ends do not finish on the same blunt line.
_FRONT_TIPS = [(34, 6), (35, 24)]

# Lighter strands on the front view's hair, as (row, offset from centre 16),
# so the mass is not a flat helmet. Same idea as _BACK_STREAKS.
# The darker brown laid in right behind the neck, so the hair between the
# jaw and the shoulders reads as falling behind her rather than as a block.
_FRONT_NAPE = [(23, 12), (23, 19), (24, 13), (24, 18), (25, 12), (25, 19)]

_FRONT_STREAKS = [
    (13, -9), (14, -9), (15, -10), (16, -10),
    (13, 8), (14, 8), (15, 9), (16, 9),
    (19, -10), (20, -10), (21, -9),
    (19, 9), (20, 9), (21, 8),
    (26, -9), (27, -9), (28, -10), (29, -10),
    (26, 8), (27, 8), (28, 9), (29, 9),
    (31, -10), (32, -9),
    (31, 9), (32, 8),
]

# The clip sits in the hair above the ear, on her left as we look at her.
_FRONT_BOW = [(8, 8, 'rose3'), (8, 9, 'rose4'), (8, 10, 'rose3'),
              (7, 9, 'rose4'), (9, 9, 'rose3')]

# ---------------------------------------------------------------- bangs
# Three curtain-bang shapes to choose between. Each is laid on top of a bare
# forehead, so swapping one for another changes nothing else.
#
#   front      (row, x) for the RIGHT half only; the left half is mirrored
#              about the cell centre as x -> 31 - x
#   front_hi   the one-pixel highlight running along the inside of the curve
#   side       (grid y, grid x) in the profile's own frame
#   side_hi    highlight along the top of the arc
#   side_lo    the skin pixel under the arc, shaded so the bang reads lifted
#
# A and its side arc are the same length and the same curve; B is longer and
# swoops wider; C is thicker and stops higher.
BANGS = {
    'A': dict(
        front=[(8, 17), (8, 18), (9, 18), (9, 19), (10, 19), (10, 20),
               (11, 20), (11, 21), (12, 21), (12, 22), (13, 21), (13, 22),
               (14, 22), (15, 22)],
        front_hi=[(8, 17), (9, 18), (10, 19), (11, 20), (12, 21), (13, 21),
                  (14, 22), (15, 22)],
        side=[(5, 15), (5, 16), (6, 14), (6, 15), (7, 13), (7, 14),
              (8, 12), (8, 13), (9, 11), (9, 12), (10, 10), (10, 11),
              (11, 10), (11, 11)],
        side_hi=[(5, 16), (6, 15), (7, 14), (8, 13), (9, 12), (10, 11),
                 (11, 11)],
        side_lo=[(7, 15), (8, 14), (9, 13), (10, 12), (11, 12)],
        note='A - short arch, ends at the cheekbone'),
    'B': dict(
        front=[(8, 18), (8, 19), (9, 19), (9, 20), (10, 20), (10, 21),
               (11, 21), (11, 22), (12, 22), (13, 22), (14, 22), (15, 22),
               (16, 22), (17, 22), (18, 22)],
        front_hi=[(8, 18), (9, 19), (10, 20), (11, 21), (12, 22), (14, 22),
                  (16, 22), (18, 22)],
        side=[(4, 16), (4, 17), (5, 15), (5, 16), (6, 14), (6, 15),
              (7, 13), (7, 14), (8, 12), (8, 13), (9, 11), (9, 12),
              (10, 10), (10, 11), (11, 10), (11, 11), (12, 10), (12, 11)],
        side_hi=[(4, 17), (5, 16), (6, 15), (7, 14), (8, 13), (9, 12),
                 (10, 11), (11, 11), (12, 11)],
        side_lo=[(6, 16), (7, 15), (8, 14), (9, 13), (10, 12), (11, 12)],
        note='B - long swoop, past the eye to the jaw'),
    'C': dict(
        front=[(8, 17), (8, 18), (8, 19), (9, 18), (9, 19), (9, 20),
               (10, 19), (10, 20), (10, 21), (11, 20), (11, 21), (11, 22),
               (12, 21), (12, 22), (13, 22)],
        front_hi=[(8, 17), (9, 18), (10, 19), (11, 20), (12, 21), (13, 22)],
        side=[(5, 14), (5, 15), (5, 16), (6, 14), (6, 15), (6, 16),
              (7, 12), (7, 13), (7, 14), (8, 11), (8, 12), (8, 13),
              (9, 10), (9, 11), (9, 12), (10, 10), (10, 11),
              (11, 10), (11, 11), (12, 10), (12, 11)],
        side_hi=[(5, 16), (6, 16), (7, 14), (8, 13), (9, 12), (10, 11),
                 (11, 11), (12, 11)],
        side_lo=[(7, 15), (8, 14), (9, 13), (10, 12), (11, 12)],
        note='C - thick and short, stops above the brow'),
}
BANG = 'C'                       # the one the sheets are built with

# ---------------------------------------------------------------- back
# No face. The skull follows the front view's own silhouette - 8, 12, 16, 18
# then 20 px wide, rows 2 to 20 - so the two heads are the same size. Below
# that the hair simply keeps falling: it narrows a little at the nape, swells
# past the shoulders and tapers out at row 35, the same length as the side
# view's drape.
_B = [
    (2,  sym('2222')),                       # 8  px, as the front
    (3,  sym('223333')),                     # 12
    (4,  sym('22333333')),                   # 16
    (5,  sym('22333333', '11')),             # 18  the centre part
    (6,  sym('223333333', '11')),            # 20
    (7,  sym('223333333', '11')),
    (8,  sym('223333333', '11')),
    (9,  sym('222222233', '22')),            # the part fades below the crown
    (10, sym('2' * 10)),
    (11, sym('2' * 10)),
    (12, sym('2' * 10)),
    (13, sym('2' * 10)),
    (14, sym('2' * 10)),
    (15, sym('2' * 10)),
    (16, sym('2' * 10)),
    (17, sym('2' * 10)),
    (18, sym('2' * 10)),
    (19, sym('2' * 10)),
    (20, sym('2' * 10)),
    (21, sym('2' * 9)),                      # drawing in at the nape, where
    (22, sym('2' * 9)),                      # the front view's jaw narrows
    (23, sym('2' * 9)),
    (24, sym('2' * 9)),
    (25, sym('2' * 10)),
    (26, sym('2' * 11)),                     # and spreading over the back
    (27, sym('2' * 11)),
    (28, sym('2' * 11)),
    (29, sym('2' * 11)),
    (30, sym('2' * 11)),
    (31, sym('2' * 10)),
    (32, sym('2' * 9)),
    (33, sym('2' * 8)),
    (34, sym('2' * 6)),
    (35, sym('2' * 4)),                      # the ends
]

# The clip, mirrored from the front view: same row, other side of centre.
_BACK_CLIP = [(8, 21, 'rose3'), (8, 22, 'rose4'), (8, 23, 'rose3'),
              (7, 22, 'rose4'), (9, 22, 'rose3')]

# Where the lighter strands sit, as (row, offset from centre x=16). Placed by
# hand and deliberately uneven, so the mass reads as separate falls of hair
# rather than one flat blob.
_BACK_STREAKS = [
    # three falls on the left of the part
    (10, -7), (11, -7), (12, -7), (13, -8), (14, -8), (15, -8),
    (12, -3), (13, -3), (14, -3), (15, -3), (16, -4), (17, -4),
    (20, -6), (21, -6), (22, -6), (23, -6), (24, -5),
    (26, -8), (27, -8), (28, -8), (29, -8), (30, -8),
    (27, -3), (28, -3), (29, -3), (30, -4), (31, -4),
    # and three on the right
    (10, 5), (11, 5), (12, 5), (13, 6), (14, 6), (15, 6),
    (19, 3), (20, 3), (21, 3), (22, 4), (23, 4),
    (26, 6), (27, 6), (28, 7), (29, 7), (30, 7),
    (31, 2), (32, 2), (33, 1),
]

# ---------------------------------------------------------------- profile
# The profile is derived from the front view rather than drawn freehand, so
# the two line up when you lay a ruler across them. The front head measures
# 20 px wide (cell columns 6..25) and 22 rows tall (rows 2..23), with the
# eyes on rows 13..16, the chin bottom on row 22 and the shoulders on row 26.
#
# The profile grid uses the same numbers: PROF_OX + 0 is cell column 6 and
# PROF_OX + 19 is cell column 25, oy + 0 is row 2.  Grid row g is cell row
# g + 2, so the feature rows are brow g10, eyes g11..g14, nose g15..g16,
# blush g17, chin bottom g20, neck g22..g23.
#
# Across the head: the hair mass takes grid 0..11 and the face grid 12..19 -
# 8 of the 20 columns, 40% - with the nose the one pixel that pokes out past
# the skull, at grid 20.
PROF_W = 21
PROF_OX = 6
PROF_OY = 2

_PROF_HEAD = [
    (6,  '22222222'),                   # g0  row 2   crown
    (4,  '222222222222'),               # g1  row 3
    (2,  '2222222222222222'),           # g2  row 4
    (1,  '222222222222222222'),         # g3  row 5
    (0,  '22222222222222222222'),       # g4  row 6   full width, as the front
    (0,  '22222222222222222222'),       # g5  row 7
    (0,  '22222222222222222222'),       # g6  row 8   the bang leaves the mass
    # Curtain bangs, in profile: the lock runs forward and down off the top
    # of the forehead, reaches furthest out over the brow, then sweeps back
    # The bare forehead and temple: the bang is NOT baked in here, it is laid
    # on afterwards from BANGS, so the shape can be swapped.
    (0,  '22222222222sssssssSS'),       # g7  row 9   hairline pulled back to
    (0,  '22222222222sssssssSS'),       # g8  row 10  grid 10, so the temple
    (0,  '2222222222ssssssssSS'),       # g9  row 11  shows under the bang
    (0,  '2222222222ssss111sSS'),       # g10 row 12  brow
    (0,  '222222222222ssweessS'),       # g11 row 13  eye: 3 wide at grid
    (0,  '222222222222sseeessS'),       # g12 row 14  14..16, as the front view,
    # The ear: a 2x3 notch cut into the hairline at grid 10..11, with a dark
    # fold of hair at grid 9 where the hair tucks in behind it.
    (0,  '2222222221sssseeessS'),       # g13 row 15  grown back not forward, so
    (0,  '2222222221hssseeessS'),       # g14 row 16  two px of cheek remain
    (0,  '2222222221sssshhhssSS'),      # g15 row 17  lower lid; lit nose tip
    (0,  '222222222222ssssssSSh'),      # g16 row 18  shadow under the nose
    (0,  '222222222222ssbbsssS'),       # g17 row 19  blush, no mouth
    (0,  '222222222222sssssssS'),       # g18 row 20
    (1,  '22222222222ssssssh'),         # g19 row 21  jaw rounds, as the front
    (2,  '2222222222sshhhh'),           # g20 row 22  chin bottom
    (3,  '222222222sshh'),              # g21 row 23
    (5,  '2222222shh'),                 # g22 row 24  neck
    (5,  '2222222shh'),                 # g23 row 25
]

_PROF_A = _PROF_HEAD
_PROF_B = _PROF_HEAD

# Version A: the loose hair, same length as the back view - down the back of
# the head, swelling past the shoulder, ending around row 35. Rows are
# (grid y, x0, length); x may sit left of the head.
_HAIR_DOWN = [
    (8, -1, 2), (9, -1, 2), (10, -2, 3), (11, -2, 3), (12, -2, 3),
    (13, -2, 3), (14, -2, 3), (15, -2, 3), (16, -2, 3), (17, -2, 3),
    (18, -2, 3), (19, -2, 4), (20, -2, 6), (21, -2, 8), (22, -2, 9),
    (23, -2, 10), (24, -2, 10), (25, -2, 10), (26, -2, 10), (27, -2, 10),
    (28, -1, 9), (29, -1, 9), (30, -1, 8), (31, 0, 7), (32, 1, 5),
    (33, 2, 3),
    # and the lock that falls forward over the near shoulder
    (24, 13, 3), (25, 13, 3), (26, 13, 3), (27, 14, 2), (28, 14, 2),
]
_HAIR_DOWN_HI = [
    (20, -1), (21, -1), (22, 0), (23, 0), (24, 0),
    (27, 0), (28, 1), (29, 1), (30, 1),
    (24, 5), (25, 5), (26, 6), (27, 6),
    (25, 13), (26, 13),
]

# Strand highlights, strand separations and the clip, placed by hand.
_PROF_HI = [
    (2, 3), (2, 4), (3, 2), (3, 3),                 # back of the crown
    (3, 13), (3, 14), (4, 14), (4, 15),             # over the top of the head
    (5, 4), (6, 4), (7, 3), (8, 3), (9, 3),         # mid strand down the back
    (10, 2), (11, 2), (12, 2),
    (6, 9), (7, 9), (8, 10),                        # a strand above the ear
]
_PROF_LO = [
    (4, 12), (5, 13),                               # one strand separation,
    (16, 6), (17, 6), (18, 6),                      # and one low at the back
]
# The clip, on the side we can see, centred on row 8 - the same row as the
# bow in the front view.
_PROF_CLIP = [(6, 6, 'rose3'), (6, 7, 'rose4'), (6, 8, 'rose3'),
              (5, 7, 'rose4'), (7, 7, 'rose3')]

# The high ponytail: a small elastic at the back of the head, the tail
# arcing out and down and tapering. Rows are (y, x0, length); x may sit
# left of the head.
_PONY = [
    (11, 0, 3), (12, -1, 4), (13, -2, 5), (14, -3, 5), (15, -3, 5),
    (16, -4, 5), (17, -4, 5), (18, -4, 5), (19, -4, 5), (20, -4, 4),
    (21, -3, 4), (22, -3, 4), (23, -2, 4), (24, -2, 3), (25, -1, 3),
    (26, -1, 2),
]
_PONY_HI = [
    (13, -1), (14, -2), (15, -2), (16, -3), (17, -3), (18, -3),
    (19, -3), (20, -3), (21, -2), (22, -2), (23, -1), (24, -1),
    (16, -1), (17, -1), (18, -1), (19, -1),
]
_PONY_TIE = [(11, 0), (11, 1), (11, 2), (12, -1), (12, 0),
             (12, 1), (12, 2)]


def _check():
    for n, g in (('front', _F), ('back', _B)):
        for row, content in g:
            if len(content) > CELL_W:
                raise ValueError('%s row %d is %d wide, max %d'
                                 % (n, row, len(content), CELL_W))
            if len(content) % 2:
                raise ValueError('%s row %d has odd width %d, so it cannot be '
                                 'symmetric' % (n, row, len(content)))
    for n, g in (('profile A', _PROF_A), ('profile B', _PROF_B)):
        for i, (x0, chars) in enumerate(g):
            if x0 < 0 or x0 + len(chars) > PROF_W:
                raise ValueError('%s row %d runs %d..%d, outside 0..%d'
                                 % (n, i, x0, x0 + len(chars), PROF_W))


_check()

GRIDS = {'down': _F, 'up': _B}
PROFILES = {'A': _PROF_A, 'B': _PROF_B}
HAIR = {'hair1', 'hair2', 'hair3'}


def _light_crown(s):
    """Light the topmost hair pixel of every column.

    Applied to all four directions, so the top of the head catches the light
    the same way whichever way she is facing.
    """
    for x in range(s.w):
        for y in range(s.h):
            c = s.at(x, y)
            if c == 'hair2':
                s.put(x, y, 'hair3')
                break
            if c is not None:
                break


def _light_hair(s, dy):
    """Light the back of the head from the upper left, then lay the streaks on.

    A flat mass plus directional lighting reads as a rounded head; a repeating
    pattern of light and dark pixels reads as a ladder, which is what an
    earlier version of this looked like.
    """
    for y in range(s.h):
        run = [x for x in range(s.w) if s.at(x, y) in HAIR]
        if not run:
            continue
        for k in range(2):                       # lit edge
            if run[0] + k <= run[-1]:
                s.put(run[0] + k, y, 'hair3')
        for k in range(2):                       # shadowed edge
            if run[-1] - k >= run[0]:
                s.put(run[-1] - k, y, 'hair1')
    _light_crown(s)
    for row, off in _BACK_STREAKS:
        x = 16 + off
        if s.at(x, row + dy) in ('hair2',):
            s.put(x, row + dy, 'hair3')


def _profile_head(s, version, dy=0, blink=False, sway=0, bang=None):
    ox, oy = PROF_OX, PROF_OY + dy
    B = BANGS[bang or BANG]
    if version == 'A':                       # loose hair, behind everything
        for y, x0, ln in _HAIR_DOWN:
            lag = sway if y >= 20 else 0
            for i in range(ln):
                s.put(ox + x0 + i + lag, oy + y, 'hair2')
        for y, x in _HAIR_DOWN_HI:
            s.put(ox + x + (sway if y >= 20 else 0), oy + y, 'hair3')

    for y, (x0, chars) in enumerate(_PROF_HEAD):
        for i, ch in enumerate(chars):
            if blink and ch in 'ew':
                ch = 's'
            s.put(ox + x0 + i, oy + y, INK[ch])

    # Back edge into shadow, so the hair mass reads as rounded.
    for y in range(s.h):
        run = [x for x in range(s.w) if s.at(x, y) in HAIR]
        if run:
            s.put(run[0], y, 'hair1')
            if run[0] + 1 <= run[-1]:
                s.put(run[0] + 1, y, 'hair1')

    # The bang, laid over the bare forehead: body, then a lit top edge, then
    # a shaded skin pixel under the arc so it reads as lifted off the face.
    for y, x in B['side']:
        s.put(ox + x, oy + y, 'hair2')
    for y, x in B['side_hi']:
        s.put(ox + x, oy + y, 'hair3')
    for y, x in B['side_lo']:
        if s.at(ox + x, oy + y) in ('skin2', 'skin3'):
            s.put(ox + x, oy + y, 'skin0')

    for y, x in _PROF_HI:
        if s.at(ox + x, oy + y) in HAIR:
            s.put(ox + x, oy + y, 'hair3')
    for y, x in _PROF_LO:
        if s.at(ox + x, oy + y) in HAIR:
            s.put(ox + x, oy + y, 'hair1')

    if version == 'B':
        # The ponytail goes on last, so it sits clearly behind the skull
        # rather than merging into it.
        for y, x0, ln in _PONY:
            lag = sway if y >= 14 else 0
            for i in range(ln):
                s.put(ox + x0 + i - lag, oy + y, 'hair2')
        skull = {y: r[0] for y, r in enumerate(_PROF_HEAD)}
        for y, x0, ln in _PONY:              # outer edge only, and only where
            lag = sway if y >= 14 else 0      # the tail clears the skull
            if x0 - lag < skull.get(y, 99):
                s.put(ox + x0 - lag, oy + y, 'hair1')
        for y, x in _PONY_HI:
            s.put(ox + x - (sway if y >= 14 else 0), oy + y, 'hair3')
        for y, x in _PONY_TIE:
            s.put(ox + x, oy + y, 'hair1')

    _light_crown(s)
    for y, x, c in _PROF_CLIP:
        s.put(ox + x, oy + y, c)
    if blink:
        for x in (14, 15, 16):
            s.put(ox + x, oy + 11, 'hair1')


def _head(s, facing, dy=0, blink=False, version='A', sway=0, bang=None):
    if facing == 'side':
        _profile_head(s, version, dy, blink, sway, bang)
        return
    for row, content in GRIDS[facing]:
        # Seen from behind, the ponytail swings a frame behind the body.
        lag = sway if (facing == 'up' and row >= 26) else 0
        for x, ch in enumerate(C(content)):
            if blink and ch in 'ew':
                ch = 's'
            s.put(x + lag, row + dy, INK[ch])
    if facing == 'up':
        _light_hair(s, dy)
        for y, x, c in _BACK_CLIP:
            s.put(x, y + dy, c)
    if facing == 'down':
        for row, x in _FRONT_TIPS:               # soften the ends
            s.put(x, row + dy, 'hair2')
        for row, x in _FRONT_NAPE:               # shadow either side of the
            if s.at(x, row + dy) in HAIR:        # neck
                s.put(x, row + dy, 'hair1')
        for row, off in _FRONT_STREAKS:          # lighter strands
            if s.at(16 + off, row + dy) == 'hair2':
                s.put(16 + off, row + dy, 'hair3')
        # The two curtain strands, mirrored about the cell centre, each with
        # a one-pixel highlight running down the inside of the curve.
        B = BANGS[bang or BANG]
        for row, x in B['front']:
            for xx in (x, 31 - x):
                s.put(xx, row + dy, 'hair2')
        for row, x in B['front_hi']:
            for xx in (x, 31 - x):
                s.put(xx, row + dy, 'hair3')
        _light_crown(s)
        for y, x, c in _FRONT_BOW:
            s.put(x, y + dy, c)
    if blink and facing == 'down':
        for x, ch in enumerate(C(_F[14][1])):
            if ch == 'e':
                s.put(x, 14 + dy, 'hair1')


# ---------------------------------------------------------------- body
def _torso(s, sweater, facing, frame, dy):
    sh, base, hi = SWEATERS[sweater]
    top = 26 + dy
    # Turned side on, the torso is about 60% as wide as it is face on: 8 px
    # against 14, cell columns 12..19.
    hw = 7 if facing != 'side' else 4

    for y in range(top, LEGS_TOP):
        # In profile the shoulder is not a corner: the back slopes in over
        # two rows and the chest over one, so the torso reads as a body
        # rather than a rectangle.
        if facing == 'side':
            k = y - top
            back = (2, 1)[k] if k < 2 else 0
            front = 1 if k < 1 else 0
        else:
            back = front = 0
        x0 = 16 - hw + back
        w = hw * 2 - back - front
        s.rect(x0, y, w, 1, base)
        for k2 in range(2):
            s.put(x0 + w - 1 - k2, y, sh)
        s.put(x0, y, hi if y < top + 5 else base)
    if facing == 'down':                       # crew neckline
        s.rect(13, top, 6, 1, 'skin1')
        s.rect(14, top + 1, 4, 1, 'skin1')
    for x in range(16 - hw, 16 + hw):          # ribbed hem
        if x % 2 == 0:
            s.put(x, LEGS_TOP - 1, sh)

    lift = ((0, 0), (2, 0), (0, 0), (0, 2))[frame % 4]
    stride = ((0, 0), (3, -3), (0, 0), (-3, 3))[frame % 4]
    for i, side in enumerate((-1, 1)):
        if facing == 'side':
            # one leg in front of the other, offset by two columns, so the
            # pair reads as a body turned side on and not as two legs apart
            lx = 12 if side < 0 else 15
        else:
            lx = 16 + (side * 4) - (4 if side > 0 else 0)
        dxs = stride[i] if facing == 'side' else 0
        for y in range(LEGS_TOP, SHOE_TOP):
            s.rect(lx + dxs, y - lift[i], 4, 1, 'wall1' if side < 0 else 'ink')
        for y in range(SHOE_TOP, CELL_H):
            # side on, both toes point the way she is facing
            toe = 0 if facing == 'side' else (1 if side < 0 else 0)
            s.rect(lx + dxs - toe, y - lift[i], 5, 1, 'ink')
        s.put(lx + dxs + (0 if side < 0 else 3), SHOE_TOP - lift[i], 'wall3')


def _arms(s, sweater, facing, frame, dy):
    """After the hair, so the forearms hang in front of it."""
    sh, base, _ = SWEATERS[sweater]
    top = 26 + dy
    hw = 7 if facing != 'side' else 4
    swing = (0, -2, 0, 2)[frame % 4]
    sides = (-1, 1) if facing != 'side' else (1,)   # profile: near arm only
    for side in sides:
        if facing == 'side':
            ax = 17                 # hangs at her side, against the body
        elif facing == 'up':        # from behind, tucked in against the body
            ax = (16 - hw - 1) if side < 0 else (16 + hw - 1)
        else:
            ax = (16 - hw - 2) if side < 0 else (16 + hw)
        adj = swing * side
        for y in range(top + 5 + max(0, adj), LEGS_TOP - 2 + adj):
            s.rect(ax, y, 2, 1, base if side < 0 else sh)
        s.rect(ax, LEGS_TOP - 2 + adj, 2, 1, 'skin2')
        s.rect(ax, LEGS_TOP - 1 + adj, 2, 1, 'skin1')


def frame_sprite(sweater, facing, frame, blink=False, version='A',
                 bang=None):
    s = Surface(CELL_W, CELL_H)
    dy = -1 if frame in (1, 3) else 0
    _torso(s, sweater, facing, frame, dy)
    _head(s, facing, dy, blink, version, (0, 0, 1, 0)[frame % 4], bang)
    _arms(s, sweater, facing, frame, dy)
    s.outline('ink')
    return s


def walk_sheet(sweater='cream', version='A'):
    """5 columns (idle + 4-frame walk) x 4 rows (down, up, left, right)."""
    out = Surface(CELL_W * 5, CELL_H * 4)
    rows = [[frame_sprite(sweater, f, i, version=version)
             for i in range(5)]
            for f in ('down', 'up', 'side')]
    rows.insert(2, [f.flipped() for f in rows[2]])      # left, then right
    for r, row in enumerate(rows):
        for c, f in enumerate(row):
            out.blit(f, c * CELL_W, r * CELL_H)
    return out
