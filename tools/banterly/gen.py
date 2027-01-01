"""Lumbli course builder. Runs in GitHub Actions.
Reads tools/banterly/request.json and runs the steps it lists:
  check  - test both API keys (no secrets are printed)
  map    - plan the units of each level (Claude)
  units  - write + review each unit (Claude), save docs/english/course/units/<id>.json
  audio  - make the audio packs for units (ElevenLabs), save docs/english/course/audio/
Every run writes a log to tools/banterly/out/<run>.json (usage, cost, errors)."""
import json, os, re, sys, time, base64, concurrent.futures as cf, datetime
import requests
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
T = os.path.join(ROOT, 'tools', 'banterly')
COURSE = os.path.join(ROOT, 'docs', 'english', 'course')
APPAUDIO = os.path.join(ROOT, 'docs', 'english', 'audio')
UNITS = os.path.join(COURSE, 'units'); AUDIO = os.path.join(COURSE, 'audio')
OUT = os.path.join(T, 'out')
for d in (UNITS, AUDIO, OUT): os.makedirs(d, exist_ok=True)
REQ = json.load(open(os.path.join(T, 'request.json')))
RUN = REQ.get('run') or datetime.datetime.utcnow().strftime('%Y%m%d-%H%M')
MODEL = REQ.get('model', 'claude-opus-5-5')
PRICE = {'claude-opus-5-5': (4.0, 20.0), 'claude-opus-5-6': (4.0, 20.0), 'claude-sonnet-5-5': (2.0, 10.0), 'claude-haiku-5-5': (0.1, 0.5)}
LOG = {'run': RUN, 'request': REQ, 'started': time.time(), 'steps': {}, 'errors': [], 'usd': 0.0, 'el_chars': 0}

def save_log():
    LOG['updated'] = time.time()
    json.dump(LOG, open(os.path.join(OUT, RUN + '.json'), 'w'), indent=1)

def err(msg):
    print('ERROR', msg, flush=True); LOG['errors'].append(str(msg)[:2000]); save_log()

# ---------------- Claude ----------------
_client = None
def client():
    global _client
    if _client is None:
        import anthropic
        _client = anthropic.Anthropic(api_key=os.environ['ANTHROPIC_API_KEY'], max_retries=4, timeout=900)
    return _client

def cost(u, batch=False):
    pi, po = PRICE.get(MODEL, (4.0, 20.0))
    cr = getattr(u, 'cache_read_input_tokens', 0) or 0
    cw = getattr(u, 'cache_creation_input_tokens', 0) or 0
    usd = (u.input_tokens * pi + cw * pi * 1.25 + cr * pi * 0.05 + u.output_tokens * po) / 1e6
    return usd / 2 if batch else usd

def ask(system_blocks, user, max_tokens=32000, tag=''):
    with client().messages.stream(model=MODEL, max_tokens=max_tokens, system=system_blocks,
                                  messages=[{'role': 'user', 'content': user}]) as s:
        msg = s.get_final_message()
    text = ''.join(b.text for b in msg.content if getattr(b, 'type', '') == 'text')
    usd = cost(msg.usage); LOG['usd'] += usd
    print(f'  [{tag}] in={msg.usage.input_tokens} out={msg.usage.output_tokens} '
          f'cache_r={getattr(msg.usage,"cache_read_input_tokens",0)} usd={usd:.3f} stop={msg.stop_reason}', flush=True)
    if msg.stop_reason == 'max_tokens': raise RuntimeError(f'{tag}: answer was cut off (max_tokens)')
    return text

def parse_json(text):
    t = text.strip()
    m = re.search(r'```(?:json)?\s*([\s\S]*?)```', t)
    if m: t = m.group(1)
    i = min([x for x in (t.find('{'), t.find('[')) if x >= 0] or [0])
    return json.loads(t[i:])

EXAMPLE = open(os.path.join(T, 'example_unit.json')).read()

# ---------------- course plan ----------------
LEVELS = {
 'A1': dict(units=20, chapters=4, hours=90, desc='A1 beginner (absolute starters who know only a few words): verb be, have got, present simple, can/can\'t, there is/are, this/that, plurals, possessives, imperatives, wh- questions (what, where, when, who, how much), numbers, time, days, prices, polite requests (Can I have...? I\'d like...). Very short sentences (3-8 words), the 600 most common words, slow and clear dialogues, lots of repetition of each phrase. Topics: hello and introductions, family, numbers and time, food and ordering, shopping and prices, my home, my day, getting around and directions, weather and clothes, feeling ill, asking for help.'),
 'A2': dict(units=20, chapters=4, hours=100, desc='A2 elementary: everyday survival English. Present simple/continuous, past simple, going to, can/could, comparatives, basic modals, countable/uncountable. Short sentences (6-12 words), the 2,000 most common words. Topics: daily routine, shopping, food, transport, health basics, home, work basics, free time, travel basics, appointments.'),
 'B1': dict(units=40, chapters=8, hours=200, desc='B1 intermediate (learners who feel stuck): present perfect, past continuous, first/second conditional, used to, passive basics, reported speech basics, phrasal verbs, natural fixed phrases. Sentences 8-16 words. Topics: work, social life, travel problems, health, money, home and neighbours, technology, plans and opinions.'),
 'B2': dict(units=40, chapters=8, hours=200, desc='B2 upper-intermediate: all conditionals, passive, modals of deduction, wish/if only, relative clauses, linking words, discourse markers, idioms in context. Topics: career, negotiation, opinions and debate, media, relationships, culture, problem solving, presentations.'),
 'C1': dict(units=40, chapters=8, hours=200, desc='C1 advanced: nuance, hedging, emphasis, inversion, cleft sentences, collocations, register switching, persuasion, diplomacy, humour and irony. Topics: leadership, ethics, science and technology debates, storytelling, complex workplace situations, public speaking.'),
 'C2': dict(units=40, chapters=8, hours=200, desc='C2 mastery: native-like precision, idiomatic and figurative language, subtle tone, rhetoric, debate at speed, cultural references explained, very natural spoken style. Topics: abstract ideas, high-stakes negotiation, mediation, comedy and wordplay, literature and film talk, expert explanations.'),
}
ORDER = ['A1', 'A2', 'B1', 'B2', 'C1', 'C2']
MAP_F = os.path.join(COURSE, 'map.json')

