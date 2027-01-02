"""My mistakes come back: wrong answers are refused, right ones pass, the days between reviews grow, junk is skipped. Free (no AI)."""
import os,sys
H=os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(H,'full_run.py')).read().split('async def run')[0])
SHOT=os.environ.get('SHOT')
SEED="""(()=>{const S=JSON.parse(localStorage.ec_state),D=new Date(Date.now()-864e5),d=D.getFullYear()+'-'+String(D.getMonth()+1).padStart(2,'0')+'-'+String(D.getDate()).padStart(2,'0');S.onb=1;S.helloSkip=1;S.phrases=[{id:'a',p:'Sorry for the delay',m:'Sorry this is late',box:1,due:d}];S.warmDay='2099-01-01';
S.mistakes=[{said:'comfortable',better:'KUMF-ter-bul (stress first)',type:'pronunciation',date:d},{said:'I am agree with you',better:'I agree with you.',type:'grammar',date:d,seen:1},{said:'yesterday i go to the store',better:'Yesterday I went to the store.',type:'grammar',date:d,box:1,due:d,seen:2},{said:'people speaks very fast',better:'People speak very fast.',type:'grammar',date:d,seen:3},{said:'hello there friend',better:'Hello there, friend!',type:'grammar',date:d,seen:4}];localStorage.ec_state=JSON.stringify(S)})()"""
async def run():
    async with async_playwright() as p:
        b=await p.chromium.launch();ctx=await b.new_context(viewport={'width':390,'height':844},device_scale_factor=2,is_mobile=True,has_touch=True,service_workers='block');await ctx.add_init_script(SR)
        pg=await ctx.new_page();errs=[];res=[];n=[0];pg.on('pageerror',lambda e:errs.append(str(e)))
        def ok(name,c,why=''): res.append(bool(c));print('PASS' if c else 'FAIL',name,'' if c else why)
        async def shot():
            if SHOT:n[0]+=1;await pg.wait_for_timeout(350);await pg.screenshot(path=f'{SHOT}/m{n[0]}.png')
        await pg.route('**/elevenlabs-client.js',lambda r:r.fulfill(body=MOCK,content_type='application/javascript'));await pg.route('**cloudfront.net/**',lambda r:r.abort())
        await pg.goto('http://localhost:8765/english/');await pg.wait_for_timeout(900);await pg.evaluate(SEED);await pg.goto('http://localhost:8765/english/?x=1#words');await pg.wait_for_timeout(1800)
        async def speak(t):
            await pg.evaluate('t=>{window.__sayFn=null;window.__say=t}',t);await pg.click('#mxMic');await pg.wait_for_timeout(2600)
        T=lambda:pg.inner_text('#mxT')
        ok('own mistakes come first',await pg.is_visible('.mxc') and 'I am agree with you' in await pg.inner_text('.mxq'));ok('counts 3 mistakes and 1 phrase','1 of 4' in await pg.inner_text('.mxc'),await pg.inner_text('.mxc'));await shot()
        await speak('I am agree with you');ok('the old mistake is refused','Not yet' in await T(),await T());await shot()
        await speak('I agree with you');ok('the right sentence passes','Yes, that is right' in await T() and '1 day' in await T(),await T());await shot()
        await pg.click('#mxNext');await pg.wait_for_timeout(200);ok('second time shows a gap',await pg.locator('.mxgap').count()==1 and 'went' not in await pg.inner_text('.mxq'));await shot()
        await speak('yesterday I go to the store');await speak('I store yesterday');ok('answer is shown after two tries',await pg.is_visible('.mxa'));await shot()
        await speak('yesterday I went to the store');ok('right after help comes back tomorrow','tomorrow' in await T(),await T());await pg.click('#mxNext')
        await pg.click('#mxDel');await pg.wait_for_timeout(200);ok('then the phrase card',await pg.is_visible('#fShow'))
        s=await pg.evaluate("JSON.parse(localStorage.ec_state).mistakes.map(m=>[m.said,m.box||0,m.due||''])");ok('saved',[x[1] for x in s]==[0,1,1,0] and s[1][2]>s[0][2] and len(s)==4,s)
        await pg.click('[data-t=mis]');await pg.wait_for_timeout(300);ok('progress on the Mistakes tab','0 of 2 fixed' in await pg.inner_text('#mistTip'),await pg.inner_text('#mistTip'));await shot()
        ok('no page errors',not errs,errs);print('my_mistakes:','PASS' if all(res) else 'FAIL');await b.close()
asyncio.run(run())
