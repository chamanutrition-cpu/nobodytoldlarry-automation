"""Banterly learner tester. Runs in GitHub Actions (or locally without the AI part).
For every written unit:
  1. data check   - phrase patterns, answer options, repeated questions, audio files present (no AI)
  2. play-through - a fake learner opens the unit in a phone-size browser and does all 5 lessons, the story,
                    practice sets and the checkpoint; records stuck steps, page errors and missing audio
  3. AI learners  - Claude reads the unit as three learners (weak A2, typical B1, strong C1) and flags
                    confusing questions, two right answers, wrong answers, unnatural English, wrong level
Reads tools/banterly/test-request.json. Writes tools/banterly/out/learner-test-<run>.md and .json"""
import json, os, re, sys, time, asyncio, subprocess, collections, concurrent.futures as cf, datetime
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
T = os.path.join(ROOT, 'tools', 'banterly'); OUT = os.path.join(T, 'out')
APP = os.path.join(ROOT, 'docs', 'english'); CD = os.path.join(APP, 'course')
REQ = json.load(open(os.path.join(T, 'test-request.json')))
RUN = REQ.get('run') or datetime.datetime.utcnow().strftime('%Y%m%d-%H%M')
MODEL = REQ.get('model', 'claude-sonnet-5-5')
PRICE = {'claude-opus-5-5': (4.0, 20.0), 'claude-sonnet-5-5': (2.0, 10.0), 'claude-haiku-5-5': (0.1, 0.5)}
IDS = [i for i in json.load(open(os.path.join(CD, 'units', 'index.json'))) if os.path.exists(os.path.join(CD, 'units', i + '.json'))]
if REQ.get('units'): IDS = [i for i in IDS if i in REQ['units']]
R = {i: {'data': [], 'play': {}, 'ai': None} for i in IDS}
LOG = {'run': RUN, 'usd': 0.0, 'errors': []}

# ---------------- 1. data check ----------------
def audio_texts(u):
    A, B = [], []
    for L in u['lessons']:
        A += [t for _, t in L['scene']]
        for q in L['q']:
            if q['t'] in ('say', 'build'): A.append(q.get('text'))
            if q['t'] == 'revl': A.append(q.get('audio'))
            if q['t'] in ('play', 'mine'): A.append(q.get('ex'))
    for x in u['listen']: B += [t for _, t in x['lines']]
    B += [t for t, _ in u['shadow']]
    for q, ans in u['qr']: B += [q] + list(ans)
    B += [x.get('ex') for x in u['tasks'] + u['write']]
    for q in u['check']:
        if q['t'] == 'revl': B.append(q.get('audio'))
        if q['t'] == 'play': B.append(q.get('ex'))
    return [t for t in A if t], [t for t in B if t]

def data_check(uid):
    P = R[uid]['data']; u = json.load(open(os.path.join(CD, 'units', uid + '.json')))
    for i, p in enumerate(u['P']):
        try:
            if not re.search('(' + p['k'] + r')\b', p['p'], re.I): P.append(f"phrase {i+1} pattern does not match its own phrase: {p['p']}")
        except re.error as e: P.append(f'phrase {i+1} bad pattern: {e}')
    items = [(f'lesson {li+1} q{qi+1}', q) for li, L in enumerate(u['lessons']) for qi, q in enumerate(L['q']) if q['t'] in ('play', 'mine')]
    items += [(f'task {i+1}', q) for i, q in enumerate(u['tasks'])] + [(f'check {i+1}', q) for i, q in enumerate(u['check']) if q['t'] == 'play']
    for w_, q in items:
        ph = [i for i in q.get('ph') or [] if 0 <= i < len(u['P'])]
        if q.get('ex') and ph and not any(__import__('near').uses(u['P'], i, q['ex']) for i in ph):
            P.append(f'{w_}: the example answer does not use its target phrase ("{u["P"][ph[0]]["p"]}") — learners saying it would fail')
    stems = collections.Counter()
    for li, L in enumerate(u['lessons']):
        for qi, q in enumerate(L['q']):
            o = q.get('o')
            if o is not None:
                if len(o) != 3 or len(set(x.strip().lower() for x in o)) != len(o) or not all(str(x).strip() for x in o):
                    P.append(f'lesson {li+1} q{qi+1} ({q["t"]}): options must be 3 different, non-empty answers')
            if q.get('q'): stems[q['q'].strip().lower()] += 1
    for s, n in stems.items():
        if n >= 3: P.append(f'question repeated {n} times in the unit: "{s[:70]}"')
    try:
        a = json.load(open(os.path.join(CD, 'audio', uid + 'a.json'))); b = json.load(open(os.path.join(CD, 'audio', uid + 'b.json')))
        A, B = audio_texts(u)
        miss = [t for t in A if not a.get(t)] + [t for t in B if not b.get(t)]
        if miss: P.append(f'{len(miss)} audio clips missing, e.g. "{miss[0][:60]}"')
    except FileNotFoundError: P.append('audio packs not made yet')
    for pi, st in enumerate(u['story']):
        f = os.path.join(APP, 'audio', f"p{st.get('n')}.json")
        if not os.path.exists(f): P.append(f'story {pi+1} audio pack p{st.get("n")} missing'); continue
        if json.load(open(f)).get('_h') != __import__('hashlib').md5(st['text'].encode()).hexdigest()[:10]: P.append(f'story {pi+1}: the recording belongs to another text')

