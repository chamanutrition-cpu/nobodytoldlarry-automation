"""Writes docs/english/audio/index.json: every pre-made phrase recording -> the pack it is in.
The app uses it so any phrase (Review cards, examples) plays the real recorded voice
instead of the phone's built-in voice, which iPhones mute in silent mode."""
import json, glob, os
D = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'docs', 'english', 'audio')
import re
def norm(t): return re.sub(r'[.!?\u2026]+$', '', ' '.join(t.lower().replace('\u2019', "'").split()))
def main():
    idx = {}
    for f in sorted(glob.glob(os.path.join(D, '*.json'))):
        n = os.path.basename(f)[:-5]
        if n == 'index': continue
        try: d = json.load(open(f))
        except Exception: continue
        if not isinstance(d, dict): continue
        for k, v in d.items():
            if isinstance(v, str) and len(v) > 200: idx.setdefault(norm(k), n)
    json.dump(idx, open(os.path.join(D, 'index.json'), 'w'), separators=(',', ':'))
    print('audio index', len(idx), 'phrases')
if __name__ == '__main__': main()
