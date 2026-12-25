"""Takes phone screenshots of Banterly's main screens for the auditor (runs in GitHub Actions)."""
import asyncio, os, sys, subprocess, time
from playwright.async_api import async_playwright
T = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(T))
OUTD = sys.argv[1]; os.makedirs(OUTD, exist_ok=True)
SR = open(os.path.join(T, 'fake_sr.js')).read(); STEP = open(os.path.join(T, 'step.js')).read(); MOCK = open(os.path.join(T, 'mock_el.js')).read()
srv = subprocess.Popen([sys.executable, '-m', 'http.server', '8765'], cwd=os.path.join(ROOT, 'docs'), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1.5)
U = 'http://localhost:8765/english/'
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-fake-ui-for-media-stream', '--use-fake-device-for-media-stream', '--autoplay-policy=no-user-gesture-required'])
        VIS = os.environ.get('VIS')  # visual check: same pictures every run (no motion, fixed clock, fixed randomness)
        ctx = await b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True, service_workers='block', reduced_motion='reduce' if VIS else 'no-preference')
        await ctx.add_init_script(SR)
        if VIS:
            await ctx.add_init_script("""(()=>{HTMLMediaElement.prototype.play=function(){const a=this;setTimeout(()=>{try{a.onended&&a.onended()}catch(e){}},5);return Promise.resolve()};let x=12345;Math.random=()=>{x=(x*1103515245+12345)%2147483648;return x/2147483648};
             const st=()=>{const s=document.createElement('style');s.textContent='*,*::before,*::after{animation:none!important;transition:none!important;caret-color:transparent!important}#snowfx,#bhello,.bsay,#readyfx,.confetti,#confetti,canvas{display:none!important}';(document.head||document.documentElement).appendChild(s)};
             if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',st);else st()})()""")
        pg = await ctx.new_page(); errs = []
        if VIS: await pg.clock.set_fixed_time('2026-12-17T10:00:00')
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.route('**/elevenlabs-client.js', lambda r: r.fulfill(body=MOCK, content_type='application/javascript'))
        async def shot(name, full=False):
            await pg.wait_for_timeout(700)
            if os.environ.get('VIS'):
                await pg.evaluate("(()=>{document.documentElement.style.scrollBehavior='auto';window.scrollTo(0,0);document.querySelectorAll('*').forEach(e=>{if(e.scrollTop)e.scrollTop=0})})()"); await pg.wait_for_timeout(150)
            await pg.evaluate("document.querySelectorAll('.sl.on').forEach(x=>x.classList.remove('on'))"); await pg.screenshot(path=os.path.join(OUTD, name + '.png'), full_page=full); print('shot', name, flush=True)
        async def safe(coro, label):
            try: await coro
            except Exception as e: errs.append(f'{label}: {str(e)[:200]}')
        await pg.goto(U); await pg.evaluate('localStorage.clear()'); await pg.reload(); await pg.wait_for_timeout(1200)
        await shot('01-onboarding-welcome')
        await pg.click('#onbBtn'); await pg.wait_for_timeout(500); await shot('02-onboarding-step2')
        await pg.click('.lvopt >> nth=2')
        for i in range(3):
            await pg.click('#onbBtn'); await pg.wait_for_timeout(400)
            if i == 2: await shot("03-onboarding-step4")
            await pg.click('.lvopt >> nth=1')
        await pg.click('#onbBtn'); await pg.wait_for_timeout(400); await shot('03b-onboarding-habit'); await pg.click('.lvopt >> nth=1')
        await pg.click('#onbBtn'); await pg.wait_for_timeout(3500)
        await shot('04-home-top'); await shot('05-home-full', True)
        await safe(pg.click('#goLesson'), 'open lesson'); await pg.wait_for_timeout(1500)
        await shot('06-lesson-q1-gist')
        await pg.evaluate("document.querySelector('#u2Play')&&document.querySelector('#u2Play').click()"); await pg.wait_for_timeout(2500)
        await pg.evaluate("(()=>{const L=__ls();const q=L.q[L.i];const o=[...document.querySelectorAll('#lBody .opt')].find(x=>x.dataset.v===q.o[1]);o&&o.click()})()")
        await safe(pg.click('#lBtn'), 'check wrong'); await shot('07-lesson-wrong-feedback')
        await pg.evaluate("(()=>{const L=__ls();const q=L.q[L.i];const o=[...document.querySelectorAll('#lBody .opt')].find(x=>x.dataset.v===q.o[0]);o&&o.click()})()")
        await safe(pg.click('#lBtn'), 'check right'); await shot('08-lesson-right-feedback')
        await safe(pg.click('#lBtn'), 'continue'); await shot('09-lesson-q2-notice')
        for k in range(30):
            t = await pg.evaluate("(()=>{const L=__ls();return L&&!L.fin?L.q[L.i].t:'fin'})()")
            if t in ('say', 'fin'): break
            await pg.evaluate("(async()=>{const L=__ls();const q=L.q[L.i];const o=[...document.querySelectorAll('#lBody .opt')].find(x=>x.dataset.v===q.o[0]);if(o){o.click();document.getElementById('lBtn').click();await new Promise(r=>setTimeout(r,300));document.getElementById('lBtn').click()}})()")
            await pg.wait_for_timeout(500)
        await shot('10-lesson-say')
        await pg.evaluate(STEP); await pg.wait_for_timeout(2500)
        await shot('11-lesson-complete')
        await safe(pg.click('#lBtn'), 'finish continue'); await pg.wait_for_timeout(1000)
        for h, n in (('talk', '12-talk'), ('words', '14-review'), ('progress', '15-me')):
            await pg.evaluate(f"location.hash='#{h}'"); await pg.wait_for_timeout(900); await shot(n)
            if h == 'talk':
                await safe(pg.click('#modes .mode >> nth=0'), 'mode'); await pg.wait_for_timeout(600)
                await safe(pg.click('#shGo'), 'start call'); await pg.wait_for_timeout(2500); await shot('13-call')
                await pg.reload(); await pg.wait_for_timeout(1200)
        await pg.evaluate("location.hash='#home'"); await pg.wait_for_timeout(900)
        await pg.evaluate("document.querySelectorAll('#courseCard details').forEach(d=>d.open=false)")
        c = await pg.query_selector('#courseCard')
        if c: await c.screenshot(path=os.path.join(OUTD, '16-all-levels.png'))
        open(os.path.join(OUTD, 'errors.txt'), 'w').write('\n'.join(errs))
        print('errors', errs, flush=True)
        await b.close()
asyncio.run(main()); srv.terminate()
