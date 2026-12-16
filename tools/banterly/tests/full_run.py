import asyncio, json
from playwright.async_api import async_playwright
import os
import asyncio, json, sys
from playwright.async_api import async_playwright
MOCK=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','mock_el.js')).read()
IMGS={'96f2be7d':'atlas_sq.webp','3f0591e6':'atlas_wd.webp','98aec4d8':'hero.webp'}
async def img(route):
    u=route.request.url
    await route.abort()

SR = r'''class FSR{start(){const s=this;this._t=setTimeout(()=>{const t=typeof window.__sayFn==='function'?window.__sayFn():(window.__say||'');if(t)s.onresult&&s.onresult({results:[{0:{transcript:t},isFinal:true,length:1}]})},250)}stop(){clearTimeout(this._t);setTimeout(()=>this.onend&&this.onend(),20)}abort(){clearTimeout(this._t);this.onend&&this.onend()}}window.webkitSpeechRecognition=FSR;window.SpeechRecognition=FSR;
window.speechSynthesis&&(window.speechSynthesis.speak=u=>{setTimeout(()=>u.onend&&u.onend(),50)});
HTMLMediaElement.prototype.play=function(){const a=this;setTimeout(()=>{a.onended&&a.onended()},60);return Promise.resolve()};'''
STEP = r"""(async()=>{const W=ms=>new Promise(r=>setTimeout(r,ms));const seen=[];const btn=()=>document.getElementById('lBtn');
 const waitBtn=async(txt)=>{for(let k=0;k<120;k++){const b=btn();if(!b.disabled&&(!txt||b.textContent.startsWith(txt)))return true;await W(100)}return false};
 for(let n=0;n<80;n++){const L=__ls();if(!L||L.fin)return seen;const q=L.q[L.i];seen.push(q.t);window.__sayFn=null;
  if(['gist','notice','best','fix','rev','revl','sq','cq'].includes(q.t)){await W(150);const o=[...document.querySelectorAll('#lBody .opt')].find(x=>x.dataset.v===q.o[0]);o.click();btn().click();await waitBtn('Continue');btn().click()}
  else if(q.t==='build'){for(const w of q.text.split(/\s+/)){const b=[...document.querySelectorAll('#lBank .wt:not(.used)')].find(x=>x.textContent===w);b&&b.click()}btn().click();await waitBtn('Continue');btn().click()}
  else if(q.t==='say'||q.t==='read'){window.__say=q.text;document.getElementById('u2Mic').click();if(!await waitBtn('Continue'))return seen.concat(['STUCK say',document.getElementById('lFb').textContent]);btn().click()}
  else if(q.t==='play'||q.t==='mine'){window.__say=q.ex;document.getElementById('u2Mic').click();if(!await waitBtn('Continue'))return seen.concat(['STUCK play',document.getElementById('lFb').textContent]);btn().click()}
  else if(q.t==='roleread'){window.__sayFn=()=>{const e=document.querySelector('#u2Sc .sl.on span');return e?e.textContent:''};document.getElementById('u2RR').click();if(!await waitBtn('Continue'))return seen.concat(['STUCK rr']);btn().click()}
  else if(q.t==='pass'){await W(100);btn().click()}
  else if(q.t==='clip'){document.getElementById('u2Play').click();if(!await waitBtn('Continue'))return seen.concat(['STUCK clip']);btn().click()}
  else if(q.t==='write'){const t=document.getElementById('u2W');t.value=q.ex;t.dispatchEvent(new Event('input'));btn().click();await waitBtn('Continue');btn().click()}
  else return seen.concat(['UNKNOWN '+q.t]);
  await W(120)}return seen})()"""
