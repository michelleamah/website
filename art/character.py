"""Michelle's sprite: 4 directions x (idle + 4-frame walk), plus a 64x64 portrait.

The head is hand-authored as pixel grids - faces are too small for procedural
drawing to stay readable. The body, arms and legs are generated, so the walk
cycle stays consistent. Light source is upper-left, matching the monitors.

Grid legend
    .  transparent      s  skin base      e  eye
    1  hair shadow      S  skin highlight m  mouth
    2  hair base        d  skin shadow    b  blush
    3  hair highlight
"""

from pixel import Surface

CELL_W, CELL_H = 24, 32
LEGS_TOP, SHOE_TOP = 24, 29

SWEATERS = {                      # (shadow, base, highlight)
    'blue': ('cyan1', 'cyan2', 'cyan3'),
    'pink': ('rose1', 'rose2', 'rose3'),
}

INK = {
    '.': None, '1': 'hair1', '2': 'hair2', '3': 'hair3',
    's': 'skin2', 'S': 'skin3', 'd': 'skin1',
    'e': 'hair1', 'E': 'hair2', 'm': 'hair1', 'M': 'hair2',
    'b': 'rose3', 'w': 'paper',
}

# ------------------------------------------------------------------ grids
# 14 wide: 3px of hair each side, an 8px face between. The silhouette tapers
# at the crown and again below the jaw, so the hair never reads as a slab.
A_DOWN = [
    '.....2222.....',   # 0  crown
    '...22311322...',   # 1  the part runs down the centre, not across
    '..2233113322..',   # 2
    '.223331133322.',   # 3
    '.223322223322.',   # 4  bangs sweeping out to each side
    '.22332ssss2332',   # 5  forehead
    '.2233ssssss332',   # 6
    '.223ssssssss32',   # 7
    '.22sEeSSEes322',   # 8  eyes: dark brown, lifted top-left
    '.22seeSSees322',   # 9
    '.22bssssssb322',   # 10 blush
    '.223ssMMss3322',   # 11 mouth
    '.2233ssssss322',   # 12
    '.22333sdds3322',   # 13 chin
    '.22333sss33322',   # 14 neck shows under the jaw
    '.223......3322',   # 15 falls past the shoulders
    '..223....322..',   # 16 taper
    '...22....22...',   # 17 taper
]


def _patch(base, rows=None, extra=None):
    out = list(base)
    for i, r in (rows or {}).items():
        out[i] = r
    return out + list(extra or [])


# B - balanced: calmer face (eyes a row lower, no blush), hair two rows longer.
B_DOWN = _patch(A_DOWN, rows={
    8:  '.223ssssssss32',
    9:  '.22sEeSSEes322',
    10: '.22seeSSees322',
    11: '.223ssMMss3322',
    12: '.2233ssssss322',
    15: '.223......3322',
    16: '.223......3322',
    17: '..223....322..',
}, extra=['...22....22...'])

# C - expressive: fuller crown, a wider smile, hair flares at the ends.
C_DOWN = _patch(A_DOWN, rows={
    1:  '..2233113322..',
    2:  '.223331133322.',
    11: '.223sMMMMs3322',
    15: '.223......3322',
    16: '.223......3322',
    17: '..223....322..',
}, extra=['...22....22...'])

SIDE = [
    '....2222....',
    '..22333322..',
    '.2233333322.',
    '.22333311ss.',
    '.223332ssss.',
    '.22333ssssd.',
    '.2233sssssd.',
    '.2233ssssss.',
    '.2233sEeSs..',
    '.2233seeSs..',
    '.2233sssss..',
    '.2233ssMMs..',
    '.22333sssd..',
    '.223333dd...',
    '.2233333s...',
    '.22333......',
    '..223.......',
    '...22.......',
]

VARIANTS = {
    'A': dict(name='A - rounder', grid=A_DOWN, head_x=5, torso_top=15,
              body_hw=4, blush=True,
              note='Shortest body and the roundest face. The most chibi of '
                   'the three.'),
    'B': dict(name='B - balanced', grid=B_DOWN, head_x=5, torso_top=14,
              body_hw=4, blush=False,
              note='Eyes sit a row lower and the hair is longer, on a longer '
                   'body. Reads a little older and calmer.'),
    'C': dict(name='C - expressive', grid=C_DOWN, head_x=5, torso_top=15,
              body_hw=4, blush=True,
              note='Taller eyes, a fuller crown and hair that flares at the '
                   'ends. The most animated of the three.'),
}


def _check():
    for key in ('A', 'B', 'C'):
        for i, r in enumerate(VARIANTS[key]['grid']):
            if len(r) != 14:
                raise ValueError('%s row %d is %d wide, expected 14: %r'
                                 % (key, i, len(r), r))
    for i, r in enumerate(SIDE):
        if len(r) != 12:
            raise ValueError('SIDE row %d is %d wide, expected 12: %r'
                             % (i, len(r), r))