def load_map():
    return json.load(open(MAP_F)) if os.path.exists(MAP_F) else {'levels': {}}

def step_map():
    M = load_map(); done = []
    for lv in REQ.get('levels') or ORDER:
        if lv in M['levels'] and not REQ.get('redo_map'): continue
        L = LEVELS[lv]; per = L['units'] // L['chapters']
        prev = [f"{x['id']} {x['t']}: {', '.join(x['phrases'])}" for pl in ORDER if pl in M['levels']
                for ch in M['levels'][pl]['chapters'] for x in ch['units']]
        sys_t = ('You are the head of curriculum for Lumbli, a speaking-first English app for adult learners '
                 '(their teacher and coach is a friendly cartoon called Lumbli). You plan CEFR-aligned courses '
                 'like Cambridge English, with one clear real-life speaking skill per lesson. Keep topics general and '
                 'useful for adults from any country: no real people, no brands, no politics or religion. Answer with JSON only.')
        keep = ('\nThe first unit of B1 already exists and must stay as unit b1-01: title "Work & Business", '
                '"Maya\'s first week on a new team", phrases: I wanted to follow up on..., Let me get back to you, '
                'Could we push it to...?, Sorry for the delay, Just to clarify, That works for me, Can you walk me through it?, '
                "I'm swamped, Let's touch base, I'll loop you in." if lv == 'B1' else '')
        user = (f'Plan level {lv} of the course. {L["desc"]}\nAbout {L["hours"]} study hours: '
                f'{L["chapters"]} chapters x {per} units = {L["units"]} units. Each unit is about 5 hours: 5 short lessons, '
                'a 2-part story, a listening set, speaking tasks, 3 voice calls with the coach, and a checkpoint.' + keep +
                '\nDo not repeat any of these units or key phrases from earlier levels:\n' + ('\n'.join(prev) or '(none)') +
                '\nReturn JSON: {"level":"' + lv + '","chapters":[{"n":1,"t":"chapter theme (1-3 words)","units":[{"id":"'
                + lv.lower() + '-01","t":"unit title (2-4 words)","d":"one-line story premise with a named main character",'
                '"goal":"I can ... (one sentence)","skills":["5 lesson skills, one per lesson"],"grammar":"main grammar point",'
                '"phrases":["exactly 10 key phrases or chunks taught in this unit, all different from every other unit"]}]}]}'
                f'. Number ids {lv.lower()}-01 to {lv.lower()}-{L["units"]:02d} in order. Make the chapters build from easier to harder.')
        print('map', lv, flush=True)
        try:
            j = parse_json(ask([{'type': 'text', 'text': sys_t}], user, 32000, 'map ' + lv))
            n = sum(len(c['units']) for c in j['chapters'])
            if n != L['units']: raise ValueError(f'{lv}: {n} units instead of {L["units"]}')
            M['levels'][lv] = j; json.dump(M, open(MAP_F, 'w'), indent=1); done.append(lv)
        except Exception as e:
            err(f'map {lv}: {e}')
    LOG['steps']['map'] = done; save_log()

