"""Looks at the steps of 20 units from all levels on a small phone: text off screen, cut text, hard-to-read colors, broken codes like &#39;. Free."""
import json,glob,asyncio,os,collections,random
H=os.path.dirname(os.path.abspath(__file__));R=os.path.dirname(os.path.dirname(os.path.dirname(H)))
exec(open(os.path.join(H,'full_run.py')).read().split('async def run')[0])
JS=r"""()=>{const B=document.getElementById('lBody'),out=[];const lum=c=>{const a=c.map(v=>{v/=255;return v<=.03928?v/12.92:Math.pow((v+.055)/1.055,2.4)});return .2126*a[0]+.7152*a[1]+.0722*a[2]};const P=s=>{const m=s.match(/[\d.]+/g);return m?m.map(Number):[0,0,0,0]};
 const bg=e=>{while(e){const s=getComputedStyle(e),c=P(s.backgroundColor);if(s.backgroundImage!=='none'&&!/^linear-gradient\(rgb\(255, 247/.test(s.backgroundImage))return null;if(c.length<4||c[3]>.95)return c;e=e.parentElement}return [255,247,240]};
 const W=innerWidth;document.querySelectorAll('#lBody *,#lFoot *').forEach(e=>{const r=e.getBoundingClientRect();if(!r.width||!r.height)return;const s=getComputedStyle(e);const own=[...e.childNodes].some(n=>n.nodeType===3&&n.textContent.trim());const t=(e.innerText||'').trim().slice(0,30);
  if(r.right>W+1||r.left<-1)if(own)out.push('off screen: '+t);
  if(own&&(e.scrollWidth>e.clientWidth+2&&s.overflowX!=='visible'&&e.clientWidth))out.push('cut text: '+t);
  if(own&&s.visibility!=='hidden'&&+s.opacity>.9){const b=bg(e);if(b){const f=P(s.color);const a=lum(f),c=lum(b),k=(Math.max(a,c)+.05)/(Math.min(a,c)+.05);const dis=e.closest('[disabled]');if(k<(dis?3:4.3))out.push('low contrast '+k.toFixed(1)+': '+t+' .'+e.className)}}
  if(e.tagName==='BUTTON'&&(r.height<40||r.width<36))out.push('small button '+Math.round(r.width)+'x'+Math.round(r.height)+': '+t+' .'+e.className)});if(/&#\d+;|&(amp|lt|quot);|undefined|NaN/.test(document.getElementById('lBody').innerText))out.push('broken text: '+document.getElementById('lBody').innerText.match(/.{0,20}(&#\d+;|&(amp|lt|quot);|undefined|NaN)/)[0]);const pic=document.querySelector('#lBody .bigplay2 svg');if(pic){const a=pic.getBoundingClientRect(),b=pic.closest('.bigplay2').getBoundingClientRect();if(Math.abs(a.x+a.width/2-b.x-b.width/2)>6)out.push('icon not in the middle: ')}return [...new Set(out)]}"""
async def run():
    async with async_playwright() as p:
        b=await p.chromium.launch();c=await b.new_context(viewport={'width':360,'height':640},service_workers='block');await c.add_init_script(SR);g=await c.new_page();errs=[];g.on('pageerror',lambda e:errs.append(str(e)[:150]))
        await g.route('**/elevenlabs-client.js',lambda r:r.fulfill(body=MOCK,content_type='application/javascript'));await g.goto('http://localhost:8765/english/');await g.wait_for_timeout(1000);await g.evaluate("document.querySelectorAll('#onb').forEach(x=>x.remove())")
        C=collections.Counter();ex={};types=collections.Counter()
        fs=sorted(glob.glob(R+'/docs/english/course/units/??-??.json'));random.seed(4)
        for f in fs[::10]:
            d=json.load(open(f));await g.evaluate("([i,d])=>__u2set(i,d)",[d['id'],d])
            for li in range(5):
                n=await g.evaluate("(i)=>{u2Lesson(i);return __ls().q.length}",li)
                for i in range(n):
                    t=await g.evaluate("(i)=>{const L=__ls();L.i=i;__rq();return L.q[i].t}",i);types[t]+=1;await g.wait_for_timeout(12)
                    for x in await g.evaluate(JS):
                        k=(t,x.split(':')[0]);C[k]+=1;ex.setdefault(k,(d['id'],li+1,x))
        for k,v in C.most_common(40):print(v,k,ex[k])
        bad=[k for k in C if not k[1].startswith('small button')];print(sum(types.values()),'steps looked at');print('layout_check:','PASS' if not bad and not errs else 'FAIL',errs[:3]);await b.close()
asyncio.run(run())
