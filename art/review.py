"""Render a few frames for review WITHOUT touching ../assets/pixel/.

    cd art && python3 review.py

Writes ./_review/*.png and ./review.html. Use this to look at a change
before build.py commits it to the shipped sheets.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from pixel import write_png, Surface     # noqa: E402
import character                         # noqa: E402
import cat                               # noqa: E402

OUT = os.path.join(HERE, '_review')
CW, CH = character.CELL_W, character.CELL_H

# idle frame only, one per direction
SHOTS = [
    ('left',  'side', True),
    ('right', 'side', False),
    ('back',  'up',   False),
    ('front', 'down', False),
]

# Cell rows worth checking the two views against each other on.
GUIDES = [(13, 'eyes 13'), (16, 'eyes 16'), (22, 'chin 22'),
          (26, 'shoulders 26')]
HAIR_VERSION = 'A'


def build():
    if not os.path.isdir(OUT):
        os.makedirs(OUT)
    made = []
    for bang in sorted(character.BANGS):
        for name, facing, flip in SHOTS:
            f = character.frame_sprite('cream', facing, 0,
                                       version=HAIR_VERSION,
                                       bang=bang)
            if flip:
                f = f.flipped()
            p = os.path.join(OUT, '%s-%s.png' % (name, bang))
            write_png(p, f)
            made.append(('%s %s' % (name, bang), p))
    for name, facing, flip in SHOTS:
        f = character.frame_sprite('cream', facing, 0,
                                   version=HAIR_VERSION)
        if flip:
            f = f.flipped()
        p = os.path.join(OUT, '%s.png' % name)
        write_png(p, f)
        made.append((name, p))
    # the four walk frames of the right-facing row, so the drape can be
    # checked through the cycle without rebuilding the sheet
    row = Surface(CW * 4, CH)
    for i in range(4):
        row.blit(character.frame_sprite('cream', 'side', i + 1,
                                        version=HAIR_VERSION), i * CW, 0)
    p = os.path.join(OUT, 'walk-right.png')
    write_png(p, row)
    made.append(('walk-right', p))
    # the cat's two candidate side-view heads, beside the sit pose
    for k in sorted(cat.HEADS):
        p = os.path.join(OUT, 'cathead-%s.png' % k)
        write_png(p, cat.side_head(k))
        made.append(('cat head %s' % k, p))
    p = os.path.join(OUT, 'catsit.png')
    write_png(p, cat.sit('A', 0))
    made.append(('cat sit', p))
    # sit, the four walk frames and the two stretch frames, one strip
    frames = ([cat.sit('A', 0)] + [cat.walk('A', i) for i in range(4)]
              + [cat.stretch('A', i) for i in range(2)])
    strip = Surface(cat.CELL_W * len(frames), cat.CELL_H)
    for i, f in enumerate(frames):
        strip.blit(f, i * cat.CELL_W, 0)
    p = os.path.join(OUT, 'catside.png')
    write_png(p, strip)
    made.append(('cat side strip', p))
    return made


CSS = """
*{box-sizing:border-box}
body{margin:0;background:#1a1430;color:#f4f0ff;padding:36px 16px 64px;
  font-family:"Quicksand",system-ui,sans-serif}
