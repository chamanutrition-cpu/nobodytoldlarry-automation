"""Agent 1 reads every lesson conversation and story the way a tired adult learner would, and marks what feels weird or confusing."""
import json, os, concurrent.futures as cf
READER = """You are Nadia, 36. You moved to Canada and you learn English at night after work with a speaking app. You read ONE unit: 5 short lesson conversations (L1-L5) and 2 reading stories (S1, S2). You see only what the app shows: the place, the title and the lines.
A learner told us the course "feels weird". Mark each item honestly.

LESSON CONVERSATIONS teach phrases for real life. An item is "fix" when ANY of these is true:
- the situation is something an ordinary adult in North America would probably never be in or near (space station, dragon eggs, haunted house worker, submarine, film-set animals...), so the learner cannot imagine using the phrase there;
- on ONE listen you can't tell who these people are to each other, where they are, or what happens; a word is used in a confusing sense (a train "car"); the end needs a second reading;
- the event is silly, random or slapstick: an animal steals food, something falls or breaks for no reason, a forced joke, a person acts like no real adult;
- the lines do not sound like two real people talking, or a line does not answer the line before it.
"ok" = a normal place and a small, believable human moment that is clear at once (a new neighbor, a wrong bill, a late friend, a lost bag, a noisy party, a first class, a coworker who needs help). A little humor is good when real people would say it. Interesting jobs or trips are ok when the moment is clear and useful. At B2-C2 the topics may be more unusual, but the talk must still be believable and clear.

READING STORIES may use imagination (a fable, science fiction, a mystery). A story is "fix" only when it is confusing, has a jump in logic, an ending that makes no sense or is just odd, or makes a reader say "what was the point of that?".

Do not be polite and do not guess what the writer meant. But do not mark a clear, normal item only because it is simple.
Return ONE JSON object only: {"L1":{"v":"ok"|"fix","why":"max 15 words"}, ... "L5":{...}, "S1":{...}, "S2":{...}}."""
def view(u):
    c = u['cast']; o = [f"LEVEL {u['lv']}. UNIT: {u['t']}"]
    for i, L in enumerate(u['lessons']): o.append(f"L{i+1}. Place: {L['day']}. Title: {L['t']}. Phrases taught: {', '.join(u['P'][p]['p'] for p in L['ph'])}\n" + '\n'.join(f'{c.get(a, a)}: {t}' for a, t in L['scene']))
    for i, s in enumerate(u['story']): o.append(f"S{i+1}. {s['title']}\n{s['text']}")
    return '\n\n'.join(o)
def judge(G, ids, cap, model_note=''):
    sysb = [{'type': 'text', 'text': READER, 'cache_control': {'type': 'ephemeral'}}]; out = {}
    def one(uid):
        if G.LOG['usd'] > cap: raise RuntimeError('cost limit')
        u = json.load(open(os.path.join(G.UNITS, uid + '.json')))
        r = G.parse_json(G.ask(sysb, view(u), 6000, 'judge ' + uid))
        return uid, {k: r[k] for k in ('L1', 'L2', 'L3', 'L4', 'L5', 'S1', 'S2')}
    with cf.ThreadPoolExecutor(8) as ex:
        for f in cf.as_completed([ex.submit(one, u) for u in ids]):
            try: k, v = f.result(); out[k] = v
            except Exception as e: G.err(f'judge: {e!r}'[:200])
    return dict(sorted(out.items()))

