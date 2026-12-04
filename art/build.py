"""Render every sprite to PNG and regenerate the asset preview page.

    cd art && python3 build.py

Writes to ../assets/pixel/ and ../art/preview.html. Standard library only.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from pixel import write_png          # noqa: E402
import character                     # noqa: E402
import cat                           # noqa: E402

OUT = os.path.normpath(os.path.join(HERE, '..', 'assets', 'pixel'))
KEYS = ('A', 'B', 'C')
SWEATERS = ('blue', 'pink')


def build():
    if not os.path.isdir(OUT):
        os.makedirs(OUT)
    made = []
    for k in KEYS:
        for sw in SWEATERS:
            p = os.path.join(OUT, 'michelle-%s-%s.png' % (k.lower(), sw))
            write_png(p, character.walk_sheet(k, sw))
            made.append(p)
            p = os.path.join(OUT, 'portrait-%s-%s.png' % (k.lower(), sw))
            write_png(p, character.portrait_sheet(k, sw))
            made.append(p)
        p = os.path.join(OUT, 'cat-%s.png' % k.lower())
        write_png(p, cat.sheet(k))
        made.append(p)
    return made


# --------------------------------------------------------------- preview
CW, CH = character.CELL_W, character.CELL_H
KW, KH = cat.CELL_W, cat.CELL_H
ROWS = ('down', 'up', 'left', 'right')

CSS = """
*{box-sizing:border-box}
body{margin:0;background:#1a1430;color:#f4f0ff;padding:36px 16px 64px;
  font-family:"Quicksand",system-ui,sans-serif}
