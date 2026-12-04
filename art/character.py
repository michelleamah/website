"""Michelle's sprite: four separately drawn views, plus a 128x128 portrait.

Each direction is its own drawing - front, back and profile are not the same
head reused. Cells are 32x48, which is what 3x4 eyes set one eye-width apart
need in order to stay readable.

Heads and torsos are hand-authored grids; arms and legs are generated so the
walk cycle stays consistent across all four views.

Grid legend
    .  transparent      s  skin base        e  eye
    1  hair shadow      S  skin highlight   w  eye highlight
    2  hair base        h  skin shadow      m  mouth
    3  hair highlight   d  skin darkest     b  blush
"""

from pixel import Surface

CELL_W, CELL_H = 32, 48
LEGS_TOP, SHOE_TOP = 38, 45

SWEATERS = {                      # (shadow, base, highlight)
    'blue': ('cyan1', 'cyan2', 'cyan3'),
    'pink': ('rose1', 'rose2', 'rose3'),
}

INK = {
    '.': None, '1': 'hair1', '2': 'hair2', '3': 'hair3',
    'd': 'skin0', 'h': 'skin1', 's': 'skin2', 'S': 'skin3',
    'e': 'hair1', 'w': 'paper', 'm': 'hair1', 'b': 'blush',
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
    (26, sym('2233', '.' * 12)),             # hair past the shoulders,
    (27, sym('2233', '.' * 12)),             # in three wave clumps
    (28, sym('223', '.' * 12)),
    (29, sym('223', '.' * 12)),
    (30, sym('2233', '.' * 12)),
    (31, sym('223', '.' * 12)),
    (32, sym('22', '.' * 12)),
    (33, sym('22', '.' * 8)),
]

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
    (19, sym('2' * 10)),
    (20, sym('2' * 10)),
    (21, sym('2' * 9)),
    (22, sym('2' * 8)),
    (23, sym('2' * 7)),
    (24, sym('2' * 8)),                      # falls past the shoulders
    (25, sym('2' * 8)),
    (26, sym('2' * 10)),                     # three wave clumps
    (27, sym('2' * 10)),
    (28, sym('2' * 9)),
    (29, sym('2' * 9)),
    (30, sym('2' * 10)),                     # ends curl outward
    (31, sym('2' * 9)),
    (32, sym('2' * 8)),
    (33, sym('2' * 6)),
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
    (26, -6), (27, -6), (28, -5), (29, -5),
    (26, 2), (27, 2), (28, 3), (29, 3),
    (26, 6), (27, 7), (28, 6), (29, 6),
]

# ---------------------------------------------------------------- profile
# A true side view: nose bump, one eye near the front edge, chin and jaw,
# the fringe crossing the forehead, hair falling behind the shoulder.
_S = [
    '......2222......',
    '....22333322....',
    '...2233333322...',
    '..223333333322..',
    '..22333333333s..',
    '..2233333333ss..',
    '..223333333sss..',
    '..22333333ssssS.',
    '..2233332sssssS.',
    '..223333s11sssS.',   # brow
    '..223332sweessh.',   # eye near the front edge
    '..22333sseeesshh',   # nose bump pushes out
    '..22333sseeesshh',
    '..22333ssssssshh',
    '..22333ssbbssshh',   # blush
    '..223333sssmmhh.',   # mouth
    '..2233333ssshhh.',
    '..22333333hhhh..',   # jaw
    '..223333333hh...',
    '..2233333333....',   # chin
    '..2233333hh.....',   # neck
    '..22333333......',
    '..223333332.....',
    '..22333333......',
    '..2233333.......',
    '..223333........',
    '..22333.........',
    '...2233.........',
    '....223.........',
    '.....22.........',
    '......2.........',
    '................',
]


def _check():
    for n, g in (('front', _F), ('back', _B)):
        for row, content in g:
            if len(content) > CELL_W:
                raise ValueError('%s row %d is %d wide, max %d'
                                 % (n, row, len(content), CELL_W))
            if len(content) % 2:
                raise ValueError('%s row %d has odd width %d, so it cannot be '
                                 'symmetric' % (n, row, len(content)))
    for i, r in enumerate(_S):
        if len(r) != 16:
            raise ValueError('profile row %d is %d wide, expected 16: %r'
                             % (i, len(r), r))