# ---------------- units ----------------
QSEQ = ['gist', 'notice', 'notice', 'say', 'say', 'best', 'fix|build', 'rev', 'revl', 'roleread', 'play', 'mine']
RULES = """You write one unit of Lumbli, a speaking-first English course. The coach is Lumbli, a friendly cartoon coach who talks with the learner by voice.
Return ONE JSON object with exactly the same structure and field names as the EXAMPLE UNIT below, and nothing else.

Field rules:
- id, t (unit title), lv (CEFR level), c (a hex colour), img: keep "u3", d (one-line premise), goal ("I can ...").
- cast: letter -> first name, 4-6 adults with varied international names. Also add "castg": letter -> "f" or "m".
- P: exactly the 10 key phrases from the unit plan. Each: p (the phrase), m (meaning in very simple English), k (a lowercase JavaScript regular expression, without slashes, that finds the phrase in what a learner says, flexible about small changes).
- lessons: exactly 5. Each: t (2-3 words), day, skill, ph (indices of the 2 new phrases of this lesson; together the 5 lessons cover all 10 phrases), me (cast letter the learner plays when reading the scene), scene (4-6 lines [letter, text] of natural dialogue that uses the lesson's phrases), q, end ("You can now ...").
- q: exactly 12 questions in this order of types: gist, notice (about ph[0]), notice (about ph[1]), say, say, best, fix (use build instead in lesson 2), rev, revl, roleread, play, mine. Same fields per type as the example. In every question with options "o", give exactly 3 options and put the CORRECT answer FIRST (the app shuffles them). Wrong options must be clearly wrong but believable. "fix" shows a typical learner mistake in "bad". rev and revl review phrases from earlier lessons of this unit (lesson 1: review general useful English at this level). "say" and "build" texts are short sentences using the new phrases. "play" and "mine" have sit or q, ph and a model answer ex.
- story: exactly 2 passages that continue one story using the unit's phrases. Each: n (use 0), title, level, text, hard (3-5 harder words from the text), q (exactly 3 questions with 3 options, correct first), read (identical to text). Length: A2 80-120 words, B1 140-180, B2 170-220, C1 and C2 200-260.
- listen: exactly 3 items (voicemail, conversation, announcement or similar), each with lines [[letter,text],...] and exactly 3 questions.
- shadow: exactly 15 [sentence, ""] pairs, natural sentences with the phrases. qr: exactly 12 [prompt, [two good replies]].
- tasks: exactly 8 {q, ph, ex}. write: exactly 3 {q, ph, ex}.
- calls: exactly 3, k = "mission", "retell", "free", written like the example. The mission brief is a role-play for the coach with 5 moments, one at a time, and must end with the list of phrases the coach must never say first. need = 4 for mission, 0 for the others.
- check: exactly 10 checkpoint questions mixing best, fix, rev, revl and play, covering all 10 phrases.

Quality rules:
- Stay strictly at the unit's CEFR level: vocabulary, grammar and sentence length.
- Natural, modern spoken English (mostly North American). No real people, no brands, no politics, no religion, nothing about the learner's private life beyond simple everyday questions. Inclusive and respectful.
- Never repeat the same question or sentence twice in the unit. Make every lesson feel different.
- The story, scenes and calls are one connected story with the same cast through the week.
"""
def system_blocks():
    return [{'type': 'text', 'text': RULES},
            {'type': 'text', 'text': 'EXAMPLE UNIT (format reference only, B1):\n' + EXAMPLE,
             'cache_control': {'type': 'ephemeral'}}]

def plan_of(uid):
    M = load_map()
    for lv in ORDER:
        for ch in M['levels'].get(lv, {}).get('chapters', []):
            for x in ch['units']:
                if x['id'] == uid: return lv, ch, x
    raise KeyError(uid)

def unit_index(uid):
    M = load_map(); i = 0
    for lv in ORDER:
        for ch in M['levels'].get(lv, {}).get('chapters', []):
            for x in ch['units']:
                if x['id'] == uid: return i
                i += 1
    return 900

def write_index():
    ids = sorted(f[:-5] for f in os.listdir(UNITS) if f.endswith('.json') and f != 'index.json')
    json.dump(ids, open(os.path.join(UNITS, 'index.json'), 'w'))

def validate(u):
    e = []
    for k in ('id','t','lv','c','d','goal','cast','castg','P','lessons','story','listen','shadow','qr','tasks','write','calls','check'):
        if k not in u: e.append('missing ' + k)
    if e: return e
    P = u['P']
    if len(P) != 10: e.append(f'P has {len(P)}, need 10')
    for i, p in enumerate(P):
        try: re.compile(p['k'])
        except Exception as x: e.append(f'P[{i}].k bad regex: {x}')
        else:
            if not re.search('(' + p['k'] + r')\b', p.get('p', ''), re.I): e.append(f'P[{i}].k does not match its own phrase p')
    cast = u['cast']
    def uses(ex, ph):
        from near import uses as _u
        return any(_u(P, i, ex) for i in (ph or []) if 0 <= i < len(P))
    items = [(f'lesson {li+1} q{qi+1}', q) for li, L in enumerate(u.get('lessons', [])) for qi, q in enumerate(L.get('q', [])) if q.get('t') in ('play', 'mine')]
    items += [(f'tasks[{i}]', q) for i, q in enumerate(u.get('tasks', []))] + [(f'check[{i}]', q) for i, q in enumerate(u.get('check', [])) if q.get('t') == 'play']
    for w_, q in items:
        if q.get('ex') and q.get('ph') and not uses(q['ex'], q['ph']): e.append(f'{w_}: ex does not use any of its phrases ph (fix the ex or widen the phrase pattern k)')
    def opts(q, where):
        o = q.get('o')
        if not isinstance(o, list) or len(o) != 3 or len(set(o)) != 3: e.append(f'{where}: needs 3 different options')
    if len(u['lessons']) != 5: e.append('need 5 lessons')
    covered = set()
    for li, L in enumerate(u['lessons']):
        w = f'lesson {li+1}'
        if L.get('me') not in cast: e.append(f'{w}: me not in cast')
        for who, _ in L.get('scene', []):
            if who not in cast: e.append(f'{w}: scene speaker {who} not in cast')
        for i in L.get('ph', []):
            if not isinstance(i, int) or not 0 <= i < len(P): e.append(f'{w}: bad ph {i}')
            else: covered.add(i)
        qs = L.get('q', [])
        if len(qs) != 12: e.append(f'{w}: {len(qs)} questions, need 12')
        for qi, (q, want) in enumerate(zip(qs, QSEQ)):
            if q.get('t') not in want.split('|'): e.append(f'{w} q{qi+1}: type {q.get("t")}, need {want}')
            if 'o' in q or q.get('t') in ('gist','notice','best','fix','rev','revl'): opts(q, f'{w} q{qi+1}')
            if q.get('t') in ('say','build') and not q.get('text'): e.append(f'{w} q{qi+1}: missing text')
            if q.get('t') == 'revl' and not q.get('audio'): e.append(f'{w} q{qi+1}: missing audio')
            if q.get('t') in ('play','mine') and not q.get('ex'): e.append(f'{w} q{qi+1}: missing ex')
            if q.get('t') == 'notice' and not (isinstance(q.get('ph'), int) and 0 <= q['ph'] < len(P)): e.append(f'{w} q{qi+1}: notice needs ph')
    if len(covered) < 10: e.append(f'lessons only teach {len(covered)} of 10 phrases')
    if len(u['story']) != 2: e.append('need 2 story parts')
    for s in u['story']:
        if not 2 <= len(s.get('q', [])) <= 4: e.append('story part needs 3 questions')
        for q in s.get('q', []): opts(q, 'story q')
    if len(u['listen']) != 3: e.append('need 3 listen items')
    for x in u['listen']:
        for who, _ in x.get('lines', []):
            if who not in cast: e.append('listen speaker not in cast')
        for q in x.get('q', []): opts(q, 'listen q')
    for k, n in (('shadow', 15), ('qr', 12), ('tasks', 8), ('write', 3), ('calls', 3), ('check', 10)):
        if len(u[k]) != n: e.append(f'{k} has {len(u[k])}, need {n}')
    if [c.get('k') for c in u['calls']] != ['mission', 'retell', 'free']: e.append('calls must be mission, retell, free')
    for q in u['check']:
        if q.get('t') in ('best','fix','rev','revl'): opts(q, 'check')
    return e