.inner{max-width:1040px;margin:0 auto}
h1,h2,h3,.px{font-family:"Silkscreen",ui-monospace,monospace;letter-spacing:.03em}
h1{font-size:26px;color:#ffe2a3;margin:0 0 6px}
.sup{font-family:"Silkscreen",monospace;font-size:10px;color:#35a8c4;
  letter-spacing:.14em;margin:0 0 26px}
h2{font-size:17px;color:#7fe3ee;border-top:2px solid #342a5e;
  margin:44px 0 4px;padding-top:20px}
.hint{color:#b9aee0;font-size:14px;margin:0 0 20px;max-width:64ch}
.card{background:#262046;border:2px solid #342a5e;border-radius:3px;
  padding:16px;margin-bottom:18px}
.card h3{font-size:13px;color:#d99a46;margin:0 0 3px}
.card .note{color:#b9aee0;font-size:13px;margin:0 0 14px}
img,.spr{image-rendering:pixelated;image-rendering:crisp-edges}
.lbl{font-family:"Silkscreen",monospace;font-size:9px;color:#b9aee0;
  letter-spacing:.08em;margin:16px 0 7px;display:block}
.sheet{background:#0c0a16;border:1px solid #342a5e;padding:8px;
  border-radius:2px;overflow-x:auto}
.sheet img{display:block}
.strip{display:flex;gap:18px;flex-wrap:wrap;align-items:flex-end}
.cell{text-align:center}
.cell span{display:block;font-family:"Silkscreen",monospace;font-size:8px;
  color:#b9aee0;margin-top:7px}
.spr{background-repeat:no-repeat;transform-origin:top left}
.pen{background:#0c0a16;border:1px solid #342a5e;border-radius:2px;padding:10px}
.row{display:flex;gap:26px;flex-wrap:wrap}
code{font-family:ui-monospace,monospace;font-size:12px;color:#ffe2a3}
"""


def _anim_css():
    """Walk-cycle keyframes: frames 1-4 of each row, idle is column 0."""
    out = []
    for r, name in enumerate(ROWS):
        out.append(
            '@keyframes walk-%s{from{background-position:%dpx %dpx}'
            'to{background-position:%dpx %dpx}}'
            % (name, -CW, -r * CH, -CW * 5, -r * CH))
    out.append(
        '@keyframes catwalk{from{background-position:%dpx 0}'
        'to{background-position:%dpx 0}}' % (-KW * 8, -KW * 12))
    out.append(
        '@keyframes catsit{from{background-position:0 0}'
        'to{background-position:%dpx 0}}' % (-KW * 2))
    return '\n'.join(out)


def preview_html():
    p = []
    p.append('<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">')
    p.append('<meta name="viewport" content="width=device-width,initial-scale=1">')
    p.append('<title>Sprite preview</title>')
    p.append('<link rel="preconnect" href="https://fonts.googleapis.com">')
    p.append('<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>')
    p.append('<link href="https://fonts.googleapis.com/css2?family=Silkscreen:wght@400;700'
             '&family=Quicksand:wght@400;500;600;700&display=swap" rel="stylesheet">')
    p.append('<style>%s\n%s</style></head><body><div class="inner">' % (CSS, _anim_css()))

    p.append('<p class="sup">STAGE 2 &middot; CHARACTER &amp; CAT &middot; PICK ONE OF EACH</p>')
    p.append('<h1>Sprite preview</h1>')
    p.append('<p class="hint">Every sprite below is built from the 32-colour palette, '
             'at 1&times; and 8&times;. Walk cycles and cat idles are running live. '
             'Nothing is in the room yet.</p>')

    # ---- character ----------------------------------------------------
    p.append('<h2>Michelle &mdash; 3 variations</h2>')
    p.append('<p class="hint">Each sheet is 5 columns (idle, then a 4-frame walk) '
             '&times; 4 rows (down, up, left, right). Cell size %d&times;%d.</p>'
             % (CW, CH))

    for k in KEYS:
        V = character.VARIANTS[k]
        p.append('<div class="card">')
        p.append('<h3>%s</h3><p class="note">%s</p>' % (V['name'], V['note']))

        for sw in SWEATERS:
            src = '../assets/pixel/michelle-%s-%s.png' % (k.lower(), sw)
            p.append('<span class="lbl">%s SWEATER &middot; SHEET AT 1&times;</span>'
                     % sw.upper())
            p.append('<div class="sheet"><img src="%s" width="%d" height="%d" alt=""></div>'
                     % (src, CW * 5, CH * 4))

            p.append('<span class="lbl">WALKING AT 8&times;</span>')
            p.append('<div class="strip">')
            for name in ROWS:
                p.append(
                    '<div class="cell"><div class="pen" style="width:%dpx;height:%dpx">'
                    '<div class="spr" style="width:%dpx;height:%dpx;'
                    'background-image:url(%s);transform:scale(8);'
                    'animation:walk-%s .64s steps(4) infinite"></div></div>'
                    '<span>%s</span></div>'
                    % (CW * 8 + 20, CH * 8 + 20, CW, CH, src, name, name))
            p.append('</div>')

            psrc = '../assets/pixel/portrait-%s-%s.png' % (k.lower(), sw)
            p.append('<span class="lbl">PORTRAIT 64&times;64 &middot; 1&times; AND 4&times;</span>')
            p.append('<div class="strip">')
            p.append('<div class="cell"><div class="pen"><img src="%s" width="%d" '
                     'height="64" alt=""></div><span>1x all three</span></div>' % (psrc, 64 * 3))
            for i, ex in enumerate(('neutral', 'smile', 'happy')):
                p.append(
                    '<div class="cell"><div class="pen" style="width:%dpx;height:%dpx">'
                    '<div class="spr" style="width:64px;height:64px;'
                    'background-image:url(%s);background-position:%dpx 0;'
                    'transform:scale(4)"></div></div><span>%s</span></div>'
                    % (64 * 4 + 20, 64 * 4 + 20, psrc, -64 * i, ex))
            p.append('</div>')
        p.append('</div>')

    # ---- cat ------------------------------------------------------------
    p.append('<h2>The cat &mdash; 3 variations</h2>')
    p.append('<p class="hint">Shell-chinchilla coat: pale cream with soft grey-cream '
             'tipping down the back, ears and tail &mdash; not a blue cat. '
             'Green eyes with dark liner. Cell size %d&times;%d.</p>' % (KW, KH))

    for k in KEYS:
        V = cat.VARIANTS[k]
        src = '../assets/pixel/cat-%s.png' % k.lower()
        p.append('<div class="card">')
        p.append('<h3>%s</h3><p class="note">%s</p>' % (V['name'], V['note']))
        p.append('<span class="lbl">SHEET AT 1&times;</span>')
        p.append('<div class="sheet"><img src="%s" width="%d" height="%d" alt=""></div>'
                 % (src, KW * len(cat.LABELS), KH))

        p.append('<span class="lbl">EVERY POSE AT 8&times;</span>')
        p.append('<div class="strip">')
        for i, lab in enumerate(cat.LABELS):
            p.append(
                '<div class="cell"><div class="pen" style="width:%dpx;height:%dpx">'
                '<div class="spr" style="width:%dpx;height:%dpx;background-image:url(%s);'
                'background-position:%dpx 0;transform:scale(5)"></div></div>'
                '<span>%s</span></div>'
                % (KW * 5 + 20, KH * 5 + 20, KW, KH, src, -KW * i, lab))
        p.append('</div>')

        p.append('<span class="lbl">LIVE &middot; BREATHING AND WALKING</span>')
        p.append('<div class="strip">')
        p.append('<div class="cell"><div class="pen" style="width:%dpx;height:%dpx">'
                 '<div class="spr" style="width:%dpx;height:%dpx;background-image:url(%s);'
                 'transform:scale(8);animation:catsit 1.8s steps(2) infinite"></div></div>'
                 '<span>idle</span></div>'
                 % (KW * 8 + 20, KH * 8 + 20, KW, KH, src))
        p.append('<div class="cell"><div class="pen" style="width:%dpx;height:%dpx">'
                 '<div class="spr" style="width:%dpx;height:%dpx;background-image:url(%s);'
                 'transform:scale(8);animation:catwalk .6s steps(4) infinite"></div></div>'
                 '<span>walk</span></div>'
                 % (KW * 8 + 20, KH * 8 + 20, KW, KH, src))
        p.append('</div></div>')

    p.append('</div></body></html>')
    return '\n'.join(p)


if __name__ == '__main__':
    files = build()
    path = os.path.join(HERE, 'preview.html')
    with open(path, 'w') as f:
        f.write(preview_html())
    total = sum(os.path.getsize(f) for f in files)
    print('%d sprite sheets, %.1f KB total' % (len(files), total / 1024.0))
    for f in files:
        print('  %-44s %5d B' % (os.path.relpath(f, HERE), os.path.getsize(f)))
    print('preview -> %s' % os.path.relpath(path, HERE))
