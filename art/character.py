"""Michelle's sprite: four separately drawn views, plus a 128x128 portrait.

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
    'blue': ('cyan1', 'cyan2', 'cyan3'),
    'pink': ('rose1', 'rose2', 'rose3'),
}

# Three bag palettes: (shadow, base, highlight, accent).
BAGS = {
    'tan':   ('warm1', 'warm2', 'warm3', 'warm4'),
    'cream': ('cat1', 'cat2', 'cat3', 'cyan3'),
    'rose':  ('rose1', 'rose2', 'rose3', 'warm4'),
    'rust':  ('warm1', 'rust', 'warm3', 'warm4'),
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
    (8,  sym('223', '33333311333333')),
    (9,  sym('223', '2233ssssss3322')),      # forehead appears
    (10, sym('223', '233ssssssss332')),
    (11, sym('223', '33ssssssssss33')),
    (12, sym('223', 'ss111ssss111ss')),      # brows
    (13, sym('223', 'ssweessssweess')),      # eyes, 4 rows
    (14, sym('223', 'sseeesssseeess')),
    (15, sym('223', 'sseeesssseeess')),
    (16, sym('223', 'sseeesssseeess')),
    (17, sym('223', 'sshhhsssshhhss')),      # lower lids
    (18, sym('223', 'sssssshhssssss')),      # nose shadow
    (19, sym('223', 'sbbsssmmsssbbs')),      # mouth + blush, 2px a cheek
    (20, sym('223', 'hssssssssssssh')),
    (21, sym('2233', 'hhsssssshh')),         # jaw rounds off
    (22, sym('22333', 'hhhhhh')),
    (23, sym('2233333')),
    (24, sym('2233322', 'ssss')),            # neck
    (25, sym('223332', 'shhhhs')),
    (26, sym('22', '.' * 14)),               # the ponytail just peeks out
    (27, sym('22', '.' * 14)),               # behind each shoulder
    (28, sym('22', '.' * 12)),
    (29, sym('22', '.' * 12)),
    (30, sym('2', '.' * 12)),
]

# The clip sits in the hair above the ear, on her left as we look at her.
_FRONT_BOW = [(8, 8, 'rose3'), (8, 9, 'rose4'), (8, 10, 'rose3'),
              (7, 9, 'rose4'), (9, 9, 'rose3')]

# ---------------------------------------------------------------- back
# No face. A part line at the crown, three clumps with highlight streaks,
# and ends curling onto the shoulders.
_B = [
    (2,  sym('2222')),
    (3,  sym('223333')),
    (4,  sym('22333333')),
    (5,  sym('2233333', '11')),              # the part, crown only
    (6,  sym('22333333', '11')),
    (7,  sym('223333333', '11')),
    (8,  sym('222222222', '11')),
    (9,  sym('222222222', '22')),            # the part fades below the crown
    (10, sym('2' * 10)),
    (11, sym('2' * 10)),
    (12, sym('2' * 10)),
    (13, sym('2' * 10)),
    (14, sym('2' * 10)),
    (15, sym('2' * 10)),
    (16, sym('2' * 10)),
    (17, sym('2' * 10)),
    (18, sym('2' * 10)),
    (19, sym('2' * 9)),                      # the back of the head rounds
    (20, sym('2' * 8)),                      # off and gathers at the nape
    (21, sym('2' * 7)),
    (22, sym('2' * 6)),
    (23, sym('2' * 5)),
    (24, sym('2' * 4)),
    (25, sym('2' * 4)),
    (26, sym('2' * 4)),                      # the ponytail, hanging
    (27, sym('2' * 5)),                      # fullest in the middle
    (28, sym('2' * 5)),
    (29, sym('2' * 5)),
    (30, sym('2' * 4)),
    (31, sym('2' * 4)),
    (32, sym('2' * 3)),
    (33, sym('2' * 3)),
    (34, sym('2' * 2)),
    (35, sym('2' * 2)),
]

# Where the highlight streaks sit on the back of the head, as (row, offset
# from centre). Placed by hand so they follow the curve instead of stacking
# into straight lines.
_BACK_STREAKS = [
    (10, -6), (11, -6), (12, -7), (13, -7), (14, -7),
    (10, -1), (11, -1), (12, -1), (13, -2), (14, -2), (15, -2),
    (10, 5), (11, 5), (12, 6), (13, 6), (14, 6),
    (17, -5), (18, -5), (19, -6), (20, -6),
    (17, 4), (18, 4), (19, 5), (20, 5),
    (26, -2), (27, -2), (28, -3), (29, -3),
    (31, -2), (32, -1), (33, -1),
]

# ---------------------------------------------------------------- profile
# Rows are (x0, chars) so a row cannot drift from miscounted dots. The face
# faces right: hair mass at the back (low columns), nose at column 17.
#
# The profile steps forehead -> brow dip -> nose (2px past the cheek line at
# column 15, with a lit tip and a shadow beneath) -> upper lip -> a 1px mouth
# notch -> chin -> jaw curving back to the neck.
PROF_W = 21
PROF_OX = 7

# Rows are (x0, chars) so a row cannot drift from miscounted dots, and every
# feature sits on the same cell row as its counterpart in the front view:
# brow 12, eyes 13-14, nose 17-18, mouth 20, chin 21, neck 24-25.
# The skull is a ball: its back edge is the mirror of its front edge, so the
# silhouette is symmetrical top to bottom and rounds off under the chin
# instead of tapering to a wedge. The face sits inside that circle, with only
# the nose poking out of it.
_PROF_HEAD = [
    (7,  '22222'),                      # 0  crown
    (5,  '222222222'),                  # 1
    (4,  '22222222222'),                # 2
    (3,  '2222222222222'),              # 3
    (2,  '222222222222222'),            # 4
    (2,  '222222222222222'),            # 5  fringe sweeps forward
    (2,  '222222222222222'),            # 6
    (1,  '2222222222222ssSS'),          # 7  forehead appears
    (1,  '22222222222ssssSS'),          # 8
    (1,  '2222222222s111ssS'),          # 9  brow
    (1,  '2222222222sssssss'),          # 10 skin between brow and eye
    (1,  '2222222222sweessS'),          # 11 eye, with its one white dot
    (1,  '2222222222seeessS'),          # 12
    (1,  '2222222222seeessS'),          # 13
    (1,  '2222222222seesssS'),          # 14 the eye tapers at the bottom
    (2,  '222222222shhsssS'),           # 15 lower lid
    (2,  '222222222sssssssS'),          # 16 a small nose, 1px proud
    (3,  '22222222sbbsshh'),            # 17 shadow under it, blush, no mouth
    (4,  '2222222sssssh'),              # 18
    (5,  '222222ssshh'),                # 19 chin, rounding off
    (7,  '2222hhh'),                    # 20
    (11, 'ssshh'),                      # 21 neck: short and wide
    (11, 'ssshh'),                      # 22
]

_PROF_A = _PROF_HEAD
_PROF_B = _PROF_HEAD

# Version A only: the loose hair falling behind the shoulder, as (y, x0, len).
_HAIR_DOWN = [
    (15, 1, 10), (16, 1, 11), (17, 1, 11), (18, 1, 12), (19, 1, 12),
    (20, 1, 11), (21, 1, 11), (22, 1, 12), (23, 1, 13), (24, 1, 13),
    (25, 1, 12), (26, 1, 12), (27, 1, 13), (28, 1, 12), (29, 1, 11),
    (30, 2, 10), (31, 3, 8), (32, 4, 6),
]
_HAIR_DOWN_HI = [
    (17, 3), (18, 3), (19, 4), (20, 4),
    (23, 3), (24, 3), (25, 4), (26, 4),
    (26, 9), (27, 9), (28, 10), (29, 10),
]

# Strand highlights, strand separations and the clip, placed by hand.
_PROF_HI = [
    (1, 6), (1, 7), (1, 8), (1, 9), (1, 10),        # bright stroke on top
    (2, 5), (2, 6), (2, 11), (2, 12),
    (3, 4), (3, 12), (3, 13),
    (4, 13), (4, 14), (5, 13), (5, 14),             # front strand of fringe
    (6, 13), (6, 14), (7, 12), (7, 13),
    (8, 10), (8, 11),                               # lit edge under the fringe
    (4, 4), (5, 4), (6, 5), (7, 5), (8, 5),         # mid strand
]
_PROF_LO = [
    (4, 12), (5, 12), (6, 12), (7, 14),             # strand separation
]
_PROF_CLIP = [(8, 8), (8, 9)]

# The high ponytail: a small elastic at the back of the head, the tail
# arcing out and down and tapering. Rows are (y, x0, length); x may sit
# left of the head.
_PONY = [
    (2, 3, 3), (3, 1, 4), (4, 0, 4), (5, -1, 5), (6, -1, 5),
    (7, -2, 5), (8, -3, 6), (9, -3, 6), (10, -3, 6), (11, -3, 6),
    (12, -4, 5), (13, -4, 5), (14, -4, 5), (15, -4, 4), (16, -5, 4),
    (17, -5, 4), (18, -6, 3), (19, -6, 3), (20, -6, 2),
]
_PONY_HI = [
    (4, 1), (5, 0), (6, -1), (7, -1), (8, -2), (9, -2), (10, -2),
    (11, -2), (12, -3), (13, -3), (14, -3), (15, -3), (16, -4),
    (17, -4), (18, -5),
    (9, 0), (10, 0), (11, 0), (12, -1), (13, -1),
]
_PONY_TIE = [(2, 2), (2, 3), (2, 4), (3, 1), (3, 4)]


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
    for x in range(s.w):                         # crown catches the light
        for y in range(s.h):
            if s.at(x, y) == 'hair2':
                s.put(x, y, 'hair3')
                break
            if s.at(x, y) is not None:
                break
    for row, off in _BACK_STREAKS:
        x = 16 + off
        if s.at(x, row + dy) in ('hair2',):
            s.put(x, row + dy, 'hair3')


def _profile_head(s, version, dy=0, blink=False, sway=0):
    ox, oy = PROF_OX, 3 + dy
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
            lag = sway if y >= 7 else 0
            for i in range(ln):
                s.put(ox + x0 + i - lag, oy + y, 'hair2')
        skull = {y: r[0] for y, r in enumerate(_PROF_HEAD)}
        for y, x0, ln in _PONY:              # outer edge only, and only where
            lag = sway if y >= 7 else 0      # the tail clears the skull
            if x0 - lag < skull.get(y, 99):
                s.put(ox + x0 - lag, oy + y, 'hair1')
        for y, x in _PONY_HI:
            s.put(ox + x - (sway if y >= 7 else 0), oy + y, 'hair3')
        for y, x in _PONY_TIE:
            s.put(ox + x, oy + y, 'hair1')

    for i, (y, x) in enumerate(_PROF_CLIP):
        s.put(ox + x, oy + y, 'rose4' if i else 'rose3')
    if blink:
        s.put(ox + 13, oy + 10, 'hair1')
        s.put(ox + 14, oy + 10, 'hair1')


def _head(s, facing, dy=0, blink=False, version='A', sway=0):
    if facing == 'side':
        _profile_head(s, version, dy, blink, sway)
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
        for x in range(12, 20):              # the elastic at the nape
            s.put(x, 24 + dy, 'hair1')
            s.put(x, 25 + dy, 'hair1' if x in (12, 19) else s.at(x, 25 + dy))
    if facing == 'down':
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
    hw = 7 if facing != 'side' else 6

    for y in range(top, LEGS_TOP):
        s.rect(16 - hw, y, hw * 2, 1, base)
        for k in range(2):
            s.put(16 + hw - 1 - k, y, sh)
        s.put(16 - hw, y, hi if y < top + 5 else base)
    if facing == 'down':                       # crew neckline
        s.rect(13, top, 6, 1, 'skin1')
        s.rect(14, top + 1, 4, 1, 'skin1')
    for x in range(16 - hw, 16 + hw):          # ribbed hem
        if x % 2 == 0:
            s.put(x, LEGS_TOP - 1, sh)

    lift = ((0, 0), (2, 0), (0, 0), (0, 2))[frame % 4]
    stride = ((0, 0), (3, -3), (0, 0), (-3, 3))[frame % 4]
    for i, side in enumerate((-1, 1)):
        lx = 16 + (side * 4) - (4 if side > 0 else 0)
        dxs = stride[i] if facing == 'side' else 0
        for y in range(LEGS_TOP, SHOE_TOP):
            s.rect(lx + dxs, y - lift[i], 4, 1, 'wall1' if side < 0 else 'ink')
        for y in range(SHOE_TOP, CELL_H):
            s.rect(lx + dxs - (1 if side < 0 else 0), y - lift[i], 5, 1, 'ink')
        s.put(lx + dxs + (0 if side < 0 else 3), SHOE_TOP - lift[i], 'wall3')


def _arms(s, sweater, facing, frame, dy):
    """After the hair, so the forearms hang in front of it."""
    sh, base, _ = SWEATERS[sweater]
    top = 26 + dy
    hw = 7 if facing != 'side' else 6
    swing = (0, -2, 0, 2)[frame % 4]
    sides = (-1, 1) if facing != 'side' else (1,)   # profile: near arm only
    for side in sides:
        ax = (16 - hw - 2) if side < 0 else (16 + hw)
        adj = swing * side
        for y in range(top + 5 + max(0, adj), LEGS_TOP - 2 + adj):
            s.rect(ax, y, 2, 1, base if side < 0 else sh)
        s.rect(ax, LEGS_TOP - 2 + adj, 2, 1, 'skin2')
        s.rect(ax, LEGS_TOP - 1 + adj, 2, 1, 'skin1')


def _bag(s, kind, sweater, facing, frame, dy):
    """A small crossbody bag, carried at the hip and steadied by one hand.

    It swings a frame behind the body, which is what stops it looking welded
    to the sprite.
    """
    if kind is None:
        return
    sh, base, hi, acc = BAGS[kind]
    sway = (0, 1, 0, 0)[frame % 4]              # one frame behind the bob
    y0 = 30 + dy + sway

    if facing == 'up':                          # just peeks past the hip
        x0 = 22
        s.rect(x0, y0 + 1, 3, 6, base)
        s.vline(x0 + 2, y0 + 1, 6, sh)
        s.put(x0, y0 + 1, hi)
        return

    x0 = 17 if facing == 'down' else 19
    bw, bh = 8, 8
    s.rect(x0, y0, bw, bh, base)
    s.vline(x0, y0, bh, hi)                     # lit edge
    s.vline(x0 + bw - 1, y0, bh, sh)            # shadowed edge
    s.hline(x0, y0 + bh - 1, bw, sh)
    s.hline(x0 + 1, y0, bw - 2, hi)             # flap
    s.hline(x0 + 1, y0 + 2, bw - 2, sh)
    s.rect(x0 + 3, y0 + 2, 2, 2, acc)           # clasp

    # strap, running up across the body to the far shoulder. Only drawn
    # where it actually lies on the sweater, so it cannot stray onto the hair.
    coat = set(SWEATERS[sweater])
    sx, sy = x0 + 1, y0 - 1
    for i in range(13):
        if s.at(sx - i, sy - i) in coat:
            s.put(sx - i, sy - i, sh)


def frame_sprite(sweater, facing, frame, blink=False, version='A', bag='tan'):
    s = Surface(CELL_W, CELL_H)
    dy = -1 if frame in (1, 3) else 0
    _torso(s, sweater, facing, frame, dy)
    _head(s, facing, dy, blink, version, (0, 0, 1, 0)[frame % 4])
    _arms(s, sweater, facing, frame, dy)
    _bag(s, bag, sweater, facing, frame, dy)
    s.outline('ink')
    return s


def walk_sheet(sweater='blue', version='A', bag='tan'):
    """5 columns (idle + 4-frame walk) x 4 rows (down, up, left, right)."""
    out = Surface(CELL_W * 5, CELL_H * 4)
    rows = [[frame_sprite(sweater, f, i, version=version, bag=bag)
             for i in range(5)]
            for f in ('down', 'up', 'side')]
    rows.insert(2, [f.flipped() for f in rows[2]])      # left, then right
    for r, row in enumerate(rows):
        for c, f in enumerate(row):
            out.blit(f, c * CELL_W, r * CELL_H)
    return out


# ---------------------------------------------------------------- portrait
P = 128


def _ell(s, cx, cy, rx, ry, c):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        for x in range(int(cx - rx), int(cx + rx) + 1):
            dx = (x - cx) / float(rx)
            dy = (y - cy) / float(ry)
            if dx * dx + dy * dy <= 1.0:
                s.put(x, y, c)


# Short highlight strokes laid on the hair by hand: (x, y, length, lean).
# Deliberately irregular - a regular diagonal reads as a texture overlay.
_STROKES = [
    (26, 34, 16, 0), (24, 56, 20, 0), (27, 82, 16, -1), (23, 100, 14, 0),
    (19, 46, 12, 1), (30, 68, 14, 0), (21, 90, 11, 1),
    (99, 36, 14, 0), (103, 58, 18, 0), (100, 84, 15, 1), (104, 102, 12, 0),
    (108, 46, 11, -1), (96, 70, 13, 0), (106, 90, 10, -1),
]


def portrait(sweater='blue', expr='neutral'):
    """A hand-built 128x128 bust - not the sprite head scaled up."""
    sh, base, hi = SWEATERS[sweater]
    s = Surface(P, P)
    cx = 64

    # hair mass behind everything, falling to the bottom edge
    _ell(s, cx, 56, 44, 50, 'hair2')
    for y in range(56, P):
        half = 44 - (y - 56) // 9
        for x in range(cx - half, cx + half):
            s.put(x, y, 'hair2')

    # shoulders and collar
    for y in range(104, P):
        half = 34 + (y - 104)
        s.rect(cx - half, y, half * 2, 1, base)
        for k in range(4):
            s.put(cx + half - 1 - k, y, sh)
            s.put(cx - half + k, y, hi)
    s.rect(cx - 17, 98, 34, 12, 'skin1')              # neck in shadow
    s.rect(cx - 20, 104, 40, 8, 'skin0')
    for x in range(cx - 15, cx + 15):                 # crew collar
        s.put(x, 103, sh)

    # face
    _ell(s, cx, 60, 32, 40, 'skin2')
    for y in range(24, 100):                          # lit side
        run = [x for x in range(P) if s.at(x, y) == 'skin2']
        if run:
            for k in range(7):
                if run[0] + k < run[-1]:
                    s.put(run[0] + k, y, 'skin3')
    for y in range(24, 100):                          # shadowed side
        run = [x for x in range(P) if s.at(x, y) in ('skin2', 'skin3')]
        if run:
            for k in range(5):
                if run[-1] - k > run[0]:
                    s.put(run[-1] - k, y, 'skin1')

    # bangs: a centre part, sweeping out to both sides above the brows
    for x in range(cx - 34, cx + 34):
        o = abs(x - cx)
        depth = 40 + (o * o) // 30
        if o < 3:
            depth = 34                                # the part
        for y in range(18, min(depth, 54)):
            if s.at(x, y) in ('skin2', 'skin3', 'skin1'):
                s.put(x, y, 'hair2')
    for y in range(27, 42):                           # part line
        s.put(cx - 1, y, 'hair1')
        s.put(cx, y, 'hair1')

    # hair lighting: lit upper left, shadowed lower right
    for y in range(P):
        run = [x for x in range(P) if s.at(x, y) == 'hair2']
        if len(run) < 14:            # too narrow to light without going dark
            continue
        for k in range(4):
            if run[0] + k < run[-1]:
                s.put(run[0] + k, y, 'hair3' if y < 96 else 'hair2')
            if run[-1] - k > run[0]:
                s.put(run[-1] - k, y, 'hair1')
    for x, y, ln, lean in _STROKES:                   # placed strokes only
        for i in range(ln):
            if s.at(x + (i * lean) // 3, y + i) == 'hair2':
                s.put(x + (i * lean) // 3, y + i, 'hair3')

    # the clip, in the hair above her left ear
    for j in range(5):
        for i in range(11):
            if s.at(28 + i, 44 + j) in ('hair1', 'hair2', 'hair3'):
                s.put(28 + i, 44 + j, 'rose4' if j else 'rose3')

    # ---- features -----------------------------------------------------
    ey, ew, eh = 58, 15, 18
    for side in (-1, 1):
        ex = cx + side * 10 + (0 if side > 0 else -ew)
        if expr == 'happy':                           # eyes as upward arcs
            for i in range(ew + 2):
                t = abs(i - (ew + 2) // 2)
                s.rect(ex - 1 + i, ey + 10 + (t * t) // 5, 1, 3, 'hair1')
        else:
            _ell(s, ex + ew // 2, ey + eh // 2, ew // 2, eh // 2, 'paper')
            _ell(s, ex + ew // 2, ey + eh // 2 + 1, ew // 2 - 2, eh // 2 - 2,
                 'hair2')
            _ell(s, ex + ew // 2, ey + eh // 2 + 1, ew // 2 - 4, eh // 2 - 4,
                 'hair1')
            s.rect(ex + 3, ey + 4, 3, 3, 'paper')     # catchlight
            for i in range(ew):                       # lash line
                s.rect(ex + i, ey - 1, 1, 3, 'hair1')
        for i in range(ew + 4):                       # brow
            s.rect(ex - 2 + i, ey - 12 - (2 if expr == 'happy' else 0)
                   - (i // 6 if side > 0 else (ew - i) // 6), 1, 3, 'hair2')

    s.rect(cx - 1, 78, 3, 9, 'skin1')                 # nose
    s.rect(cx - 3, 85, 7, 2, 'skin1')
    s.rect(cx - 1, 76, 2, 4, 'skin3')                 # lit bridge
    s.rect(cx - 3, 87, 7, 1, 'skin0')                 # shadow under the tip

    my = 89 if expr == 'happy' else 93
    if expr == 'neutral':
        s.rect(cx - 6, my, 12, 2, 'hair1')
    elif expr == 'smile':
        s.rect(cx - 9, my, 18, 2, 'hair1')
        s.rect(cx - 11, my - 2, 2, 2, 'hair1')
        s.rect(cx + 9, my - 2, 2, 2, 'hair1')
    else:
        s.rect(cx - 10, my - 2, 20, 2, 'hair1')
        s.rect(cx - 8, my, 16, 4, 'rose1')
        s.rect(cx - 5, my + 4, 10, 2, 'hair1')

    for side in (-1, 1):                              # blush
        for i in range(12):
            for j in range(6):
                if (i + j) % 2 == 0 and 2 < i + j < 14:
                    s.put(cx + side * 24 - (i if side > 0 else -i),
                          my - 12 + j, 'blush')

    s.outline('ink')
    return s


def portrait_sheet(sweater='blue'):
    out = Surface(P * 3, P)
    for i, e in enumerate(('neutral', 'smile', 'happy')):
        out.blit(portrait(sweater, e), i * P, 0)
    return out
