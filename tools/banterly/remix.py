"""Rewrites the lessons, stories and listening of every unit so nothing repeats across the COURSE.
The old writer saw one unit at a time and was told to use one cast and one connected week, so 200 units came out alike.
Here code hands every unit its own people, places, story forms, tellers and endings (assign), Claude writes with them,
an editor patches the text, and check() refuses anything that falls back into the old pattern.
Text goes to tools/banterly/remix/<id>.json first. Nothing reaches the app until step remix_apply."""
import json, os, re, random, collections
WEEK = re.compile(r'\b(Mon|Tues|Wednes|Thurs|Fri|Satur|Sun)days?\b')
F = 'Abena Adaeze Agnes Aiko Alma Amina Anika Anouk Asha Astrid Ayla Beatriz Bianca Camila Carmen Chiara Chloe Clara Dalia Daria Delia Diana Edith Elif Elena Eleni Emma Esther Eva Farah Fatou Fiona Freya Gabriela Gita Giulia Greta Gwen Hana Hazel Helga Imani Ines Ingrid Irina Isla Ivy Jana Jasmine Jin Joanna Judith Kamala Karina Katya Keiko Kira Lan Laila Leila Lidia Lin Lola Lucia Luz Maeve Magda Mai Maren Margot Marisol Meera Mei Milena Mina Mira Nadine Naomi Nia Nina Noor Nora Odile Olga Olive Paloma Pearl Petra Pilar Rania Renata Rhea Rosa Ruth Sabine Salma Samira Saoirse Selin Shreya Signe Simone Sora Stella Suki Tala Tamar Tara Tess Thandi Tova Uma Vera Wanda Willa Xenia Yara Yasmin Yuna Zahra Zelda Zoe'.split()
M = 'Abdou Adam Aidan Ajay Alec Amir Anders Andre Anton Arjun Arlo Arturo Asher Baraka Bastian Benno Boris Bruno Callum Caspian Cesar Chidi Conor Cyrus Dae Damian Dante Darius Davi Dev Diego Dmitri Edgar Elias Emil Emeka Enzo Erik Esteban Ezra Fabio Farid Felix Finn Franco Gabor Gael Gideon Gil Goran Gus Hakim Hamid Hans Haruki Hassan Hector Henrik Hugo Ian Idris Igor Isaac Ivan Jae Jakob Jamal Jasper Javier Joao Jonas Jorge Julian Kai Karim Karl Kofi Kwame Lars Lev Liam Luca Lukas Malik Mateo Matti Milo Minh Mustafa Nabil Nico Nikhil Nils Oleg Olu Oscar Otis Pablo Pavel Pedro Quang Rafael Rahul Rami Raul Reza Ricardo Robin Rohan Ruben Sami Santiago Saul Sergio Silas Stefan Sven Tarek Tariq Teo Theo Thiago Tobias Tomas Umar Viktor Vikram Walter Wen Xavier Yannick Yusuf Zane Zubin'.split()
FORMS = [
 'a small mystery: something strange happens and the reader looks for the reason', 'a voice message one person leaves for another (I)', 'a true nature or science story using only very well-known, certain facts',
 'a funny story where a simple misunderstanding grows', 'a page from a travel diary (I)', 'a local news report about something unusual but harmless', 'a slightly scary night story with a safe explanation',
 'a letter to a future self (I)', 'a story told by an animal or an object (I)', 'a sports moment told second by second', 'a story told backwards: the end first, then how it happened',
 'an online review that turns into a story (I)', 'a science-fiction story in the near or far future', 'a folk tale or fable with a clear, non-religious lesson', 'an interview with someone who has an unusual job (questions and answers)',
 'a rescue in nature: weather, sea, snow or forest', 'a story about how a dish, tool or everyday object was made', 'a radio host telling listeners a story', 'a big decision with two good choices',
 'a race against the clock in one hour', 'a story about a secret or a surprise', 'a tour guide speaking to visitors', 'two neighbors who do not get along', 'a story across many years of one place (a house, a bridge, a tree)',
 'a game, puzzle or competition that goes wrong', 'a detective conversation: someone is not telling the whole truth', 'a kitchen disaster', 'a group chat turned into a story', 'someone learning a difficult skill and failing first', 'a lost thing that travels from person to person']
