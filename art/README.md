# Pixel art pipeline

Standard library Python only — no Pillow, no build step, nothing added to the repo.

    cd art && python3 build.py

Renders every sprite to `../assets/pixel/*.png` and regenerates `preview.html`.

| File | What it holds |
| --- | --- |
| `pixel.py` | The 32-colour palette, a drawing surface, and a PNG writer built on `zlib`. |
| `character.py` | Michelle, 32x48. Front, back and profile are three separate hand-authored grids - no view is another one mirrored or reused. Arms and legs are generated so the walk cycle stays consistent. The 128x128 portrait is built at full resolution, not scaled from the sprite. |
| `cat.py` | The cat. Pose grids plus a region shader that lays the shell-chinchilla tipping over the crown, back and tail. |
| `build.py` | Renders the sheets and writes the preview page. |

To change the art, edit the grids — a row that is the wrong width raises an error
naming the file, row and width, so a typo can't silently skew a sprite.

Sheet layouts: Michelle is 5 columns (idle, then a 4-frame walk) × 4 rows
(down, up, left, right) at 32×48 per cell. Portraits are 3 × 128×128
(neutral, smile, happy). The cat is 12 frames at 20×16.

The palette is 34 colours: the 32 approved, plus a fourth skin tone and a
dedicated blush. The cat's darkest tipping was widened to `#A89384` so the
shaded coat reads at sprite size.
