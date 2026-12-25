"""The iPhone microphone pop-up: at most once, never while a clock runs, and changing tabs must not make iOS forget it.
The fake iPhone below behaves like a Home Screen app: a pop-up needs an answer, and any change of the address clears the permission."""
import asyncio, sys, os
from playwright.async_api import async_playwright
PHONE = r"""window.__iosApp=true;window.__asks=[];window.__perm=false;window.__answer=null;
addEventListener('hashchange',()=>{if(location.hash!==window.__h){window.__h=location.hash;window.__perm=false}});window.__h=location.hash;
class SR{start(){const go=()=>{if(this.x)return;this.onstart&&this.onstart();if(window.__say)this.t=setTimeout(()=>this.onresult&&this.onresult({results:[{0:{transcript:window.__say},isFinal:true,length:1}]}),200)};
 if(window.__perm)return void setTimeout(go,30);const k=document.getElementById('tpS');window.__asks.push(k?'speaking clock '+k.textContent:document.getElementById('tpP')?'prepare clock':'no clock');
 window.__answer=ok=>{window.__answer=null;if(ok){window.__perm=true;go()}else{this.onerror&&this.onerror({error:'not-allowed'});this.onend&&this.onend()}}}
 stop(){clearTimeout(this.t);setTimeout(()=>this.onend&&this.onend(),20)}abort(){this.x=1;clearTimeout(this.t);this.onend&&this.onend()}}
window.webkitSpeechRecognition=window.SpeechRecognition=SR;"""
bad = []
def ok(n, c, w=''):
    print('PASS' if c else 'FAIL', n, '' if c else w); c or bad.append(n)
async def run():
    async with async_playwright() as p:
        b = await p.chromium.launch(); ctx = await b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True, service_workers='block'); await ctx.add_init_script(PHONE)
        pg = await ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e))); W = pg.wait_for_timeout
        await pg.route('**cloudfront.net/**', lambda r: r.abort()); await pg.route('**/elevenlabs-client.js', lambda r: r.abort())
        await pg.goto('http://localhost:8765/english/?go=celpip'); await W(1300)
        await pg.click('.tpr[data-i="0"]'); await W(400); await pg.click('#lBtn'); await W(3500)
        ok('the pop-up comes before any clock', await pg.evaluate("__asks.join()") == 'no clock' and not await pg.query_selector('#tpP'), await pg.evaluate("__asks.join()"))
        if os.environ.get('SHOT'): await pg.screenshot(path=os.environ['SHOT'] + '/mic.png')
        await pg.evaluate("__answer(true)"); await W(700); ok('Allow goes straight to prepare', bool(await pg.query_selector('#tpP')))
        await pg.evaluate("window.__say='I think you should arrive early on the first day because traffic is bad'"); await pg.click('#lBtn'); await W(1500)
        ok('speaking starts with no second pop-up', await pg.evaluate("__asks.length") == 1 and '1:2' in await pg.inner_text('#tpS'), await pg.evaluate("__asks.join()"))
        await pg.click('#lX'); await W(300); await pg.evaluate("document.querySelectorAll('#onb,.onb').forEach(x=>x.remove());document.querySelectorAll('.sheet,.modal').forEach(x=>x.classList.add('hide'))")
        before = await pg.evaluate("location.href"); seen = []
        for t in ('words', 'talk', 'home', 'progress'):
            r = await pg.evaluate("async t=>{const a=[...document.querySelectorAll('a[href=\"#'+t+'\"]')][0];if(a)a.click();else setTab('#'+t);await new Promise(r=>setTimeout(r,250));return tabNow()}", t); seen.append(r)
        ok('tabs work and the address never changes', seen == ['#words', '#talk', '#home', '#progress'] and before == await pg.evaluate("location.href"), str(seen) + await pg.evaluate("location.href"))
        await pg.evaluate("setTab('#talk')"); vis = await pg.evaluate("[...document.querySelectorAll('.view')].filter(v=>v.offsetParent).map(v=>v.id).join()"); ok('the right screen is open', 'talk' in vis.lower(), vis)
        await pg.evaluate("window.__say='hello there my friend';window.__got=null;u2HearOnce({}).then(h=>window.__got=h)") if await pg.evaluate("typeof u2HearOnce==='function'") else None; await W(300)
        ok('no new pop-up after changing tabs', await pg.evaluate("__asks.length") == 1, await pg.evaluate("__asks.join()"))
        # Cancel
        await pg.evaluate("window.__perm=false"); await pg.reload(); await W(1300); await pg.click('.tpr[data-i="1"]'); await W(300); await pg.click('#lBtn'); await W(300); await pg.evaluate("__answer(false)"); await W(600)
        ok('Cancel gives a clear choice', 'The microphone is off' in await pg.inner_text('#lBody') and await pg.is_visible('text=Continue and type')); await pg.click('text=Continue and type'); await W(300); ok('and the test still goes on', bool(await pg.query_selector('#tpP')))
        ok('no page errors', not errs, str(errs[:2])); await b.close()
asyncio.run(run()); print('mic_popup:', 'FAIL' if bad else 'PASS'); sys.exit(1 if bad else 0)
