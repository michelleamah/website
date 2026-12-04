"""Render every sprite to PNG and regenerate the asset preview page.

    cd art && python3 build.py

Writes to ../assets/pixel/ and ./preview.html. Standard library only.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from pixel import write_png          # noqa: E402
import character                     # noqa: E402
import cat                           # noqa: E402

OUT = os.path.normpath(os.path.join(HERE, '..', 'assets', 'pixel'))
SWEATERS = ('blue', 'pink')
HAIRS = (('B', ''), ('A', '-down'))
BAGS = ('tan', 'rust', 'cream', 'rose')


def build():
    if not os.path.isdir(OUT):
        os.makedirs(OUT)
    made = []

    def put(name, surf):
        p = os.path.join(OUT, name)
        write_png(p, surf)
        made.append(p)

    for sw in SWEATERS:
        for v, suffix in HAIRS:
            put('michelle-%s%s.png' % (sw, suffix),
                character.walk_sheet(sw, version=v, bag='tan'))
        put('portrait-%s.png' % sw, character.portrait_sheet(sw))
    for b in BAGS:
        put('bag-%s.png' % b, character.walk_sheet('blue', version='B', bag=b))
    put('cat.png', cat.sheet('A'))
    return made


CW, CH = character.CELL_W, character.CELL_H
KW, KH = cat.CELL_W, cat.CELL_H
P = character.P
ROWS = ('down', 'up', 'left', 'right')

CSS = """
*{box-sizing:border-box}
body{margin:0;background:#1a1430;color:#f4f0ff;padding:36px 16px 64px;
  font-family:"Quicksand",system-ui,sans-serif}
