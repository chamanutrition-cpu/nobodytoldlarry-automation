import os
import asyncio
from playwright.async_api import async_playwright
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'full_run.py')).read().split('async def run')[0])
async def run():
    async with async_playwright() as p:
        b=await p.chromium.launch(); ctx=await b.new_context(viewport={'width':390,'height':844},service_workers='block'); await ctx.add_init_script(SR)
        pg=await ctx.new_page(); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route('**/elevenlabs-client.js',lambda r: r.fulfill(body=MOCK,content_type='application/javascript')); await pg.route('**cloudfront.net/**',lambda r:r.abort())
        await pg.goto('http://localhost:8765/english/'); await pg.wait_for_timeout(800)
        await pg.click('#onbBtn'); await pg.click('.lvopt >> nth=4')
        for i in range(3): await pg.click('#onbBtn'); await pg.click('.lvopt >> nth=1')
        await pg.click('#onbBtn'); await pg.click('.lvopt >> nth=1')
        await pg.click('#onbBtn'); await pg.wait_for_timeout(3000)
        print('unit after choosing C1:', await pg.evaluate('__u2().U2.id'), await pg.inner_text('#stLevel'))
        await pg.click('#u2Out'); await pg.wait_for_timeout(600)
        seen=await pg.evaluate(STEP); print('test-out steps', len(seen), seen[-2:])
        await pg.screenshot(path='z_out.png'); await pg.click('#lBtn'); await pg.wait_for_timeout(500)
        st=await pg.evaluate("JSON.parse(localStorage.ec_state).u2"); print('state', {k:st.get(k) for k in ('l','story','out')})
        print('review due', await pg.evaluate("JSON.parse(localStorage.ec_state).phrases.length"))
        await pg.evaluate("location.hash='#talk'"); await pg.wait_for_timeout(600)
        print('modes', (await pg.inner_text('#modes'))[:80].replace('\n',' | '))
        print(errs); await b.close()
asyncio.run(run())
