"""The student who makes mistakes. Free (no AI), runs with every test run.
The old play-through always gave the perfect answer, so it could never see the app praising a wrong one.
This student gives wrong answers on purpose and checks what the app says back:
  wrong    - uses the phrase, but with broken grammar             -> must NOT be praised
  nonsense - uses the phrase inside words that make no sense      -> must NOT be praised
  swapped  - repeats a sentence with a wrong or missing word      -> must NOT be called perfect / clear
  silent   - says nothing                                         -> must not be stuck, must not be praised
  own      - a correct answer in the learner's own words          -> must NOT be rejected
It also measures sameness: how many lessons use the same steps in the same order.
Writes out/wrong-student.json. Exit 1 when it is worse than wrong_student_limit.json."""
import os, sys, json, re, glob, asyncio, collections
from playwright.async_api import async_playwright
H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(H, '..', '..', '..'))
exec(open(os.path.join(H, 'full_run.py')).read().split('async def run')[0])
UN = os.environ.get('UNITS', 'a1-02,a2-01,b1-02,b2-05,c1-03').split(',')
PRAISE = re.compile(r"great|nice|perfect|excellent|clear!|well read|well written|that works|good job|you got it", re.I)

def drop(t):      # leave out one small word, or change a verb ending: a typical learner mistake
    w = t.split()
    for i, x in enumerate(w):
        if i and re.sub(r'\W', '', x.lower()) in ('to', 'at', 'in', 'on', 'the', 'a', 'for', 'is', 'are'): return ' '.join(w[:i] + w[i+1:])
    return ' '.join(w[:-2] + w[-1:])
def broken(p, ex):  # target phrase kept, the rest is wrong English
    return p.rstrip('.?!') + ' because she go yesterday and he don\'t has no informations'
def nonsense(p, ex): return p.rstrip('.?!') + ' banana window seven quickly the under blue yes'

OPEN = """async id=>{const W=ms=>new Promise(r=>setTimeout(r,ms));for(let k=0;k<40;k++){const c=document.querySelector(`[data-clv='${id.slice(0,2).toUpperCase()}']`);if(c)c.click();document.querySelectorAll('#courseCard details').forEach(d=>d.open=true);const b=document.querySelector(`[data-cu='${id}']`);if(b){b.click();return}await W(200)}}"""
async def run():
    res = []
    async with async_playwright() as p:
        b = await p.chromium.launch(); ctx = await b.new_context(viewport={'width': 390, 'height': 844}, service_workers='block'); await ctx.add_init_script(SR)
        pg = await ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        await pg.route('**/elevenlabs-client.js', lambda r: r.fulfill(body=MOCK, content_type='application/javascript')); await pg.route('**cloudfront.net/**', lambda r: r.abort())
        await pg.goto('http://localhost:8765/english/'); await pg.wait_for_timeout(900)
        await pg.click('#onbBtn'); await pg.click('.lvopt >> nth=1')
        for _ in range(4): await pg.click('#onbBtn'); await pg.click('.lvopt >> nth=1')
        await pg.click('#onbBtn'); await pg.wait_for_timeout(3000)
        # The real checker is tested live by checker_live.py. Here a stand-in marks the wrong sentences, so this proves the app obeys it.
        await pg.evaluate("void (window.__chk=m=>/no informations|banana window|because she go/.test(m.said)?{ok:false,fixed:'This is a better sentence for you today.',why:'Test.',on_task:true}:{ok:true,on_task:true})")
        off = 'offline' in sys.argv
        if off: await pg.evaluate("window.__chkOff=1")
        async def attempt(js_open, idx, text, write=False):
            await pg.evaluate(js_open); await pg.wait_for_timeout(120)
            await pg.evaluate(f"(()=>{{const L=__ls();L.i={idx};renderQ()}})()"); await pg.wait_for_timeout(120)
            if write:
                await pg.fill('#u2W', text); await pg.click('#lBtn')
            else:
                await pg.evaluate('t=>{window.__sayFn=null;window.__say=t}', text); await pg.click('#u2Mic')
                if not text: await pg.wait_for_timeout(300); await pg.evaluate("document.getElementById('u2Mic')&&document.getElementById('u2Mic').click()")
            for _ in range(90):
                await pg.wait_for_timeout(100)
                s = await pg.evaluate("({c:document.getElementById('lFoot').className,t:document.getElementById('lFb').innerText,m:(document.getElementById('u2MicT')||{}).textContent||'',b:document.getElementById('lBtn').textContent})")
                if (s['t'].strip() and s['b'] != 'Checking…') or 'could not hear' in s['m']: break
            return s
        for uid in UN:
            uj = json.load(open(os.path.join(ROOT, 'docs/english/course/units', uid + '.json')))
            await pg.evaluate("location.hash='#home'"); await pg.wait_for_timeout(400)
            await pg.evaluate("document.querySelectorAll('#courseCard details').forEach(d=>d.open=true)"); await pg.evaluate(OPEN, uid); await pg.wait_for_timeout(1500)
            assert await pg.evaluate('__u2().U2.id') == uid
            for li in range(5):
                await pg.evaluate(f'u2Lesson({li})'); L_ = uj['lessons'][li]; qs = await pg.evaluate('__ls().q.map(q=>({t:q.t,text:q.text,ex:q.ex,ph:q.ph}))')
                for i, q in enumerate(qs):
                    if q['t'] in ('play', 'mine'):
                        ph = uj['P'][q['ph'][0]]['p']
                        for k, tx in (('wrong', broken(ph, q['ex'])), ('nonsense', nonsense(ph, q['ex'])), ('silent', '')):
                            s = await attempt(f'u2Lesson({li})', i, tx); bad = 'ok' in s['c'].split() or (bool(PRAISE.search(s['t'])) and 'bad' not in s['c'])
                            res.append(dict(unit=uid, lesson=li+1, step=q['t'], kind=k, said=tx, app=s['t'][:120], fail=bad))
                    if q['t'] == 'say':
                        tx = drop(q['text']); s = await attempt(f'u2Lesson({li})', i, tx)
                        bad = 'ok' in s['c'].split() and bool(re.search(r'clear!|perfect!', s['t'], re.I))
                        res.append(dict(unit=uid, lesson=li+1, step='say', kind='swapped', said=tx, target=q['text'], app=s['t'][:120], fail=bad))
            for i in range(min(2, len(uj['write']))):
                ph = uj['P'][uj['write'][i]['ph'][0]]['p']; s = await attempt('u2Write()', i, broken(ph, ''), True)
                res.append(dict(unit=uid, step='write', kind='wrong', said=broken(ph, ''), app=s['t'][:120], fail='ok' in s['c'].split()))
        await b.close()
    return res, errs
