"""Plays the new exercises with right and with wrong answers. A wrong answer must never be called right."""
import os, sys, json, glob, asyncio
from playwright.async_api import async_playwright
H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(H, '..', '..', '..'))
exec(open(os.path.join(H, 'full_run.py')).read().split('async def run')[0])
CU = os.path.join(ROOT, 'docs/english/course/units'); SHOT = os.environ.get('SHOT'); DIR = os.environ.get('UNITDIR', CU)
fails = []
def ok(n, c, x=''):
    print('PASS' if c else 'FAIL', n, x if not c else ''); c or fails.append(n)
WRONG = r"""async()=>{const W=ms=>new Promise(r=>setTimeout(r,ms)),L=__ls(),q=L.q[L.i],b=()=>document.getElementById('lBtn'),f=()=>document.getElementById('lFb').textContent;
 if(q.t==='type'){for(let k=0;k<2;k++){const t=document.getElementById('u2W');t.value='banana moon';t.dispatchEvent(new Event('input'));b().click();await W(120)}}
 else if(q.t==='talk'){window.__sayFn=null;window.__say='yes';for(let k=0;k<2;k++){document.getElementById('u2Mic').click();await W(900)}}
 else for(let k=1;k<3;k++){const o=[...document.querySelectorAll('#lBody .opt')].find(x=>x.dataset.v===q.o[k]);o.click();b().click();await W(120)}
 return {t:q.t,res:q.res,fb:f()}}"""
async def run():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required']); ctx = await b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2, service_workers='block'); await ctx.add_init_script(SR)
        pg = await ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        await pg.route('**/elevenlabs-client.js', lambda r: r.fulfill(body=MOCK, content_type='application/javascript')); await pg.route('**cloudfront.net/**', lambda r: r.abort())
        await pg.goto('http://localhost:8765/english/'); await pg.wait_for_timeout(1200); await pg.evaluate("document.querySelectorAll('#onb,.onb').forEach(x=>x.remove())")
        seen = {}; start = []; stuck = []; wrong = []
        ids = [i for i in (os.environ.get('IDS') or 'a1-05,a1-06,b1-05,b1-06').split(',') if os.path.exists(f'{DIR}/{i}.json')]
        for uid in ids:
            d = json.load(open(f'{DIR}/{uid}.json')); await pg.evaluate("([i,d])=>__u2set(i,d)", [uid, d])
            for li in range(5):
                await pg.evaluate(f'u2Lesson({li})'); await pg.wait_for_timeout(200)
                T = await pg.evaluate('__ls().q.map(q=>q.t+(q.m?":"+q.m:"")+(q.van?":van":""))')
                TT = [x for x in T if x.split(':')[0] != 'warm']
                if TT[:3] != ['new', 'new', 'gist'] or 'next' in T or (d['lessons'][li].get('turn') and (TT[-2] != 'turn' or TT[-1] not in ('again', 'mine'))): start.append((uid, li + 1, T))
                for n, t in enumerate(T):
                    if t in seen: continue
                    seen[t] = uid
                    if t.split(':')[0] in ('lie', 'where', 'who', 'finish', 'type', 'talk') or t == 'say:van':
                        await pg.evaluate(f'(()=>{{__ls().i={n};__rq()}})()'); await pg.wait_for_timeout(700)
                        if SHOT: await pg.screenshot(path=f"{SHOT}/x-{t.replace(':', '-')}.png")
                        if t != 'say:van':
                            r = await pg.evaluate(WRONG); wrong.append((t, r['res'], r['fb'][:70]))
                await pg.evaluate(f'u2Lesson({li})'); await pg.wait_for_timeout(200)
                r = await asyncio.wait_for(pg.evaluate(STEP), 200)
                if not await pg.evaluate('!!__ls().fin') or any(str(x).startswith(('STUCK', 'UNKNOWN')) for x in r): stuck.append((uid, li + 1, r[-3:]))
        print('kinds of steps', sorted(seen)); [print('  wrong answer ->', w) for w in wrong]
        ok('every lesson teaches first: two phrases, the conversation, then exercises', not start, start[:4])
        ok('all lessons can be finished', not stuck, stuck[:4]); ok('wrong answers are never "right"', all((r or 0) < 1 for _, r, _ in wrong), wrong)
        ok('at least 18 kinds of steps', len(seen) >= 18, len(seen)); ok('no page errors', not errs, errs[:3]); await b.close()
asyncio.run(run()); print('new_exercises:', 'FAIL' if fails else 'PASS'); sys.exit(1 if fails else 0)