_check()


def _draw_grid(s, rows, ox, oy, blush=True, blink=False, back=False):
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch == '.':
                continue
            if back:                       # back of the head: all hair
                ch = {'s': '2', 'S': '2', 'd': '2', 'e': '2', 'E': '2',
                      'm': '2', 'M': '2', 'b': '2', 'w': '2'}.get(ch, ch)
            if ch == 'b' and not blush:
                ch = 's'
            if ch == 'e' and blink:
                ch = 's'
            s.put(ox + x, oy + y, INK[ch])
    if blink and not back:                 # one closed lid per eye
        for y, row in enumerate(rows):
            runs, run = [], []
            for x, ch in enumerate(row):
                if ch == 'e':
                    run.append(x)
                elif run:
                    runs.append(run); run = []
            if run:
                runs.append(run)
            if runs and y == _eye_rows(rows)[-1]:
                for r in runs:
                    for x in r:
                        s.put(ox + x, oy + y, 'hair1')


def _eye_rows(rows):
    return [y for y, r in enumerate(rows)
            if 'e' in r or 'E' in r] or [0]


# ------------------------------------------------------------------ body
def _torso(s, V, sweater, facing, frame, dy):
    sh, base, hi = SWEATERS[sweater]
    top = V['torso_top'] + dy
    hw = V['body_hw'] if facing != 'side' else V['body_hw'] - 1
    lo, up = 12 - hw, 12 + hw

    s.rect(11, top, 2, 1, 'skin1')                      # neck
    for y in range(top + 1, LEGS_TOP):
        s.rect(lo, y, up - lo, 1, base)
        s.put(up - 1, y, sh)
        s.put(lo, y, hi if y < top + 4 else base)
    if facing == 'down':                                # crew neckline
        s.rect(10, top + 1, 4, 1, 'skin1')
        s.rect(11, top + 2, 2, 1, 'skin1')

    lift = ((0, 0), (1, 0), (0, 0), (0, 1))[frame % 4]
    for i, side in enumerate((-1, 1)):
        lx = 12 + (side * 3) - (3 if side > 0 else 0)
        for y in range(LEGS_TOP, SHOE_TOP):
            s.rect(lx, y - lift[i], 3, 1, 'wall1' if side < 0 else 'ink')
        for y in range(SHOE_TOP, CELL_H):
            s.rect(lx - (1 if side < 0 else 0), y - lift[i], 4, 1, 'ink')
        s.put(lx + (0 if side < 0 else 2), SHOE_TOP - lift[i], 'wall3')


def _arms(s, V, sweater, facing, frame, dy):
    """Drawn after the hair, so the forearms hang in front of it."""
    sh, base, _ = SWEATERS[sweater]
    top = V['torso_top'] + dy
    hw = V['body_hw'] if facing != 'side' else V['body_hw'] - 1
    swing = (0, -1, 0, 1)[frame % 4]
    for side in (-1, 1):
        ax = (12 - hw - 1) if side < 0 else (12 + hw)
        adj = swing * side
        out = ax - 1 if side < 0 else ax + 1      # second column, outward
        for y in range(top + 4 + max(0, adj), LEGS_TOP - 1 + adj):
            s.put(ax, y, base if side < 0 else sh)
            s.put(out, y, sh if side < 0 else base)
        for x in (ax, out):                        # hand
            s.put(x, LEGS_TOP - 1 + adj, 'skin2')
        s.put(out, LEGS_TOP + adj, 'skin1')


def frame_sprite(key, sweater, facing, frame, blink=False):
    V = VARIANTS[key]
    s = Surface(CELL_W, CELL_H)
    dy = -1 if frame in (1, 3) else 0

    _torso(s, V, sweater, facing, frame, dy)
    if facing == 'side':
        _draw_grid(s, SIDE, 6, 1 + dy, V['blush'], blink)
    else:
        _draw_grid(s, V['grid'], V['head_x'], 1 + dy,
                   V['blush'], blink, back=(facing == 'up'))
    _arms(s, V, sweater, facing, frame, dy)
    s.outline('ink')
    return s


def walk_sheet(key, sweater='blue'):
    """5 columns (idle + 4-frame walk) x 4 rows (down, up, left, right)."""
    out = Surface(CELL_W * 5, CELL_H * 4)
    rows = []
    for facing in ('down', 'up', 'side'):
        rows.append([frame_sprite(key, sweater, facing, f) for f in range(5)])
    rows.append([f.flipped() for f in rows[2]])
    for r, row in enumerate(rows):
        for c, f in enumerate(row):
            out.blit(f, c * CELL_W, r * CELL_H)
    return out


