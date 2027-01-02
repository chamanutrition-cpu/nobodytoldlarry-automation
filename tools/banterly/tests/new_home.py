"""lumbli.com: recordings come from the storage site; progress moves with copy and paste."""
import asyncio, json, os
from playwright.async_api import async_playwright
ROOT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','..','docs','english')
OLD='https://chamanutrition-cpu.github.io/nobodytoldlarry-automation/english/'
bad=[]
def ok(n,c,x=''):
    print(('ok   ' if c else 'FAIL ')+n,x)
    if not c: bad.append(n)
async def main():
    seen=[]
    async def serve(r):
        u=r.request.url.split('?')[0].split('#')[0]
        if u.endswith('/server.json'): return await r.fulfill(status=404)  # the move without an account
        for b in (OLD,'https://lumbli.com/'):
            if u.startswith(b):
                seen.append(u); p=os.path.normpath(os.path.join(ROOT,u[len(b):] or 'index.html'))
                if os.path.isfile(p): return await r.fulfill(path=p,headers={'access-control-allow-origin':'*'} if b==OLD else {})
                return await r.fulfill(status=404)
        await r.abort()
    async with async_playwright() as p:
        b=await p.chromium.launch(); c=await b.new_context(viewport={'width':390,'height':844},is_mobile=True,has_touch=True,service_workers='block',permissions=['clipboard-read','clipboard-write'])
        errs=[]
        o=await c.new_page(); o.on('pageerror',lambda e:errs.append(str(e))); await o.route('**/*',serve); await o.add_init_script("localStorage.setItem('ec_state',JSON.stringify({v:2,fresh2:1,onb:1,name:'Test',days:{'2026-12-01':{lesson:1}},phrases:[{id:'x',p:'hang on',m:'wait',box:0,due:'2026-12-01'}]}))"); await o.goto(OLD); await o.wait_for_timeout(1500)
        ok('the card is the first thing on the screen', (await o.locator('#moveCard').bounding_box())['y']<260)
        ok('old address shows the new-home card', await o.locator('#mvCopy').is_visible())
        await o.screenshot(path='/tmp/move_old.png')
        await o.click('#mvCopy'); await o.wait_for_timeout(300); ok('copied','Copied' in await o.inner_text('#mvCopy'))
        n=await c.new_page(); n.on('pageerror',lambda e:errs.append(str(e))); await n.route('**/*',serve); await n.goto('https://lumbli.com/'); await n.wait_for_timeout(1800)
        ok('no new-home card on lumbli.com', not await n.locator('#moveCard').is_visible())
        ok('recording list comes from storage', OLD+'audio/index.json' in seen)
        await n.screenshot(path='/tmp/move_new.png')
        await n.click('#brGo'); await n.wait_for_timeout(2200)
        ok('progress arrives', await n.evaluate("()=>{const S=JSON.parse(localStorage.getItem('ec_state'));return S.name==='Test'&&S.phrases.length===1&&S.onb===1}"))
        await n.evaluate("()=>{location.hash='#listen'}"); await n.wait_for_timeout(700)
        for k in range(await n.locator('#v-listen button').count()):
            if any(u.startswith(OLD+'audio/') and not u.endswith('index.json') for u in seen): break
            try: await n.locator('#v-listen button').nth(k).click(timeout=800); await n.wait_for_timeout(700)
            except Exception: pass
        ok('voice files come from storage only', not any('lumbli.com/audio' in u or 'lumbli.com/course/audio' in u for u in seen) and any(u.startswith(OLD+'audio/') and not u.endswith('index.json') for u in seen), str([u[-30:] for u in seen if '/audio/' in u]))
        await n.evaluate("()=>{localStorage.clear()}"); await n.evaluate("()=>navigator.clipboard.writeText('hello')")
        await n.reload(); await n.wait_for_timeout(1200); await n.click('#brGo'); await n.wait_for_timeout(400)
        ok('wrong copy gives help, not a crash', 'No copied progress' in await n.inner_text('#brMsg') and await n.locator('#brFile').is_visible())
        ok('no page errors', not errs, str(errs)); await b.close()
    print('new_home: '+('PASS' if not bad else 'FAIL'))
asyncio.run(main())
