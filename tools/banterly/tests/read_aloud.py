"""Reading a story aloud: never judged before the end, survives phone cut-offs and pauses, and the speaker plays the recorded story. (bugs found by a learner, Dec 30)"""
import asyncio,json,os,sys,re
H=os.path.dirname(os.path.abspath(__file__)); SH=os.environ.get('SHOTS'); R=os.path.join(H,'../../../docs/english/')
from playwright.async_api import async_playwright
bad=[]
def ck(n,ok,x=''):
    print('PASS' if ok else 'FAIL',n,'' if ok else x,flush=True); ok or bad.append(n)
# a phone that hears word by word, stops by itself after CUT words, and only starts again when asked
SR=r"""window.__w=[];window.__i=0;window.__cut=30;window.__ms=40;window.__deny=0;window.__starts=0;
class FSR{start(){window.__starts++;if(window.__deny&&window.__starts>window.__deny){setTimeout(()=>{this.onerror&&this.onerror({error:'not-allowed'});this.onend&&this.onend()},20);return}
 let t='',n=0;setTimeout(()=>this.onstart&&this.onstart(),5);const step=()=>{if(this.x)return;if(n>=window.__cut){this.x=1;this.onend&&this.onend();return}if(window.__i<window.__w.length){t+=' '+window.__w[window.__i++];n++;this.onresult&&this.onresult({results:[{0:{transcript:t},isFinal:false,length:1}]})}setTimeout(step,window.__i===window.__pauseAt&&!this.p?(this.p=1,window.__pause):window.__ms)};setTimeout(step,window.__ms)}
 stop(){this.x=1;setTimeout(()=>this.onend&&this.onend(),10)}abort(){this.x=1}}
window.webkitSpeechRecognition=FSR;window.SpeechRecognition=FSR;
window.__pl=[];HTMLMediaElement.prototype.play=function(){window.__pl.push(this.src.length);setTimeout(()=>this.onended&&this.onended(),30);return Promise.resolve()};"""
D=json.load(open(R+'course/units/a1-01.json')); C=json.load(open(R+'course/units/c1-10.json'))
def words(t): return [w for w in re.sub(r'[^A-Za-z0-9\' ]+',' ',t).lower().split()]
async def run():
    async with async_playwright() as p:
        b=await p.chromium.launch(); c=await b.new_context(viewport={'width':390,'height':844},service_workers='block'); await c.add_init_script(SR); g=await c.new_page(); g.on('pageerror',lambda e:ck('no page error',False,str(e)))
        await g.goto('http://localhost:8765/english/'); await g.wait_for_timeout(1200); await g.evaluate("document.querySelectorAll('#onb,.onb').forEach(x=>x.remove())")
        async def at(id,D): await g.evaluate("([i,d])=>{__u2set(i,d);u2Story();const l=__ls();l.i=l.q.findIndex(q=>q.t==='read');__rq()}",[id,D]); await g.wait_for_timeout(700)
        async def foot(): return (await g.inner_text('#lFb')).replace('\n',' ')
        async def shot(n):
            if SH: await g.screenshot(path=f'{SH}/{n}.png')
        T=D['story'][0]['read']; W=[w if w!='kofi' else 'coffee' for w in words(T)]
        async def setw(w,**k): await g.evaluate("([w,k])=>{Object.assign(window,{__w:w,__i:0,__cut:30,__ms:40,__pauseAt:-1,__pause:0,__deny:0,__starts:0,__pl:[]},k)}",[w,k])
        await at('a1-01',D); await shot('r0')
        await setw([]); await g.click('#rdH'); await g.wait_for_timeout(1500); n=len(await g.evaluate('__pl.filter(x=>x>1000)')); ck('speaker plays the recorded story, every sentence',n>=15,n); ck('speaker button is ready again','Hear' in await g.inner_text('#rdH'))
        # phone stops every 30 words and the reader rests 5 seconds in the middle
        await setw(W,__pauseAt=20,__pause=5000); await g.click('#lBtn'); await g.wait_for_timeout(4500); f=await foot(); await shot('r1'); ck('no judging during a 4 second pause',f=='',f); ck('finish button',(await g.inner_text('#lBtn'))=='I finished')
        await g.wait_for_timeout(9000); f=await foot(); await shot('r2'); st=await g.evaluate('__starts'); ck('whole story heard through phone cut-offs','Well read' in f and st>=3,(f,st)); ck('names are not judged','Kofi' not in f,f)
        # phone refuses to start again after 30 words -> keeps the place
        await at('a1-01',D); await setw(W,__deny=1); await g.click('#lBtn'); await g.wait_for_timeout(3200); f=await foot(); await shot('r3'); ck('cut off early: not judged, keeps the place','not finished yet' in f and 'did not hear' not in f,f)
        await g.evaluate('__deny=0'); await g.click('#lBtn'); await g.wait_for_timeout(6500); f=await foot(); ck('goes on from the same place','Well read' in f,f)
        # finish button before the end, and one with missing words
        await at('a1-01',D); await setw([w for i,w in enumerate(W) if i%4],__cut=500,__ms=15); await g.click('#lBtn'); await g.wait_for_timeout(5000); f=await foot(); await shot('r4'); ck('missing words are named once','not clear' in f and len(re.findall('“([^”]+)”',f))==len(set(re.findall('“([^”]+)”',f))),f)
        await at('c1-10',C); n=len((await g.inner_text('#u2Tx')).split()); ck('long stories: one part of about 100 words',70<=n<=125,n); await shot('r5')
        await b.close()
asyncio.run(run()); print('read_aloud:','FAIL' if bad else 'PASS'); sys.exit(bool(bad))
