import os
import asyncio
from playwright.async_api import async_playwright
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'full_run.py')).read().split('async def run')[0])
async def run():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=['--use-fake-ui-for-media-stream','--use-fake-device-for-media-stream']); ctx=await b.new_context(viewport={'width':390,'height':844},service_workers='block',permissions=['microphone']); await ctx.add_init_script(SR)
        pg=await ctx.new_page(); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route('**cloudfront.net/**',lambda r:r.abort())
        await pg.goto('http://localhost:8765/english/'); await pg.wait_for_timeout(800)
        await pg.click('#onbBtn'); await pg.click('.lvopt >> nth=1')
        for i in range(3): await pg.click('#onbBtn'); await pg.click('.lvopt >> nth=1')
        await pg.click('#onbBtn'); await pg.click('.lvopt >> nth=1')
        await pg.click('#onbBtn'); await pg.wait_for_timeout(3000)
        print('home label:', (await pg.inner_text('#unitCard'))[:120].replace('\n',' | '))
        await pg.click('#goLesson'); await pg.wait_for_timeout(800)
        print('core steps', await pg.evaluate('__ls().q.map(x=>x.t).join(",")'))
        seen=await pg.evaluate(STEP); print('lesson done', await pg.evaluate('__ls().fin'), len(seen))
        await pg.click('#exGo'); await pg.wait_for_timeout(800)
        print('extra steps', await pg.evaluate('__ls().q.map(x=>x.t).join(",")'))
        seen=await pg.evaluate(STEP); print('extra done', await pg.evaluate('__ls().fin'), seen[-2:])
        print('title', (await pg.inner_text('.fin h1')))
        print(errs); await b.close()
asyncio.run(run())
