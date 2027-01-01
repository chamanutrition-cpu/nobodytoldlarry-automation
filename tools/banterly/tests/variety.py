"""Looks at the WHOLE course at once and fails when it repeats itself. (The old agents only saw one or two units.)"""
import json, glob, re, os, sys, collections
H = os.path.dirname(os.path.abspath(__file__)); D = os.environ.get('UNITDIR') or os.path.join(H, '..', '..', '..', 'docs/english/course/units')
U = [json.load(open(f)) for f in sorted(glob.glob(D + '/*-*.json'))]; N = max(1, len(U)); bad = []
day = re.compile(r'\b(Mon|Tues|Wednes|Thurs|Fri|Satur|Sun)days?\b'); C = collections.Counter
def limit(name, value, most):
    print(('PASS' if value <= most else 'FAIL'), name, value, '(limit', str(most) + ')'); value <= most or bad.append(name)
S = [(u['id'], s) for u in U for s in u['story']]
limit('% of stories with a weekday', round(100 * sum(bool(day.search(s['text'])) for _, s in S) / len(S)), 25)
first = C(re.findall(r"[\w']+", s['text'])[0] for _, s in S); print('  first words', first.most_common(5)); limit('% of stories with the same first word', round(100 * first.most_common(1)[0][1] / len(S)), 12)
limit('% of stories ending with happy or smiled', round(100 * sum(bool(re.search(r'\b(happy|smil\w+)\b[^.!?]*[.!?"\u201d]*\s*$', s['text'])) for _, s in S) / len(S)), 3)
nm = C(n for u in U for n in set(u['cast'].values())); print('  names', nm.most_common(5)); limit('% of units with the same character name', round(100 * nm.most_common(1)[0][1] / N), 12 if N > 50 else 100)
pl = C(L['day'].lower() for u in U for L in u['lessons']); print('  places', pl.most_common(5)); limit('% of lessons in the same place', round(100 * pl.most_common(1)[0][1] / (5 * N)), 2 if N > 50 else 100)
fo = C(s.get('form', 'none') for _, s in S); limit('% of stories in the same form', round(100 * fo.most_common(1)[0][1] / len(S)), 8 if N > 50 else 100)
sys.path.insert(0, os.path.join(H, '..')); import remix
limit('% of stories that open with a sound', round(100 * sum(remix.sound(s['text']) for _, s in S) / len(S)), 10)
ti = C(s['title'].lower() for _, s in S); limit('stories with a title used before', sum(v - 1 for v in ti.values()), 4)
cast2 = sum(len({w for L in u['lessons'] for w, _ in L['scene']}) < 8 for u in U); limit('% of units that follow the same people all week', round(100 * cast2 / N), 3)
qs = C(' '.join(q['q'].lower().split()[:3]) for u in U for L in u['lessons'] for q in L['q'] if q.get('q')); print('  question openings', qs.most_common(6)); limit('% of questions with the same opening', round(100 * qs.most_common(1)[0][1] / sum(qs.values()), 1), 6)
g = collections.defaultdict(set)
for u in U:
    P = ' '.join(p['p'].lower() for p in u['P'])
    for t in [s['text'] for s in u['story']] + [t for L in u['lessons'] for _, t in L['scene']]:
        w = re.findall(r"[a-z']+", t.lower())
        for i in range(len(w) - 7):
            k = ' '.join(w[i:i + 8]); g[k].add(u['id'])
same = {k: v for k, v in g.items() if len(v) > 1}; print('  shared 8-word strings', list(same.items())[:4]); limit('8-word strings used in more than one unit', len(same), 60)
print('units', N, 'variety:', 'FAIL ' + str(bad) if bad else 'PASS'); sys.exit(1 if bad else 0)
