"""Builds and draws every step of all 1,000 lessons. Free. Fails on: page error, a type with too few steps, a lesson that does
not end with free speaking, the same type twice in a row, a gap/spot with a broken answer, or text wider than the phone."""
import os, sys, json, glob, asyncio, collections
from playwright.async_api import async_playwright
H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(H, '..', '..', '..'))
exec(open(os.path.join(H, 'full_run.py')).read().split('async def run')[0])
JS = r"""([id,d])=>{const out=[];__u2set(id,d);
 for(let i=0;i<5;i++){const P=__plan(i),bad=[];u2Lesson(i);const LS=__ls();LS.q.forEach((q,n)=>{LS.i=n;try{__rq()}catch(e){bad.push(q.t+' threw '+e.message);return}
   const b=document.getElementById('lBody');if(b.scrollWidth>b.clientWidth+1)bad.push(q.t+' wider than the phone');if(/undefined|\bNaN\b/.test(b.innerText))bad.push(q.t+' shows undefined');
   if(q.t==='gap'&&(new Set(q.o.map(x=>x.toLowerCase())).size!==3||!q.o.every(x=>x.length>1)))bad.push('gap options '+JSON.stringify(q.o));
   if(q.t==='spot'&&q.right.toLowerCase()===q.wrong.toLowerCase())bad.push('spot same word');if(q.t==='match'&&!(q.ids&&q.ids.length>=4))bad.push('match '+JSON.stringify(q).slice(0,200));
   if(q.t==='judge'&&!q.text)bad.push('judge empty')});
  out.push({id,i,T:P.T,sig:LS.q.map(q=>q.t+(q.mem?'*':'')+(q.chat?'~':'')).join(','),last:LS.q[LS.q.length-1].t,n:LS.q.length,rest:P.rest.length,bad})}
 return out}"""
async def run():
    async with async_playwright() as p:
        b = await p.chromium.launch(); ctx = await b.new_context(viewport={'width': 390, 'height': 844}, service_workers='block'); await ctx.add_init_script(SR)
        pg = await ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        await pg.route('**/elevenlabs-client.js', lambda r: r.fulfill(body=MOCK, content_type='application/javascript')); await pg.route('**cloudfront.net/**', lambda r: r.abort())
        await pg.goto('http://localhost:8765/english/'); await pg.wait_for_timeout(1200)
        await pg.evaluate("document.querySelectorAll('#onb,.onb').forEach(x=>x.remove())")
        res = []
        for f in sorted(glob.glob(os.path.join(ROOT, 'docs/english/course/units/*.json'))):
            d = json.load(open(f))
            if isinstance(d, dict): res += await pg.evaluate(JS, [os.path.basename(f)[:-5], d])
        await b.close(); return res, errs
res, errs = asyncio.run(run()); bad = [(r['id'], r['i'] + 1, x) for r in res for x in r['bad']]
sig = collections.Counter(r['sig'] for r in res); rep = sum(a['T'] == b['T'] for a, b in zip(res, res[1:]) if a['id'][:2] == b['id'][:2])
end = [r['id'] for r in res if r['last'] not in ('play', 'mine', 'again')]; few = [(r['id'], r['i'], r['sig']) for r in res if r['n'] < 6]
print(len(res), 'lessons'); [print(' ', v, k) for k, v in sig.most_common(8)]
print('steps per lesson', min(r['n'] for r in res), '-', max(r['n'] for r in res))
for name, v in (('problems', bad), ('page errors', errs), ('do not end with speaking', end), ('under 6 steps', few)): print('PASS' if not v else 'FAIL', name, len(v), v[:6])
print('PASS' if not rep else 'FAIL', 'same type twice in a row', rep); top = 100 * sig.most_common(1)[0][1] / len(res); print('same order: %.0f%%' % top)
json.dump({'same_order_pct': top}, open(os.path.join(H, '..', 'out', 'lesson-types.json'), 'w')); sys.exit(1 if bad or errs or end or few or rep or top > 40 else 0)