# ---------------- Agent 2: rewrites the marked ones as normal life ----------------
import re, random, copy
SEEDS = [s.strip() for s in '''neighbors and noise at night|a package delivered to the wrong door|a shared laundry room, someone's wet clothes are still in the machine|the elevator is out and there are groceries to carry|a new roommate and the house rules|asking the landlord about a repair|moving a sofa with a friend|a dog that barks when its owner is at work|borrowing a tool from a neighbor|a parking spot that somebody else took|
a wrong item on a restaurant bill|the table is not ready yet|a friend who is always late for dinner|choosing what to eat with a picky eater|a food allergy at a dinner party|a birthday cake order with the wrong name|sharing the bill with friends|coffee order mix-up between two customers|cooking a first dinner for the in-laws|leftovers that disappeared from the office fridge|
returning shoes that are too small|a sale price that does not work at the checkout|trying on a jacket with a sister|a used bike for sale, seller and buyer|a phone with a cracked screen at the repair shop|a gift for someone hard to buy for|the last loaf of bread in the store|a lost receipt|buying a first car with a brother|a garage sale, buyer and seller|
a missed bus and a stranger who also missed it|the wrong train platform|a delayed flight, two passengers at the gate|a suitcase that did not arrive|asking a stranger for directions|a taxi driver who knows a shortcut|a flat tire on the way to a wedding|a road trip and an empty gas tank|giving a coworker a ride home|a full bus and an older man standing|
checking in at a hotel, the room is too noisy|a vacation rental with no hot water|a beach day and it starts to rain|taking a photo for tourists|planning a trip with a friend who has less money|a lost passport found in a coat|a camping trip where someone forgot the food|a museum visit with a bored teenager|
the first day of an evening class|a classmate who missed the lesson|two students preparing for a test|a parent and a teacher at school|a child who does not want to go to school|choosing a course|a library book that is late|a study group where one person does no work|a driving lesson|learning to swim as an adult|
a coworker's first week|asking to change a shift|calling in sick|a meeting where nobody can hear one person|a mistake in an email that was already sent|asking a boss for a day off|two coworkers, one deadline|a customer who waited too long|a printer that does not work before a meeting|a colleague who is leaving the company|
a job interview small talk moment|a pay question|feedback from a manager|a coworker takes credit for an idea|training a new employee|a night shift break|a team lunch and what to order|working from home with a noisy family|a small business owner and a first customer|a contractor who is late|
making a doctor's appointment|the waiting room is slow|picking up medicine|a sore back after gardening|a child with a fever at night|a visit to the dentist|helping a friend after a small operation|trying to sleep better|a worried daughter calls her father about his health|a new gym member|
a running partner who wants to stop|joining a local soccer team|a yoga class that is too hard|teaching a friend to skate|a board game night|tickets to a concert, one ticket too many|choosing a movie|a book club where someone did not read the book|singing in a choir for the first time|a community garden|
planning a surprise party|a wedding invitation with no plus-one|meeting a partner's parents|an old school friend on the street|two sisters and their mother's birthday gift|a brother who never calls back|a grandparent learning to use a phone|a baby that will not sleep|sharing chores at home|a teenager who wants to stay out later|
who feeds the cat during vacation|a lost dog and the person who found it|adopting a pet|a vet visit|a broken heater in winter|a power cut in the building|the Wi-Fi is down|a leak under the kitchen sink|painting a room, choosing the color|locked out of the house|
opening a bank account|a card that is declined|a strange charge on a bank statement|saving money together as a couple|lending money to a friend|a phone plan that costs too much|a form that is hard to fill in|a long line at a government office|a subscription that is hard to cancel|insurance after a small car accident|
a noisy cafe and two people who want to work|a stranger's bag left on a seat|someone cuts in line|a found wallet|helping a lost child in a mall|a snowstorm and a closed road|shoveling snow for an older neighbor|a street with construction|a heat wave and no air conditioning|a power tool too early on the weekend|
a volunteer at a food bank|organizing a neighborhood cleanup|a school fundraiser|a farmers' market stand|a haircut that went too short|choosing glasses|a tailor and a dress for tomorrow|a flower order for a sick friend|a photographer at a family party|a babysitter's first evening|
apologizing for forgetting a birthday|saying no to an invitation|two friends who disagree about a plan|someone who talks about their ex all the time|a friend who moves to another city|good news that is hard to keep secret|asking for advice about a job offer|a friend starting a small business|a rumor at work|trying to make a new friend as an adult'''.replace('\n', '').split('|') if s.strip()]
WRITER = """You rewrite parts of a unit of Lumbli, a speaking-first English app for adults. A learner said the stories "feel weird". A checker marked the parts you must replace and says why.
Return ONE JSON object only, with the marked parts and "d": {"L2": {...lesson...}, "S1": {...story...}, "d": "..."}.

WHAT GOOD MEANS: normal life in North America. Two ordinary people in a place we all know, who want something small and real. The learner must think "this could be me tomorrow". On ONE listen it is clear who they are to each other, where they are and what the problem or news is. Every line answers the line before it, like real people talk: warm, direct, a little humor only if a real person would say it. The interest comes from people (someone is late, unsure, proud, tired, kind, wrong), never from strange places, animals that steal things, falling objects, silly jokes or a trick ending. The last line closes the moment naturally.
Never: space, film sets, haunted houses, circuses, lighthouses, robots, magic, slapstick, a word in a confusing sense, a hidden fact the learner must guess. No real people or brands, politics, religion, alcohol, violence, stereotypes.

LESSON fields: t (2-5 plain words), day (the place or situation, plain words, max 34 characters, no weekday, e.g. "At the front desk of a hotel"), skill, ph and me (keep), scene (4-6 lines [letter, text], the letters given), q (12), end, x.
- scene: both phrases of the lesson are really said, naturally, in a form that matches their pattern. The first two lines already show who they are and what is going on.
- q: exactly 12 in this order: gist, notice (ph[0]), notice (ph[1]), say, say, best, fix (or build), rev, revl, roleread, play, mine. Same fields per type as the old lesson. "o": exactly 3 different options, the CORRECT one FIRST, all of similar length, wrong ones believable but clearly wrong. gist asks why, what someone wants or feels. rev and revl review EARLIER lessons of the unit in a normal situation (keep the old ones if they are fine). play.sit: a role-play in a normal situation, different from the scene. mine.q: about the learner's own life or opinion, easy, nothing private. Each ex uses the phrase in its ph.
- x: "next": {"q": asked after the learner heard ONLY lines 1 and 2, mentions nothing from later lines, "o": [what is really said or happens in line 3, wrong, wrong]}, "lie": {"o": [one FALSE statement about the scene, true, true], "exp": short reason}, "where": {"audio": one or two sentences by a new person in a common place, full of clues, never naming the place or job, "q": "Where is this person?" or "Who is speaking?", "o": [right, wrong, wrong]} (keep the old "where" if it is normal and clear).
STORY fields: title, text, hard (3-5 words from the text), q (3 questions, 3 options, correct first), and "retell" only for S1: {"t": "Retell: <title>", "brief": ...} written like the current retell call. If the idea is good, repair it: remove the jump in logic, say clearly who does what, give it an ending that makes sense and means something. If the idea itself is odd, write a new clear story about ordinary people. Use at least 4 of the 10 phrases. Do not start with "On" or a sound effect. Do not end with someone smiling or "happy".
"d": one line that makes someone want to open the unit, about ALL five lessons as they are now. No character names.
Natural North American English, strictly at the unit's level (A1-A2: very short, very common words)."""
def seeds(marks):
    """Every marked lesson gets four situations to choose from; the same one never comes back within 60 lessons."""
    R = random.Random(71); q = []; out = {}
    for uid, ks in marks.items():
        for k in ks:
            if k[0] != 'L': continue
            if len(q) < 4: ys = SEEDS[:]; R.shuffle(ys); q += [y for y in ys if y not in q]
            out[uid, k] = [q.pop(0) for _ in range(4)]
    return out
