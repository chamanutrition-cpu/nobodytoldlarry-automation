"""Writes the "Your turn" speaking task for every lesson that has none.  steps: turn (write + check), turn_audio (record the examples)
Recordings go to lumbli-audio/<unit>.json (deployed to lumbli.com/course/turn/), because the old Pages site is full."""
import json, os, re, random, concurrent.futures as cf
AREAS = '''the first week in a new job|a talk with a manager|a new coworker|a shift change|a day when you are sick|a small accident at work|a phone call with an office|a walk-in clinic|a pharmacy|a dentist's desk|a parent and teacher meeting|a call from school|picking up a child|a landlord|a repair at home|looking for an apartment|moving day|a noisy neighbor|a friendly neighbor|a bank|a bill that looks wrong|a phone plan|a package that did not arrive|returning something to a store|a grocery store|a bus or train ride|a driving lesson|a car repair|asking the way|bad winter weather|a job interview|a talk after an interview|a volunteer job|a community center|a library|an evening class|a study group|a coffee break|lunch with coworkers|a dinner at someone's home|a birthday party|a weekend plan|a sports game with friends|a gym|a park with children|a barber or hair salon|a restaurant order|a mistake in a restaurant|a food market|cooking for guests|a trip to another city|a hotel desk|an airport|lost property|a government office|a form you do not understand|a customer who is not happy|a message to a friend|a video call with family|a new hobby|a pet|a team meeting|a training day|a project that is late|good news|a favor|an apology|a plan that changed'''.split('|')
WORDS = {'A1': (14, 32), 'A2': (24, 42), 'B1': (38, 62), 'B2': (48, 76), 'C1': (58, 90), 'C2': (66, 100)}
RULES = '''You write the main speaking task of an English course for adults who live and work in North America, many of them new there. The learner has just studied two phrases in a short story. Now a real person speaks to them and they answer in their own words, out loud, for the first time without help.

For every lesson you get, write one object:
 "q": the situation, then what the other person says or asks. 1-3 short sentences. The other person's words go in double quotes. Example: It's your first day in an English class. The teacher asks: "Who are you?"
 "pts": exactly 3 things to say. Each starts with a verb: Say, Ask, Tell, Explain, Offer, Suggest, Thank, Agree... At most 9 words each.
 "ex": one natural answer that a good student at this level could say. It is all spoken by the learner, in one go.

Hard rules:
1. The learner can do every point with what is on the screen. If a point needs a fact (a time, a price, a name, what went wrong, an opinion about a thing), then either the situation gives it, or it is something from the learner's own life or something they are free to make up ("Say what time you can come"). Never ask about the lesson story, its people, or special knowledge.
2. Everything is one answer to one person in one moment. The learner cannot hear a reply in the middle. Do not write points that need the other person's answer first.
3. A learner who does the 3 points will naturally use both lesson phrases. Do not put the phrase itself, or most of its words, in a point.
4. "ex" does all 3 points, in order, and uses both phrases correctly in the form that fits. Nothing in it goes against the situation.
5. Ordinary life. It must make sense for a real person to say this here. No strange events, no jokes that need explaining, no lessons about being good.
6. A new place and new people, different from the lesson story. The 6 situations of a unit are different from each other. You get a life area for each lesson: use it when it fits the phrases, or choose another ordinary one.
7. Mix who speaks to the learner and how they start: a question, a problem, an invitation, a phone message, a mistake, a request. Do not start all of them the same way.
8. Easy to read: the words in "q" and "pts" are at the level or easier. For A1 and A2 only very common words, simple present and short sentences, plus what the lesson teaches.
9. North American English and spelling. Contractions. No brand names, no real companies, no politics, religion, dating, alcohol, or details about money someone earns. Say "you" to the learner; do not decide the learner's sex, country, family or job, except as a role in the situation ("You work in a bakery").
10. Any name in "ex" is short and simple. No name from the lesson. No blanks, no brackets, no "...".

Return only JSON.'''
CHECK = '''You are a strict, practical English teacher. You check speaking tasks before real adult learners see them. For each task ask yourself:
- Read only "q" and "pts", as the learner. Do I know what to say for each point? Is a fact missing? Is any point impossible before the other person answers?
- Is this a thing a person would really be asked and would really answer like this? Does each point fit the question?
- Is "ex" good, natural spoken North American English, at this level, does it do all 3 points, use both phrases with the right meaning and grammar, and never go against "q"?
- Are the words in "q" and "pts" easy enough for the level? Does a point give away the phrase?
- Are two of the 6 situations nearly the same?
Fix what is wrong, with the smallest change that truly solves it, or write the task again if it is weak. Leave good ones alone.
Return only JSON: {"lessons": [6 objects {"q","pts","ex"}, all of them, in order, corrected], "changed": {"<number 0-5>": "why, in a few words"}}'''

