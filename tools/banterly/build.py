"""Builds the Lumbli app: app/index.template.html + app/styles + app/scripts -> docs/english/index.html.
Run: python3 tools/banterly/build.py   (add --check to only compare with the current file)."""
import re, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
APP = os.path.join(ROOT, 'app'); OUT = os.path.join(ROOT, 'docs', 'english', 'index.html')
def read(p): return open(os.path.join(APP, p), encoding='utf-8').read()
def build():
    t = read('index.template.html')
    t = re.sub(r'<!--#include-list ([^>]+?)-->', lambda m: ''.join(read(p) for p in m.group(1).split()), t)
    return re.sub(r'<!--#include ([^>]+?)-->', lambda m: read(m.group(1).strip()), t)
if __name__ == '__main__':
    html = build()
    if '--check' in sys.argv:
        same = open(OUT, encoding='utf-8').read() == html
        print('same as live file' if same else 'DIFFERENT from live file'); sys.exit(0 if same else 1)
    open(OUT, 'w', encoding='utf-8').write(html); print('built', OUT, len(html), 'bytes')
    try:  # the example answers of the speaking turns are published with the app, not with the big storage
        import shutil; A = os.path.join(ROOT, 'lumbli-audio'); B = os.path.join(ROOT, 'docs', 'english', 'course', 'turn'); os.makedirs(B, exist_ok=True)
        for f in os.listdir(A):
            if f.endswith('.json'): shutil.copy2(os.path.join(A, f), B)
    except Exception as e: print('turn recordings not copied:', e)
    try:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import audio_index; audio_index.main()
    except Exception as e: print('audio index skipped:', e)