# ---------------- 2. play-through ----------------
STEP = open(os.path.join(T, 'step.js')).read(); SR = open(os.path.join(T, 'fake_sr.js')).read(); MOCK = open(os.path.join(T, 'mock_el.js')).read()
OPEN = """async id=>{const W=ms=>new Promise(r=>setTimeout(r,ms));for(let k=0;k<40;k++){const c=document.querySelector(`[data-clv='${id.slice(0,2).toUpperCase()}']`);if(c)c.click();document.querySelectorAll('#courseCard details').forEach(d=>d.open=true);const b=document.querySelector(`[data-cu='${id}']`);if(b){b.click();return}await W(200)}}"""
async def worker(br, ids):
    from playwright.async_api import TimeoutError as TE
    ctx = await br.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True, service_workers='block')
    await ctx.add_init_script(SR)
    pg = await ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    await pg.route('**/elevenlabs-client.js', lambda r: r.fulfill(body=MOCK, content_type='application/javascript'))
    await pg.route('**fonts.g**', lambda r: r.abort()); await pg.route('**cloudfront.net/**', lambda r: r.abort())
    await pg.goto('http://localhost:8765/english/'); await pg.evaluate('localStorage.clear()'); await pg.reload(); await pg.wait_for_timeout(900)
    await pg.click('#onbBtn'); await pg.click('.lvopt >> nth=2')
    for _ in range(3): await pg.click('#onbBtn'); await pg.click('.lvopt >> nth=1')
    await pg.click('#onbBtn'); await pg.click('.lvopt >> nth=1')
    await pg.click('#onbBtn'); await pg.wait_for_timeout(2500)
    pg.set_default_timeout(15000)
    for uid in ids:
        res = R[uid]['play'] = {'steps': {}, 'stuck': [], 'errors': [], 'missing_audio': []}
        errs.clear(); t0 = time.time()
        try:
            await pg.evaluate("location.hash='#home'"); await pg.wait_for_timeout(400)
            await pg.evaluate("document.querySelectorAll('#courseCard details').forEach(d=>d.open=true)")
            await pg.evaluate(OPEN, uid); await pg.wait_for_timeout(1500)
            cur = await pg.evaluate('__u2().U2.id')
            if cur != uid: res['stuck'].append(f'could not open unit (got {cur})'); continue
            await pg.evaluate('window.__miss=[]')
            plan = [(f'lesson {i+1}', f'u2Lesson({i})') for i in range(5)] + [('story', 'u2Story()')] + \
                   [(f'{k} {n+1}', f"u2Start('{k}')") for k, c in (('tasks', 2), ('write', 1), ('listen', 1), ('review', 1)) for n in range(c)] + \
                   [('checkpoint', 'u2Checkpoint()')]
            for name, js in plan:
                await pg.evaluate(js); await pg.wait_for_timeout(500)
                if not await pg.evaluate('!!(__ls()&&!__ls().fin)'):
                    res['stuck'].append(f'{name}: did not open'); continue
                seen = await asyncio.wait_for(pg.evaluate(STEP), 240)
                res['steps'][name] = len(seen)
                bad = [s for s in seen if isinstance(s, str) and (s.startswith('STUCK') or s.startswith('UNKNOWN'))]
                if bad:
                    info = await pg.evaluate("(()=>{const L=__ls();const q=L&&L.q[L.i];return q?{t:q.t,ex:q.ex||q.text||'',ph:q.ph,heard:(document.getElementById('u2Heard')||{}).textContent||'',fb:(document.getElementById('lFb')||{}).textContent||''}:null})()")
                    bad = [b_ + ' ' + json.dumps(info, ensure_ascii=False)[:400] for b_ in bad]
                if bad or not await pg.evaluate('!!(__ls()&&__ls().fin)'):
                    res['stuck'].append(f'{name}: ' + ' | '.join(str(x) for x in (bad or seen[-3:])))
                    await pg.evaluate("document.getElementById('lX')&&document.getElementById('lX').click()")
                else:
                    await pg.click('#lBtn')
                await pg.wait_for_timeout(300)
            st = await pg.evaluate(f"JSON.parse(localStorage.ec_state).us['{uid}']")
            res['passed'] = bool(st and st.get('passed')); res['check'] = st and st.get('check')
            res['missing_audio'] = sorted(set(await pg.evaluate('window.__miss||[]')))[:20]
        except Exception as e:
            res['stuck'].append(f'crash: {str(e)[:200]}')
            try: await pg.evaluate("document.getElementById('lX')&&document.getElementById('lX').click()")
            except Exception: pass
        res['errors'] = list(dict.fromkeys(errs))[:10]; res['sec'] = round(time.time() - t0)
        print(f"play {uid}: steps={sum(res['steps'].values())} stuck={len(res['stuck'])} err={len(res['errors'])} miss={len(res['missing_audio'])} {res['sec']}s", flush=True)
    await ctx.close()

