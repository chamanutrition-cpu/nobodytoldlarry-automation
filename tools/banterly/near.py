"""Same phrase check as the app (u2Used): the regex k, or most of the phrase's content words."""
import re
STOP = set('a an the to of in on at for and or but so is are was were be been it its this that my your his her our their me you he she we they i him them do does did with as by from up out about just really very'.split())
def words(t): return [w for w in re.sub(r"[^a-z' ]+", ' ', (t or '').lower().replace('’', "'")).split() if w and w not in STOP]
def core(p): return re.sub(r'[?!.]+$', '', re.sub(r'\.\.\.|…', '', p)).strip()
def near(p, t):
    pw, tw = words(core(p)), words(t)
    if not pw: return False
    hit = sum(1 for w in pw if any(h.startswith(w[:max(3, len(w) - 2)]) for h in tw))
    return hit / len(pw) >= (1 if len(pw) <= 2 else .6)
def uses(P, i, t):
    try:
        if re.search(r'\b(' + P[i]['k'] + r')\b', t or '', re.I) or re.search('(' + P[i]['k'] + r')\b', t or '', re.I): return True
    except re.error: pass
    return near(P[i]['p'], t)
