"""Downloads unit pictures listed in tools/banterly/pics.json ({unit_id: url}) and saves small WebP files
into docs/english/img/units/<id>.webp (960 wide) and <id>-s.webp (320 wide). Writes docs/english/course/pics.json."""
import json, os, io, requests
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = json.load(open(os.path.join(ROOT, 'tools', 'banterly', 'pics.json')))
OUT = os.path.join(ROOT, 'docs', 'english', 'img', 'units'); os.makedirs(OUT, exist_ok=True)
done = []
for uid, url in SRC.items():
    big = os.path.join(OUT, uid + '.webp')
    if not os.path.exists(big):
        try:
            r = requests.get(url, timeout=60); r.raise_for_status()
            im = Image.open(io.BytesIO(r.content)).convert('RGB')
            im.resize((960, round(im.height * 960 / im.width)), Image.LANCZOS).save(big, 'WEBP', quality=78, method=6)
            im.resize((320, round(im.height * 320 / im.width)), Image.LANCZOS).save(os.path.join(OUT, uid + '-s.webp'), 'WEBP', quality=72, method=6)
            print('saved', uid, flush=True)
        except Exception as e:
            print('FAILED', uid, e, flush=True); continue
    done.append(uid)
json.dump(sorted(done), open(os.path.join(ROOT, 'docs', 'english', 'course', 'pics.json'), 'w'))
print('total', len(done))
