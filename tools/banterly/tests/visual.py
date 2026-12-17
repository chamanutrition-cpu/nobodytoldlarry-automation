"""Visual check: takes the main screens and compares them with the saved pictures in visual_baseline/.
Fails when a screen changed more than LIMIT % of its pixels, so layout bugs are caught before release.
If a change is on purpose, save the new pictures:  python3 tools/banterly/tests/visual.py --update"""
import os, sys, subprocess, tempfile, shutil
from PIL import Image, ImageChops
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
BASE = os.path.join(HERE, 'visual_baseline'); LIMIT = float(os.environ.get('VIS_LIMIT', '1.0'))
SKIP = {'16-all-levels.png', '07-lesson-wrong-feedback.png', '08-lesson-right-feedback.png'}  # mid-transition or timing-based screens (covered by the lesson tests)
def small(p):
    im = Image.open(p).convert('RGB'); return im.resize((390, round(im.height * 390 / im.width)), Image.LANCZOS)
tmp = tempfile.mkdtemp()
env = dict(os.environ, VIS='1')
subprocess.run([sys.executable, os.path.join(ROOT, 'tools', 'banterly', 'shots.py'), tmp], env=env, capture_output=True, text=True, timeout=600)
shots = sorted(f for f in os.listdir(tmp) if f.endswith('.png') and f not in SKIP)
if not shots: print('visual: no screenshots taken'); sys.exit(1)
if '--update' in sys.argv:
    shutil.rmtree(BASE, ignore_errors=True); os.makedirs(BASE)
    for f in shots: small(os.path.join(tmp, f)).save(os.path.join(BASE, f), optimize=True)
    print('visual: saved', len(shots), 'pictures'); sys.exit(0)
bad = []
for f in shots:
    b = os.path.join(BASE, f)
    if not os.path.exists(b): print(f'{f}: NEW screen (no saved picture)'); bad.append(f); continue
    x = Image.open(b).convert('RGB'); y = small(os.path.join(tmp, f))
    if x.size != y.size: print(f'{f}: size {x.size} -> {y.size}'); bad.append(f); continue
    d = ImageChops.difference(x, y).convert('L').point(lambda v: 255 if v > 32 else 0)
    pct = 100 * d.histogram()[255] / (x.size[0] * x.size[1]); print(f'{f}: {pct:.2f}% changed')
    if pct > LIMIT:
        bad.append(f); out = os.path.join(ROOT, 'visual_diff'); os.makedirs(out, exist_ok=True)
        w = Image.new('RGB', (x.width * 3 + 20, x.height), 'white'); w.paste(x, (0, 0)); w.paste(y, (x.width + 10, 0))
        w.paste(Image.composite(Image.new('RGB', x.size, (255, 0, 60)), y, d), (2 * x.width + 20, 0)); w.save(os.path.join(out, f))
print('visual: PASS' if not bad else f'visual: FAIL {bad} (pictures in visual_diff/: before | after | changes). If the change is on purpose run: python3 tools/banterly/tests/visual.py --update')
sys.exit(1 if bad else 0)