async def run():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-fake-ui-for-media-stream','--use-fake-device-for-media-stream','--autoplay-policy=no-user-gesture-required'])
        ctx = await b.new_context(viewport={'width':390,'height':844},device_scale_factor=2,is_mobile=True,has_touch=True,permissions=['microphone'],service_workers='block')
        await ctx.add_init_script(SR)
        page = await ctx.new_page(); errs=[]; page.on('pageerror',lambda e: errs.append(str(e)))
        await page.route('**/elevenlabs-client.js',lambda r: r.fulfill(body=MOCK,content_type='application/javascript'))
        await page.route('**cloudfront.net/**',img); await page.route('**fonts.g**',lambda r: r.abort())
        U='http://localhost:8765/english/'
        await page.goto(U); await page.wait_for_timeout(300)
        # an old student with progress -> should be backed up and reset
        await page.evaluate("localStorage.clear()")
        await page.reload(); await page.wait_for_timeout(900)
        keys = await page.evaluate("Object.keys(localStorage)"); st = await page.evaluate("JSON.parse(localStorage.ec_state)")
        print('keys', keys, 'fresh', st.get('fresh2'), 'onb', st.get('onb'), 'phrases', len(st.get('phrases',[])))
        await page.screenshot(path='z_onb.png')
        await page.click('#onbBtn'); await page.click('.lvopt >> nth=2')
        for i in range(3): await page.click('#onbBtn'); await page.click('.lvopt >> nth=2')
        await page.click('#onbBtn'); await page.click('.lvopt >> nth=1')
        await page.click('#onbBtn'); await page.wait_for_timeout(2500)
        await page.screenshot(path='z_home.png', full_page=True)
        # lesson 1, screenshots of some steps
        await page.click('#goLesson'); await page.wait_for_timeout(700); await page.screenshot(path='z_l1_gist.png')
        await page.evaluate("(()=>{const L=__ls();L.i=1;__rq()})()"); await page.wait_for_timeout(300); await page.screenshot(path='z_l1_notice.png')
        await page.evaluate("(()=>{const L=__ls();L.i=6;__rq()})()"); await page.wait_for_timeout(300); await page.screenshot(path='z_l1_roleread.png')
        await page.evaluate("(()=>{const L=__ls();L.i=7;__rq()})()"); await page.wait_for_timeout(300); await page.screenshot(path='z_l1_play.png')
        await page.evaluate("(()=>{const L=__ls();L.i=0;__rq()})()"); await page.wait_for_timeout(300)
        for li in range(5):
            if li>0: await page.click('#goLesson'); await page.wait_for_timeout(500)
            seen = await page.evaluate(STEP); print('lesson', li+1, len(seen), seen[-3:])
            if li==0: await page.screenshot(path='z_l1_end.png')
            await page.click('#lBtn'); await page.wait_for_timeout(400)
        await page.screenshot(path='z_home_after5.png', full_page=True)
        # try to open checkpoint and practice early -> locked
        await page.evaluate("u2Start('check')"); await page.wait_for_timeout(200); print('toast', await page.inner_text('#toastMsg'))
        # story
        await page.click('#goLesson'); await page.wait_for_timeout(500); await page.screenshot(path='z_story.png')
        seen = await page.evaluate(STEP); print('story', seen); await page.screenshot(path='z_story_end.png'); await page.click('#lBtn'); await page.wait_for_timeout(400)
        # practice: tasks x2, write, listen x3, review x3
        for k,n in [('tasks',2),('write',1),('listen',3),('review',3)]:
            for _ in range(n):
                await page.evaluate(f"u2Start('{k}')"); await page.wait_for_timeout(500)
                if k=='tasks' and _==0: await page.screenshot(path='z_task.png')
                if k=='write': await page.screenshot(path='z_write.png')
                seen = await page.evaluate(STEP); print(k, len(seen), seen[-2:]); await page.click('#lBtn'); await page.wait_for_timeout(300)
        # shadow + qr render check, then mark done
        await page.evaluate("u2Start('shadow')"); await page.wait_for_timeout(600); await page.screenshot(path='z_shadow.png'); await page.click('#lX'); await page.wait_for_timeout(200)
        await page.evaluate("u2Start('qr')"); await page.wait_for_timeout(900); await page.screenshot(path='z_qr.png')
        await page.evaluate("(()=>{const L=__ls();L.passed=4;L.fin=0;finishQuick()})()"); await page.wait_for_timeout(300); await page.click('#lBtn')
        await page.evaluate("u2Done('shadow',3);u2Done('qr',2)")
        # mission call with mock: user says 4 phrases
        await page.evaluate("u2Start('call_mission')"); await page.wait_for_timeout(300); await page.click('#shGo'); await page.wait_for_timeout(600)
        await page.evaluate("""(()=>{const o=window.__o;['Sorry for the delay, it is almost done.','Can you walk me through it? Just to clarify, is it today?',"I'm swamped today, could we push it to Monday?",'That works for me. I will loop you in.'].forEach(m=>o.onMessage({message:m,role:'user',source:'user'}));__call().t0=Date.now()-4*60000})()""")
        await page.wait_for_timeout(300); await page.screenshot(path='z_call.png')
        print('ctx', (await page.evaluate("window.__ctx"))[-1][:120])
        await page.click('#callEnd'); await page.wait_for_timeout(800); await page.screenshot(path='z_done.png')
        await page.evaluate("closeCall()"); await page.evaluate("u2Done('call_retell');u2Done('call_free')")
        await page.wait_for_timeout(300); await page.screenshot(path='z_home_pb.png', full_page=True)
        st = await page.evaluate("JSON.parse(localStorage.ec_state).u2"); print('u2', st)
        # checkpoint
        await page.click('#ucCheck'); await page.wait_for_timeout(500)
        seen = await page.evaluate(STEP); print('check', seen); await page.screenshot(path='z_check_end.png'); await page.click('#lBtn'); await page.wait_for_timeout(500)
        st = await page.evaluate("JSON.parse(localStorage.ec_state)"); print('passed', st['u2'].get('passed'), st['u2'].get('check'), 'path', st['path'], 'phrases', len(st['phrases']))
        await page.screenshot(path='z_home_end.png', full_page=True)
        print('errors', errs)
        await b.close()
asyncio.run(run())