REVIEW = """You are a strict senior editor for a CEFR English course. Check the unit below and return the corrected unit as ONE JSON object with the same structure (no comments, nothing else).
Check and fix: (1) every item is at the unit's CEFR level; (2) English is natural and error-free (except the deliberate mistake in "fix" questions); (3) in every question the FIRST option is the only correct one and the others are clearly wrong; (4) no question, sentence or option is repeated anywhere in the unit; (5) each lesson's questions really practise that lesson's phrases; (6) regex k fields match the phrase in normal learner sentences; (7) story, scenes, listening and calls tell one consistent story with the same cast; (8) the mission call brief has 5 moments and ends with the phrases the coach must not say first; (9) nothing about real people, brands, politics or religion; (10) wrong options are believable for the level (never nonsense or broken grammar, except in "fix" questions), so the learner must understand to choose; (11) no single sentence or example is reused more than twice in the whole unit - vary the situations; (12) every speaking example (ex) uses one of its own target phrases and matches its regex k; (13) use North American English (Canadian/US spelling and everyday expressions; avoid British-only words unless the unit teaches them as British); (14) vary the situations so lessons do not feel the same, and make reading questions check understanding, not just who/where/when.
Keep everything that is already good. Do not shorten the unit."""

def write_unit(uid):
    lv, ch, x = plan_of(uid)
    f = os.path.join(UNITS, uid + '.json')
    if os.path.exists(f) and not REQ.get('redo_units'): return 'exists'
    user = (f'UNIT PLAN\nLevel: {lv}. {LEVELS[lv]["desc"]}\nChapter {ch["n"]}: {ch["t"]}\nUnit id: {uid}\nTitle: {x["t"]}\n'
            f'Premise: {x["d"]}\nGoal: {x["goal"]}\nLesson skills: {"; ".join(x["skills"])}\nGrammar: {x["grammar"]}\n'
            f'Key phrases (P, in this order): {json.dumps(x["phrases"])}\nWrite the full unit now as JSON.')
    u = parse_json(ask(system_blocks(), user, 56000, uid + ' write'))
    for attempt in range(2):
        e = validate(u)
        if not e: break
        print('  fixing', e[:8], flush=True)
        u = parse_json(ask(system_blocks(), user + '\n\nYour previous answer had these problems:\n- ' + '\n- '.join(e[:40]) +
                           '\nPrevious answer:\n' + json.dumps(u) + '\nReturn the full corrected unit as JSON.', 56000, uid + ' fix'))
    r = parse_json(ask([{'type': 'text', 'text': REVIEW}], 'UNIT:\n' + json.dumps(u), 32000, uid + ' review'))
    if not validate(r): u = r
    else: print('  review result invalid, keeping writer version', validate(r)[:5], flush=True)
    e = validate(u)
    if e: raise ValueError(f'{uid} still invalid: {e[:10]}')
    u['id'] = uid; u['lv'] = lv; u['ch'] = {'n': ch['n'], 't': ch['t']}
    for k, st in enumerate(u['story']): st['n'] = 2000 + unit_index(uid) * 2 + k
    json.dump(u, open(f, 'w'), ensure_ascii=False, separators=(',', ':'))
    return 'ok'

FIX = """You are the senior editor of a CEFR English course. Testers found problems in the unit below.
Apply every listed fix that is correct (skip a fix only if it is wrong, and keep the rest of the unit unchanged).
Keep the same JSON structure, ids, story numbers (n), cast and phrase order. Change as little text as possible:
every changed sentence needs new audio. Return the full corrected unit as ONE JSON object, nothing else."""

