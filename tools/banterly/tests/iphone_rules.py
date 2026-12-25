"""iPhone rules: every real-phone bug Osama found becomes a test so it cannot come back.
Prints 'PASS <name>' / 'FAIL <name>: why'. Needs the app served at localhost:8765."""
import asyncio, json
from playwright.async_api import async_playwright
U = 'http://localhost:8765/english/'
INIT = r"""
navigator.audioSession={type:'auto'};
window.__spoke=[];window.__inClick=false;
document.addEventListener('click',()=>{window.__inClick=true;setTimeout(()=>window.__inClick=false,0)},true);
const _ss={speaking:false,pending:false,cancel(){},resume(){},getVoices(){return [{name:'Samantha',lang:'en-US'}]},
 speak(u){window.__spoke.push({text:u.text,sync:window.__inClick,session:navigator.audioSession.type});setTimeout(()=>{u.onstart&&u.onstart();setTimeout(()=>u.onend&&u.onend(),30)},10)}};
Object.defineProperty(window,'speechSynthesis',{value:_ss,configurable:true});
window.SpeechSynthesisUtterance=function(t){this.text=t};
"""
# A call where Lumbli's audio flickers speaking -> listening -> speaking before the hello really ends (like on iPhone).
FLICKER = r"""window.ElevenLabsClient={Conversation:{startSession:async(o)=>{window.__o=o;window.__ctx=[];window.__sent=[];
 const conv={endSession:async()=>{o.onDisconnect&&o.onDisconnect()},sendContextualUpdate:t=>window.__ctx.push(t),setMicMuted:()=>{},sendUserMessage:t=>window.__sent.push([Date.now()-window.__t0,t])};
 window.__t0=Date.now();
 setTimeout(()=>{o.onConnect&&o.onConnect({});o.onModeChange({mode:'speaking'})},50);
 setTimeout(()=>o.onModeChange({mode:'listening'}),400);
 setTimeout(()=>o.onModeChange({mode:'speaking'}),900);
 setTimeout(()=>{o.onMessage({message:"Hey, it's Lumbli! Good to hear from you. Ready?",role:'agent',source:'ai'});o.onModeChange({mode:'listening'})},3000);
 return conv}}};"""

async def main():
    res = []
    def ok(name, cond, why=''):
        res.append(cond); print(('PASS ' if cond else 'FAIL ') + name + ('' if cond else ': ' + why), flush=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-fake-ui-for-media-stream', '--use-fake-device-for-media-stream'])
        ctx = await b.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True, permissions=['microphone'], service_workers='block')
        await ctx.add_init_script(INIT)
        page = await ctx.new_page(); errs = []
        page.on('pageerror', lambda e: errs.append(str(e)))
        await page.route('**/elevenlabs-client.js', lambda r: r.fulfill(body=FLICKER, content_type='application/javascript'))
        await page.route('**cloudfront.net/**', lambda r: r.abort())
        await page.route('**fonts.g**', lambda r: r.abort())
        await page.goto(U); await page.wait_for_timeout(800)

        # 1. speaker buttons speak inside the tap (iPhone blocks sound later) and switch to playback (plays on silent mode)
        await page.evaluate("""(()=>{const b=document.createElement('button');b.id='tSay';b.style.cssText='position:fixed;top:0;left:0;z-index:99999;width:60px;height:60px';b.dataset.say='Zebra quilt marmalade today';b.textContent='x';document.body.appendChild(b)})()""")
        await page.evaluate("navigator.audioSession.type='play-and-record'")
        await page.click('#tSay'); await page.wait_for_timeout(300)
        sp = await page.evaluate('window.__spoke')
        ok('speaker speaks', len(sp) == 1, json.dumps(sp))
        ok('speaker speaks inside the tap', bool(sp) and sp[0]['sync'], json.dumps(sp))
        # 1b. a phrase we have recorded plays the real voice (iPhones mute the phone voice in silent mode)
        await page.evaluate("window.__spoke=[];window.__src=[];const _p=HTMLMediaElement.prototype.play;HTMLMediaElement.prototype.play=function(){window.__src.push((this.src||'').slice(0,22));return _p.apply(this,arguments).catch(()=>{})};document.getElementById('tSay').dataset.say='Sorry for the delay.'")
        await page.wait_for_timeout(2500)
        await page.click('#tSay'); await page.wait_for_timeout(2500)
        rec = await page.evaluate('[window.__spoke, window.__src]')
        ok('recorded phrase uses the real voice', not rec[0] and any(s.startswith('data:audio/mpeg') for s in rec[1]), json.dumps(rec))
        ok('speaker plays on silent mode (playback session)', bool(sp) and sp[0]['session'] == 'playback', json.dumps(sp))

        # 2. iPhone sends the spoken sentence twice -> shown once
        j = await page.evaluate("""(()=>{const R=a=>a.map(t=>[{transcript:t}]);return [
          joinRes(R(['I go to bed early on work nights','I go to bed early on work nights'])),
          joinRes(R(['I go to bed early on work nights I go to bed early on work nights'])),
          joinRes(R(['I go to bed','I go to bed early on work nights'])),
          joinRes(R(['I go to bed',' early on work nights']))]})()""")
        ok('spoken sentence shown once', all(x == 'I go to bed early on work nights' for x in j), json.dumps(j))

        # 3. answer sounds: switch to playback and wake the audio engine
        await page.evaluate("navigator.audioSession.type='play-and-record'")
        st = await page.evaluate("(()=>{__sfx.ok();return {s:navigator.audioSession.type,ac:!!__ac()}})()")
        ok('right-answer sound uses playback session', st['s'] == 'playback' and st['ac'], json.dumps(st))

        # 4. Lumbli's hello is not cut off by the app's topic message
        await page.evaluate("startCall('sam',{title:'Daily Chat',say:'Daily chat'})")
        await page.wait_for_timeout(2600)
        early = await page.evaluate('window.__sent||[]')
        ok('no topic message while Lumbli says hello', len(early) == 0, json.dumps(early))
        await page.wait_for_timeout(3500)
        later = await page.evaluate('window.__sent||[]')
        ok('topic message sent after the hello', len(later) == 1 and later[0][0] >= 3000, json.dumps(later))
        await page.evaluate("try{finishCall();closeCall()}catch(e){}")

        # 5. Report a problem works
        await page.evaluate("openReport()"); await page.wait_for_timeout(300)
        ok('report sheet opens', await page.is_visible('#rpSheet textarea'))
        ok('no page errors', not errs, '; '.join(errs)[:300])
        await b.close()
    print('iphone rules:', 'all passed' if all(res) else 'FAILED')

asyncio.run(main())
