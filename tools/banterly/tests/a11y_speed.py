"""Accessibility (axe-core) and speed check on a simulated mid-range phone.
Prints 'A11Y <screen>: <n> serious/critical' lines, 'SPEED ...' lines and a final 'a11y_speed: PASS' or 'FAIL'."""
import asyncio, json, os, subprocess, sys
from playwright.async_api import async_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); AXE = os.path.join(HERE, 'axe.min.js')
U = 'http://localhost:8765/english/'
if not os.path.exists(AXE):
    d = '/tmp/axe_dl'; os.makedirs(d, exist_ok=True)
    subprocess.run('npm pack -s axe-core && tar xzf axe-core-*.tgz', shell=True, cwd=d, check=True)
    os.replace(os.path.join(d, 'package', 'axe.min.js'), AXE)
AXE_JS = open(AXE).read()

async def axe(page, name, out):
    await page.add_script_tag(content=AXE_JS)
    r = await page.evaluate("""async()=>{const r=await axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa']},resultTypes:['violations']});
      return r.violations.filter(v=>v.impact==='critical'||v.impact==='serious').map(v=>({id:v.id,impact:v.impact,n:v.nodes.length,help:v.help,ex:v.nodes.slice(0,2).map(n=>n.target.join(' '))}))}""")
    out[name] = r
    print(f'A11Y {name}: {sum(v["n"] for v in r)} serious/critical in {len(r)} rule(s)' + ''.join(f'\n   - {v["impact"]} {v["id"]} x{v["n"]}: {v["help"]} e.g. {v["ex"]}' for v in r), flush=True)

async def main():
    res = {}; ok = True
    async with async_playwright() as p:
        b = await p.chromium.launch()
        # speed: mid-range phone (4x slower CPU, fast 3G-like network), cold load
        ctx = await b.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True, service_workers='block')
        page = await ctx.new_page()
        await page.route('**cloudfront.net/**', lambda r: r.abort()); await page.route('**fonts.g**', lambda r: r.abort())
        cdp = await ctx.new_cdp_session(page)
        await cdp.send('Network.enable'); await cdp.send('Network.emulateNetworkConditions', {'offline': False, 'latency': 150, 'downloadThroughput': 1.6e6 / 8 * 1.0 * 1, 'uploadThroughput': 750e3 / 8})
        await cdp.send('Emulation.setCPUThrottlingRate', {'rate': 4})
        await page.goto(U, wait_until='load')
        m = await page.evaluate("""()=>{const n=performance.getEntriesByType('navigation')[0];const f=performance.getEntriesByName('first-contentful-paint')[0];
          return {fcp:f?Math.round(f.startTime):null,dom:Math.round(n.domContentLoadedEventEnd),load:Math.round(n.loadEventEnd),kb:Math.round(n.transferSize/1024)}}""")
        print(f"SPEED cold load on a mid-range phone: first paint {m['fcp']} ms, ready {m['dom']} ms, fully loaded {m['load']} ms, page {m['kb']} KB", flush=True)
        if (m['fcp'] or 99999) > 3000: ok = False; print('SPEED FAIL: first paint over 3 s')
        await cdp.send('Emulation.setCPUThrottlingRate', {'rate': 1})
        await ctx.close()
        # accessibility on the main screens
        ctx = await b.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True, service_workers='block')
        page = await ctx.new_page()
        await page.route('**cloudfront.net/**', lambda r: r.abort()); await page.route('**fonts.g**', lambda r: r.abort())
        await page.goto(U); await page.wait_for_timeout(900)
        await axe(page, 'onboarding', res)
        for i in range(6):
            if not await page.is_visible('#onb'): break
            o = await page.query_selector_all('.lvopt')
            if o: await o[min(2, len(o) - 1)].click()
            await page.click('#onbBtn'); await page.wait_for_timeout(250)
        await page.wait_for_timeout(600); await axe(page, 'home', res)
        for h in ['words', 'talk', 'progress']:
            await page.evaluate(f"location.hash='#{h}'"); await page.wait_for_timeout(700); await axe(page, h, res)
        await page.evaluate("location.hash='#home'"); await page.wait_for_timeout(500)
        await page.click('#goLesson'); await page.wait_for_timeout(900)
        if await page.is_visible('#lesson'): await axe(page, 'lesson', res)
        await b.close()
    crit = sum(v['n'] for r in res.values() for v in r if v['impact'] == 'critical')
    serious = sum(v['n'] for r in res.values() for v in r if v['impact'] == 'serious')
    print(f'A11Y total: {crit} critical, {serious} serious')
    limit = int(os.environ.get('A11Y_MAX_SERIOUS', '9999'))
    if crit or serious > limit: ok = False
    print('a11y_speed:', 'PASS' if ok else 'FAIL')
asyncio.run(main())
