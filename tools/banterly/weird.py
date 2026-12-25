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
