import os
import asyncio
from playwright.async_api import async_playwright
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'full_run.py')).read().split('async def run')[0])
async def run():
    async with async_playwright() as p:
        b=await p.chromium.launch(); ctx=await b.new_context(viewport={'width':390,'height':844},service_workers='block'); await ctx.add_init_script(SR)
        pg=await ctx.new_page(); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route('**cloudfront.net/**',lambda r:r.abort())
        await pg.goto('http://localhost:8765/english/'); await pg.wait_for_timeout(800)
        await pg.click('#onbBtn'); await pg.click('.lvopt >> nth=1')
        for i in range(3): await pg.click('#onbBtn'); await pg.click('.lvopt >> nth=1')
        await pg.click('#onbBtn'); await pg.click('.lvopt >> nth=1')
        await pg.click('#onbBtn'); await pg.wait_for_timeout(3000)
        await pg.click('#goLesson'); await pg.wait_for_timeout(800)
        for k in range(3):
            await pg.evaluate("(async()=>{const L=__ls();const q=L.q[L.i];if(q.t==='new'){document.getElementById('lBtn').click();return}const o=[...document.querySelectorAll('#lBody .opt')].find(x=>x.dataset.v===q.o[0]);if(o){o.click();document.getElementById('lBtn').click();await new Promise(r=>setTimeout(r,300));document.getElementById('lBtn').click()}})()")
            await pg.wait_for_timeout(700)
        print('at step', await pg.evaluate('__ls().i'))
        await pg.reload(); await pg.wait_for_timeout(2500)
        print('button:', await pg.inner_text('#goLesson'))
        await pg.click('#goLesson'); await pg.wait_for_timeout(800)
        print('resumed at', await pg.evaluate('__ls().i'), await pg.evaluate('__ls().q[__ls().i].t'))
        print(errs); await b.close()
asyncio.run(run())
