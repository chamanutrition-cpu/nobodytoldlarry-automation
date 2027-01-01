"""Helpers for agents that change the app: they read and edit the source in app/, then build docs/english/index.html."""
import os, re, glob, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
APP = os.path.join(ROOT, 'app')

def files():
    out = ['index.template.html']
    for pat in ('styles/*.css', 'scripts/main/*.js', 'scripts/*.js'):
        out += sorted(os.path.relpath(p, APP) for p in glob.glob(os.path.join(APP, pat)))
    return out

def bundle():
    """All app source in one text, each file marked with === FILE: path ===."""
    return ''.join(f'\n=== FILE: {f} ===\n' + open(os.path.join(APP, f), encoding='utf-8').read() for f in files())

def snapshot():
    return {f: open(os.path.join(APP, f), encoding='utf-8').read() for f in files()}

def restore(snap):
    for f, t in snap.items(): open(os.path.join(APP, f), 'w', encoding='utf-8').write(t)

def apply_edits(edits):
    """Each edit {old,new} must match exactly once across all source files. Raises ValueError otherwise."""
    cur = snapshot()
    for e in edits:
        old, new = e.get('old', ''), e.get('new', '')
        hits = [(f, t.count(old)) for f, t in cur.items() if old and old in t]
        total = sum(n for _, n in hits)
        if total != 1: raise ValueError(f'edit text found {total} times: {old[:100]!r}')
        f = hits[0][0]; cur[f] = cur[f].replace(old, new)
    restore(cur)

def build():
    p = subprocess.run([sys.executable, os.path.join(ROOT, 'tools', 'banterly', 'build.py')], capture_output=True, text=True)
    if p.returncode: raise RuntimeError(p.stderr[-500:])

def bump_version():
    sw = os.path.join(ROOT, 'docs', 'english', 'sw.js'); t = open(sw).read()
    m = re.search(r'banterly-v(\d+)', t); n = int(m.group(1)) + 1
    open(sw, 'w').write(t.replace(m.group(0), f'banterly-v{n}'))
    tp = os.path.join(APP, 'index.template.html'); s = open(tp).read()
    open(tp, 'w').write(re.sub(r'<meta name="app-version" content="v\d+">', f'<meta name="app-version" content="v{n}">', s))