_check()

GRIDS = {'down': _F, 'up': _B}


def _light_hair(s, dy):
    """Light the back of the head from the upper left, then lay the streaks on.

    A flat mass plus directional lighting reads as a rounded head; a repeating
    pattern of light and dark pixels reads as a ladder, which is what an
    earlier version of this looked like.
    """
    for y in range(s.h):
        run = [x for x in range(s.w) if s.at(x, y) in ('hair1', 'hair2', 'hair3')]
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


def _head(s, facing, dy=0, blink=False):
    if facing == 'side':
        ox = (CELL_W - 16) // 2
        for y, row in enumerate(_S):
            for x, ch in enumerate(row):
                if blink and ch in 'ew':
                    ch = 's'
                s.put(ox + x, 2 + y + dy, INK[ch])
        if blink:
            for x, ch in enumerate(_S[11]):
                if ch == 'e':
                    s.put(ox + x, 13 + dy, 'hair1')
        return
    for row, content in GRIDS[facing]:
        for x, ch in enumerate(C(content)):
            if blink and ch in 'ew':
                ch = 's'
            s.put(x, row + dy, INK[ch])
    if facing == 'up':
        _light_hair(s, dy)
    if blink and facing == 'down':
        for x, ch in enumerate(C(_F[14][1])):
            if ch == 'e':
                s.put(x, 14 + dy, 'hair1')


# ---------------------------------------------------------------- body
def _torso(s, sweater, facing, frame, dy):
    sh, base, hi = SWEATERS[sweater]
    top = 26 + dy
    hw = 7 if facing != 'side' else 5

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
    stride = ((0, 0), (2, -2), (0, 0), (-2, 2))[frame % 4]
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
    hw = 7 if facing != 'side' else 5
    swing = (0, -2, 0, 2)[frame % 4]
    sides = (-1, 1) if facing != 'side' else (1,)   # profile: near arm only
    for side in sides:
        ax = (16 - hw - 2) if side < 0 else (16 + hw)
        adj = swing * side
        for y in range(top + 5 + max(0, adj), LEGS_TOP - 2 + adj):
            s.rect(ax, y, 2, 1, base if side < 0 else sh)
        s.rect(ax, LEGS_TOP - 2 + adj, 2, 1, 'skin2')
        s.rect(ax, LEGS_TOP - 1 + adj, 2, 1, 'skin1')


def frame_sprite(sweater, facing, frame, blink=False):
    s = Surface(CELL_W, CELL_H)
    dy = -1 if frame in (1, 3) else 0
    _torso(s, sweater, facing, frame, dy)
    _head(s, facing, dy, blink)
    _arms(s, sweater, facing, frame, dy)
    s.outline('ink')
    return s


def walk_sheet(sweater='blue'):
    """5 columns (idle + 4-frame walk) x 4 rows (down, up, left, right)."""
    out = Surface(CELL_W * 5, CELL_H * 4)
    rows = [[frame_sprite(sweater, f, i) for i in range(5)]
            for f in ('down', 'up', 'side')]
    rows.append([f.flipped() for f in rows[2]])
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
    (99, 36, 14, 0), (103, 58, 18, 0), (100, 84, 15, 1), (104, 102, 12, 0),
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
        if not run:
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

    # ---- features -----------------------------------------------------
    ey, ew, eh = 58, 15, 18
    for side in (-1, 1):
        ex = cx + side * 10 + (0 if side > 0 else -ew)
        if expr == 'happy':                           # eyes as upward arcs
            for i in range(ew):
                t = abs(i - ew // 2)
                s.rect(ex + i, ey + 6 + t // 2, 1, 4, 'hair1')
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

    my = 94
    if expr == 'neutral':
        s.rect(cx - 6, my, 12, 2, 'hair1')
    elif expr == 'smile':
        s.rect(cx - 9, my, 18, 2, 'hair1')
        s.rect(cx - 11, my - 2, 2, 2, 'hair1')
        s.rect(cx + 9, my - 2, 2, 2, 'hair1')
    else:
        s.rect(cx - 11, my - 2, 22, 2, 'hair1')
        s.rect(cx - 9, my, 18, 5, 'rose1')
        s.rect(cx - 6, my + 5, 12, 2, 'hair1')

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