.inner{max-width:1100px;margin:0 auto}
h1,h2,h3,.px{font-family:"Silkscreen",ui-monospace,monospace;letter-spacing:.03em}
h1{font-size:26px;color:#ffe2a3;margin:0 0 6px}
.sup{font-family:"Silkscreen",monospace;font-size:10px;color:#35a8c4;
  letter-spacing:.14em;margin:0 0 26px}
h2{font-size:17px;color:#7fe3ee;border-top:2px solid #342a5e;
  margin:44px 0 4px;padding-top:20px}
.hint{color:#b9aee0;font-size:14px;margin:0 0 20px;max-width:64ch}
.card{background:#262046;border:2px solid #342a5e;border-radius:3px;
  padding:16px;margin-bottom:18px}
img,.spr{image-rendering:pixelated;image-rendering:crisp-edges}
.lbl{font-family:"Silkscreen",monospace;font-size:9px;color:#b9aee0;
  letter-spacing:.08em;margin:18px 0 8px;display:block}
.sheet{background:#0c0a16;border:1px solid #342a5e;padding:8px;
  border-radius:2px;overflow-x:auto}
.sheet img{display:block}
.strip{display:flex;gap:18px;flex-wrap:wrap;align-items:flex-end}
.cell{text-align:center}
.cell span{display:block;font-family:"Silkscreen",monospace;font-size:8px;
  color:#b9aee0;margin-top:7px}
.spr{background-repeat:no-repeat;transform-origin:top left}
.pen{background:#0c0a16;border:1px solid #342a5e;border-radius:2px;padding:10px}
code{font-family:ui-monospace,monospace;font-size:12px;color:#ffe2a3}
"""


def _anim_css():
    out = []
    for r, name in enumerate(ROWS):
        out.append('@keyframes walk-%s{from{background-position:%dpx %dpx}'
                   'to{background-position:%dpx %dpx}}'
                   % (name, -CW, -r * CH, -CW * 5, -r * CH))
    out.append('@keyframes catwalk{from{background-position:%dpx 0}'
               'to{background-position:%dpx 0}}' % (-KW * 8, -KW * 12))
    out.append('@keyframes catsit{from{background-position:0 0}'
               'to{background-position:%dpx 0}}' % (-KW * 2))
    return '\n'.join(out)


def _still(src, row, scale, label, w=CW, h=CH):
    return ('<div class="cell"><div class="pen" style="width:%dpx;height:%dpx">'
            '<div class="spr" style="width:%dpx;height:%dpx;'
            'background-image:url(%s);background-position:0 %dpx;'
            'transform:scale(%d)"></div></div><span>%s</span></div>'
            % (w * scale + 20, h * scale + 20, w, h, src, -row * h,
               scale, label))


def preview_html():
    p = ['<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">',
         '<meta name="viewport" content="width=device-width,initial-scale=1">',
         '<title>Sprite preview</title>',
         '<link rel="preconnect" href="https://fonts.googleapis.com">',
         '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>',
         '<link href="https://fonts.googleapis.com/css2?family=Silkscreen:wght@400;700'
         '&family=Quicksand:wght@400;500;600;700&display=swap" rel="stylesheet">',
         '<style>%s\n%s</style></head><body><div class="inner">'
         % (CSS, _anim_css()),
         '<p class="sup">STAGE 2 &middot; PONYTAIL IN ALL FOUR VIEWS</p>',
         '<h1>Side views, bag, cat and portraits</h1>',
         '<p class="hint">A compact profile with a high ponytail. Every '
         'feature sits on the same row as its counterpart in the front view '
         '&mdash; brow 12, eyes 13&ndash;14, nose 17&ndash;18, mouth 20, '
         'chin 21 &mdash; so the three views are the same person. Front and '
         'back are untouched.</p>']

    # ---- side views, A vs B
    p.append('<h2>1 &middot; Side view &mdash; redrawn</h2>')
    for v, suffix, name in (('B', '', 'B &mdash; high ponytail'),
                            ('A', '-down', 'A &mdash; hair down')):
        src = '../assets/pixel/michelle-blue%s.png' % suffix
        p.append('<div class="card"><h2 style="border:0;margin:0;padding:0">'
                 '%s</h2>' % name)
        p.append('<span class="lbl">LEFT AND RIGHT AT 8&times;</span>'
                 '<div class="strip">')
        for r in (2, 3):
            p.append(_still(src, r, 8, ROWS[r]))
        p.append('</div><span class="lbl">AT 1&times; AND 4&times;</span>'
                 '<div class="strip">')
        for r in (2, 3):
            p.append(_still(src, r, 1, ROWS[r]))
            p.append(_still(src, r, 4, ROWS[r]))
        p.append('</div><span class="lbl">WALKING</span><div class="strip">')
        for r, nm in ((2, 'left'), (3, 'right')):
            p.append('<div class="cell"><div class="pen" style="width:%dpx;'
                     'height:%dpx"><div class="spr" style="width:%dpx;'
                     'height:%dpx;background-image:url(%s);transform:scale(6);'
                     'animation:walk-%s .64s steps(4) infinite"></div></div>'
                     '<span>%s</span></div>'
                     % (CW * 6 + 20, CH * 6 + 20, CW, CH, src, nm, nm))
        p.append('</div><span class="lbl">ALL FOUR DIRECTIONS</span>'
                 '<div class="strip">')
        for r, nm in enumerate(ROWS):
            p.append(_still(src, r, 5, nm))
        p.append('</div></div>')

    # ---- bag options
    p.append('<h2>2 &middot; The bag &mdash; four palettes</h2>')
    p.append('<p class="hint">A small crossbody bag held at the hip, with the '
             'strap crossing the body. It swings one frame behind the walk. '
             '<code>rust</code> is the terracotta option.</p>')
    p.append('<div class="card"><div class="strip">')
    for b in BAGS:
        src = '../assets/pixel/bag-%s.png' % b
        p.append(_still(src, 0, 8, b))
        p.append(_still(src, 3, 8, b + ' / side'))
    p.append('</div><span class="lbl">AT 1&times;</span><div class="strip">')
    for b in BAGS:
        src = '../assets/pixel/bag-%s.png' % b
        p.append(_still(src, 0, 1, b))
        p.append(_still(src, 1, 1, b + ' / back'))
    p.append('</div></div>')

    # ---- cat
    src = '../assets/pixel/cat.png'
    p.append('<h2>3 &middot; The cat &mdash; reverted</h2>')
    p.append('<p class="hint">Back to the earlier, slimmer design.</p>')
    p.append('<div class="card"><span class="lbl">EVERY POSE AT 6&times;</span>'
             '<div class="strip">')
    for i, lab in enumerate(cat.LABELS):
        p.append('<div class="cell"><div class="pen" style="width:%dpx;height:%dpx">'
                 '<div class="spr" style="width:%dpx;height:%dpx;background-image:url(%s);'
                 'background-position:%dpx 0;transform:scale(6)"></div></div>'
                 '<span>%s</span></div>'
                 % (KW * 6 + 20, KH * 6 + 20, KW, KH, src, -KW * i, lab))
    p.append('</div><span class="lbl">SHEET AT 1&times;</span>')
    p.append('<div class="sheet"><img src="%s" width="%d" height="%d" alt="">'
             '</div>' % (src, KW * len(cat.LABELS), KH))
    p.append('<span class="lbl">LIVE</span><div class="strip">')
    for name, anim in (('idle', 'catsit 1.8s steps(2)'),
                       ('walk', 'catwalk .6s steps(4)')):
        p.append('<div class="cell"><div class="pen" style="width:%dpx;height:%dpx">'
                 '<div class="spr" style="width:%dpx;height:%dpx;background-image:url(%s);'
                 'transform:scale(8);animation:%s infinite"></div></div>'
                 '<span>%s</span></div>'
                 % (KW * 8 + 20, KH * 8 + 20, KW, KH, src, anim, name))
    p.append('</div></div>')

    # ---- portraits
    p.append('<h2>4 &middot; Portraits</h2>')
    p.append('<p class="hint">The happy mouth has moved up to a third of the '
             'way from nose to chin, the closed eyes are clearer arcs, the '
             'nose has a lit bridge and a shadow under the tip, and the clip '
             'is in the hair.</p>')
    for sw in SWEATERS:
        ps = '../assets/pixel/portrait-%s.png' % sw
        p.append('<div class="card"><span class="lbl">%s SWEATER</span>'
                 '<div class="strip">' % sw.upper())
        for i, e in enumerate(('neutral', 'smile', 'happy')):
            p.append('<div class="cell"><div class="pen" style="width:%dpx;'
                     'height:%dpx"><div class="spr" style="width:%dpx;'
                     'height:%dpx;background-image:url(%s);'
                     'background-position:%dpx 0"></div></div><span>%s</span>'
                     '</div>' % (P + 20, P + 20, P, P, ps, -P * i, e))
        p.append('</div></div>')

    # ---- full sheets
    p.append('<h2>5 &middot; Full sheets at 1&times;</h2><div class="card">')
    for sw in SWEATERS:
        for v, suffix in HAIRS:
            src = '../assets/pixel/michelle-%s%s.png' % (sw, suffix)
            p.append('<span class="lbl">%s &middot; HAIR %s</span>'
                     % (sw.upper(), v))
            p.append('<div class="sheet"><img src="%s" width="%d" height="%d" '
                     'alt=""></div>' % (src, CW * 5, CH * 4))
    p.append('</div>')

    p.append('</div></body></html>')
    return '\n'.join(p)


if __name__ == '__main__':
    files = build()
    path = os.path.join(HERE, 'preview.html')
    with open(path, 'w') as f:
        f.write(preview_html())
    total = sum(os.path.getsize(f) for f in files)
    print('%d sheets, %.1f KB total' % (len(files), total / 1024.0))
    for f in files:
        print('  %-36s %5d B' % (os.path.relpath(f, HERE), os.path.getsize(f)))
