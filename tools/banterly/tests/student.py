"""The student: uses the app like a new learner and takes a picture of every step (before, wrong answer, right answer).
python3 student.py OUTDIR [width height]. Needs the local server on 8765. Free (no AI)."""
import sys,asyncio,os,json,re
H=os.path.dirname(os.path.abspath(__file__));OUT=sys.argv[1] if len(sys.argv)>1 else '/tmp/student';W=int(sys.argv[2]) if len(sys.argv)>2 else 390;HH=int(sys.argv[3]) if len(sys.argv)>3 else 844
exec(open(os.path.join(H,'full_run.py')).read().split('async def run')[0]);os.makedirs(OUT,exist_ok=True)
Q="(()=>{const L=__ls();if(!L||L.fin||!L.q[L.i])return null;const q=L.q[L.i];return {i:L.i,t:q.t,ex:q.ex||q.p||q.text||([].concat(q.ph==null?[]:q.ph).map(i=>__u2().U2.P[i].p).join(' ')+' They talk about a problem and then they find a good idea together.'),n:L.q.length,o:!!(q.o&&document.querySelector('#lBody .opt'))}})()"
async def run():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=['--use-fake-ui-for-media-stream','--use-fake-device-for-media-stream','--autoplay-policy=no-user-gesture-required']);c=await b.new_context(viewport={'width':W,'height':HH},device_scale_factor=1,is_mobile=True,has_touch=True,permissions=['microphone'],service_workers='block');await c.add_init_script(SR)
        g=await c.new_page();errs=[];g.on('pageerror',lambda e:errs.append(str(e)[:200]));await g.route('**/elevenlabs-client.js',lambda r:r.fulfill(body=MOCK,content_type='application/javascript'));await g.route('**cloudfront.net/**',lambda r:r.abort())
        k=[0]
        async def shot(n,full=False):
            k[0]+=1;await g.wait_for_timeout(350);await g.screenshot(path=f'{OUT}/{k[0]:03d}-{n}.png',full_page=full)
        btn=lambda:g.evaluate("(()=>{const b=document.getElementById('lBtn');return [b.disabled,b.textContent]})()")
        async def ready(t=9):
            for _ in range(t*10):
                d,x=await btn()
                if not d:return x
                await g.wait_for_timeout(100)
        async def lesson(tag,wrong=True):
            """goes through whatever lesson is open"""
            seen={}
            for _ in range(60):
                q=await g.evaluate(Q)
                if not q:break
                n=f"{tag}-{q['i']+1:02d}-{q['t']}";first=n not in seen;seen[n]=seen.get(n,0)+1
                if seen[n]>6:print('STUCK',n);await shot(n+'-STUCK');return False
                if first:await shot(n)
                await g.evaluate("window.__sayFn=null")
                if q['t']=='roleread':
                    await g.evaluate("window.__sayFn=()=>{const e=document.querySelector('#u2Sc .sl.on span');return e?e.textContent:''}");await g.evaluate("document.getElementById('u2RR').click()");await g.wait_for_timeout(500);await shot(n+'-talking');await ready(25);await shot(n+'-done')
                elif q['o']:
                    for good in ([0,1] if wrong and seen[n]==1 else [1]):
                        cur=await g.evaluate(Q)
                        if not cur or cur['i']!=q['i']:break
                        await g.evaluate("(good)=>{const L=__ls(),q=L.q[L.i],o=[...document.querySelectorAll('#lBody .opt')];const e=good?o.find(x=>x.dataset.v===q.o[0]):o.find(x=>x.dataset.v!==q.o[0]);e&&e.click()}",good);await ready();await g.evaluate("document.getElementById('lBtn').click()");await g.wait_for_timeout(350);await shot(n+('-right' if good else '-wrong'));
                        if not good:
                            await ready();await g.evaluate("document.getElementById('lBtn').click()");await g.wait_for_timeout(300)
                    cur=await g.evaluate(Q)
                    if not cur or cur['i']!=q['i']:continue
                elif q['t']!='new' and await g.evaluate("!!document.getElementById('u2Mic')"):
                    if wrong and seen[n]==1 and q['t'] in('turn','say','warm'):
                        await g.evaluate("window.__say='I like red cars'");await g.evaluate("document.getElementById('u2Mic').click()");await g.wait_for_timeout(1500);await shot(n+'-weak')
                        if (await g.evaluate(Q) or {}).get('i')!=q['i']:continue
                    await g.evaluate("(t)=>{window.__say=t}",q['ex']);await g.evaluate("document.getElementById('u2Mic')&&document.getElementById('u2Mic').click()");await g.wait_for_timeout(1500);await ready(25 if q['t']=='turn' else 12);await shot(n+'-said')
                else:
                    r=await g.evaluate("""async()=>{const W=ms=>new Promise(r=>setTimeout(r,ms)),L=__ls(),q=L.q[L.i];
                      if(q.t==='build'){for(const w of q.text.split(/\\s+/)){const b=[...document.querySelectorAll('#lBank .wt:not(.used)')].find(x=>x.textContent===w);b&&b.click()}}
                      else if(q.t==='spot')document.querySelector(`#lBody .spw[data-k="${q.k}"]`).click();
                      else if(q.t==='order')for(let i=1;i<q.lines.length;i++)document.querySelector(`#ordB [data-i="${i}"]`).click();
                      else if(q.t==='type'||q.t==='write'){const t=document.querySelector('#lBody textarea,#lBody input');if(t){t.value=q.text||q.ex||'';t.dispatchEvent(new Event('input'))}}
                      else if(q.t==='match'){for(const x of [...document.querySelectorAll('#lBody [data-m]')]){}return 'match'}return ''}""")
                    x=await ready(4)
                    if q['t'] in('build','spot','order','type','write'):await shot(n+'-filled');await g.evaluate("document.getElementById('lBtn').click()");await g.wait_for_timeout(700);await shot(n+'-checked')
                x=await ready(6)
                if x is None:
                    # last resort for a step this student cannot do: go on
                    await g.evaluate("(()=>{const L=__ls();L.i++;L.done++;if(L.i<L.q.length)__rq();else{L.i--;closeLesson()}})()");print('skipped',n);await g.wait_for_timeout(300);continue
                await g.evaluate("document.getElementById('lBtn').click()");await g.wait_for_timeout(450)
            await shot(tag+'-end');await g.evaluate("(()=>{const b=document.getElementById('lBody');if(b)b.scrollTop=9999;scrollTo(0,9999)})()");await shot(tag+'-end-low');await g.evaluate("document.getElementById('lBtn').click()");await g.wait_for_timeout(900);return True
        async def page_shots(n):
            await g.evaluate("scrollTo(0,0)");h=await g.evaluate('document.documentElement.scrollHeight');y=0;j=0
            while j<9:
                await g.evaluate(f'scrollTo({{top:{y},behavior:"instant"}})');await shot(f'{n}-{j+1}');y+=HH-170;j+=1
                if y+100>=h-0 or y>=h-HH+HH-170 and y+170>=h:break
        LV=os.environ.get('LV','0')
        await g.goto('http://localhost:8765/english/');await g.wait_for_timeout(1500);await shot('visit1');await g.click(f'.lvopt >> nth={LV}');await shot('visit1-picked');await g.click('#onbBtn');await shot('visit2')
        await g.click('#obMic');await g.wait_for_timeout(600);await shot('visit2-recording');await g.wait_for_timeout(1800)
        if await g.is_visible('#obMic'):await g.click('#obMic')
        await g.wait_for_timeout(900);await shot('visit3');await g.click('#onbBtn');await g.wait_for_timeout(2500);await page_shots('learn-new')
        for i in range(5):
            await g.evaluate("scrollTo(0,0)");await g.click('#goLesson');await g.wait_for_timeout(900)
            while await g.is_visible('#gG') or await g.is_visible('#fShow'):
                await shot(f'warmup{i}');
                if await g.is_visible('#fShow'):await g.click('#fShow');await shot(f'warmup{i}-answer')
                if await g.is_visible('#gG'):await g.click('#gG');await g.wait_for_timeout(900)
                if await g.is_visible('#lesson'):break
            await lesson(f'L{i+1}',wrong=True)
            if i==0:await page_shots('learn-after')
        await g.evaluate("u2Lesson(1)");await g.wait_for_timeout(600);await g.evaluate("__ls().i=2;__rq()");await g.evaluate("document.getElementById('lX').click()");await shot('leave-question');await g.click('.askbox [data-a=yes]');await g.wait_for_timeout(500)
        await page_shots('learn-story');await g.evaluate("scrollTo(0,0)");await g.click('#goLesson');await g.wait_for_timeout(900);await lesson('story',False)
        await g.evaluate("scrollTo(0,0)");await shot('learn-call');await g.click('#goLesson');await shot('call-sheet')
        if await g.is_visible('#shGo'):
            await g.click('#shGo');await g.wait_for_timeout(1200);await shot('call')
            await g.evaluate("""(()=>{const o=__o;[['ai','Good evening! Welcome! I am Anna, your teacher.'],['user',"Hi, I'm Oscar. Nice to meet you."],['ai','Your classmate is Siobhan.'],['user','How do you spell that?'],['user','I am fine, thanks. And you?'],['user','Goodbye, see you tomorrow']].forEach(m=>o.onMessage({message:m[1],role:m[0],source:m[0]}))})()""");await shot('call-talking');await g.click('#callHelp');await shot('call-help');await g.click('#helpX')
            await g.evaluate("(()=>{__call().t0=Date.now()-110000;__o.clientTools.save_session_notes({mode:'Real-Life Scenes',topic:'First class',corrections:\"said: I am Oscar => better: I'm Oscar | type: naturalness\",new_phrases:'Nice to meet you || You say it the first time you meet || Hi! Nice to meet you.',fluency_score:6});__o.onDisconnect()})()");await g.wait_for_timeout(900);await shot('call-result');await g.evaluate("document.getElementById('done').scrollTop=9999");await shot('call-result-low');await g.click('#dClose');await g.wait_for_timeout(800)
        await g.evaluate("scrollTo(0,0)");await shot('learn-check');await g.click('#goLesson');await g.wait_for_timeout(800);await lesson('check',False);await g.wait_for_timeout(2500);await g.evaluate("scrollTo(0,0)");await page_shots('learn-unit2')
        if await g.is_visible('.pmore'):await g.click('.pmore');await g.wait_for_timeout(600);await page_shots('learn-whole')
        for v in ('words','talk','progress','read','listen','test'):
            await g.evaluate(f"location.hash='#{v}'");await g.wait_for_timeout(1000);await page_shots('tab-'+v)
            if v=='words':
                for z in range(1,4):await g.click(f'#v-words .seg button >> nth={z}');await shot(f'tab-words-seg{z}')
                await g.click('#v-words .seg button >> nth=0')
        for js,n in (("u2Tasks()",'tasks'),("u2Write()",'write'),("u2ListenSet()",'listenset'),("u2Shadow()",'shadow'),("u2QR()",'quick'),("u2Review()",'review')):
            await g.evaluate("location.hash='#home'");await g.wait_for_timeout(500);await g.evaluate(js);await g.wait_for_timeout(1200);await shot('more-'+n);await g.evaluate("document.getElementById('lX').click()");await g.wait_for_timeout(400)
        await g.evaluate("location.hash='#progress'");await g.wait_for_timeout(500)
        for sel,n in (('#tileDiary','diary'),('#tileShadow','shadowing'),('#goQuick','quickreply')):
            await g.evaluate("location.hash='#talk'");await g.wait_for_timeout(600);await g.click(sel);await g.wait_for_timeout(1000);await shot('tile-'+n);await g.reload();await g.wait_for_timeout(1300)
        print(k[0],'pictures. errors',errs);await b.close()
asyncio.run(run())