async def play_all():
    from playwright.async_api import async_playwright
    srv = subprocess.Popen([sys.executable, '-m', 'http.server', '8765'], cwd=os.path.join(ROOT, 'docs'), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    await asyncio.sleep(1.5)
    try:
        async with async_playwright() as p:
            br = await p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
            n = max(1, REQ.get('browsers', 3)); parts = [IDS[k::n] for k in range(n)]
            await asyncio.gather(*[worker(br, ids) for ids in parts if ids])
            await br.close()
    finally: srv.terminate()

# ---------------- 3. AI learners ----------------
SYS = """You test lessons for BANTERLY, an English speaking app for adults. You read one unit's JSON as three learners:
(1) a weak A2 learner, (2) a typical B1 learner, (3) a strong C1 learner. A lesson question has t (type), q (question),
o (3 options; the FIRST is always the correct one; the app shuffles them), text/ex (sentence to say), scene (dialogue).
Find only REAL problems a learner would hit:
- wrong: the first option is not correct, or another option is also correct, or the answer is not in the scene
- confusing: unclear question, trick wording, needs knowledge not taught, two options mean the same thing
- english: unnatural or incorrect English in any line, phrase or model answer
- level: clearly too hard or too easy for the unit's level
- repeat: the same question or sentence used so often it gets boring
- unsafe: personal data, risky, offensive or culture-specific content
Do not report style opinions. For each problem give the exact place (lesson N question M, story N, check item N...)
and a concrete replacement text. Return ONLY JSON:
{"score": 0-10, "summary": "one sentence", "issues": [{"where": "...", "type": "wrong|confusing|english|level|repeat|unsafe",
 "severity": "high|medium|low", "problem": "...", "fix": "exact new text"}]}"""

def ai_unit(uid):
    import anthropic
    cl = anthropic.Anthropic(api_key=os.environ['ANTHROPIC_API_KEY'], max_retries=4, timeout=900)
    u = open(os.path.join(CD, 'units', uid + '.json')).read()
    with cl.messages.stream(model=MODEL, max_tokens=16000, system=SYS, messages=[{'role': 'user', 'content': f'<unit id="{uid}">\n{u}\n</unit>'}]) as s:
        msg = s.get_final_message()
    pi, po = PRICE.get(MODEL, (2.0, 10.0)); LOG['usd'] += (msg.usage.input_tokens * pi + msg.usage.output_tokens * po) / 1e6
    t = ''.join(b.text for b in msg.content if getattr(b, 'type', '') == 'text')
    m = re.search(r'```(?:json)?\s*([\s\S]*?)```', t); t = m.group(1) if m else t
    R[uid]['ai'] = json.loads(t[t.find('{'):t.rfind('}') + 1])
    print(f"ai {uid}: score={R[uid]['ai'].get('score')} issues={len(R[uid]['ai'].get('issues', []))}", flush=True)

def ai_all():
    def one(uid):
        try: ai_unit(uid)
        except Exception as e: LOG['errors'].append(f'ai {uid}: {e!r}'[:300]); print('ERROR ai', uid, e, flush=True)
    with cf.ThreadPoolExecutor(REQ.get('parallel', 6)) as ex: list(ex.map(one, IDS))

# ---------------- 4. student journey reviews ----------------
PERSONAS = [
 ('A2', 'Adult in their 30s working in a warehouse. Understands simple English, freezes on the phone and in meetings. '
        'Has 10-15 minutes a day on the bus. Gets bored fast, has quit two apps before.'),
 ('B1', 'Professional in their late 20s who moved to Canada. Reads English well, but speaks slowly and translates in their head. '
        'Has a job interview in 6 weeks. Will practise 20-30 minutes most evenings.'),
 ('C1', 'University student, fluent on paper, wants to sound natural, funny and relaxed with friends and coworkers. '
        'Sceptical of apps, compares everything with Duolingo and Speak.'),
]
JSYS = """You role-play a real learner testing a new English app called BANTERLY for one month, then write HONEST feedback.
You are not polite to the developer. You are a paying customer deciding if it is worth your time and money.
Base every opinion on what you actually see in the screenshots and the lessons you are given; do not invent features.
Speak in first person, in simple, natural English at your level (an A2 learner writes simply)."""

def journey_one(lv, who, imgs):
    import anthropic
    cl = anthropic.Anthropic(api_key=os.environ['ANTHROPIC_API_KEY'], max_retries=4, timeout=900)
    ids = [i for i in IDS if i[:2].upper() == lv[:2]] or IDS
    units = ''.join(f'<unit id="{i}">\n' + open(os.path.join(CD, 'units', i + '.json')).read() + '\n</unit>\n' for i in ids[:2])
    stats = {i: R[i]['play'].get('steps') for i in ids[:2]}
    content = []
    for f in imgs:
        content += [{'type': 'text', 'text': 'Screenshot: ' + os.path.basename(f)[:-4]}, img_block(f)]
    content.append({'type': 'text', 'text': f"""You are: {who} Your level: {lv}.
The screenshots show the app from the first launch: onboarding, home path, a lesson, speaking step, lesson complete,
the Talk tab (live voice calls with Banty, the AI coach), Review and Me. Below are full units from your level
(each unit = 5 short lessons of 8 steps, about 5 minutes each, with an optional 4-step 'extra practice' and a 30-second speed round after each lesson; a story; practice sets; 3 Banty calls; a checkpoint). Other features: a 3-minute test to skip a unit and go straight to the Banty calls, quiet mode for speaking steps when you cannot talk out loud, stars and streaks, a 'Today's call' card, and Talk modes including Job Interview, Small Talk, Phone Call and Humour Lab.
Steps a test learner went through per part: {json.dumps(stats)}
{units}
Imagine using Banterly every day for a month as this person. Write your honest experience. Return ONLY JSON:
{{"persona": "short label", "level": "{lv}",
 "day1": "first impression, 2-4 sentences", "week1": "2-4 sentences", "month1": "2-4 sentences",
 "helped_most": ["..."], "annoyed_me": ["..."], "boring_parts": ["..."],
 "speaking_progress": "honest: did it actually help me speak more confidently, and why or why not",
 "scores": {{"helped_me_speak": 0-10, "fun": 0-10, "clear": 0-10, "would_continue_after_month": 0-10}},
 "would_pay": "yes/no/maybe + why, at about CA$18 a month or CA$95 a year",
 "would_quit_because": "the most likely reason I would stop",
 "compared_to": "how it compares with apps I know (Duolingo, Busuu, Speak...)",
 "one_change": "the one change that would make me stay"}}"""})
    with cl.messages.stream(model=REQ.get('journey_model', 'claude-opus-5-5'), max_tokens=12000, system=JSYS, messages=[{'role': 'user', 'content': content}]) as s:
        msg = s.get_final_message()
    pi, po = PRICE.get(REQ.get('journey_model', 'claude-opus-5-5'), (4.0, 20.0)); LOG['usd'] += (msg.usage.input_tokens * pi + msg.usage.output_tokens * po) / 1e6
    t = ''.join(b.text for b in msg.content if getattr(b, 'type', '') == 'text')
    m = re.search(r'```(?:json)?\s*([\s\S]*?)```', t); t = m.group(1) if m else t
    return json.loads(t[t.find('{'):t.rfind('}') + 1])

def img_block(p):
    import base64, io
    from PIL import Image
    im = Image.open(p).convert('RGB')
    if im.width > 400: im = im.resize((390, int(im.height * 390 / im.width)))
    if im.height > 1800: im = im.crop((0, 0, im.width, 1800))
    b = io.BytesIO(); im.save(b, 'JPEG', quality=80)
    return {'type': 'image', 'source': {'type': 'base64', 'media_type': 'image/jpeg', 'data': base64.b64encode(b.getvalue()).decode()}}

JOURNEYS = []
def whole_course():
    """One reader sees a short line about EVERY unit together, so sameness across the course cannot hide."""
    import anthropic, glob
    rows = []
    for f in sorted(glob.glob(os.path.join(CD, 'units', '*-*.json'))):
        u = json.load(open(f)); rows.append(f"{u['id']} | " + '; '.join(f"{L['t']} ({L['day']})" for L in u['lessons']) + ' | ' + ' || '.join(f"{x['title']}: {x['text'][:110]} ... {x['text'][-90:]}" for x in u['story']))
    m = anthropic.Anthropic(api_key=os.environ['ANTHROPIC_API_KEY'], timeout=900).messages.create(model=MODEL, max_tokens=6000, system='You check a whole English course for repetition. Be strict and concrete.', messages=[{'role': 'user', 'content': 'List what repeats across units: plots, places, people, endings, jokes, openings. For each: the unit ids and what to change. Then a score 0-10 for variety. Plain markdown, under 500 words.\n\n' + '\n'.join(rows)}])
    pi, po = PRICE.get(MODEL, (2.0, 10.0)); LOG['usd'] += (m.usage.input_tokens * pi + m.usage.output_tokens * po) / 1e6
    LOG['whole_course'] = ''.join(b.text for b in m.content if getattr(b, 'type', '') == 'text')

def journeys():
    import glob
    sd = os.path.join(OUT, 'shots', RUN)
    subprocess.run([sys.executable, os.path.join(T, 'shots.py'), sd], timeout=600)
    imgs = sorted(glob.glob(os.path.join(sd, '*.png')))
    for lv, who in PERSONAS:
        try: JOURNEYS.append(journey_one(lv, who, imgs)); print('journey', lv, 'done', flush=True)
        except Exception as e: LOG['errors'].append(f'journey {lv}: {e!r}'[:300]); print('ERROR journey', lv, e, flush=True)

# ---------------- report ----------------
def report():
    rows, high = [], []
    for uid in IDS:
        r = R[uid]; pl = r['play']; ai = r['ai'] or {}
        iss = ai.get('issues', []); h = [x for x in iss if x.get('severity') == 'high']
        ok = not r['data'] and not pl.get('stuck') and not pl.get('errors') and not pl.get('missing_audio') and not h
        rows.append(f"| {uid} | {'✅' if ok else '⚠️'} | {'yes' if pl.get('passed') else 'no'} | {len(pl.get('stuck', []))} | {len(pl.get('errors', []))} | {len(r['data'])} | {ai.get('score', '-')} | {len(h)}/{len(iss)} |")
        for x in r['data']: high.append(f'- **{uid}** data: {x}')
        for x in pl.get('stuck', []): high.append(f'- **{uid}** stuck: {x}')
        for x in pl.get('errors', []): high.append(f'- **{uid}** page error: {x}')
        if pl.get('missing_audio'): high.append(f"- **{uid}** {len(pl['missing_audio'])} sentences had no audio, e.g. \"{pl['missing_audio'][0][:60]}\"")
        for x in h: high.append(f"- **{uid}** {x.get('type')} — {x.get('where')}: {x.get('problem')} → fix: {x.get('fix')}")
    n_ok = sum(1 for r in rows if '✅' in r)
    L = [f'# Banterly learner test — {RUN}', '', f'**{n_ok} of {len(IDS)} units have no serious problems.** AI cost ${LOG["usd"]:.2f}.', '',
         '| Unit | OK | Checkpoint passed | Stuck | Page errors | Data problems | AI score | High/all AI issues |', '|---|---|---|---|---|---|---|---|'] + rows
    L += ['', '## Problems to fix', ''] + (high or ['None.'])
    if JOURNEYS:
        L += ['', '## What the fake students said', '', '_These are simulated learners (Claude role-playing), not real people. Use them to spot problems; only real testers can prove the app works._']
        for j in JOURNEYS:
            sc = j.get('scores', {})
            L += ['', f"### {j.get('persona')} ({j.get('level')})", '',
                  f"Helped me speak **{sc.get('helped_me_speak')}/10** · Fun **{sc.get('fun')}/10** · Clear **{sc.get('clear')}/10** · Would continue **{sc.get('would_continue_after_month')}/10**", '',
                  f"**Day 1:** {j.get('day1')}", '', f"**Week 1:** {j.get('week1')}", '', f"**Month 1:** {j.get('month1')}", '',
                  f"**Did it help me speak?** {j.get('speaking_progress')}", '',
                  '**Helped most:** ' + '; '.join(j.get('helped_most', [])), '', '**Annoyed me:** ' + '; '.join(j.get('annoyed_me', [])), '',
                  '**Boring:** ' + '; '.join(j.get('boring_parts', [])), '', f"**Would I pay?** {j.get('would_pay')}", '',
                  f"**I would quit because:** {j.get('would_quit_because')}", '', f"**Compared to other apps:** {j.get('compared_to')}", '',
                  f"**One change that would make me stay:** {j.get('one_change')}"]
    if LOG.get('whole_course'): L += ['', '## The whole course together: what repeats', '', LOG['whole_course']]
    if LOG['errors']: L += ['', '## Tester errors', ''] + [f'- {e}' for e in LOG['errors']]
    open(os.path.join(OUT, f'learner-test-{RUN}.md'), 'w').write('\n'.join(L))
    json.dump({'log': LOG, 'units': R, 'journeys': JOURNEYS}, open(os.path.join(OUT, f'learner-test-{RUN}.json'), 'w'), indent=1, ensure_ascii=False)
    print(f'REPORT {n_ok}/{len(IDS)} ok, usd={LOG["usd"]:.2f}', flush=True)

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); print('units', len(IDS), flush=True)
    for uid in IDS: data_check(uid)
    use_ai = REQ.get('ai', True) and os.environ.get('ANTHROPIC_API_KEY')
    with cf.ThreadPoolExecutor(1) as ex:
        fut = ex.submit(ai_all) if use_ai else None
        if REQ.get('play', True): asyncio.run(play_all())
        if fut: fut.result()
    if os.environ.get('ANTHROPIC_API_KEY') and REQ.get('journey', True): journeys()
    if os.environ.get('ANTHROPIC_API_KEY') and REQ.get('whole_course', True):
        try: whole_course()
        except Exception as e: LOG['errors'].append(f'whole course: {e!r}'[:300])
    report()
