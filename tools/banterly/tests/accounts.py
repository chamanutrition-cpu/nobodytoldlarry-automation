"""Accounts: guest, permission for the voice, sign in by code, call tickets and limits, progress on two phones, sign out, delete. A small stand-in plays the server. Free."""
import asyncio,os,json,uuid
H=os.path.dirname(os.path.abspath(__file__));SHOT=os.environ.get('SHOTS')
exec(open(os.path.join(H,'full_run.py')).read().split('async def run')[0])
res=[]
def ok(n,c,x=''):res.append(bool(c));print('ok  ' if c else 'FAIL',n,'' if c else str(x)[:400])
class Srv:
    def __init__(s):s.tok={};s.ppl={};s.starts=[];s.calls=[];s.down=False
    def user(s,email=''):
        u=next((x for x in s.ppl.values() if email and x['email']==email),None)
        if not u:u={'id':str(uuid.uuid4()),'email':email,'guest':not email,'rev':0,'state':None,'consent':False,'call':600,'check':30 if email else 8};s.ppl[u['id']]=u
        t='at-'+uuid.uuid4().hex;s.tok[t]=u['id'];return {'access_token':t,'refresh_token':'rt-'+t,'expires_in':3600,'user':{'id':u['id'],'email':u['email'],'is_anonymous':u['guest']}}
    def left(s,u):return {'call':u['call'],'month_left':3600,'check':u['check']}
    async def handle(s,r):
        q=r.request;path=q.url.split('sb.test')[1];hd={'access-control-allow-origin':'*','access-control-allow-headers':'*'}
        async def say(x,st=200):await r.fulfill(status=st,headers=hd,content_type='application/json',body=json.dumps(x))
        if q.method=='OPTIONS':return await say({})
        if s.down:return await r.abort()
        b=json.loads(q.post_data or '{}');s.calls.append((path,b.get('a')))
        if path.endswith('/signup'):return await say(s.user())
        if path.endswith('/otp'):return await say({})
        if path.endswith('/verify'):return await say(s.user(b['email'])) if b['token']=='123456' else await say({'msg':'bad'},403)
        u=s.ppl.get(s.tok.get(q.headers.get('authorization','')[7:]))
        if not u:return await say({'no':'login'},401)
        a=b['a']
        if a=='consent':u['consent']=True;return await say({'ok':1})
        if a=='start':
            k=b['kind'];s.starts.append(k)
            if not u['consent']:return await say({'no':'consent'})
            if k=='coach':return await say({'no':'account'} if u['guest'] else {'no':'day'} if u['call']<60 else {'id':'1','sec':u['call'],'token':'TOK'})
            if k=='hello':return await say({'id':'1','sec':210,'token':'TOK'})
            u['check']-=1;return await say({'no':'account' if u['guest'] else 'day'} if u['check']<0 else {'id':'1','url':'wss://x'})
        if a=='push':
            if b['base']!=u['rev']:return await say({'no':'newer','rev':u['rev'],'state':u['state']})
            u['rev']+=1;u['state']=b['state'];return await say({'rev':u['rev']})
        if a=='pull':return await say({'rev':u['rev']} if not u['rev'] or b.get('rev')==u['rev'] else {'rev':u['rev'],'state':u['state']})
        if a=='delete':s.ppl.pop(u['id']);return await say({'ok':1})
        return await say({'left':s.left(u)})
