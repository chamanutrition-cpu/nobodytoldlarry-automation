"""Speaking test practice: opens from the shared link without sign-up questions, one task, second try, the full 8 tasks, typing, checker offline. Free (no AI)."""
import os
H=os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(H,'full_run.py')).read().split('async def run')[0])
SHOT=os.environ.get('SHOT')
SAID="i think you should to arrive early in the first day because the traffic is bad also ask your manager many question and write the answers so you do not forget and finally be friendly with your coworkers they will help you when you have a problem"
async def run():
    async with async_playwright() as p:
        b=await p.chromium.launch();ctx=await b.new_context(viewport={'width':390,'height':844},device_scale_factor=2,is_mobile=True,has_touch=True,service_workers='block');await ctx.add_init_script(SR)
        pg=await ctx.new_page();errs=[];res=[];n=[0];pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('dialog',lambda d:asyncio.create_task(d.accept()))
        def ok(name,c,why=''): res.append(bool(c));print('PASS' if c else 'FAIL',name,'' if c else why)
        async def shot(full=False):
            if SHOT:n[0]+=1;await pg.wait_for_timeout(350);await pg.screenshot(path=f'{SHOT}/t{n[0]:02}.png')
        await pg.route('**/elevenlabs-client.js',lambda r:r.fulfill(body=MOCK,content_type='application/javascript'));await pg.route('**cloudfront.net/**',lambda r:r.abort())
        # clock that can be sped up for the full test
        await pg.add_init_script("(()=>{const D=Date.now.bind(Date),t0=D();window.__x=1;let off=0,last=D();Date.now=()=>{const n=D();off+=(n-last)*(window.__x-1);last=n;return n+off}})()")
        await pg.goto('http://localhost:8765/english/?go=celpip');await pg.wait_for_timeout(1300)
        ok('the link opens the practice, no sign-up first',await pg.is_visible('#tpM') and not await pg.is_visible('#onb'));await pg.wait_for_timeout(500)
        ok('every task has a picture',await pg.evaluate("(async()=>{const a=[...document.querySelectorAll('.tpth')];a.forEach(x=>{const i=x.querySelector('img');if(i)i.loading='eager'});await new Promise(r=>setTimeout(r,900));return a.length===8&&a.every(x=>x.querySelector('img').naturalWidth>0)})()"));await shot()
        await pg.evaluate("void (window.__chk=m=>{window.__last=m;return {parts:m.parts.map((x,i)=>i!==2),strength:'You gave three clear ideas.',fixes:/should to/.test(m.said)?[{said:'you should to arrive early',better:'you should arrive early',why:'After \"should\", use the verb alone.'},{said:'many question',better:'many questions',why:'Many things: add s.'},{said:'words they never said',better:'invented',why:'x'}]:[],stronger:'If I were you, I would arrive early on the first day, because the traffic is bad.',tip:'Add an example from your own first job.'}})")
        await pg.click('.tpr[data-i="0"]');await pg.wait_for_timeout(400);await shot()
        await pg.click('#lBtn');await pg.wait_for_timeout(800);ok('prepare clock runs','0:' in await pg.inner_text('#tpP'));await shot()
        await pg.evaluate('t=>{window.__sayFn=null;window.__say=t}',SAID);await pg.click('#lBtn');await pg.wait_for_timeout(900);ok('counts the words while speaking','words' in await pg.inner_text('#tpW'),await pg.inner_text('#tpW'));await shot()
        await pg.click('#lBtn');await pg.wait_for_timeout(1500);t=await pg.inner_text('#lBody');ok('shows parts, fixes and tip',all(x in t for x in('Did you do the task?','you should arrive early','Next time','Missing')),t[:300]);ok('a fix the learner never said is dropped','invented' not in t);await shot()
        await pg.evaluate("document.querySelectorAll('#lBody details').forEach(d=>d.open=true);document.getElementById('lBody').scrollTop=620");await shot()
        await pg.evaluate("t=>{window.__say=t}",SAID.replace('should to','should').replace('many question','many questions')+' for example in my first job this helped me a lot');await pg.click('#lBtn');await pg.wait_for_timeout(250);await pg.click('#lBtn');await pg.wait_for_timeout(800);await pg.click('#lBtn');await pg.wait_for_timeout(1500)
        t=await pg.inner_text('.tpcmp');ok('second try is compared','2 of 2 old mistakes did not come back' in t,t);await shot()
        ok('mistakes go to Review',await pg.evaluate("JSON.parse(localStorage.ec_state).mistakes.length")==2)
        await pg.click('#lBody >> text=Back to the tasks');await pg.wait_for_timeout(400);ok('menu shows the finished task','1 of 8 done' in await pg.inner_text('#tpM'))
        # picture, choice and unusual thing
        for i,k in ((2,'pic'),(4,'opt'),(7,'svg')):
            await pg.click(f'.tpr[data-i="{i}"]');await pg.wait_for_timeout(500)
            if k=='opt':
                await pg.click('#lBtn');await pg.wait_for_timeout(200);await shot();ok('both choices have a picture',await pg.evaluate("[...document.querySelectorAll('.tpc img')].filter(i=>i.naturalWidth>0).length")==2);await pg.click('.tpc[data-k="1"]');await pg.click('#lBtn');await pg.wait_for_timeout(200);ok('persuade step shows the choice','Your choice' in await pg.inner_text('#lBody') and 'Persuade' in await pg.inner_text('#lBody'))
            else: ok(k+' is visible',await pg.evaluate("document.querySelector('.tpimg').naturalWidth>0"))
            await shot();await pg.click('#lX');await pg.wait_for_timeout(300)
        # typing + checker offline
        await pg.evaluate("window.__chkOff=1");await pg.click('.tpr[data-i="6"]');await pg.click('#lBtn');await pg.click('#lBtn');await pg.wait_for_timeout(200);await pg.click('#tpType');await pg.fill('#tpA','I agree because workers are tired and they need time with family every week');await pg.click('#lBtn');await pg.wait_for_timeout(700)
        ok('offline is honest','could not check' in await pg.inner_text('#lBody'));await pg.evaluate("window.__chkOff=0");await pg.click('#lBody >> text=Back to the tasks')
        # full test, clock 40x
        await pg.click('#tpAll');await pg.click('#lBtn');await pg.evaluate("window.__x=40")
        for _ in range(140):
            await pg.wait_for_timeout(300)
            if await pg.evaluate("!!(__ls()&&__ls().fin)"):break
        await pg.evaluate("window.__x=1");await pg.wait_for_timeout(600);t=await pg.inner_text('#lBody');ok('full test runs by itself and shows 8 results','You did all 8 tasks' in t and t.count('parts done')==8,t[:500]);await shot()
        await pg.click('#lBtn');await pg.wait_for_timeout(300);await pg.click('#tpX');await pg.wait_for_timeout(600);ok('then the sign-up questions',await pg.is_visible('#onb'))
        # easy to find: on Home and at the top of Talk, inside the first screen
        await pg.evaluate("(()=>{const S=JSON.parse(localStorage.ec_state);S.onb=1;localStorage.ec_state=JSON.stringify(S)})()");await pg.goto('http://localhost:8765/english/');await pg.wait_for_timeout(1500)
        y=await pg.evaluate("document.getElementById('tpHome').getBoundingClientRect().bottom");ok('Home shows it in the first screen',y<740,y)
        await pg.evaluate("location.hash='#talk'");await pg.wait_for_timeout(700);y=await pg.evaluate("document.getElementById('tpCard').getBoundingClientRect().bottom");ok('Talk shows it in the first screen',y<740,y);await pg.click('#tpCard');ok('and it opens',await pg.is_visible('#tpM'))
        ok('no page errors',not errs,errs);print('speaking_test:','PASS' if all(res) else 'FAIL');await b.close()
asyncio.run(run())