def wc(t): return len(re.findall(r"[A-Za-z0-9']+", t))
def brief(u, uid, n0):
    r = random.Random(uid); a = r.sample(AREAS, 6); L = []
    for i, l in enumerate(u['lessons']):
        L.append({'lesson': i, 'can': l['skill'], 'story_place': l['day'], 'story': ' '.join(t for _, t in l['scene']), 'phrases': [{'phrase': u['P'][p]['p'], 'means': u['P'][p]['m']} for p in l['ph']], 'life_area': a[i]})
    lo, hi = WORDS[u['lv']]
    return (f"Level {u['lv']}. Unit goal: {u['goal']}\n\"ex\" has {lo} to {hi} words.\nNames in the lessons (do not use): {', '.join(u['cast'].values())}\n\n" + json.dumps(L, ensure_ascii=False, indent=0))
def norm(t): return t.replace('\u2019', "'").replace('\u2018', "'").replace('\u201c', '"').replace('\u201d', '"').replace('\u2014', ', ').strip()
def clean(x): return {'q': norm(x['q']), 'pts': [norm(p).rstrip('.') for p in x['pts']], 'ex': norm(x['ex'])}
def faults(u, T):
    lo, hi = WORDS[u['lv']]; e = []
    if len(T) != len(u['lessons']): return [f"need {len(u['lessons'])} lessons"]
    names = {n.lower() for n in u['cast'].values()}
    for i, (l, t) in enumerate(zip(u['lessons'], T)):
        w = f'lesson {i}: '
        if len(t['pts']) != 3: e.append(w + 'needs 3 points')
        if any(wc(p) > 11 for p in t['pts']): e.append(w + 'a point is too long')
        if not lo * .85 <= wc(t['ex']) <= hi * 1.15: e.append(w + f"ex has {wc(t['ex'])} words, must be {lo} to {hi}")
        if wc(t['q']) > 48: e.append(w + 'q is too long')
        if re.search(r'\.\.\.|\u2026|[\[\]_]', t['q'] + t['ex'] + ''.join(t['pts'])): e.append(w + 'blank or dots in the text')
        for p in l['ph']:
            k = u['P'][p]['k'].replace('\u2019', "'")
            if not re.search(k, t['ex'], re.I): e.append(w + f"ex does not use the phrase \"{u['P'][p]['p']}\" (it must match /{k}/)")
            if any(re.search(k, x, re.I) for x in t['pts']) and wc(u['P'][p]['p']) > 2: e.append(w + f"a point gives away the phrase \"{u['P'][p]['p']}\"")
        hit = [n for n in re.findall(r'[A-Z][a-z]+', t['ex'] + ' ' + t['q']) if n.lower() in names]
        if hit: e.append(w + f'uses a name from the lesson: {hit}')
    return e
def one(G, uid, cap):
    f = os.path.join(G.UNITS, uid + '.json'); u = json.load(open(f))
    if all('turn' in l for l in u['lessons']): return 'has'
    if G.LOG['usd'] > cap: raise RuntimeError('cost limit')
    s = lambda t: [{'type': 'text', 'text': t, 'cache_control': {'type': 'ephemeral'}}]
    b = brief(u, uid, 0); T = [clean(x) for x in G.parse_json(G.ask(s(RULES), b + '\n\nReturn {"lessons": [6 objects]}', 16000, 'turn ' + uid))['lessons']]
    note = {}
    for rnd in range(3):
        e = faults(u, T)
        if rnd and not e: break
        j = G.parse_json(G.ask(s(RULES + '\n\n----\n\n' + CHECK), b + '\n\nTASKS TO CHECK:\n' + json.dumps(T, ensure_ascii=False, indent=0) + ('\n\nA program found these faults, all of them must be solved:\n- ' + '\n- '.join(e) if e else ''), 16000, 'check ' + uid))
        T = [clean(x) for x in j['lessons']]; note.update({f'{rnd}.{k}': v for k, v in (j.get('changed') or {}).items()})
    e = faults(u, T); bad = {int(m.group(1)) for x in e for m in [re.match(r'lesson (\d)', x)] if m}
    if len(T) != len(u['lessons']): raise RuntimeError('wrong number of lessons')
    for i, (l, t) in enumerate(zip(u['lessons'], T)):
        if i not in bad: l['turn'] = t
    json.dump(u, open(f, 'w'), ensure_ascii=False, separators=(',', ':'))
    G.LOG['steps'].setdefault('turn_notes', {})[uid] = {'changed': note, 'left': e}
    return 'ok' if not e else e