def step_fix():
    src = REQ['fix_from']; data = json.load(open(os.path.join(OUT, src)))
    sev = {'high': 3, 'medium': 2, 'low': 1}; need = sev.get(REQ.get('fix_min_severity', 'medium'), 2)
    only = REQ.get('ids'); F = Mv = None; res = {}
    for uid, r in data['units'].items():
        if only and uid not in only: continue
        items = list(r.get('data', [])) + [x for x in r.get('play', {}).get('stuck', [])]
        items += [f"{x.get('where')}: {x.get('problem')} -> FIX: {x.get('fix')}" for x in (r.get('ai') or {}).get('issues', []) if sev.get(x.get('severity'), 1) >= need]
        if not items: continue
        f = os.path.join(UNITS, uid + '.json'); u0 = json.load(open(f))
        try:
            u = parse_json(ask([{'type': 'text', 'text': RULES}, {'type': 'text', 'text': FIX}],
                               'PROBLEMS:\n- ' + '\n- '.join(items) + '\n\nUNIT:\n' + json.dumps(u0, ensure_ascii=False), 32000, uid + ' fixfeedback'))
            for k in ('id', 'lv', 'ch'): u[k] = u0[k]
            for k, st in enumerate(u['story']): st['n'] = u0['story'][k]['n']
            e = validate(u)
            if e:
                u = parse_json(ask([{'type': 'text', 'text': RULES}], 'Fix these problems and return the full unit JSON:\n- ' + '\n- '.join(e[:40]) + '\nUNIT:\n' + json.dumps(u, ensure_ascii=False), 32000, uid + ' fixvalid'))
                for k in ('id', 'lv', 'ch'): u[k] = u0[k]
                for k, st in enumerate(u['story']): st['n'] = u0['story'][k]['n']
                if validate(u): raise ValueError(f'still invalid {validate(u)[:5]}')
            json.dump(u, open(f, 'w'), ensure_ascii=False, separators=(',', ':'))
            ch = {k for k, st in enumerate(u['story']) if st['text'] != u0['story'][k]['text']}
            if F is None: F, Mv = voices()
            n = audio_unit(uid, F, Mv, keep=True, story_changed=ch)
            res[uid] = f'fixed {len(items)} problems, {n} new clips'; checkpoint(f'fix {uid}')
        except Exception as x:
            res[uid] = 'error'; err(f'fix {uid}: {x}')
        print('fix', uid, res[uid], f'usd={LOG["usd"]:.2f}', flush=True); LOG['steps']['fix'] = res; save_log()

import threading, subprocess
_glock = threading.Lock()
T0 = time.time()
def checkpoint(msg):
    if not REQ.get('checkpoint'): return
    with _glock:
        save_log()
        sh = lambda c: subprocess.run(c, shell=True, cwd=ROOT, capture_output=True, text=True)
        sh('git add docs/english/course docs/english/audio tools/banterly/out tools/banterly/remix')
        r = sh(f'git commit -q -m "banterly: {msg}"')
        if 'nothing to commit' in (r.stdout + r.stderr): return
        for _ in range(5):
            if sh('git pull --rebase --autostash -q origin main').returncode == 0 and sh('git push -q origin HEAD:main').returncode == 0: return
            time.sleep(5)
        print('  checkpoint push failed', flush=True)

_VOX = None
def unit_and_audio(i):
    global _VOX
    if (time.time() - T0) / 60 > float(REQ.get('max_minutes', 300)): return 'skipped (time)'
    r = write_unit(i)
    if REQ.get('audio_after') and r in ('ok', 'exists') and not os.path.exists(os.path.join(AUDIO, i + 'a.json')):
        with _glock:
            if _VOX is None: _VOX = voices()
        r += f' audio {audio_unit(i, *_VOX)}'
    if r != 'exists': write_index(); checkpoint(f'unit {i}')
    return r

def step_units():
    ids = REQ.get('ids') or []
    if REQ.get('all_levels'):
        M = load_map(); ids = [x['id'] for lv in REQ['all_levels'] for ch in M['levels'][lv]['chapters'] for x in ch['units'] if x['id'] != 'b1-01']
    res = {}
    with cf.ThreadPoolExecutor(int(REQ.get('parallel', 4))) as ex:
        futs = {ex.submit(unit_and_audio, i): i for i in ids}
        for fu in cf.as_completed(futs):
            i = futs[fu]
            try: res[i] = fu.result()
            except Exception as e: res[i] = 'error'; err(f'unit {i}: {e}')
            print('unit', i, res[i], f'total usd={LOG["usd"]:.2f}', flush=True); LOG['steps']['units'] = res; save_log()
    write_index()

# ---------------- audio (ElevenLabs) ----------------
EL = 'https://api.elevenlabs.io/v1'
def el_h(): return {'xi-api-key': os.environ['ELEVENLABS_API_KEY']}
EL_MODEL = REQ.get('tts_model', 'eleven_flash_v2_5')
FEMALE = ['Sarah', 'Laura', 'Alice', 'Matilda', 'Jessica', 'Lily', 'Charlotte', 'River']
MALE = ['Roger', 'Charlie', 'George', 'Callum', 'Liam', 'Will', 'Eric', 'Chris', 'Brian', 'Daniel', 'Bill']
def voices():
    r = requests.get(EL + '/voices', headers=el_h(), timeout=60); r.raise_for_status()
    by = {}
    for v in r.json().get('voices', []):
        nm = v['name'].split(' ')[0].split('-')[0].strip()
        by.setdefault(nm, v['voice_id'])
    f = [by[n] for n in FEMALE if n in by]; m = [by[n] for n in MALE if n in by]
    if not f or not m: raise RuntimeError('could not find premade voices: ' + ', '.join(sorted(by)[:30]))
    return f, m