def put(cur, new):
    u = copy.deepcopy(cur)
    for k, v in new.items():
        if k == 'd': u['d'] = v; continue
        i = int(k[1]) - 1
        if k[0] == 'L':
            v = dict(v); v['ph'] = cur['lessons'][i]['ph']; v['me'] = cur['lessons'][i]['me']; u['lessons'][i] = v
        else:
            s = dict(cur['story'][i]); r = v.get('retell'); s.update({x: v[x] for x in ('title', 'text', 'hard', 'q')}); s['read'] = s['text']; s.pop('h', None); u['story'][i] = s
            if i == 0 and r: u['calls'][1].update(say=f"I'd like to tell you a story. It's called {s['title']}.", t=r['t'], brief=r['brief'])
    return u
def problems(u, ks, G):
    import remix
    e = [x for x in remix.check(u, None, G.validate) if 'day must be a short' not in x]
    for k in ks:
        if k[0] == 'L' and len(u['lessons'][int(k[1]) - 1].get('day', '')) > 36: e.append(k + ': day is too long')
    nums = {k[1] for k in ks if k[0] == 'L'}; st = {k[1] for k in ks if k[0] == 'S'}
    def mine(x):
        m = re.match(r'(lesson|story) (\d)', x); return not m or (m.group(2) in (nums if m.group(1) == 'lesson' else st))
    return [x for x in e if mine(x)]