def step_turn(G):
    cap = float(G.REQ.get('max_usd', 5)); ids = G.REQ.get('ids') or G.all_ids(); res = {}
    with cf.ThreadPoolExecutor(int(G.REQ.get('parallel', 6))) as ex:
        fs = {ex.submit(one, G, i, cap): i for i in ids}
        for fu in cf.as_completed(fs):
            i = fs[fu]
            try: res[i] = fu.result()
            except Exception as x: res[i] = 'error'; G.err(f'turn {i}: {x!r}'[:300])
            print('turn', i, res[i], f"usd={G.LOG['usd']:.2f}", flush=True); G.LOG['steps']['turn'] = res; G.save_log()
FEM = r"she|her|woman|mom|mother|sister|aunt|daughter|grandmother|grandma|wife|niece|girl|lady|ms|mrs|ana|anna|nina|dana|maya|mia|sara|sarah|lena|lisa|maria|rosa|tess|emma|kim|amy|julia|laura|nora|eva|lucy|grace|sofia|linda|jen|jenny|kate|ella|zoe|priya|mei|fatima|leila|layla|rita|carla|tina|olga|ruth|alice|claire|diane|helen|irene|joan|karen|megan|paula|rachel|susan|wendy"
MAL = r"he|his|him|man|dad|father|brother|uncle|son|grandfather|grandpa|husband|nephew|boy|mr|sam|ben|tom|dave|david|mark|paul|ray|carl|leo|max|omar|ali|luis|carlos|marco|john|mike|dan|nick|joe|jack|james|peter|steve|tim|victor|ivan|hassan|raj|diego|pedro|henry|eric|frank|george|kevin|martin|oscar|theo|noah|liam|adam"
def line(q):
    """what the other person says: the last words in quotes, at the end. And the voice: f, m or any"""
    m = re.search(r'^(.*?)\s*"([^"]+)"$', q.strip(), re.S)
    if not m: return None
    ctx = m.group(1); ctx = ctx[ctx.rfind('"') + 1:]
    last = re.split(r'[.!?]\s+', ctx.strip())[-1].lower(); w = [x for x in re.findall(r"[a-z]+", last)]
    me = re.search(r"\b(?:I'm|This is|this is|My name is|it's) ([A-Z][a-z]+)\b", m.group(2))
    if me: w.append(me.group(1).lower())
    for x in reversed(w):
        if re.fullmatch(FEM, x): return m.group(2), 'f'
        if re.fullmatch(MAL, x): return m.group(2), 'm'
    return m.group(2), ''
def step_turn_audio(G):
    D0 = os.path.join(G.ROOT, 'lumbli-audio'); os.makedirs(D0, exist_ok=True); F, M = G.voices(); res = {}
    for n, uid in enumerate(G.REQ.get('ids') or G.all_ids()):
        try:
            u = json.load(open(os.path.join(G.UNITS, uid + '.json'))); p = os.path.join(D0, uid + '.json'); old = G._old(p)
            want = [(l['turn']['ex'], (F if i % 2 == 0 else M)[(G.unit_index(uid) + i) % len(F if i % 2 == 0 else M)]) for i, l in enumerate(u['lessons']) if 'turn' in l]
            if uid == 'a1-01': want = []
            for i, l in enumerate(u['lessons']):
                x = line(l['turn']['q']) if 'turn' in l else None
                if x:
                    V = F if x[1] == 'f' else M if x[1] == 'm' else (F + M); want.append((x[0], V[(G.unit_index(uid) * 3 + i * 7 + 2) % len(V)]))
            D = {t: old[t] for t, _ in want if old.get(t)}; todo = [x for x in want if x[0] not in D]
            with cf.ThreadPoolExecutor(6) as ex:
                for (t, _), b in zip(todo, ex.map(lambda x: G.tts(*x), todo)): D[t] = b
            json.dump(D, open(p, 'w'), separators=(',', ':')); res[uid] = len(todo)
        except Exception as x: res[uid] = 'error'; G.err(f'turn_audio {uid}: {x!r}'[:300])
        print('turn_audio', uid, res[uid], G.LOG['el_chars'], flush=True); G.LOG['steps']['turn_audio'] = res; G.save_log()
