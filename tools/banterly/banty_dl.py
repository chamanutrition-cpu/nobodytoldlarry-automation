"""Downloads Lumbli pose pictures listed in tools/banterly/banty.json ({"name": "url"}),
removes the plain white background (flood fill from the edges), crops, and saves
docs/english/img/banty/<name>.webp (transparent, 512 px high)."""
import json, os, io, urllib.request
from collections import deque
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, 'docs', 'english', 'img', 'banty'); os.makedirs(OUT, exist_ok=True)
LIST = json.load(open(os.path.join(ROOT, 'tools', 'banterly', 'banty.json')))

def cut(im, tol=34):
    im = im.convert('RGBA'); w, h = im.size; px = im.load()
    def bg(c): return c[0] > 255 - tol and c[1] > 255 - tol and c[2] > 255 - tol
    seen = bytearray(w * h); q = deque()
    for x in range(w):
        for y in (0, h - 1): q.append((x, y))
    for y in range(h):
        for x in (0, w - 1): q.append((x, y))
    while q:
        x, y = q.popleft(); i = y * w + x
        if seen[i]: continue
        seen[i] = 1
        if not bg(px[x, y]): continue
        r, g, b, a = px[x, y]; px[x, y] = (r, g, b, 0)
        for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if 0 <= nx < w and 0 <= ny < h and not seen[ny * w + nx]: q.append((nx, ny))
    # soften the edge: semi-transparent for near-white pixels touching the cut
    bbox = im.getbbox(); im = im.crop(bbox)
    s = 512 / im.height; im = im.resize((max(1, round(im.width * s)), 512), Image.LANCZOS)
    return im

for name, url in LIST.items():
    try:
        data = urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'banterly'}), timeout=60).read()
        if name.startswith('raw-'):
            # untouched download, processed later by hand
            rd = 'tools/banterly/raw'; os.makedirs(rd, exist_ok=True)
            Image.open(io.BytesIO(data)).convert('RGB').save(os.path.join(rd, name[4:] + '.png')); print('ok', name); continue
        if name.startswith('scene-'):
            # full scene pictures: keep the background, 960 px wide
            sd = os.path.join(os.path.dirname(OUT), 'scenes'); os.makedirs(sd, exist_ok=True)
            im = Image.open(io.BytesIO(data)).convert('RGB'); s = 960 / im.width
            im = im.resize((960, round(im.height * s)), Image.LANCZOS)
            im.save(os.path.join(sd, name[6:] + '.webp'), 'WEBP', quality=84); print('ok', name, im.size); continue
        im = cut(Image.open(io.BytesIO(data)))
        im.save(os.path.join(OUT, f'{name}.webp'), 'WEBP', quality=90)
        im.save(os.path.join(OUT, f'{name}.png'), optimize=False)
        print('ok', name, im.size)
    except Exception as e:
        print('FAIL', name, e)