def rewrite(G, marks, cap):
    """marks: {uid: {"L2": why}}. Writes the new text to tools/banterly/remix/<uid>.json. A fresh reader judges it again; what is still weird is written again."""
    SD = seeds(marks); done = {}; sysb = [{'type': 'text', 'text': WRITER, 'cache_control': {'type': 'ephemeral'}}]; rsys = [{'type': 'text', 'text': READER, 'cache_control': {'type': 'ephemeral'}}]
    def request(uid, cur, base, todo, note):
        ask = '\n'.join(f'- {k}: {why}' + (f'\n  Situations you may choose from (take the one where the two phrases fit best): {"; ".join(SD[uid, k])}. Letters: {", ".join(sorted({a + " = " + base["cast"][a] + " (" + base["castg"][a] + ")" for a, _ in cur["lessons"][int(k[1]) - 1]["scene"]}))}' if k[0] == 'L' else '') for k, why in todo.items())
        parts = {k: (base['lessons'] if k[0] == 'L' else base['story'])[int(k[1]) - 1] for k in todo}
        others = [f'L{i+1}: {L["t"]} ({L["day"]})' for i, L in enumerate(base['lessons']) if f'L{i+1}' not in todo]
        return (f'LEVEL {cur["lv"]}: {G.LEVELS[cur["lv"]]["desc"].split("Topics:")[0]}\nUNIT: {cur["t"]}. Goal: {cur["goal"]}\nPHRASES (p = phrase, k = pattern): {json.dumps(cur["P"], ensure_ascii=False)}\nStory length: {remix_len(cur["lv"])} words.\nLessons that stay: {"; ".join(others) or "none"}\n\nREPLACE THESE:\n{ask}\n\nOLD PARTS (for the format only): {json.dumps(parts, ensure_ascii=False)}' + (f'\nCURRENT RETELL CALL: {json.dumps(cur["calls"][1], ensure_ascii=False)}' if 'S1' in todo else '') + note)
    load = lambda uid: json.load(open(os.path.join(G.UNITS, uid + '.json')))
    first = bulk(G, {u: (sysb, request(u, c, c, marks[u], '')) for u in marks for c in [load(u)]}) if G.REQ.get('bulk') else {}
    def one(uid):
        if G.LOG['usd'] > cap: raise RuntimeError('cost limit')
        cur = json.load(open(os.path.join(G.UNITS, uid + '.json'))); todo = dict(marks[uid]); base = cur; note = ''; log = []
        for rnd in range(3):
            if G.LOG['usd'] > cap: break
            t = first.pop(uid, None) if rnd == 0 else None
            if t is None: t = G.ask(sysb, request(uid, cur, base, todo, note), 32000, f'write{rnd} {uid}')
            try: new = G.parse_json(t); new = {k: v for k, v in new.items() if k in todo or k == 'd'}; assert set(todo) <= set(new), 'parts missing'; u = put(base, new); e = problems(u, todo, G)
            except Exception as x: note = f'\n\nYour last answer could not be used: {x!r}'[:300]; log.append('unreadable'); continue
            for _ in range(2):
                if not e: break
                try:
                    import remix
                    remix.patch(u, G.parse_json(G.ask([{'type': 'text', 'text': WRITER}], 'Correct these problems. Return ONLY a JSON list [{"path":"lessons.0.q.5.o.1","value":new value}], paths from the root of UNIT.\n- ' + '\n- '.join(e[:20]) + '\nUNIT:\n' + json.dumps({k: u[k] for k in ('P', 'cast', 'lessons', 'story')}, ensure_ascii=False), 12000, f'repair {uid}')))
                    for s in u['story']: s['read'] = s['text']
                    e = problems(u, todo, G)
                except Exception as x: log.append(repr(x)[:80])
            if e: note = '\n\nYour last answer had these problems:\n- ' + '\n- '.join(e[:12]); log.append(e[:3]); continue
            base = u; j = G.parse_json(G.ask(rsys, view(u), 6000, f'judge{rnd} {uid}'))
            todo = {k: j[k]['why'] for k in todo if j[k]['v'] == 'fix'}; log.append(sorted(todo)); note = ''
            if not todo: break
        if base is not cur: json.dump(base, open(os.path.join(G.REMIX, uid + '.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
        return uid, {'left': todo, 'log': log, 'changed': base is not cur}
    n = 0
    with cf.ThreadPoolExecutor(10) as ex:
        for f in cf.as_completed([ex.submit(one, u) for u in marks]):
            try: k, v = f.result(); done[k] = v
            except Exception as e: G.err(f'rewrite: {e!r}'[:200])
            n += 1
            if n % 20 == 0: G.LOG['steps']['rewrite'] = done; print('rewritten', n, f'usd={G.LOG["usd"]:.2f}', flush=True); G.checkpoint(f'{n} units with normal-life stories')
    return dict(sorted(done.items()))
def remix_len(lv):
    import remix; a, b = remix.LEN[lv]; return f'{a + 8}-{b - 5}'

def bulk(G, reqs):
    """The first draft of every unit at half price. After the time limit the rest is written the normal way."""
    import time
    c = G.client(); bid = G.REQ.get('batch_id') or c.messages.batches.create(requests=[{'custom_id': u, 'params': {'model': G.MODEL, 'max_tokens': 32000, 'system': s, 'messages': [{'role': 'user', 'content': q}]}} for u, (s, q) in reqs.items()]).id
    print('BULK', bid, len(reqs), flush=True); G.LOG['steps']['batch_id'] = bid; G.save_log(); t0 = time.time(); stop = False
    while True:
        b = c.messages.batches.retrieve(bid)
        if b.processing_status == 'ended': break
        print('  bulk', b.request_counts.succeeded, 'of', len(reqs), flush=True)
        if not stop and time.time() - t0 > 60 * float(G.REQ.get('bulk_minutes', 100)): c.messages.batches.cancel(bid); stop = True
        time.sleep(45)
    out = {}
    for r in c.messages.batches.results(bid):
        if r.result.type != 'succeeded': continue
        m = r.result.message; G.LOG['usd'] += G.cost(m.usage, batch=True)
        if m.stop_reason != 'max_tokens': out[r.custom_id] = ''.join(x.text for x in m.content if getattr(x, 'type', '') == 'text')
    print('BULK done', len(out), f'usd={G.LOG["usd"]:.2f}', flush=True); G.save_log(); return out

# ---------------- Agent 3: North American English, and no title used twice ----------------
BRIT = re.compile(r"\b(neighbou?rs? *noise|\w*neighbour\w*|mould\w*|colour\w*|favourite\w*|humour\w*|(?:organ|real|recogn|apolog)is(?:e|es|ed|ing)|mum|mums|car parks?|queue\w*|queuing|till|fortnight|boilers?|damp|(?:come|comes|came|coming) round|on holiday|holidays?|flats?(?! (?:tire|note|shoe|surface))|flatmates?|fancy (?!\w*(?:dress|dinner|restaurant|hotel|suit))|jumpers?|haven't got|hasn't got|have (?:you|they|we) got|has (?:he|she|it) got|straight away|lorry|petrol|rubbish|trousers|cheque|metre\w*|centre\w*|theatre\w*|travell\w+|cancell(?:ed|ing)|jewellery|pyjamas|post it|hire a|bill, please|tap water|check my diary|in my diary|quite (?:bright|loud))\b", re.I)
AMER = """You are a copy editor who grew up in Ohio. The course teaches NORTH AMERICAN English. Below are texts from one unit, each with its path. Change every British word, spelling or phrase to what an American says in daily life, for example flat -> apartment, on holiday -> on vacation, check my diary -> check my calendar, come round -> come over / come by, damp on the walls -> water stains on the walls / the walls are damp-looking -> moisture, boiler -> furnace or water heater, mould -> mold, Have you got...? -> Do you have...?, I haven't got -> I don't have, straight away -> right away, fancy joining us -> want to join us, bill -> check (in a restaurant), till -> register or until, sort out -> figure out / take care of. Keep words that Americans also use (I've got, voice diary, fell flat, ski lift, public holiday).
A key phrase ("P") that is British gets a new American phrase with the same meaning and level: change p, m (meaning) and k (the regular expression that recognizes it, lowercase, must match the new phrase), and then EVERY text of the unit that uses the old phrase. Keep everything else exactly the same: length, meaning, order, answers. In "fix" questions the wrong sentences stay wrong for the same reason.
Return ONLY a JSON list [{"path": "...", "value": "the whole new text"}] with only the texts that change; [] if none."""
def leaves(o, p=''):
    if isinstance(o, dict):
        for k, v in o.items(): yield from leaves(v, f'{p}.{k}' if p else k)
    elif isinstance(o, list):
        for i, v in enumerate(o): yield from leaves(v, f'{p}.{i}')
    elif isinstance(o, str): yield p, o
SKIP = re.compile(r'(^|\.)(id|c|img|lv|level|read|form|kind|h|v|t)$')
def setp(u, path, v):
    ks = [int(k) if k.isdigit() else k for k in path.split('.')]; o = u
    for k in ks[:-1]: o = o[k]
    assert isinstance(o[ks[-1]], str) and isinstance(v, str); o[ks[-1]] = v
def american(G, cap):
    res = {}; ids = sorted(f[:-5] for f in os.listdir(G.REMIX) if f.endswith('.json')); C = set(G.REQ['changed'])
    def one(uid):
        f = os.path.join(G.REMIX, uid + '.json'); u = json.load(open(f if uid in C else os.path.join(G.UNITS, uid + '.json')))
        T = [(p, t) for p, t in leaves(u) if not p.split('.')[-1] in ('id', 'c', 'img', 'lv', 'level', 'read', 'form', 'kind', 'h', 'v', 'src', 'skill') ]
        hit = [t for p, t in T if BRIT.search(t)]
        if not hit or G.LOG['usd'] > cap: return uid, 0
        inP = any(BRIT.search(p['p']) for p in u['P']); rx = [re.compile('(' + p['k'] + ')', re.I) for p in u['P'] if BRIT.search(p['p'])]
        send = [(p, t) for p, t in T if p.startswith('P.') and inP or BRIT.search(t) or any(r.search(t) for r in rx)]
        ch = 0
        for a in range(2):
            t = G.ask([{'type': 'text', 'text': AMER}], f'Level {u["lv"]}\n' + '\n'.join(json.dumps({'path': p, 'text': t}, ensure_ascii=False) for p, t in send), 24000, f'us{a} {uid}'); w = copy.deepcopy(u)
            for it in G.parse_json(t):
                try: setp(w, it['path'], it['value']); ch += 1
                except Exception: pass
            for s in w['story']: s['read'] = s['text']; s.pop('h', None)
            import remix
            e = [x for x in remix.check(w, None, G.validate) if 'day must' not in x and x not in remix.check(u, None, G.validate)]
            if not e: json.dump(w, open(f, 'w'), ensure_ascii=False, separators=(',', ':')); return uid, ch
            send.append(('NOTE', 'your last answer caused: ' + '; '.join(e[:8])))
        return uid, 'kept old: ' + '; '.join(e[:4])
    with cf.ThreadPoolExecutor(8) as ex:
        for x in cf.as_completed([ex.submit(one, u) for u in ids]):
            try: k, v = x.result(); res[k] = v
            except Exception as e: G.err(f'american: {e!r}'[:200])
    # titles used twice
    seen = {}; rows = []; U = {i: json.load(open(os.path.join(G.REMIX, i + '.json'))) for i in ids}
    for i in ids:
        for n, L in enumerate(U[i]['lessons']):
            k = L['t'].lower()
            if k in seen: rows.append({'id': f'{i}#{n}', 'title': L['t'], 'scene': ' / '.join(t for _, t in L['scene'])})
            seen[k] = 1
    if rows:
        try:
            for a in G.parse_json(G.ask([{'type': 'text', 'text': 'These lesson titles are already used by another lesson. Give each a new plain title of 2-5 words that names a detail special to THIS scene, all different from each other. Return ONLY JSON [{"id":"...","title":"..."}].'}], json.dumps(rows, ensure_ascii=False), 6000, 'titles')):
                i, n = a['id'].split('#')
                if a['title'].lower() in seen: continue
                seen[a['title'].lower()] = 1; U[i]['lessons'][int(n)]['t'] = a['title']
                if i in C or res.get(i): json.dump(U[i], open(os.path.join(G.REMIX, i + '.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
        except Exception as e: G.err(f'titles: {e!r}'[:200])
    return {k: v for k, v in sorted(res.items()) if v}
