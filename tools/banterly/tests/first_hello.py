"""First hello: card in Talk, 3 questions, the 2-minute talk with its own agent, corrections shown, then lesson 1 opens. Free (no AI)."""
import sys,asyncio
import os
H=os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(H,'full_run.py')).read().split('async def run')[0])
async def run():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=['--use-fake-ui-for-media-stream','--use-fake-device-for-media-stream']);ctx=await b.new_context(viewport={'width':390,'height':844},device_scale_factor=2,is_mobile=True,has_touch=True,permissions=['microphone'],service_workers='block');await ctx.add_init_script(SR)
        pg=await ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route('**/elevenlabs-client.js',lambda r:r.fulfill(body=MOCK,content_type='application/javascript'));await pg.route('**cloudfront.net/**',lambda r:r.abort())
        await pg.goto('http://localhost:8765/english/');await pg.wait_for_timeout(900)
        await pg.click('.lvopt >> nth=1'); await pg.click('#onbBtn'); await pg.wait_for_timeout(200); await pg.click('#onbBtn');await pg.wait_for_timeout(4500);
        await pg.evaluate("location.hash='#talk'");await pg.wait_for_timeout(600);await pg.click('#helloTalk [data-hello=open]');await pg.wait_for_timeout(500);
        await pg.click('#helloNerv [data-n="4"]');await pg.click('#helloGo');await pg.wait_for_timeout(1300);
        print('agent',await pg.evaluate('__o.agentId'),await pg.evaluate('JSON.stringify(__o.dynamicVariables)'),'ctx',await pg.evaluate('__ctx'),'time',await pg.inner_text('#callTime'))
        await pg.evaluate("""(()=>{const o=__o;['I wake up at six and I go to work','I need English at work with customers','On the phone, people speaks fast'].forEach(m=>o.onMessage({message:m,role:'user',source:'user'}));__call().t0=Date.now()-110000;
          o.clientTools.save_session_notes({mode:'First hello',topic:'Talking to customers at work',corrections:'said: people speaks fast => better: People speak fast. | type: grammar',new_phrases:'Could you say that more slowly, please? || You ask someone to speak slowly || Could you say that more slowly, please? I am new here.',fluency_score:5});o.onDisconnect()})()""")
        await pg.wait_for_timeout(900);
        await pg.click('#dPrac');await pg.wait_for_timeout(900);print('lesson open',await pg.evaluate("!!__ls()&&__ls().kind"),'card gone',await pg.locator('#helloTalk').count()==0)
        s=await pg.evaluate("(()=>{const s=JSON.parse(localStorage.ec_state);return [s.hello,s.need,s.helloN,s.mistakes.length]})()");print(s,'errs',errs)
        ok=s[0] and s[1]=='Talking to customers at work' and s[2]==1 and s[3]==1 and not errs and await pg.evaluate("__ls()&&__ls().kind")=='u2l'
        print('first_hello:','PASS' if ok else 'FAIL');await b.close()
asyncio.run(run())