.inner{max-width:900px;margin:0 auto}
h1{font-family:"Silkscreen",monospace;font-size:22px;color:#ffe2a3;margin:0 0 6px}
.sup{font-family:"Silkscreen",monospace;font-size:10px;color:#35a8c4;
  letter-spacing:.14em;margin:0 0 24px}
.hint{color:#b9aee0;font-size:14px;margin:0 0 22px;max-width:62ch}
.card{background:#262046;border:2px solid #342a5e;border-radius:3px;
  padding:16px;margin-bottom:18px}
.lbl{font-family:"Silkscreen",monospace;font-size:9px;color:#b9aee0;
  letter-spacing:.08em;margin:0 0 10px;display:block}
.strip{display:flex;gap:18px;flex-wrap:wrap;align-items:flex-end}
.cell{text-align:center}
.cell span{display:block;font-family:"Silkscreen",monospace;font-size:8px;
  color:#b9aee0;margin-top:7px}
.pen{background:#0c0a16;border:1px solid #342a5e;border-radius:2px;padding:10px}
.spr{image-rendering:pixelated;background-repeat:no-repeat;
  transform-origin:top left}
img{image-rendering:pixelated;display:block}
@keyframes catwalk{from{background-position:-20px 0}to{background-position:-100px 0}}
.rule{position:relative;display:inline-block;background:#0c0a16;
  border:1px solid #342a5e;border-radius:2px}
.rule .pair{display:flex}
.rule .pair img{display:block}
.rule .g{position:absolute;left:0;right:0;height:1px;background:#35a8c4;
  opacity:.85;pointer-events:none}
.rule .g b{position:absolute;right:4px;top:-11px;font-weight:400;
  font-family:"Silkscreen",monospace;font-size:8px;color:#7fe3ee}
"""


def cell(src, scale, label, w=CW, h=CH):
    return ('<div class="cell"><div class="pen" style="width:%dpx;height:%dpx">'
            '<div class="spr" style="width:%dpx;height:%dpx;'
            'background-image:url(%s);transform:scale(%d)"></div></div>'
            '<span>%s</span></div>'
            % (w * scale + 20, h * scale + 20, w, h, src, scale, label))


def ruler(scale=5):
    """Front, side and back at the same scale, with guides across all three."""
    w, h = CW * scale, CH * scale
    p = ['<div class="rule"><div class="pair">']
    for name in ('front', 'left', 'right', 'back'):
        p.append('<img src="_review/%s.png" width="%d" height="%d" alt="">'
                 % (name, w, h))
    p.append('</div>')
    for row, label in GUIDES:
        p.append('<div class="g" style="top:%dpx"><b>%s</b></div>'
                 % (row * scale, label))
    p.append('</div>')
    return '\n'.join(p)


def cat_head_card():
    """The two side-view head shapes, each beside the sit pose it must match."""
    hw, hh = cat.HEAD_W + 2, cat.HEAD_H + 2
    p = ['<div class="card"><span class="lbl">CAT &mdash; TWO SIDE-VIEW HEADS '
         '(THE SIT POSE IS THE ONE THEY HAVE TO MATCH)</span>',
         '<p class="hint">Front poses are untouched. Nothing else about the '
         'cat has been redrawn yet.</p>']
    for k in sorted(cat.HEADS):
        p.append('<p class="hint" style="margin:14px 0 8px">%s</p>'
                 % cat.HEADS[k]['note'])
        p.append('<div class="strip">')
        for scale in (10, 6, 2):
            p.append(cell('_review/cathead-%s.png' % k, scale,
                          'head %s %d&times;' % (k, scale), hw, hh))
        p.append(cell('_review/catsit.png', 6, 'sit (keep)',
                      cat.CELL_W, cat.CELL_H))
        p.append('</div>')
    p.append('</div>')
    kw, kh = cat.CELL_W, cat.CELL_H
    p.append('<span class="lbl">SIT, THE FOUR WALK FRAMES, THEN THE TWO '
             'STRETCH FRAMES &mdash; ALL AT THE SAME SCALE</span>')
    for scale in (7, 3, 1):
        p.append('<div class="pen" style="display:inline-block;'
                 'margin:0 10px 10px 0">'
                 '<img src="_review/catside.png" width="%d" height="%d" alt="">'
                 '</div>' % (kw * 7 * scale, kh * scale))
    p.append('<span class="lbl">LIVE &mdash; THE WALK</span>'
             '<div class="strip">'
             '<div class="cell"><div class="pen" style="width:%dpx;'
             'height:%dpx"><div class="spr" style="width:%dpx;height:%dpx;'
             'background-image:url(_review/catside.png);'
             'transform:scale(8);animation:catwalk .6s steps(4) infinite">'
             '</div></div><span>walk</span></div></div>'
             % (kw * 8 + 20, kh * 8 + 20, kw, kh))
    p.append('</div>')
    return '\n'.join(p)


def bangs_card():
    """The three bang shapes, front and side together, at 1x, 4x and 8x."""
    p = ['<div class="card"><span class="lbl">THREE BANG SHAPES &mdash; '
         'PICK ONE</span>']
    for key in sorted(character.BANGS):
        p.append('<p class="hint" style="margin:14px 0 8px">%s</p>'
                 % character.BANGS[key]['note'])
        p.append('<div class="strip">')
        for scale in (8, 4, 1):
            for view in ('front', 'right'):
                p.append(cell('_review/%s-%s.png' % (view, key), scale,
                              '%s %s %d&times;' % (view, key, scale)))
        p.append('</div>')
    p.append('</div>')
    return '\n'.join(p)


def html():
    p = ['<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">',
         '<title>Frame review</title>',
         '<link href="https://fonts.googleapis.com/css2?family=Silkscreen'
         '&family=Quicksand:wght@400;600&display=swap" rel="stylesheet">',
         '<style>%s</style></head><body><div class="inner">' % CSS,
         '<p class="sup">REVIEW ONLY &middot; THE SHIPPED SHEET IS UNCHANGED</p>',
         '<h1>Side view, redrawn off the front</h1>',
         '<p class="hint">Two idle frames and the back view. Nothing in '
         '<code>assets/pixel/</code> has been rebuilt.</p>',
         '<div class="card"><span class="lbl">ALL FOUR DIRECTIONS, SAME '
         'SCALE, WITH GUIDES AT THE EYES, CHIN AND SHOULDERS</span>',
         ruler(), '</div>',
         cat_head_card(),
         bangs_card(),
         '<div class="card"><span class="lbl">LEFT AND RIGHT, IDLE, AT 8&times;'
         '</span><div class="strip">',
         cell('_review/left.png', 8, 'left'),
         cell('_review/right.png', 8, 'right'),
         '</div></div>',
         '<div class="card"><span class="lbl">BACK &mdash; THE DRAPE</span>'
         '<div class="strip">',
         cell('_review/back.png', 8, 'back'),
         cell('_review/front.png', 8, 'front (unchanged)'),
         '</div></div>',
         '<div class="card"><span class="lbl">AT 1&times; AND 3&times;</span>'
         '<div class="strip">',
         cell('_review/left.png', 1, 'left'),
         cell('_review/left.png', 3, 'left'),
         cell('_review/right.png', 1, 'right'),
         cell('_review/right.png', 3, 'right'),
         cell('_review/back.png', 3, 'back'),
         '</div></div>',
         '<div class="card"><span class="lbl">THE FOUR RIGHT-FACING WALK '
         'FRAMES, FOR REFERENCE ONLY</span>',
         '<div class="pen" style="display:inline-block">'
         '<img src="_review/walk-right.png" width="%d" height="%d" alt="">'
         '</div></div>' % (CW * 4 * 4, CH * 4),
         '</div></body></html>']
    return '\n'.join(p)


if __name__ == '__main__':
    made = build()
    with open(os.path.join(HERE, 'review.html'), 'w') as f:
        f.write(html())
    for name, path in made:
        print('%-12s %5d B' % (name, os.path.getsize(path)))
