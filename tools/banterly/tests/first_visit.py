"""First visit: level, first sentence, own voice. The voice is saved only when the learner agrees. Then the Learn card before and after a lesson. Also: American spelling. Free (no AI)."""
import asyncio,glob,json,os,re
from playwright.async_api import async_playwright
R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))));res=[]
def ok(n,c,x=''):res.append(bool(c));print('ok  ' if c else 'FAIL',n,x if not c else '')
U='http://localhost:8765/english/';VOICES="new Promise(r=>{const q=indexedDB.open('banterly',1);q.onsuccess=()=>{try{const g=q.result.transaction(q.result.objectStoreNames[0]).objectStore(q.result.objectStoreNames[0]).getAll();g.onsuccess=()=>r(g.result.map(v=>v.p))}catch(e){r([])}}})"
async def run():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=['--use-fake-ui-for-media-stream','--use-fake-device-for-media-stream'])
        async def new():
            c=await b.new_context(viewport={'width':390,'height':664},permissions=['microphone'],service_workers='block');g=await c.new_page();g.on('pageerror',lambda e:errs.append(str(e)));await g.goto(U);await g.wait_for_timeout(900);return g
        errs=[]
        async def speak(g):
            await g.click('.lvopt >> nth=0');await g.click('#onbBtn');await g.click('#obMic');await g.wait_for_timeout(2500)
            if await g.is_visible('#obMic'):await g.click('#obMic')
            await g.wait_for_selector('#obPlay',timeout=6000)
        g=await new();ok('Next waits for a level',await g.is_disabled('#onbBtn'));ok('old progress can be brought in',await g.is_visible('#onbBring'));await speak(g)
        ok('shows how long you spoke',re.match(r'\d+ seconds? of English',await g.inner_text('.obsec')));await g.click('#onbBtn');await g.wait_for_timeout(1500)
        v=await g.evaluate(VOICES);ok('voice kept when the learner agrees',len(v)==1,v)
        y=await g.evaluate("document.getElementById('goLesson').getBoundingClientRect().bottom");n=await g.evaluate("document.querySelector('nav.tabs').getBoundingClientRect().top");ok('Start is visible without scrolling on a small phone',y<=n,(y,n))
        ok('Learn shows one lesson',await g.inner_text('#goLesson')=='Start' and await g.locator('#todayList:visible,#goalCard:visible,#helloCard,#tpHome').count()==0)
        ok('beginner call is a beginner mission','Friday' not in await g.text_content('#todayCall'))
        await g.evaluate("(()=>{const S=JSON.parse(localStorage.ec_state),d=new Date(),k=new Date(d-d.getTimezoneOffset()*6e4).toISOString().slice(0,10);S.days[k]={lesson:1};S.us['a1-01'].l=1;S.lastL={cu:'a1-01',li:0,d:k};localStorage.ec_state=JSON.stringify(S)})()");await g.reload();await g.wait_for_timeout(2000)
        ok('after the lesson: talk to Lumbli',await g.is_visible('#goTalk'));ok('after the lesson: goal question',await g.is_visible('#askCard'));ok('1 of 7 days','1 of 7 days' in await g.inner_text('#wkDots'))
        await g.evaluate("(()=>{const S=JSON.parse(localStorage.ec_state);S.hello=1;localStorage.ec_state=JSON.stringify(S)})()");await g.reload();await g.wait_for_timeout(2000);await g.click('#goTalk');await g.wait_for_timeout(600);ok('the short talk opens',await g.locator('.sheet:visible').count()>0,await g.evaluate("document.body.innerText.slice(0,200)"))
        await g.reload();await g.wait_for_timeout(2000);await g.click('#goLesson');await g.wait_for_timeout(1200);ok('and the next lesson still opens',await g.is_visible('#lesson'))
        g=await new();await speak(g);await g.click('#obNo');await g.wait_for_timeout(1200);v=await g.evaluate(VOICES);ok('nothing kept when the learner says no',len(v)==0,v)
        g=await new();await g.click('.lvopt >> nth=0');await g.click('#onbBtn');await g.click('#onbBtn');await g.wait_for_timeout(1200);ok('a learner who cannot talk can start',not await g.is_visible('#onb') and await g.is_visible('#goLesson'))
        ok('no page errors',not errs,errs);await b.close()
    bad=re.compile(r"\b(colou?rs?(?<!color)(?<!colors)|favourites?|neighbours?|theatre|organis(?!t|m)\w+|realis(?!t|m)\w+|travell\w+|mum|centre|grey|apologis\w+|programme)\b",re.I);hit=[]
    for f in glob.glob(R+'/docs/english/course/units/*.json'):
        m=bad.findall(open(f,encoding='utf-8').read()); 
        if m and not f.endswith('a1-04.json'):hit.append((os.path.basename(f),m[:3]))
    ok('American spelling in the course',not hit,hit[:8])
    print('first_visit:','PASS' if all(res) else 'FAIL')
asyncio.run(run())