def tts(text, vid):
    for a in range(5):
        r = requests.post(f'{EL}/text-to-speech/{vid}?output_format=mp3_22050_32', headers=el_h(),
                          json={'text': text, 'model_id': EL_MODEL}, timeout=120)
        if r.status_code == 200:
            LOG['el_chars'] += len(text); return base64.b64encode(r.content).decode()
        if r.status_code in (429, 500, 502, 503): time.sleep(3 * (a + 1)); continue
        raise RuntimeError(f'TTS {r.status_code}: {r.text[:300]}')
    raise RuntimeError('TTS kept failing')

def _old(path):
    try: return json.load(open(path))
    except Exception: return {}

_NLOCK = __import__('threading').Lock(); _NLAST = [0]
def next_story_n():
    # Never reuse a number: two stories with one number overwrite each other's recording (A1 did this to A2).
    with _NLOCK:
        used = [int(m.group(1)) for f in os.listdir(APPAUDIO) for m in [re.match(r'p(\d+)\.json$', f)] if m]
        for f in os.listdir(UNITS):
            if f.endswith('.json') and f != 'index.json':
                try: used += [x['n'] for x in json.load(open(os.path.join(UNITS, f))).get('story', []) if isinstance(x.get('n'), int)]
                except Exception: pass
        _NLAST[0] = max([2439, _NLAST[0]] + used) + 1
        return _NLAST[0]

def narrator(uid, pi, p, F, Mv):
    if 'v' not in p: return F[0] if pi == 0 else Mv[0]
    X = F if p['v'] == 'f' else Mv; return X[(unit_index(uid) * 2 + pi) % len(X)]