ST="JSON.parse(localStorage.ec_state)"
async def run():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=['--use-fake-ui-for-media-stream','--use-fake-device-for-media-stream']);errs=[];V=Srv();n=[0]
        async def phone(on=True,start=True):
            c=await b.new_context(viewport={'width':390,'height':844},permissions=['microphone'],service_workers='block');await c.add_init_script(SR);g=await c.new_page();g.on('pageerror',lambda e:errs.append(str(e)))
            await g.route('**/elevenlabs-client.js',lambda r:r.fulfill(body=MOCK+";(()=>{const C=window.ElevenLabsClient.Conversation,o=C.startSession;C.startSession=x=>{(window.__ss=window.__ss||[]).push(Object.fromEntries(Object.entries(x).filter(e=>typeof e[1]!=='function'&&typeof e[1]!=='object')));return o.call(C,x)}})()",content_type='application/javascript'))
            if on:await g.route('**/server.json',lambda r:r.fulfill(content_type='application/json',body='{"url":"https://sb.test","key":"pub"}'))
            await g.route('https://sb.test/**',V.handle);await g.goto('http://localhost:8765/english/');await g.wait_for_timeout(900)
            if start:await g.click('.lvopt >> nth=0');await g.click('#onbBtn');await g.wait_for_timeout(200);await g.click('#onbBtn');await g.wait_for_timeout(1200)
            return g
        async def shot(g,x):
            if SHOT:n[0]+=1;await g.wait_for_timeout(250);await g.screenshot(path=f'{SHOT}/{n[0]:02d}-{x}.png')
        async def login(g,mail='ana@example.com'):
            await g.fill('#acE','ana@');await g.click('#acSend');ok('a wrong email is explained','full email' in await g.inner_text('#acM')) if mail[0]=='a' else None
            await g.fill('#acE',mail);await shot(g,'email');await g.click('#acSend');await g.wait_for_selector('#acC');await g.fill('#acC','111111');await g.click('#acOk');await g.wait_for_timeout(300);ok('a wrong code is explained','not right' in await g.inner_text('#acM'));await shot(g,'code')
            await g.fill('#acC','123456');await g.click('#acOk');await g.wait_for_selector('#acSh',state='detached',timeout=5000);await g.wait_for_timeout(300)
        # without a server everything stays as it is today
        g=await phone(on=False);await g.evaluate("location.hash='#me'");await g.evaluate("void startCall('sam',{title:'Daily Chat',say:'hi'})");await g.wait_for_timeout(900);s0=(await g.evaluate('window.__ss'))[0]
        ok('no server file: calls work like before, no account card',s0.get('agentId','').startswith('agent_') and s0['connectionType']=='webrtc' and await g.locator('#acCard').count()==0 and not V.calls,s0)
        # guest
        g=await phone();ok('opening the app sends nothing',not V.calls,V.calls)
        await g.evaluate("window.__c=__bc({sit:'x',q:'y'},'I am Ana')&&1");await g.wait_for_selector('#acYes');await shot(g,'permission');ok('the voice permission names the company','ElevenLabs' in await g.inner_text('#acSh') and not V.starts);await g.click('#acNo');await g.wait_for_timeout(300);ok('"Not now" sends nothing',not V.starts)
        await g.evaluate("window.__c=__bc({sit:'x',q:'y'},'I am Ana')&&1");await g.wait_for_timeout(500);ok('checks do not ask twice a day',await g.locator('#acSh').count()==0)
        await g.evaluate("void startCall('sam',{first:1,title:'First hello'})");await g.click('#acYes');await g.wait_for_timeout(1200);x=(await g.evaluate('window.__ss'))[-1];ok('the first hello works for a guest, with a ticket',x.get('conversationToken')=='TOK' and 'agentId' not in x and V.starts==['hello'],(x,V.starts));await g.evaluate('__o.onDisconnect()');await g.evaluate('closeCall()')
        await g.evaluate("void startCall('sam',{title:'Daily Chat',say:'hi'})");await g.wait_for_timeout(500);ok('a guest is asked for an account before a call','free account' in await g.inner_text('#acSh') and V.starts==['hello']);await shot(g,'need-account')
        guest=next(iter(V.ppl));await g.click('#acGo');await login(g);ok('the guest data is deleted after sign in',guest not in V.ppl);U=next(u for u in V.ppl.values() if u['email']=='ana@example.com');ok('progress is in the account',U['rev']==1 and U['state']['onb']==1,U['rev'])
        # call with a limit
        U['call']=90;await g.evaluate("void startCall('sam',{title:'Daily Chat',say:'hi'})");await g.wait_for_timeout(900);x=(await g.evaluate('window.__ss'))[-1];ok('a call uses one ticket',x.get('conversationToken')=='TOK',x);await g.evaluate("(()=>{const m=__call();m.t0=Date.now()-60000})()")
        await g.evaluate('__o.onDisconnect()');await g.wait_for_timeout(200);await g.evaluate('closeCall()');U['call']=20;await g.evaluate("void startCall('sam',{title:'Daily Chat',say:'hi'})");await g.wait_for_timeout(500);ok('no minutes left: a kind answer','tomorrow' in await g.inner_text('#acSh'));await shot(g,'no-minutes');await g.click('#acGo')
        await g.evaluate("location.hash='#progress'");await g.evaluate("ACC.left={call:300,month_left:2400}");await g.evaluate("document.getElementById('acCard').scrollIntoView({block:'center'})");await shot(g,'me-card');ok('Me shows the account','ana@example.com' in await g.inner_text('#acCard') and await g.is_hidden('#backupCard'))
        # a second phone
        await g.evaluate("(()=>{const S="+ST+"})()")
        h=await phone(start=False);await h.wait_for_selector('#acHave');await shot(h,'first-screen');await h.click('#acHave');await login(h,'ana@example.com');ok('the second phone gets the progress without choosing a level again',await h.is_hidden('#onb') and (await h.evaluate(ST+'.cu'))=='a1-01',await h.evaluate(ST))
        ev="(x)=>{const S=JSON.parse(localStorage.ec_state);return S}"
        add=lambda pg,w,xp:pg.evaluate("([w,xp])=>{const S=JSON.parse(localStorage.ec_state);S.phrases.push({id:w,p:w,m:w,box:1,due:'2027-01-01'});S.us['a1-01'].l=xp;S.sv=Date.now();localStorage.ec_state=JSON.stringify(S)}",[w,xp])
        await add(h,'from two',3);await h.reload();await h.wait_for_timeout(1200);await h.evaluate("window.dispatchEvent(new Event('x'))");await h.evaluate("ACC.test=1");await h.evaluate("acPushT()") if await h.evaluate("typeof acPushT==='function'") else None
        await add(g,'from one',2);await g.reload();await g.wait_for_timeout(1200);await g.evaluate("acPushT()");await h.reload();await h.wait_for_timeout(1500);st=await h.evaluate(ST);ph=[x['p'] for x in st['phrases']]
        ok('two phones are joined, nothing is lost','from one' in ph and 'from two' in ph and st['us']['a1-01']['l']==3 and len(ph)==len(set(ph)),(ph,st['us']));ok('the unit link is not broken',await h.evaluate("__u2().U2.id")=='a1-01' and await h.evaluate("(()=>{return JSON.stringify("+ST+".u2)===JSON.stringify("+ST+".us['a1-01'])})()"))
        # no internet, sign out, delete
        await g.evaluate("location.hash='#progress'");V.down=True;await g.click('#acOut');await g.click('#acGo');await g.wait_for_timeout(600);ok('no sign out while progress is not saved','could not save' in await g.inner_text('#acM') and await g.evaluate('!!localStorage.ec_state'));V.down=False;await g.click('#acGo');await g.wait_for_timeout(2200);ok('sign out leaves a clean phone',await g.is_visible('#onb') and not await g.evaluate('localStorage.lb_s||""') and U['rev']>1)
        # somebody else signs in on a phone that has other progress
        await h.evaluate("(()=>{const s=JSON.parse(localStorage.lb_s);localStorage.removeItem('lb_s')})()");await h.reload();await h.wait_for_timeout(1000);await h.evaluate("location.hash='#progress'");await h.click('#acIn1');await login(h,'bo@example.com');await h.wait_for_timeout(300);B=next(u for u in V.ppl.values() if u['email']=='bo@example.com');ok('another person does not get this progress',not (B['state'] or {}).get('phrases'),B['state'])
        await h.evaluate("location.hash='#progress'");await h.evaluate("document.querySelectorAll('#onb').forEach(x=>x.classList.add('hide'))");await h.click('#acDel');await shot(h,'delete');await h.click('#acGo');await h.wait_for_timeout(2500);ok('delete removes the account and the phone data',B['id'] not in V.ppl and not await h.evaluate('localStorage.lb_s||""'))
        ok('no page errors',not errs,errs[:3]);await b.close()
asyncio.run(run());print('accounts:','PASS' if all(res) else 'FAIL');raise SystemExit(0 if all(res) else 1)
