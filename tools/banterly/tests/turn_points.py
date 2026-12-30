"""Your turn: a point that is missing on the list must never be called correct. (bug found by a learner, Dec 30)"""
import asyncio,json,os,sys
H=os.path.dirname(os.path.abspath(__file__)); SH=os.environ.get('SHOTS')
from playwright.async_api import async_playwright
exec(open(os.path.join(H,'full_run.py')).read().split('async def run')[0])
D=json.load(open(os.path.join(H,'../../../docs/english/course/units/a1-01.json'))); bad=[]
def ck(n,ok,x=''):
    print('PASS' if ok else 'FAIL',n,'' if ok else x); ok or bad.append(n)
SAID='Hi my name is Angie what is your name is it your first day'
async def run():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required']); c=await b.new_context(viewport={'width':390,'height':844},service_workers='block'); await c.add_init_script(SR); g=await c.new_page(); g.on('pageerror',lambda e:ck('no page error',False,str(e)))
        await g.route('**/elevenlabs-client.js',lambda r:r.fulfill(body=MOCK,content_type='application/javascript'))
        await g.goto('http://localhost:8765/english/'); await g.wait_for_timeout(1200); await g.evaluate("document.querySelectorAll('#onb,.onb').forEach(x=>x.remove())"); await g.evaluate("([i,d])=>__u2set(i,d)",['a1-01',D])
        async def at(): await g.evaluate("u2Lesson(2);(()=>{const l=__ls();l.i=l.q.findIndex(q=>q.t==='turn');__rq()})()"); await g.wait_for_timeout(600)
        async def say(t,ans): await g.evaluate("([t,a])=>{window.__say=t;window.__chk=m=>{window.__last=m;return a}}",[t,ans]); await g.click('#u2Mic'); await g.wait_for_timeout(4600); return (await g.inner_text('#lFb')).replace('\n',' ')
        async def shot(n):
            if SH: await g.screenshot(path=f'{SH}/{n}.png')
        miss=dict(ok=True,fixed='',why='',on_task=True,found={'1':'Hi my name is Angie','2':'what is your name','3':'','4':''}); full=dict(miss,found={k:'x' for k in '1234'})
        await at(); f=await say(SAID,miss); await shot('p0')
        ck('the checker gets the list',(await g.evaluate('__last.points')).get('3')=="Say it's your first day"); ck('two missing points are named','missed 2 things' in f and 'first day' in f and 'correct' not in f.lower(),f)
        ck('ticks',await g.evaluate("[...document.querySelectorAll('.tpts li')].map(e=>e.className).join()")=='done,done,miss,miss'); ck('mic is still there',await g.is_visible('#u2Mic'))
        f=await say(SAID+' and you',full); await shot('p1'); ck('second try with everything passes','everything' in f,f)
        await at(); await say(SAID,miss); f=await say(SAID,miss); ck('second miss shows an example next','still missed' in f and 'example' in f,f); await g.click('#lBtn'); await g.wait_for_timeout(700); t=await g.inner_text('#lBody'); await shot('p2'); ck('again step shows the example',"It's my first day here" in t,t[:200])
        await at(); f=await say(SAID,dict(miss,ok=False,fixed='Hi! My name is Angie. What is your name? It is my first day.',why='Say my, not me.')); ck('missing point and grammar are both told','missed 2' in f and 'Say my, not me' in f,f)
        await at(); f=await say(SAID,dict(ok=True,fixed='',why='',on_task=False)); ck('off topic is not correct','correct' not in f.lower(),f)
        # the learner's own words are spoken inside the tap (iPhone blocks sound that starts later)
        await g.evaluate("""()=>{window.__sp=[];window.__in=false;document.addEventListener('click',()=>{window.__in=true;setTimeout(()=>window.__in=false,0)},true);
          speechSynthesis.speak=u=>{window.__sp.push([u.text,window.__in]);setTimeout(()=>{u.onstart&&u.onstart();u.onend&&u.onend()},10)}}""")
        await at(); await say('hi my name is Omar O M A R what is your name it is my first day and you',dict(full,fixed='Hi! My name is Omar, O-M-A-R. What is your name? It is my first day. And you?')); await g.click('#lBtn'); await g.wait_for_timeout(700); await g.click('#agH'); await g.wait_for_timeout(300)
        sp=await g.evaluate('__sp'); ck('Hear it speaks inside the tap',len(sp)==1 and sp[0][1] and sp[0][0].startswith('Hi! My name is Omar, O-M-A-R.'),sp); await shot('q0')
        await g.click('#u2Mic'); await g.wait_for_timeout(4600); await shot('q1'); await g.evaluate('__sp.length=0'); await g.click('#agH'); await g.wait_for_timeout(300); ck('Hear it still works after speaking',len(await g.evaluate('__sp'))==1)
        await at(); await say(SAID,dict(full,ok=False,fixed='Hi! My name is Angie. What is your name? It is my first day.',why='Say my.')); await g.evaluate('__sp.length=0'); await g.click('#fixHear'); await g.wait_for_timeout(300); sp=await g.evaluate('__sp'); ck('Better sentence speaks inside the tap',len(sp)==1 and sp[0][1],sp)
        await b.close()
asyncio.run(run()); print('turn_points:','FAIL' if bad else 'PASS'); sys.exit(bool(bad))
