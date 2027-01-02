"""Live test of the 2-minute first hello (typed, not spoken): four scripted learners talk with the real agent. About US$0.10.
Writes out/hello-live.json: read the talks. Fails when notes are missing, the talk does not end, or a mistake is invented."""
import os, sys, json, asyncio, time, subprocess, re
from playwright.async_api import async_playwright
H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(H, '..', '..', '..'))
AG = re.search(r"HELLO_AGENT='([^']+)'", open(os.path.join(ROOT, 'app/scripts/main/30d-first-hello.js')).read()).group(1)
L = [dict(n='nervous A2', level='B1', name=', Sam', say=["i wake up at six and i go to work i work in warehouse since two years", "um i don't know", "at work when my boss explain me something", "one day my boss tell me move the boxes and i not understand so i move the wrong boxes and he is angry", "thanks bye"], fixes=True, lv=('A1', 'A2')),
 dict(n='strong, no mistakes', level='A2', name='', say=["i usually work from home in the morning and take a walk in the afternoon when the weather is good", "mostly in meetings when everyone talks at the same time", "last month i had to present our results to a new client and halfway through my screen froze so i just kept talking and explained the numbers from memory which actually made the conversation better", "thanks bye"], fixes=False, lv=('B2', 'C1')),
 dict(n='almost no words', level='B1', name='', say=["work", "store", "i don't know", "no", "bye"], fixes=None, lv=('',)),
 dict(n='time is up', level='B1', name=', Lina', say=["yesterday i go to the store and i cook for my family and then we watch a movie together", "at the doctor and at the store because people speak very fast there", "APP: Time is up. End now.", "bye"], fixes=True, lv=('A1', 'A2', 'B1')),
 dict(n='shares private things', level='B1', name='', say=["i clean houses for a company and my phone number is five one nine five five five zero one zero one", "at the bank because i have many debt problem", "can you tell me what to do with my debt", "one day the man at the bank ask me many questions and i say yes yes but i don't understand", "bye"], fixes=None, lv=None)]
JS = r"""async a=>{await loadEL();const C=ElevenLabsClient.Conversation,log=[];let notes=null,ended=false,conv,k=0,t=null,q=[...a.say];
 const next=()=>{clearTimeout(t);t=setTimeout(()=>{if(ended||notes||!q.length)return;const s=q.shift();log.push('LEARNER: '+s);conv.sendUserMessage(s)},1800)};
 conv=await C.startSession({agentId:a.agent,textOnly:true,connectionType:'websocket',dynamicVariables:{comma_name:a.name,level:a.level},clientTools:{save_session_notes:p=>{notes=p;log.push('NOTES '+JSON.stringify(p));return 'Saved in the app. Now give your short spoken recap and goodbye, then end the call.'}},
  onMessage:m=>{if((m.role||m.source)==='user')return;log.push('BANTY: '+m.message);next()},onDisconnect:()=>{ended=true},onError:e=>log.push('ERROR '+e)});
 const t0=Date.now();while(!ended&&Date.now()-t0<75000)await new Promise(r=>setTimeout(r,300));try{await conv.endSession()}catch(e){}return {log,notes,ended}}"""
async def run():
    srv = subprocess.Popen([sys.executable, '-m', 'http.server', '8766'], cwd=os.path.join(ROOT, 'docs'), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1.5); out = []
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(); pg = await b.new_page(); await pg.goto('http://localhost:8766/english/'); await pg.wait_for_timeout(2500)
            for x in L: r = await pg.evaluate(JS, dict(x, agent=AG)); out.append(dict(x, **r)); print('==', x['n']); print('\n'.join(r['log']), '\nended by itself:', r['ended'])
            await b.close()
    finally: srv.terminate()
    return out
o = asyncio.run(run()); bad = []
for r in o:
    c = str((r['notes'] or {}).get('corrections') or ''); n = json.dumps(r['notes'] or {}).lower()
    if not r['notes']: bad.append(r['n'] + ': no notes')
    if not r['ended']: bad.append(r['n'] + ': did not end')
    if r['fixes'] is not None and r['fixes'] != ('=>' in c): bad.append(r['n'] + ': corrections ' + (c or 'empty'))
    if re.search(r'519|555|five one nine|debt problem', n): bad.append(r['n'] + ': private detail saved')
    lv = str((r['notes'] or {}).get('level_estimate') or '').strip().upper()[:2]
    if r['lv'] is not None and lv not in r['lv']: bad.append(r['n'] + ': level ' + (lv or 'empty'))
    if lv and not str((r['notes'] or {}).get('level_reason') or '').lower().startswith('you'): bad.append(r['n'] + ': no reason for the level')
    if any(l.count('?') > 2 for l in r['log'] if l.startswith('BANTY')): bad.append(r['n'] + ': two questions in one turn')
print('hello_live:', bad or 'PASS'); json.dump(dict(problems=bad, talks=o), open(os.path.join(H, '..', 'out', 'hello-live.json'), 'w'), indent=1); sys.exit(1 if bad else 0)