# ------------------------------------------------------------------ portrait
P = 64


def portrait(key, sweater, expr):
    """A 64x64 dialogue bust: the sprite head scaled x4, then detailed."""
    V = VARIANTS[key]
    sh, base, hi = SWEATERS[sweater]
    s = Surface(P, P)

    # shoulders
    for y in range(46, P):
        half = 19 + (y - 46) * 2 // 3
        s.rect(32 - half, y, half * 2, 1, base)
        for k in range(3):
            s.put(32 + half - 1 - k, y, sh)
            s.put(32 - half + k, y, hi)
    s.rect(27, 46, 10, 1, 'skin1')
    s.rect(29, 47, 6, 1, 'skin1')

    # head: the 14-wide sprite grid at x3, detailed afterwards
    rows = V['grid']
    Z = 3
    ox, oy = 32 - (len(rows[0]) * Z) // 2, 1
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch == '.':
                continue
            c = ch
            if c == 'b' and not V['blush'] and expr == 'neutral':
                c = 's'
            for j in range(Z):
                for i in range(Z):
                    s.put(ox + x * Z + i, oy + y * Z + j, INK[c])

    # soften the x4 blockiness on the hair edge and add strand detail
    for y in range(2, 62):
        for x in range(2, 62):
            if s.at(x, y) == 'hair2' and s.at(x, y - 1) is None:
                s.put(x, y, 'hair3')
            if s.at(x, y) == 'hair2' and (x + y) % 11 == 0:
                s.put(x, y, 'hair3')
            if s.at(x, y) == 'hair2' and s.at(x + 1, y) is None:
                s.put(x, y, 'hair1')

    # --- expression, drawn at full portrait resolution -------------------
    eys = _eye_rows(rows)
    ey = oy + eys[0] * Z
    eh = len(eys) * Z
    cols = [x for x, ch in enumerate(rows[eys[0]]) if ch in 'eE']
    groups, cur = [], [cols[0]]
    for x in cols[1:]:
        if x == cur[-1] + 1:
            cur.append(x)
        else:
            groups.append(cur); cur = [x]
    groups.append(cur)

    for g in groups:
        x0 = ox + g[0] * Z
        w = len(g) * Z
        for j in range(eh):                      # clear, then redraw
            for i in range(w):
                s.put(x0 + i, ey + j, 'skin2')
        if expr == 'happy':
            for i in range(w):
                k = 2 if i in (0, 1, w - 2, w - 1) else 0
                s.put(x0 + i, ey + eh // 2 + k, 'hair1')
                s.put(x0 + i, ey + eh // 2 + 1 + k, 'hair1')
        else:
            for j in range(eh - 2):
                for i in range(w):
                    s.put(x0 + i, ey + 1 + j, 'hair1')
            for i in range(w):
                s.put(x0 + i, ey, 'hair1')       # lash line
            s.put(x0 + 1, ey + 2, 'paper')
            s.put(x0 + 2, ey + 2, 'paper')
            s.put(x0 + w - 2, ey + eh - 3, 'leaf2')
        for i in range(w + 2):                   # brow
            s.put(x0 - 1 + i, ey - 4 - (1 if expr == 'happy' else 0), 'hair2')

    mr = [y for y, r in enumerate(rows) if 'm' in r or 'M' in r]
    my = oy + mr[0] * Z + 1
    for j in range(6):                           # clear the blocky mouth
        for i in range(20):
            if s.at(22 + i, my - 2 + j) in ('hair1', 'hair2'):
                s.put(22 + i, my - 2 + j, 'skin2')
    if expr == 'neutral':
        s.rect(30, my, 4, 1, 'hair1')
    elif expr == 'smile':
        s.rect(29, my, 6, 1, 'hair1')
        s.put(28, my - 1, 'hair1')
        s.put(35, my - 1, 'hair1')
    else:
        s.rect(28, my - 1, 8, 1, 'hair1')
        s.rect(29, my, 6, 1, 'rose1')
        s.rect(30, my + 1, 4, 1, 'hair1')

    if V['blush'] or expr in ('smile', 'happy'):
        for side in (-1, 1):
            for i in range(5):
                for j in range(2):
                    if (i + j) % 2 == 0 and not (i > 2 and j == 0):
                        s.put(32 + side * 16 - (i if side > 0 else -i),
                              my - 4 + j, 'rose3')

    s.outline('ink')
    return s


def portrait_sheet(key, sweater='blue'):
    out = Surface(P * 3, P)
    for i, expr in enumerate(('neutral', 'smile', 'happy')):
        out.blit(portrait(key, sweater, expr), i * P, 0)
    return out
