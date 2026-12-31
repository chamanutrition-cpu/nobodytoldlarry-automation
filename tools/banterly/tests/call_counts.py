"""A finished unit call counts even when it is short, it opens the checkpoint, and passing opens the next unit. A call where the learner hardly speaks does not count. Free (no AI)."""
import asyncio,os,json
H=os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(H,'full_run.py')).read().split('async def run')[0])
res=[]
def ok(n,c,x=''):res.append(bool(c));print('ok  ' if c else 'FAIL',n,x if not c else '')
ST="JSON.parse(localStorage.ec_state)"
async def run():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=['--use-fake-ui-for-media-stream','--use-fake-device-for-media-stream']);errs=[]
        async def new(js):
            c=await b.new_context(viewport={'width':390,'height':844},permissions=['microphone'],service_workers='block');await c.add_init_script(SR);g=await c.new_page();g.on('pageerror',lambda e:errs.append(str(e)))
            await g.route('**/elevenlabs-client.js',lambda r:r.fulfill(body=MOCK,content_type='application/javascript'));await g.goto('http://localhost:8765/english/');await g.click('.lvopt >> nth=0');await g.click('#onbBtn');await g.wait_for_timeout(200);await g.click('#onbBtn');await g.wait_for_timeout(1500)
            await g.evaluate("(()=>{const S="+ST+",p=S.us['a1-01'];p.l=5;p.story=1;S.hello=1;"+js+";localStorage.ec_state=JSON.stringify(S)})()");await g.reload();await g.wait_for_timeout(1800);return g
        async def talk(g,lines,secs,notes):
            await g.click('#goLesson');await g.wait_for_timeout(400);await g.click('#shGo');await g.wait_for_timeout(900)
            await g.evaluate("([l,s,n])=>{const o=__o;l.forEach(m=>o.onMessage({message:m,role:'user',source:'user'}));__call().t0=Date.now()-s*1000;if(n)o.clientTools.save_session_notes({mode:'Real-Life Scenes',topic:'x',corrections:'',new_phrases:'',fluency_score:5});o.onDisconnect()}",[lines,secs,notes]);await g.wait_for_timeout(700)
        g=await new('');ok('after the story comes the call','First class' in await g.inner_text('#unitCard'))
        await talk(g,["Hi","..."],40,False);await g.evaluate('closeCall()');await g.wait_for_timeout(400);ok('a call with almost no speaking does not count','call_mission' not in await g.evaluate(ST+".us['a1-01'].tasks"))
        await talk(g,["Hi, I'm Oscar","My name is Oscar","Hi, Siobhan","How do you spell that?","Yes, I am"],100,True);t=await g.inner_text('#doneBody');ok('a short finished call counts','Unit call done' in t and 'checkpoint' in t,t[:200])
        ctx=await g.evaluate('__ctx');ok('the second try gets new details',any('already did this call' in x for x in ctx))
        await g.click('#dClose');await g.wait_for_timeout(600);ok('Learn now shows the checkpoint','checkpoint' in (await g.inner_text('#unitCard')).lower())
        await g.click('#goLesson');await g.wait_for_timeout(700);sn=await g.evaluate(STEP);tx=await g.inner_text('#lBody');await g.wait_for_timeout(500);await g.click('#lBtn');await g.wait_for_timeout(2500);cu=await g.evaluate(ST+'.cu');ok('passing opens unit 2',cu=='a1-02',(cu,sn,tx[:300]));ok('Learn shows lesson 1 of unit 2',await g.inner_text('#goLesson')=='Start' and 'Unit 2' in await g.inner_text('#path'))
        g=await new("S.sessions=[{id:'s1',agent:'sam',date:'2026-12-31',dur:2,mode:'Real-Life Scenes',topic:'First English class, meeting a teacher and classmate'}]");ok('calls that were wrongly not counted are given back','checkpoint' in (await g.inner_text('#unitCard')).lower())
        ok('Talk offers a different call next','First class' not in await g.text_content('#todayCall'));await g.screenshot(path='/tmp/sh/cc.png')
        # the checkpoint: a small slip in speaking does not fail it; a failed one is clear and asks only the open steps
        PRE="S.us['a1-01'].tasks={call_mission:1}"
        g=await new(PRE);await g.evaluate("window.__chk={}");await g.click('#goLesson');await g.wait_for_timeout(600)
        await g.evaluate("(()=>{const L=__ls();L.q.forEach((q,i)=>{q.res=q.t==='play'?.4:i===1?.5:1});L.i=L.q.length-1;L.done=9})()");await g.evaluate("u2Finish()");await g.wait_for_timeout(300);await g.screenshot(path='/tmp/ck.png');t=await g.inner_text('#lBody')
        ok('not passed is said clearly','steps left' in t and 'Still open' in t and 'complete' not in t.lower(),t[:200]);ok('no confetti when not passed',await g.locator('.confetti').count()==0)
        await g.click('#ckAgain');await g.wait_for_timeout(600);ok('second try asks only the open steps',await g.evaluate("__ls().q.length")==3,await g.evaluate("__ls().q.length"))
        await g.evaluate("closeLesson()");await g.wait_for_timeout(400);t=await g.inner_text('#unitCard');ok('Learn says what is left','3 steps left' in t,t)
        await g.click('#goLesson');await g.wait_for_timeout(600);sn=await g.evaluate(STEP);await g.wait_for_timeout(400);await g.click('#lBtn');await g.wait_for_timeout(2500);ok('finishing them opens unit 2',await g.evaluate(ST+'.cu')=='a1-02',sn)
        r=await g.evaluate("[fixNames({sit:'Your friend Kenji goes home.',ex:'Bye, Kenji!'},'Kenzie was nice meeting you'),fixNames({sit:'Your friend Kenji goes home.',ex:'Bye, Kenji!'},'I like kitchens and keys'),fixNames({sit:'You meet Maria at work.',ex:'Hi, Maria!'},'I want to marry her and make dinner')]");ok('names heard wrong are repaired, other words are not',r==['Kenji was nice meeting you','I like kitchens and keys','I want to marry her and make dinner'],r)
        g=await new(PRE+";S.mistakes=[{said:'Kenzie was nice meeting you goodbye see you tomorrow',better:'x',type:'grammar',date:'2026-12-31',src:'Lesson'}]");await g.wait_for_timeout(1500);ok('a checkpoint that was wrongly not passed is given back',await g.evaluate(ST+'.cu')=='a1-02')
        ok('no page errors',not errs,errs);await b.close();print('call_counts:','PASS' if all(res) else 'FAIL')
asyncio.run(run())
