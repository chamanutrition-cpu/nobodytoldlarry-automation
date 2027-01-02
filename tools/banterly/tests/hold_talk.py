import sys,asyncio,os
H=os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(H,'full_run.py')).read().split('async def run')[0])
SH=os.environ.get('SHOTS','/tmp/')
async def run():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=['--use-fake-ui-for-media-stream','--use-fake-device-for-media-stream']);ctx=await b.new_context(viewport={'width':390,'height':844},device_scale_factor=2,is_mobile=True,has_touch=True,permissions=['microphone'],service_workers='block');await ctx.add_init_script(SR)
        pg=await ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route('**/elevenlabs-client.js',lambda r:r.fulfill(body=MOCK.replace("setMicMuted:m=>","sendUserActivity:()=>window.__act=(window.__act||0)+1,setMicMuted:m=>"),content_type='application/javascript'));await pg.route('**cloudfront.net/**',lambda r:r.abort())
        n=0
        async def shot(k):
            await pg.screenshot(path=SH+f'c_{k}.png')
        await pg.goto('http://localhost:8765/english/');await pg.wait_for_timeout(900)
        await pg.click('.lvopt >> nth=2');await pg.click('#onbBtn');await pg.wait_for_timeout(300)
        await pg.click('#obMic');await pg.wait_for_timeout(2500);await pg.evaluate("document.querySelector('#obMic')&&document.querySelector('#obMic').click()");await pg.wait_for_selector('#obPlay',timeout=15000);await pg.click('#onbBtn');await pg.wait_for_timeout(1200);await shot('1sheet')
        await pg.click('#helloGo');await pg.wait_for_timeout(1500);await shot('2you')
        st=lambda:pg.evaluate("[document.querySelector('#call').dataset.turn,__hold(),document.querySelector('#callStatus').textContent]")
        print(await st());bx=await pg.locator('#callHold').bounding_box();x,y=bx['x']+50,bx['y']+50
        await pg.mouse.move(x,y);await pg.mouse.down();await pg.wait_for_timeout(1500);dn0=await st();print('down',dn0,await pg.evaluate('window.__act'));await shot('3hold')
        await pg.mouse.up();await pg.wait_for_timeout(400);up0=await st();print('up',up0)
        await pg.evaluate("""(()=>{const o=__o;o.onMessage({message:'I wake up at six and I go to work in a warehouse. I work there since two years.',role:'user',source:'user'});o.onModeChange({mode:'speaking'});o.onMessage({message:"Oh, so you've worked there for two years. Where do you need English the most?",role:'agent',source:'ai'})})()""")
        await pg.wait_for_timeout(400);print('talk',await st());await shot('4talk')
        await pg.evaluate("__o.onModeChange({mode:'listening'})");await pg.wait_for_timeout(300);early=(await st())[0];await pg.wait_for_timeout(1000);await pg.mouse.down();await pg.wait_for_timeout(600);await pg.evaluate("__o.onModeChange({mode:'speaking'})");await pg.wait_for_timeout(100);keep=await st();print('early',early,'keep',keep);await pg.mouse.up();await pg.evaluate("__o.onModeChange({mode:'listening'})");await pg.wait_for_timeout(1200);await pg.mouse.down();await pg.wait_for_timeout(80);await pg.mouse.up();await pg.wait_for_timeout(600);tp0=await st();print('tap',tp0);await pg.mouse.down();await pg.mouse.up();await pg.wait_for_timeout(400);print('tap2',await st())
        await pg.click('#callHelp');await pg.wait_for_timeout(500);await shot('5help');await pg.click('#helpX')
        await pg.evaluate("""(()=>{const o=__o;['At work with my boss and with customers on the phone','One day a customer call me and he speaks very fast and I not understand nothing so I say please repeat'].forEach(m=>o.onMessage({message:m,role:'user',source:'user'}));__call().t0=Date.now()-110000;
          o.clientTools.save_session_notes({mode:'First hello',topic:'Talking to customers at work',theme:'work',level_estimate:'A2',level_reason:'You told a real story, but most of it was in the present.',corrections:'said: he speaks very fast and I not understand nothing => better: He spoke very fast and I didn’t understand anything. | type: grammar',new_phrases:'Could you say that more slowly, please? || You ask someone to speak slowly || Could you say that more slowly, please? I am new here.',fluency_score:4});o.onDisconnect()})()""")
        await pg.wait_for_timeout(1200);h=await pg.evaluate("document.querySelector('#done').scrollHeight");await pg.screenshot(path=SH+'c_6done.png')
        await pg.evaluate("document.querySelector('[data-plv=B1]').click()");await pg.evaluate("document.querySelector('#done').scrollTop=430");await pg.wait_for_timeout(500);await shot('7done')
        await pg.click('#dPrac');await pg.wait_for_timeout(1500);print('start',await pg.evaluate("[__fplan(),!!__ls()]"));await shot('8lesson')
        await pg.evaluate("__fpass()");print('next',await pg.evaluate("__fplan().next"),'errs',errs);print('hold_talk:','PASS' if not errs and await pg.evaluate("__fplan().next")=='b1-03' and up0[0]=='think' and dn0[1]['on'] and not up0[1]['on'] and tp0[1]['lock'] and early=='talk' and keep[1]['on'] else 'FAIL')
        await b.close()
asyncio.run(run())
