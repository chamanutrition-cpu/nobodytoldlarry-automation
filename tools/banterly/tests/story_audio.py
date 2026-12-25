"""Every story must play its own recording: one number per story, the text's own mark (_h), one clip per sentence."""
import json, glob, re, hashlib, os, sys, base64
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'docs', 'english')
bad = []; seen = {}
def clip_ok(t, b):  # speech runs ~4-30 letters a second (32 kbps = 4000 bytes a second)
    sec = len(b) * 3 / 4 / 4000; return 3 < len(t) / max(sec - .4, .15) < 45
for f in sorted(glob.glob(R + '/course/units/*-*.json')):
    u = json.load(open(f))
    for i, p in enumerate(u['story']):
        n = p['n']; w = f"{u['id']} story {i+1} (p{n})"
        if n in seen: bad.append(f'{w}: same number as {seen[n]}')
        seen[n] = w; a = f'{R}/audio/p{n}.json'
        if not os.path.exists(a): bad.append(w + ': no recording'); continue
        d = json.load(open(a)); ss = re.findall(r'[^.!?]+[.!?]+["\u201d]?\s*', p['text']) or [p['text']]
        if d.get('_h') != hashlib.md5(p['text'].encode()).hexdigest()[:10]: bad.append(w + ': recording was made for another text')
        if set(d) - {'_h'} != {f'p{n}s{k}' for k in range(len(ss))}: bad.append(w + ': sentence count is different'); continue
        k = [k for k, t in enumerate(ss) if len(t) > 25 and not clip_ok(t, d[f'p{n}s{k}'])]
        if k: bad.append(f'{w}: strange clip length in sentences {k}')
print('stories checked', len(seen)); [print('FAIL', b) for b in bad[:40]]
print('story_audio:', 'FAIL' if bad else 'PASS'); sys.exit(1 if bad else 0)