LABEL = ['Mystery', 'Voice message', 'True nature story', 'Funny story', 'Travel diary', 'Local news', 'Night story', 'Letter to myself', 'Told by an animal or a thing', 'Sports moment', 'Told backwards', 'Review', 'Science fiction', 'Folk tale', 'Interview', 'Rescue', 'How it was made', 'Radio story', 'Big decision', 'Race against time', 'Secret', 'Guided tour', 'Neighbors', 'Across the years', 'The game goes wrong', 'Who is lying?', 'Kitchen disaster', 'Group chat', 'Learning the hard way', 'The lost thing']
def label(form):
    for f, l in zip(FORMS, LABEL):
        if f.startswith(form): return l
    return ''
ENDS = ['an open question the reader must decide', 'a surprise that changes the meaning of the beginning', 'a small failure that nobody can fix', 'a joke', 'a quiet image, no lesson', 'someone changes their mind', 'the problem gets solved in a way nobody planned',
 'the last line is something a character says', 'a new problem starts', 'the main person was wrong', 'a choice with a real cost', 'a fact that explains everything', 'a goodbye', 'someone wins but it does not feel like winning', 'someone finally tells the truth']
PLACES = '''a bakery at three in the morning|a space station|a football stadium before a match|a night train|a mountain hut in snow|a radio studio|a fishing boat|an aquarium|a recording studio|a film set|a fire station|a farm at harvest time|a hair salon|a chess tournament|a museum after closing time|a desert campsite|a car repair garage|a flower market|a ski lift that has stopped|a bowling alley|a lighthouse|a theater backstage|a zoo kitchen|a hot-air balloon|a ferry in bad weather|a pottery class|a beehive farm|a city rooftop garden|a comedy club|an ice rink|an airport control tower|a chocolate factory|a second-hand bookstore|a wedding kitchen|a laundromat|a climbing wall|a marathon route|a jungle research camp|a toy repair shop|a cooking contest on TV|a cruise ship|a swimming race|a moving van|a dance rehearsal|an escape room|a road trip with no map|a language exchange night|a tattoo studio|a dentist's waiting room|a parking lot at midnight|a school science fair|a ghost tour|a horse stable|an art gallery opening|a snowstorm bus stop|a tailor's workshop|a video game studio|a food truck festival|a library basement|a river kayak trip|a drone race|a wind farm|a vet clinic|a karaoke bar|a street parade|a treehouse|a weather station|a photo booth|a perfume shop|a skate park|a tea house|a newspaper office|a harbor market|a volcano tour|a puppet theater|a cheese cave|a bicycle workshop|a hospital reception|an elevator that is stuck|a barber's chair|an online game chat|a birdwatching hut|a pizza kitchen on a busy night|a crowded beach|a clock tower|a city marathon water stand|a car wash|a costume shop|a subway platform|a garden with a strange plant|a music festival tent|a quiz show|a boxing gym|a cable car|an antique auction|a robot lab|a dog-walking park|a surf school|a farmers' fair|a coffee plantation|a night market|a sleep laboratory|a circus tent|a shipyard|a mirror maze|an underwater hotel|a ranger's office in a national park|a call with a friend in another time zone|a community theater audition|a lost-and-found office|a snow hotel|a train dining car|a balcony concert|a crossword club|a photo safari|a rainy campsite|an ambulance station|a barge on a canal|a kite festival|a wood workshop|a stadium lost-child desk|a soap-making class|a family video call|a job at a haunted house attraction|a planetarium|a mushroom walk in the forest|a repair cafe|an ice cream truck|a border-crossing bus|a model-train club|a gym locker room|a rooftop cinema|a gas station on an empty road'''.split('|')

