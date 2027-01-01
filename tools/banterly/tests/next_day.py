"""Nothing new asks for review on the same day; the next day brings one small set of at most 10; and the other person speaks in Your turn. Free."""
import asyncio,os,json
H=os.path.dirname(os.path.abspath(__file__));SH=os.environ.get('SHOTS')
exec(open(os.path.join(H,'full_run.py')).read().split('async def run')[0])
res=[]
def ok(n,c,x=''):res.append(bool(c));print('ok  ' if c else 'FAIL',n,'' if c else str(x)[:300])
D=lambda i:json.load(open(os.path.join(H,f'../../../docs/english/course/units/{i}.json')))
async def run():
    async with async_playwright() as p:
        b=await p.chromium.launch();c=await b.new_context(viewport={'width':390,'height':844},service_workers='block');await c.add_init_script(SR);g=await c.new_page();errs=[];g.on('pageerror',lambda e:errs.append(str(e)))
        await g.route('**/elevenlabs-client.js',lambda r:r.fulfill(body=MOCK,content_type='application/javascript'));await g.goto('http://localhost:8765/english/');await g.wait_for_timeout(900);await g.click('.lvopt >> nth=0');await g.click('#onbBtn');await g.wait_for_timeout(200);await g.click('#onbBtn');await g.wait_for_timeout(1200)
        edit=lambda js:g.evaluate("(()=>{const S=JSON.parse(localStorage.ec_state),k=new Date(),K=(n)=>{const d=new Date();d.setDate(d.getDate()+n);return d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0')};"+js+";localStorage.ec_state=JSON.stringify(S)})()")
        words=lambda:g.inner_text('#flash')
        async def show():await g.reload();await g.wait_for_timeout(1200);await g.evaluate("location.hash='#words'");await g.wait_for_timeout(400)
        # six lessons today: really finish them
        for i in range(5):await g.evaluate("(i)=>{u2Lesson(i);const L=__ls();L.i=L.q.length-1;L.done=5;u2Finish()}",i);await g.wait_for_timeout(120)
        await g.evaluate("closeLesson()");await edit("S.mistakes.push({said:'I has a dog',better:'I have a dog',type:'grammar',date:K(0),src:'Lesson'})");await show();t=await words();n=await g.evaluate("JSON.parse(localStorage.ec_state).phrases.length");ok('five lessons and a mistake: nothing to review today',n>=10 and 'next day' in t and await g.locator('#fShow,#mxMic').count()==0,(n,t))
        # tomorrow
        await edit("S.phrases.forEach(x=>x.due=K(0));for(let i=0;i<12;i++)S.phrases.push({id:'x'+i,p:'phrase '+i,m:'m',box:1,due:K(0)});S.mistakes=[];for(let i=0;i<6;i++)S.mistakes.push({said:'I has '+i+' dogs',better:'I have '+i+' dogs',type:'grammar',date:K(-1)})");await show();t=await words();ok('the next day: one set of 10, not 28','1 of 10' in t,t[:200])
        if SH:await g.screenshot(path=SH+'/r1.png')
        await edit("S.revToday={d:K(0),n:10};S.mxToday={d:K(0),n:3}");await show();t=await words();ok('after 10 it is enough for today','That is enough' in t and await g.locator('#rvMore').count()==1,t);
        if SH:await g.screenshot(path=SH+'/r2.png')
        await g.click('#rvMore');await g.wait_for_timeout(300);ok('who wants more gets 5 more','11 of 15' in await words(),await words())
        # the other person speaks
        seen={}
        for u in ('a1-02','a1-09','b1-12','c1-15','b2-10','a2-07'):
            d=D(u);await g.evaluate("([i,d])=>__u2set(i,d)",[u,d])
            for li in range(5):
                await g.evaluate("(i)=>{u2Lesson(i);const l=__ls();l.i=l.q.findIndex(q=>q.t==='turn');__rq()}",li);await g.wait_for_timeout(60);k=await g.evaluate("(()=>{const e=document.querySelector('.u2sit.tl');return e?e.className.split(' ').pop():'text'})()")
                key=(k,u[0])
                if key not in seen:
                    seen[key]=1;await g.wait_for_timeout(200)
                    if SH:await g.screenshot(path=f'{SH}/t-{k}-{u}.png')
                    if k in('call','msg'):
                        ok(f'{k} {u}: first listen, the words are hidden',await g.is_hidden('#tlTx') and await g.is_visible('#tlShow'));await g.click('#tlPlay');await g.wait_for_timeout(500)
                        if u[0] in 'a' or u[:2]=='b1':ok(f'{k} {u}: then the words come',await g.is_visible('#tlTx'))
                        else:await g.click('#tlShow');ok(f'{k} {u}: the words on request',await g.is_visible('#tlTx'))
                    if k=='face' and u[0]=='a':ok(f'{u}: beginners see the words',await g.is_visible('#tlTx'))
        print(seen);ok('face to face, phone and voice message all happen',{k for k,_ in seen}>={'face','call','msg'});ok('no page errors',not errs,errs[:3]);await b.close()
asyncio.run(run());print('next_day:','PASS' if all(res) else 'FAIL');raise SystemExit(0 if all(res) else 1)