def audio_unit(uid, F, Mv, keep=True, story_changed=None):
    u = json.load(open(os.path.join(UNITS, uid + '.json')))
    OLD = {}
    if keep:
        for nm in ('a', 'b'): OLD.update(_old(os.path.join(AUDIO, uid + nm + '.json')))
    g = u.get('castg', {}); fi = mi = (unit_index(uid) * 5 if any('v' in p for p in u['story']) else 0); V = {}
    for k in u['cast']:
        if g.get(k, 'f') == 'm': V[k] = Mv[mi % len(Mv)]; mi += 1
        else: V[k] = F[fi % len(F)]; fi += 1
    V['N'] = F[-1]; V['Q'] = Mv[-1]
    jobs = []
    def add(D, t, who):
        if t and t not in D:
            if OLD.get(t): D[t] = OLD[t]
            else: D[t] = None; jobs.append((D, t, V.get(who, V['N'])))
    A, B = {}, {}
    for L in u['lessons']:
        for who, t in L['scene']: add(A, t, who)
        for q in L['q']:
            if q['t'] in ('say', 'build'): add(A, q.get('text'), 'N')
            if q['t'] == 'revl': add(A, q.get('audio'), 'Q')
            if q['t'] in ('play', 'mine'): add(A, q.get('ex'), 'N')
        w = (L.get('x') or {}).get('where'); tn = L.get('turn')
        if w: add(A, w['audio'], 'Q' if len(w['audio']) % 2 else 'N')
        if tn: add(A, tn['ex'], 'N')
    for x in u['listen']:
        for who, t in x['lines']: add(B, t, who)
    for i, (t, _) in enumerate(u['shadow']): add(B, t, 'N' if i % 2 == 0 else 'Q')
    for q, ans in u['qr']:
        add(B, q, 'Q')
        for a in ans: add(B, a, 'N')
    for x in u['tasks'] + u['write']: add(B, x.get('ex'), 'N')
    for q in u['check']:
        if q['t'] == 'revl': add(B, q.get('audio'), 'Q')
        if q['t'] == 'play': add(B, q.get('ex'), 'N')
    SP = {}
    changed = False
    for pi, p in enumerate(u['story']):
        if not isinstance(p.get('n'), int) or p['n'] < 2000: p['n'] = next_story_n(); changed = True
        n = p['n']; SP[n] = {}
        import hashlib
        h = hashlib.md5(p['text'].encode()).hexdigest()[:10]; changed = changed or p.get('h') != h; p['h'] = h; old = _old(os.path.join(APPAUDIO, f'p{n}.json')) if keep else {}
        if old and (old.get('_h') == h or (not old.get('_h') and story_changed is not None and pi not in story_changed)):
            SP[n] = dict(old); SP[n]['_h'] = h; continue
        SP[n]['_h'] = h
        ss = re.findall(r'[^.!?]+[.!?]+["”]?\s*', p['text']) or [p['text']]
        for i, t in enumerate(ss):
            SP[n][f'p{n}s{i}'] = None; jobs.append((SP[n], f'p{n}s{i}', narrator(uid, pi, p, F, Mv), t.strip()))
    if changed: json.dump(u, open(os.path.join(UNITS, uid + '.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
    def run(j):
        if len(j) == 4: D, key, vid, text = j
        else: D, key, vid = j; text = key
        D[key] = tts(text, vid)
    with cf.ThreadPoolExecutor(int(REQ.get('tts_parallel', 6))) as ex:
        list(ex.map(run, jobs))
    for name, D in ((uid + 'a', A), (uid + 'b', B)):
        json.dump(D, open(os.path.join(AUDIO, name + '.json'), 'w'), separators=(',', ':'))
    for n, D in SP.items():
        json.dump(D, open(os.path.join(APPAUDIO, f'p{n}.json'), 'w'), separators=(',', ':'))
    return len(jobs)

REMIX = os.path.join(T, 'remix')
def all_ids(): return [x['id'] for lv in ORDER for ch in load_map()['levels'].get(lv, {}).get('chapters', []) for x in ch['units']]
def step_remix():
    import remix; os.makedirs(REMIX, exist_ok=True)
    ALL = all_ids(); A = remix.assign(ALL); ids = REQ.get('ids') or ALL; res = {}; t0 = time.time()
    ids = [i for i in ids if REQ.get('redo') or not os.path.exists(os.path.join(REMIX, i + '.json'))]
    def save(uid, u): json.dump(u, open(os.path.join(REMIX, uid + '.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
    LOG['steps']['remix'] = remix.run_all(sys.modules[__name__], ids, A, save, float(REQ.get('max_usd', 5))); save_log()
def step_turn():
    import turn; turn.step_turn(sys.modules[__name__])
def step_turn_audio():
    import turn; turn.step_turn_audio(sys.modules[__name__])
def step_judge():
    import weird
    LOG['steps']['judge'] = weird.judge(sys.modules[__name__], REQ.get('ids') or all_ids(), float(REQ.get('max_usd', 5))); save_log()
def step_rewrite():
    import weird
    j = json.load(open(os.path.join(OUT, REQ['judge'] + '.json')))['steps']['judge']; ids = REQ.get('ids') or list(j)
    marks = {u: {k: x['why'] for k, x in j[u].items() if x['v'] == 'fix'} for u in ids if u in j}; marks = {u: m for u, m in marks.items() if m}
    LOG['steps']['rewrite'] = weird.rewrite(sys.modules[__name__], marks, float(REQ.get('max_usd', 5))); save_log()
def step_american():
    import weird
    LOG['steps']['american'] = weird.american(sys.modules[__name__], float(REQ.get('max_usd', 5))); save_log()
def step_reopen():
    import remix
    LOG['steps']['reopen'] = remix.reopen(sys.modules[__name__], REMIX); save_log()
def step_blind():
    import remix
    LOG['steps']['blind'] = remix.blind(sys.modules[__name__], REMIX, float(REQ.get('max_usd', 5))); save_log()
    n = 0  # the same answer choices go into the units the app uses; choices are never spoken, so no new recordings
    for f in sorted(os.listdir(REMIX)):
        if not f.endswith('.json'): continue
        a = json.load(open(os.path.join(REMIX, f))); g = os.path.join(UNITS, f); b = json.load(open(g))
        if a['story'][0]['text'] != b['story'][0]['text']: continue
        for path, _, _ in remix.questions(a):
            x, y = remix.at(a, path), remix.at(b, path)
            if x != y: y[:] = x; n += 1
        json.dump(b, open(g, 'w'), ensure_ascii=False, separators=(',', ':'))
    LOG['steps']['blind_to_app'] = n; save_log()
def step_remix_apply():
    """Moves checked text into the app together with its recordings, unit by unit."""
    F, Mv = voices(); ids = REQ.get('ids') or sorted(f[:-5] for f in os.listdir(REMIX) if f.endswith('.json')); res = {}; M = load_map(); t0 = time.time()
    for uid in ids:
        if (time.time() - t0) / 60 > float(REQ.get('max_minutes', 280)): res[uid] = 'stopped: time'; continue
        src = os.path.join(REMIX, uid + '.json'); f = os.path.join(UNITS, uid + '.json'); old = open(f).read()
        if json.load(open(src))['story'][0]['text'] == json.loads(old)['story'][0]['text'] and not REQ.get('redo'): res[uid] = 'done before'; continue
        try:
            import remix; nu = json.load(open(src))
            for st in nu['story']: st['kind'] = remix.label(st.get('form', '')) or st.get('kind', ''); st.pop('h', None)
            json.dump(nu, open(f, 'w'), ensure_ascii=False, separators=(',', ':')); res[uid] = f'{audio_unit(uid, F, Mv, keep=True, story_changed={0, 1})} clips'
            for ch in M['levels'][uid[:2].upper()]['chapters']:
                for x in ch['units']:
                    if x['id'] == uid: x['d'] = json.load(open(f))['d']
        except Exception as e: open(f, 'w').write(old); res[uid] = 'error'; err(f'apply {uid}: {e}')
        print('apply', uid, res[uid], 'chars', LOG['el_chars'], flush=True); LOG['steps']['remix_apply'] = res; save_log()
        if len(res) % 25 == 0: json.dump(M, open(MAP_F, 'w'), indent=1); checkpoint(f'{len(res)} rewritten units recorded')
    json.dump(M, open(MAP_F, 'w'), indent=1)

def step_audio():
    F, Mv = voices()
    ids = REQ.get('audio_ids') or REQ.get('ids') or []
    if REQ.get('all_levels'):
        ids = sorted(f[:-5] for f in os.listdir(UNITS) if f.endswith('.json') and f != 'index.json')
    ids = [i for i in ids if i != 'index']
    res = {}
    for i in ids:
        if os.path.exists(os.path.join(AUDIO, i + 'a.json')) and not REQ.get('redo_audio') and not REQ.get('missing'): res[i] = 'exists'; continue
        try: res[i] = audio_unit(i, F, Mv, keep=not REQ.get('redo_audio'))
        except Exception as e: res[i] = 'error'; err(f'audio {i}: {e}')
        print('audio', i, res[i], 'chars so far', LOG['el_chars'], flush=True); LOG['steps']['audio'] = res; save_log()

# ---------------- check ----------------
def step_check():
    c = {}
    try:
        t = ask([{'type': 'text', 'text': 'Reply with the single word OK.'}], 'Test', 20, 'check')
        c['claude'] = 'ok: ' + t.strip()[:20]
    except Exception as e: c['claude'] = 'FAILED: ' + str(e)[:300]
    try:
        r = requests.get(EL + '/user/subscription', headers=el_h(), timeout=60)
        if r.ok:
            j = r.json(); c['elevenlabs'] = {'tier': j.get('tier'), 'used': j.get('character_count'), 'limit': j.get('character_limit'), 'status': j.get('status')}
        else: c['elevenlabs'] = f'FAILED: {r.status_code} {r.text[:200]}'
        r = requests.get(EL + '/models', headers=el_h(), timeout=60)
        if r.ok: c['el_models'] = [(m['model_id'], m.get('model_rates', {}).get('character_cost_multiplier')) for m in r.json()]
    except Exception as e: c['elevenlabs'] = 'FAILED: ' + str(e)[:300]
    LOG['steps']['check'] = c; save_log(); print(json.dumps(c, indent=1), flush=True)

# ---------------- phrase cards (Review) ----------------
def core_p(p): return re.sub(r'[?!.]+$', '', re.sub(r'\.\.\.|\u2026', '', p)).strip()
def unit_phrases(u):
    """The exact texts the Review cards play for this unit: each phrase, and its example line from the lesson scene."""
    out = []
    if not isinstance(u, dict) or not isinstance(u.get('P'), list): return out
    for L in u.get('lessons', []):
        for i in L.get('ph', []):
            try: P = u['P'][i]
            except Exception: continue
            if not isinstance(P, dict): continue
            c = core_p(P.get('p', ''))
            if c: out.append(c)
            k = str(P.get('k') or '').replace('\u2019', "'").replace('\u2018', "'")
            ex = ''
            for pat in (r'\b(' + k + r')\b', '(' + k + r')\b'):
                try:
                    rx = re.compile(pat, re.I)
                    ex = next((t for _, t in L.get('scene', []) if rx.search(t.replace('\u2019', "'"))), '')
                except re.error: ex = ''
                if ex: break
            if ex: out.append(ex)
    seen = set(); return [t for t in out if not (t in seen or seen.add(t))]
def step_phrases():
    """Records every Review card phrase + example in one clear voice: docs/english/audio/ph-<unit>.json"""
    F, Mv = voices(); vid = F[0]
    have = set()
    try: have = set(json.load(open(os.path.join(APPAUDIO, 'index.json'))).keys())
    except Exception: pass
    def norm(t): return re.sub(r'[.!?\u2026]+$', '', ' '.join(t.lower().replace('\u2019', "'").split()))
    ids = sorted(f[:-5] for f in os.listdir(UNITS) if f.endswith('.json'))
    if REQ.get('ids'): ids = [i for i in ids if i in REQ['ids']]
    res = {}
    for uid in ids:
        try:
            u = json.load(open(os.path.join(UNITS, uid + '.json')))
            path = os.path.join(APPAUDIO, 'ph-' + uid + '.json'); D = _old(path)
            todo = [t for t in unit_phrases(u) if t not in D and norm(t) not in have]
            with cf.ThreadPoolExecutor(int(REQ.get('tts_parallel', 6))) as ex:
                for t, b in zip(todo, ex.map(lambda t: tts(t, vid), todo)): D[t] = b
            if D: json.dump(D, open(path, 'w'), separators=(',', ':'))
            res[uid] = len(todo)
        except Exception as e: res[uid] = 'error'; err(f'phrases {uid}: {e}')
        print('phrases', uid, res[uid], 'chars so far', LOG['el_chars'], flush=True); LOG['steps']['phrases'] = res; save_log()

if __name__ == '__main__':
    for st in REQ.get('steps', []):
        print('==== step', st, flush=True)
        try: {'check': step_check, 'map': step_map, 'units': step_units, 'audio': step_audio, 'index': write_index, 'fix': step_fix, 'phrases': step_phrases, 'remix': step_remix, 'reopen': step_reopen, 'judge': step_judge, 'rewrite': step_rewrite, 'american': step_american, 'blind': step_blind, 'remix_apply': step_remix_apply, 'turn': step_turn, 'turn_audio': step_turn_audio}[st]()
        except Exception as e: err(f'step {st}: {e}')
    LOG['finished'] = time.time(); LOG['usd'] = round(LOG['usd'], 3); save_log()
    print('DONE usd', LOG['usd'], 'el_chars', LOG['el_chars'], flush=True)