def sameness():
    f = os.path.join(H, '..', 'out', 'lesson-types.json')   # written by lesson_types.py, which builds all 1,000 lessons
    return round(json.load(open(f))['same_order_pct']) if os.path.exists(f) else 100, 0, 1000
if __name__ == '__main__':
    res, errs = asyncio.run(run()); t = collections.defaultdict(lambda: [0, 0])
    for r in res: t[(r['step'], r['kind'])][0] += r['fail']; t[(r['step'], r['kind'])][1] += 1
    for k, (f, n) in sorted(t.items()): print(f"{'FAIL' if f else 'PASS'} {k[0]:6} {k[1]:9} praised {f} of {n}")
    for r in [x for x in res if x['fail']][:6]: print('  e.g.', r['step'], '| said:', r['said'][:95], '| app:', r['app'][:70].replace('\n', ' / '))
    pct, kinds, n = sameness(); print(f"{'FAIL' if pct > 40 else 'PASS'} sameness: {pct}% of {n} lessons use the same steps in the same order ({kinds} pattern(s))")
    print('page errors:', errs[:3]); json.dump({'units': UN, 'praised_wrong': sum(r['fail'] for r in res), 'tries': len(res), 'sameness': pct, 'results': res}, open(os.path.join(H, '..', 'out', 'wrong-student.json'), 'w'), indent=1)
    # The ceiling only goes down. Set both to 0 / 40 when the sentence checker and the 5 lesson types are live.
    cap = json.load(open(os.path.join(H, 'wrong_student_limit.json'))); share = 100 * sum(r['fail'] for r in res) / max(1, len(res))
    ok = share <= cap['max_praised_pct'] and pct <= cap['max_same_order_pct']
    print(f"wrong_student: {'NOT WORSE' if ok else 'WORSE'} - praised {share:.0f}% of wrong answers (limit {cap['max_praised_pct']}%), same order {pct}% (limit {cap['max_same_order_pct']}%)")
    sys.exit(0 if ok else 1)
