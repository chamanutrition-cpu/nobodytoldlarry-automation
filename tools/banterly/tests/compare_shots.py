"""Compare two screenshot folders (from shots.py). Prints the % of changed pixels per screen. Exit 1 if any screen changed more than the limit."""
import sys, os
from PIL import Image, ImageChops
a, b = sys.argv[1], sys.argv[2]; limit = float(sys.argv[3]) if len(sys.argv) > 3 else 0.5
bad = 0
for f in sorted(os.listdir(a)):
    if not f.endswith('.png') or not os.path.exists(os.path.join(b, f)): continue
    x = Image.open(os.path.join(a, f)).convert('RGB'); y = Image.open(os.path.join(b, f)).convert('RGB')
    if x.size != y.size:
        print(f'{f}: size {x.size} -> {y.size}'); bad += 1; continue
    d = ImageChops.difference(x, y).convert('L').point(lambda v: 255 if v > 24 else 0)
    pct = 100 * sum(d.histogram()[255:]) / (x.size[0] * x.size[1])
    print(f'{f}: {pct:.2f}% changed'); bad += pct > limit
sys.exit(1 if bad else 0)
