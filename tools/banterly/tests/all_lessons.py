"""Opens all 1,000 lessons and checks that every one has the full order: learn, listen, practice, act, your turn, again. Free."""
import asyncio,json,glob,collections,sys,os
H=os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(H,'full_run.py')).read().split('async def run')[0])
async def run():
    async with async_playwright() as p:
        b=await p.chromium.launch();c=await b.new_context(viewport={'width':390,'height':844},service_workers='block');await c.add_init_script(SR);g=await c.new_page();errs=[];g.on('pageerror',lambda e:errs.append(str(e)[:150]))
        await g.goto('http://localhost:8765/english/');await g.wait_for_timeout(1000)
        C=collections.Counter();kinds=[];odd=[];gaps=[]
        for f in sorted(glob.glob(''+os.path.join(H,'../../..')+'/docs/english/course/units/??-??.json')):
            d=json.load(open(f));await g.evaluate("([i,d])=>__u2set(i,d)",[d['id'],d])
            for li in range(5):
                r=await g.evaluate("""(i)=>{u2Lesson(i);return __ls().q.map(q=>({t:q.t,st:q.st,q:(q.t==='gap'||q.t==='choose')?JSON.stringify(q).slice(0,600):'' }))}""",li)
                C[tuple(x['t'] for x in r)]+=1
                sts=[x['st'] for x in r]
                for s in ('Learn','Listen','Your turn'):
                    if s not in sts:odd.append((d['id'],li,'no '+s))
                if sts[-1] not in ('Again, faster','About you'):odd.append((d['id'],li,'ends with '+str(sts[-1])))
                mid=sts[sts.index('Listen')+1:sts.index('Your turn')];kinds.append(mid[0] if mid else '')
                if len(mid)<2 or len(set(mid))!=1:odd.append((d['id'],li,'middle',mid))
                gaps+=[(d['id'],li,x['q']) for x in r if x['t']=='gap']
        for k,v in C.most_common():print(v,k)
        K=collections.Counter(kinds);near=sum(a==b for i in range(0,len(kinds),5) for a,b in zip(kinds[i:i+5],kinds[i+1:i+5]));print('kinds',dict(K),'same kind twice in a row',near);len(K)==10 and max(K.values())<=110 and not near or odd.append(('kinds',K,near));print(len(odd),odd[:30],errs[:3]);import random;random.seed(2)
        for x in random.sample(gaps,min(14,len(gaps))):print(x)
        print('all_lessons:','PASS' if not odd and not errs and sum(C.values())==1000 else 'FAIL')
        await b.close()
asyncio.run(run())