def assign(uids):
    """Same input, same result: every unit gets its own set, and close units never share."""
    R = random.Random(2027); out = {}
    def stream(xs, gap):
        last = collections.deque(maxlen=gap)
        while True:
            ys = xs[:]; R.shuffle(ys)
            for y in [y for y in ys if y not in last] + [y for y in ys if y in last]:
                last.append(y); yield y
    f, m, fo, en, pl = stream(F, 60), stream(M, 60), stream(FORMS, 12), stream(ENDS, 6), stream(PLACES, 60)
    for uid in uids:
        cast, g = {}, {}
        for i, L in enumerate('ABCDEFGHIJKL'):
            s = 'f' if (i + i // 2) % 2 == 0 else 'm'; s = s if R.random() < .75 else ('m' if s == 'f' else 'f')
            cast[L] = next(f if s == 'f' else m); g[L] = s
        out[uid] = dict(cast=cast, castg=g, places=[next(pl) for _ in range(5)], forms=[next(fo), next(fo)], ends=[next(en), next(en)],
                        who=[[next(f), next(m)], [next(m), next(f)]], voice=[R.choice('fm'), R.choice('fm')])
    return out

LEN = {'A1': (45, 85), 'A2': (75, 125), 'B1': (125, 190), 'B2': (150, 230), 'C1': (180, 270), 'C2': (180, 270)}
RULES = """You rewrite one unit of Banterly, a speaking-first English course for adults. Learners complained that every unit feels the same.
Keep WHAT is taught (the 10 key phrases P, the two phrases of each lesson, the CEFR level). Replace the WORLD: people, places, events, jokes, questions.
Return ONE JSON object only: {"d","lessons","story","listen","retell"}.

- d: one line that makes someone want to open the unit. No character names.
- lessons: exactly 5, each in the PLACE given for it, each a completely separate little scene with its own two people (letters given). No lesson continues another one.
  Fields: t (2-4 words, specific to the scene), day (the place as a short label, max 24 characters, never a weekday), skill, ph (copy from the current unit), me (one of its letters),
  scene (4-6 lines [letter, text]; both phrases of the lesson must really be said, naturally; something small HAPPENS: a surprise, a joke, a problem, a disagreement), q (exactly 12), end ("You can now ...", about the skill), x.
- q: exactly 12 in this order of types: gist, notice (ph[0]), notice (ph[1]), say, say, best, fix (build in lesson 2), rev, revl, roleread, play, mine. Same fields per type as the current unit.
  Options "o": exactly 3 different ones, the CORRECT one FIRST, wrong ones believable (never silly, never obvious). gist asks why, what someone wants or feels, or what will happen, not only where or who.
  Write notice questions in different ways (When would you say it? Who would say it? Which reply fits? What does it NOT mean?), not always "means". rev and revl review earlier lessons of the unit in a new situation (in lesson 1: useful English for this level).
  play.sit: a role-play in a lively situation outside home and office. mine.q: a question about the learner's own opinion, memory or imagination, easy to answer, nothing private. Do not start questions with "Think of". Each ex must use the phrase in its ph.
- x: three small games about THIS scene: "next": {"q": a question asked after the learner has heard ONLY lines 1 and 2 (mention nothing from later lines), "o": [what really happens or is said in line 3 or 4 of the scene, wrong, wrong]},
  "lie": {"o": [one FALSE statement about the scene, a true one, a true one], "exp": short reason}, "where": {"audio": one or two sentences said by a new person in a new place, full of clues, never naming the place or job, "q": "Where is this person?" or "Who is speaking?" or "What just happened?", "o": [right, wrong, wrong]}.
- story: exactly 2 stories with NOTHING in common: different people, place, time, mood. Follow the FORM, NAMES and ENDING given for each. Fields: title (makes you curious), text, hard (3-5 words from the text), q (3 questions, 3 options, correct first, at least one about why or feelings).
  Use at least 4 of the 10 phrases in each story, where they fit. Open with speech, a question, an object, a fact, an action or a strange detail. Never open with a sound effect (Beep, Click, Tap...).
- listen: exactly 3 items with letters K and L (or only one of them), each a different kind: announcement, ad, podcast clip, voicemail, phone call, weather report, game commentary, tour, prank, instructions. Fields t, lines, q (exactly 3). New places again.
- retell: {"t": "Retell: <title of story 1>", "brief"}: instructions for the voice coach, written like the current unit's retell call: the facts of story 1 in order for the coach only, ask the learner to tell it, one short follow-up at a time, do not tell the story yourself, and the level advice.

Never: weekday names (use at most one in the whole answer), a story that starts with "On", a new job or a first week at work, office small talk, a problem that ends with everybody smiling, "happy" or "smiled" as an ending, waking up, coffee as decoration.
Natural North American spoken English and spelling, strictly at the unit's level (short sentences and very common words for A1 and A2, even in space). No real people, brands, politics, religion, alcohol, violence, stereotypes or private questions. Facts must be true."""
EDIT = """You are a strict senior editor of a CEFR English course. Read the rewritten unit. Return ONLY a JSON list of corrections: [{"path":"lessons.0.q.5.o.1","value":<new value>,"why":"short"}]. Return [] when it is good.
Correct: a first option that is not the only right answer (or, in x.lie, a first statement that is not the only false one); an option that is silly or obviously wrong; unnatural or incorrect English (except "fix.bad" and wrong options); words or grammar too hard for the level; an ex that does not use its phrase; a question the scene or story does not answer; a wrong fact; British spelling; the coach brief not matching story 1; anything dull or generic that a small change makes livelier.
Never change ph, me, letters, or the number of items."""

def merged(cur, new, A):
    u = json.loads(json.dumps(cur)); lv = u['lv']
    u['d'] = new['d']; u['cast'] = A['cast']; u['castg'] = A['castg']; u['listen'] = new['listen']; u['lessons'] = new['lessons']
    for L, o in zip(u['lessons'], cur['lessons']): L['ph'] = o['ph']
    st = []
    for i, s in enumerate(new['story']):
        s = dict(s); s['level'] = lv; s['read'] = s['text']; s['n'] = cur['story'][i]['n']; s['v'] = A['voice'][i]; s['form'] = A['forms'][i].split(':')[0].split(' (')[0]; s['kind'] = label(s['form']); st.append(s)
    u['story'] = st
    u['calls'][1].update(say=f"I'd like to tell you a story. It's called {new['story'][0]['title']}.", t=new['retell']['t'], brief=new['retell']['brief'])
    return u

def check(u, A, validate):
    e = validate(u)
    if e: return e
    txt = json.dumps([u['lessons'], u['story'], u['listen']])
    if len(WEEK.findall(txt)) > (12 if WEEK.search(json.dumps(u['P'])) or 'monday' in json.dumps(u['P']) or 'day' in u['t'].lower() or 'week' in u['t'].lower() else 2): e.append(f'{len(WEEK.findall(txt))} weekday names, use at most one')
    rx = [re.compile('(' + p['k'] + r')\b', re.I) for p in u['P']]; fix = lambda t: t.replace('\u2019', "'").replace('\u2018', "'")
    for i, L in enumerate(u['lessons']):
        for p in L['ph']:
            if not any(rx[p].search(fix(t)) for _, t in L['scene']): e.append(f'lesson {i+1}: nobody says the phrase "{u["P"][p]["p"]}" in the scene in a form that matches /{u["P"][p]["k"]}/')
        if not 4 <= len(L['scene']) <= 6: e.append(f'lesson {i+1}: scene needs 4-6 lines')
        if len(L.get('day', '')) > 26 or WEEK.search(L.get('day', '')): e.append(f'lesson {i+1}: day must be a short place label')
        x = L.get('x') or {}
        for k in ('next', 'lie', 'where'):
            o = (x.get(k) or {}).get('o')
            if not isinstance(o, list) or len(o) != 3 or len(set(o)) != 3: e.append(f'lesson {i+1}: x.{k} needs 3 different options')
        if not (x.get('where') or {}).get('audio') or not (x.get('next') or {}).get('q'): e.append(f'lesson {i+1}: x.where.audio or x.next.q missing')
    lo, hi = LEN[u['lv']]
    for i, s in enumerate(u['story']):
        n = len(s['text'].split()); used = sum(bool(r.search(fix(s['text']))) for r in rx)
        if not lo <= n <= hi * 1.1: e.append(f'story {i+1}: {n} words, need {lo}-{hi}')
        if used < 3: e.append(f'story {i+1}: only {used} of the unit phrases, use at least 4')
        if re.match(r'\W*On\b', s['text']): e.append(f'story {i+1}: must not start with "On"')
        if re.search(r'\b(smiled|smiling|happy)\b[^.!?]*[.!?"\u201d]*\s*$', s['text']): e.append(f'story {i+1}: ends with smiling or happy')
        if len(s.get('q', [])) != 3: e.append(f'story {i+1}: needs 3 questions')
    for x in u['listen']:
        if len(x.get('q', [])) != 3: e.append('every listen item needs 3 questions')
    return e

def patch(new, items):
    n = 0
    for it in items:
        try:
            ks = [int(k) if k.isdigit() else k for k in it['path'].replace('[', '.').replace(']', '').split('.')]
            if ks[-1] in ('ph', 'me', 't') and ks[0] == 'lessons' and len(ks) > 3 or ks[-1] == 'ph': continue
            o = new
            for k in ks[:-1]: o = o[k]
            if type(o[ks[-1]]) is not type(it['value']): continue
            o[ks[-1]] = it['value']; n += 1
        except Exception: pass
    return n

def prompt(uid, A, G):
    cur = json.load(open(os.path.join(G.UNITS, uid + '.json'))); keep = {k: cur[k] for k in ('id', 't', 'lv', 'goal', 'P', 'lessons')}; keep['retell call'] = cur['calls'][1]
    lo, hi = LEN[cur['lv']]
    L = '\n'.join(f'  Lesson {i+1}: place = {A["places"][i]}; people = {a} {A["cast"][a]} ({A["castg"][a]}), {b} {A["cast"][b]} ({A["castg"][b]}); phrases {cur["lessons"][i]["ph"]}' for i, (a, b) in enumerate(['AB', 'CD', 'EF', 'GH', 'IJ']))
    S = '\n'.join(f'  Story {i+1}: form = {A["forms"][i]}; names you may use = {", ".join(A["who"][i])}; ending = {A["ends"][i]}; read aloud by a {"woman" if A["voice"][i]=="f" else "man"} (match any "I")' for i in (0, 1))
    user = (f'LEVEL {cur["lv"]}: {G.LEVELS[cur["lv"]]["desc"].split("Topics:")[0]}\nStory length: {lo+8}-{hi-5} words each.\n\nUSE THESE:\n{L}\n  Listening people: K {A["cast"]["K"]} ({A["castg"]["K"]}), L {A["cast"]["L"]} ({A["castg"]["L"]})\n{S}\n\n'
            f'CURRENT UNIT (for the format, the phrases and the level; do not reuse its people, places, plots or sentences):\n{json.dumps(keep, ensure_ascii=False)}')
    sysb = [{'type': 'text', 'text': RULES, 'cache_control': {'type': 'ephemeral'}}]
    return cur, sysb, user

def batch(G, reqs, tag):
    """Half price. reqs: {uid: (system, user, max_tokens)} -> {uid: text}. The batch id is printed, so paid results can always be fetched again."""
    import time
    if not reqs: return {}
    c = G.client(); known = (G.REQ.get('batch_ids') or {}).get(tag)
    def live(rs):
        import concurrent.futures as cf
        out = {}; cap = float(G.REQ.get('max_usd', 5))
        def one(u):
            if G.LOG['usd'] > cap: raise RuntimeError('cost limit')
            s, q, m = rs[u]; return u, G.ask(s, q, m, f'{tag} {u}')
        with cf.ThreadPoolExecutor(8) as ex:
            for fu in cf.as_completed([ex.submit(one, u) for u in rs]):
                try: u, t = fu.result(); out[u] = t
                except Exception as e: G.err(f'{tag}: {e!r}'[:200])
        print('LIVE', tag, len(out), f'usd={G.LOG["usd"]:.2f}', flush=True); G.save_log(); return out
    if G.REQ.get('live') and not known: return live(reqs)
    bid = known or c.messages.batches.create(requests=[{'custom_id': u, 'params': {'model': G.MODEL, 'max_tokens': m, 'system': s, 'messages': [{'role': 'user', 'content': q}]}} for u, (s, q, m) in reqs.items()]).id
    print('BATCH', tag, bid, len(reqs), flush=True); G.LOG['steps'].setdefault('batches', {})[tag] = bid; G.save_log()
    if G.REQ.get('live'):
        try: c.messages.batches.cancel(bid)
        except Exception as e: print('  cancel', repr(e)[:150], flush=True)
    while True:
        b = c.messages.batches.retrieve(bid)
        if b.processing_status == 'ended': break
        print('  waiting', tag, b.request_counts.succeeded, 'of', len(reqs), flush=True); time.sleep(60)
    out = {}
    for r in c.messages.batches.results(bid):
        if r.result.type != 'succeeded' and G.REQ.get('live'): continue
        if r.result.type != 'succeeded': G.err(f'{tag} {r.custom_id}: {r.result.type}'); continue
        m = r.result.message; G.LOG['usd'] += G.cost(m.usage, batch=True)
        if m.stop_reason == 'max_tokens': G.err(f'{tag} {r.custom_id}: cut off'); continue
        out[r.custom_id] = ''.join(x.text for x in m.content if getattr(x, 'type', '') == 'text')
    print('BATCH', tag, 'done', len(out), f'usd={G.LOG["usd"]:.2f}', flush=True); G.save_log()
    if G.REQ.get('live'): out.update(live({u: r for u, r in reqs.items() if u not in out}))
    return out

def run_all(G, ids, ALLA, save, max_usd):
    cur, new, bad = {}, {}, {}
    def room(tag, n, each):
        ok = G.LOG['usd'] + n * each <= max_usd
        if not ok: G.err(f'{tag}: stopped, it could pass the cost limit of {max_usd}')
        return ok
    P = {u: prompt(u, ALLA[u], G) for u in ids}; cur = {u: p[0] for u, p in P.items()}
    if not room('write', len(ids), .22): return {}
    for u, t in batch(G, {u: (p[1], p[2], 60000) for u, p in P.items()}, 'write').items():
        try: new[u] = G.parse_json(t)
        except Exception as x: G.err(f'{u}: not JSON {x!r}'[:200])
    def look(u):
        try: return check(merged(cur[u], new[u], ALLA[u]), ALLA[u], G.validate)
        except Exception as x: return [f'structure problem: {x!r}']
    first = {}
    for k in (1, 2, 3):
        bad = {u: e for u, e in ((u, look(u)) for u in new) if e}
        if k == 1: first = dict(bad)
        print('round', k, 'units with problems', len(bad), collections.Counter(re.sub(r'\d+|".*?"|/.*?/', '#', x)[:60] for e in bad.values() for x in e).most_common(8), flush=True)
        if not bad or not room('repair', len(bad), .08): break
        for u, t in batch(G, {u: ([{'type': 'text', 'text': RULES}], 'Correct these problems. Return ONLY a JSON list [{"path":"lessons.0.q.5.o.1","value":new value}], paths from the root of the answer; give a whole lesson or story as the value if that is easier.\n- ' + '\n- '.join(e[:30]) + '\nPHRASES: ' + json.dumps(cur[u]['P'], ensure_ascii=False) + '\nANSWER:\n' + json.dumps(new[u], ensure_ascii=False), 16000) for u, e in bad.items()}, f'repair{k}').items():
            try: patch(new[u], G.parse_json(t))
            except Exception as x: print('  repair not readable', u, repr(x)[:120])
    good = [u for u in new if not look(u)]; n = {u: 0 for u in good}
    for u in good: save(u, merged(cur[u], new[u], ALLA[u]))
    if room('edit', len(good), .07):
        for u, t in batch(G, {u: ([{'type': 'text', 'text': EDIT}], f'Level {cur[u]["lv"]}. Phrases: {json.dumps(cur[u]["P"], ensure_ascii=False)}\nUNIT:\n' + json.dumps(new[u], ensure_ascii=False), 12000) for u in good}, 'edit').items():
            old = json.dumps(new[u])
            try:
                n[u] = patch(new[u], G.parse_json(t))
                if look(u): new[u] = json.loads(old); n[u] = -1
            except Exception: new[u] = json.loads(old); n[u] = -1
            save(u, merged(cur[u], new[u], ALLA[u]))
    return {u: (f'ok, {n[u]} edits' if u in n else 'FAILED ' + str(bad.get(u, ['no answer'])[:3])) for u in ids}

SOUND = re.compile(r"^\W*(?:[A-Za-z]+(?:-[a-z]+)?[,.!…\s]*){1,4}[.!…]")
def sound(t):
    f = re.split(r'(?<=[.!?…])\s', t.strip())[0]; w = re.findall(r"[A-Za-z']+", f)
    return 0 < len(w) <= 4 and (len(set(x.lower() for x in w)) == 1 and len(w[0]) > 2 and w[0].lower() not in ('dear', 'day', 'hello', 'listen', 'wait', 'stop', 'nobody', 'everyone', 'ladies', 'welcome', 'help', 'silence', 'imagine', 'nothing', 'yes'))
KINDS = ['someone speaking', 'a surprising object', 'a question', 'a strange fact about the main person', 'an action in the middle of the story', 'a rule, a sign or a note', 'the weather or light in one short picture', 'a number']
def reopen(G, folder, keep_every=6):
    """Too many stories opened with a sound effect. Gives most of them another kind of first line."""
    J = []; n = 0
    for f in sorted(os.listdir(folder)):
        if not f.endswith('.json'): continue
        u = json.load(open(os.path.join(folder, f)))
        for i, s in enumerate(u['story']):
            if sound(s['text']):
                n += 1
                if n % keep_every: J.append({'id': f"{u['id']}#{i}", 'level': u['lv'], 'form': s['form'], 'open_with': KINDS[n % len(KINDS)], 'text': s['text'], 'questions': [q['q'] for q in s['q']]})
    print('sound openings', n, 'to change', len(J), flush=True); done = 0
    for k in range(0, len(J), 15):
        part = J[k:k + 15]
        try: ans = G.parse_json(G.ask([{'type': 'text', 'text': 'Each story opens with a sound effect; too many stories do that. Rewrite ONLY the beginning (the sound and the one or two sentences that explain it) so it opens the way open_with says, in the same voice, level and form. The rest must still make sense and the questions must still have their answers. If a question asks about that first sound, keep the sound but place it later. Return ONLY JSON: [{"id": "...", "old": "exact start of the text you replace, copied character by character", "new": "the new beginning"}]'}], json.dumps(part, ensure_ascii=False), 12000, f'reopen {k}'))
        except Exception as e: G.err(f'reopen {k}: {e!r}'[:200]); continue
        for a in ans:
            try:
                uid, i = a['id'].split('#'); f = os.path.join(folder, uid + '.json'); u = json.load(open(f)); s = u['story'][int(i)]
                if not s['text'].startswith(a['old']) or len(a['old']) > 400: continue
                t = a['new'].rstrip() + (a['old'][len(a['old'].rstrip()):] or '') + s['text'][len(a['old']):]
                rx = [re.compile('(' + p['k'] + r')\b', re.I) for p in u['P']]
                if sum(bool(r.search(t)) for r in rx) < 3 or sound(t) or re.match(r'\W*On\b', t): continue
                s['text'] = s['read'] = t; json.dump(u, open(f, 'w'), ensure_ascii=False, separators=(',', ':')); done += 1
            except Exception: pass
    return f'{done} of {len(J)} changed'

def questions(u):
    """Every question with options, with what the learner can see or hear. -> [(path to o, context, question)]"""
    sc = lambda ls: ' / '.join(f"{u['cast'][w]}: {t}" for w, t in ls); Q = []
    for li, L in enumerate(u['lessons']):
        for qi, q in enumerate(L['q']):
            if 'o' not in q: continue
            t = q['t']; ctx = 'SCENE ' + sc(L['scene']) if t in ('gist', 'notice') else 'HEARD ' + q.get('audio', '') if t == 'revl' else ''
            ask = f'Which is the correct sentence that fixes: "{q.get("bad")}"' if t == 'fix' else ('Best thing to say or write: ' if t == 'best' else 'Complete: ' if t == 'rev' else '') + q.get('q', '')
            Q.append((f'lessons.{li}.q.{qi}.o', ctx, ask))
        x = L['x']; Q += [(f'lessons.{li}.x.next.o', 'SCENE ' + sc(L['scene']), 'What really happens after line 2? ' + x['next']['q']), (f'lessons.{li}.x.lie.o', 'SCENE ' + sc(L['scene']), 'Which statement is FALSE?'), (f'lessons.{li}.x.where.o', 'HEARD ' + x['where']['audio'], x['where']['q'])]
    for si, s in enumerate(u['story']): Q += [(f'story.{si}.q.{k}.o', 'STORY ' + s['text'], q['q']) for k, q in enumerate(s['q'])]
    for i, s in enumerate(u['listen']): Q += [(f'listen.{i}.q.{k}.o', 'HEARD ' + sc(s['lines']), q['q']) for k, q in enumerate(s['q'])]
    return Q
def at(u, path):
    for k in path.split('.'): u = u[int(k) if k.isdigit() else k]
    return u
def blind(G, folder, max_usd):
    """A second AI answers every question without the key. Where it disagrees or sees two right answers, an editor repairs the question."""
    R = random.Random(5); req = {}; key = {}; U = {}; keep = G.MODEL
    for f in sorted(os.listdir(folder)):
        if not f.endswith('.json'): continue
        u = json.load(open(os.path.join(folder, f))); U[u['id']] = u; rows = []; last = None; key[u['id']] = []
        for n, (p, ctx, ask) in enumerate(questions(u)):
            o = at(u, p); mix = o[:]; R.shuffle(mix); key[u['id']].append((p, 'ABC'[mix.index(o[0])], ctx, ask))
            rows.append((f'\n{ctx}\n' if ctx and ctx != last else '') + f'{n}. {ask}  A) {mix[0]}  B) {mix[1]}  C) {mix[2]}'); last = ctx or last
        req[u['id']] = ([{'type': 'text', 'text': 'Answer each question from an English course. Use the text shown above it. Return ONLY a JSON object {"number":"letter"}. If two options are both clearly right give both letters ("AB"); if none is right give "X".'}], '\n'.join(rows), 6000)
    G.MODEL = 'claude-sonnet-5-5'
    try: ans = batch(G, req, 'blind')
    finally: G.MODEL = keep
    bad = {}; total = 0
    for uid, t in ans.items():
        try: a = G.parse_json(t)
        except Exception: G.err(f'blind {uid}: not readable'); continue
        for n, (p, k, ctx, ask) in enumerate(key[uid]):
            total += 1
            if str(a.get(str(n), '')).strip().upper() != k: bad.setdefault(uid, []).append({'path': p, 'context': ctx, 'question': ask, 'options_first_is_the_key': at(U[uid], p), 'blind_answer': a.get(str(n))})
    nb = sum(map(len, bad.values())); print('blind questions', total, 'disagreements', nb, flush=True); fixed = kept = 0
    if G.LOG['usd'] + .03 * len(bad) > max_usd: G.err('blind: no room to repair'); return {'questions': total, 'disagree': nb}
    sysm = 'You are a strict editor of an English course. A second reader did not choose the keyed answer (or saw two right answers). For each item decide. If the key is the only right answer, leave it out. Otherwise return new options: exactly 3, the ONLY right one FIRST, the wrong ones believable but clearly wrong for this question and text, same level and length. In "Which statement is FALSE?" items the first option is the only false one. Return ONLY a JSON list [{"path":"...","o":["","",""]}].'
    for uid, t in batch(G, {u: ([{'type': 'text', 'text': sysm}], f'Level {U[u]["lv"]}\n' + json.dumps(b, ensure_ascii=False), 6000) for u, b in bad.items()}, 'blindfix').items():
        try:
            u = U[uid]; old = json.dumps(u, ensure_ascii=False); ch = 0
            for it in G.parse_json(t):
                if it['path'] in {b['path'] for b in bad[uid]} and len(it['o']) == 3 == len(set(it['o'])): at(u, it['path'])[:] = it['o']; ch += 1
            if G.validate(u): u = json.loads(old); G.err(f'blindfix {uid}: broke the unit, kept'); ch = 0
            fixed += ch; json.dump(u, open(os.path.join(folder, uid + '.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
        except Exception as e: G.err(f'blindfix {uid}: {e!r}'[:200])
    return {'questions': total, 'disagree': nb, 'fixed': fixed, 'examples': [b for v in list(bad.values())[:12] for b in v[:1]]}
