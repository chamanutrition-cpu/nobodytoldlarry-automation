"""Banterly auditor. Runs in GitHub Actions after shots.py.
A second, independent Claude agent that checks the whole app and says whether it can compete
with Duolingo, Busuu, Memrise, Babbel, Speak, Praktika and ELSA.
Reads tools/banterly/audit-request.json. Writes tools/banterly/out/audit-<run>.md and .json"""
import json, os, re, sys, time, base64, io, glob, random, datetime, concurrent.futures as cf
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
T = os.path.join(ROOT, 'tools', 'banterly'); OUT = os.path.join(T, 'out')
APP = os.path.join(ROOT, 'docs', 'english')
REQ = json.load(open(os.path.join(T, 'audit-request.json')))
RUN = REQ.get('run') or datetime.datetime.utcnow().strftime('%Y%m%d-%H%M')
MODEL = REQ.get('model', 'claude-opus-5-5')
SHOTS = os.path.join(OUT, 'shots', RUN)
LOG = {'run': RUN, 'usd': 0.0, 'errors': [], 'parts': {}}
PRICE = {'claude-opus-5-5': (4.0, 20.0), 'claude-sonnet-5-5': (2.0, 10.0)}

import anthropic
CL = anthropic.Anthropic(api_key=os.environ['ANTHROPIC_API_KEY'], max_retries=4, timeout=1200)

def ask(system, content, max_tokens=24000, tag='', tools=None):
    kw = dict(model=MODEL, max_tokens=max_tokens, system=system, messages=[{'role': 'user', 'content': content}])
    if tools: kw['tools'] = tools
    with CL.messages.stream(**kw) as s:
        msg = s.get_final_message()
    u = msg.usage; pi, po = PRICE.get(MODEL, (4.0, 20.0))
    usd = (u.input_tokens * pi + u.output_tokens * po) / 1e6
    st = getattr(u, 'server_tool_use', None)
    if st and getattr(st, 'web_search_requests', 0): usd += st.web_search_requests * 0.01
    LOG['usd'] += usd
    print(f'[{tag}] in={u.input_tokens} out={u.output_tokens} usd={usd:.2f} stop={msg.stop_reason}', flush=True)
    return ''.join(b.text for b in msg.content if getattr(b, 'type', '') == 'text')

ROLE = """You are a senior product auditor for consumer language-learning apps. You have shipped apps that
compete with Duolingo, Busuu, Memrise, Babbel, and AI speaking apps (Speak, Praktika, ELSA).
You are reviewing BANTERLY, a new English speaking-practice app, before it goes to the App Store and Play Store.
Be honest and specific. Do not praise to be nice. Every issue must name WHERE it is (screen, function, unit id, line)
and a CONCRETE fix a developer can do. Judge against what top competitors actually ship.

About Banterly:
- Learners: adults stuck at A2-B1 who can read English but freeze when speaking. Course covers A2 to C2 (A1 later).
- Course shape: level > chapters > units. Each unit = 5 short lessons (8 core steps, about 5 min, plus an optional 4-step extra practice and a speed round) + a story + practice tasks + a checkpoint. Learners can test out of a unit and go to the calls; quiet mode lets them do speaking steps silently.
  Every lesson mixes listening (gist), noticing, saying phrases aloud (speech recognition), choosing the best reply,
  fixing/building sentences, review, a role-play read, a live role-play, and a 'make it mine' step.
- Mascot and AI voice coach: Banty (coral). Talk tab = live voice calls with Banty (ElevenLabs agent), modes like
  small talk, job interview, humour, dating conversations.
- Design rules from the redesign plan: one clear next step on every screen, short lessons (5-8 min), speaking in
  every lesson, instant friendly feedback, a visible path with lesson numbers, 'You can now...' can-do statement
  after each lesson, healthy streaks (no guilt), coral brand #FF6B4A, Nunito font, 4 tabs: Learn, Review, Talk, Me.
- Today it is a single-file installable web app (PWA) hosted on GitHub Pages. Plan: wrap it for iOS/Android,
  add accounts and a subscription later. Accounts, payments and a server do not exist yet; say what is needed.
- The app is in personal testing now. Judge it as a product that must be launch-ready in about 6 months."""
DEFERRED = REQ.get('deferred', ['user accounts and cloud sync', 'privacy policy, consent and data deletion',
  'price, free tier and in-app purchases', 'server that gives short-lived voice-call tokens and minute limits',
  'native iOS/Android wrapper (Capacitor)'])
ROLE += ('\nThe owner already planned these for the pre-launch stage, so do NOT list them as issues again '
         '(only mention them in the final checklist): ' + '; '.join(DEFERRED) + '.')
PREV = ''
_prev = sorted(f for f in os.listdir(OUT) if f.startswith('audit-') and f.endswith('.md') and f != f'audit-{RUN}.md') if os.path.isdir(OUT) else []
if not REQ.get('previous') and _prev: REQ['previous'] = _prev[-1]
if REQ.get('previous') and os.path.exists(os.path.join(OUT, REQ['previous'])):
    PREV = open(os.path.join(OUT, REQ['previous'])).read()[:30000]

ISSUE_FMT = """Return ONLY JSON (no prose before or after) in this shape:
{"summary": "3-5 sentences", "scores": {"<area>": {"score": 0-10, "why": "one sentence"}},
 "strengths": ["..."],
 "issues": [{"id": "X1", "priority": "P0|P1|P2", "area": "...", "where": "...", "problem": "...",
             "fix": "concrete fix", "effort": "S|M|L", "evidence": "for code issues: a short exact piece of the code (copied, under 120 characters)"}]}
P0 = broken, blocks a learner, data loss, security/privacy risk, or a store-rejection risk.
P1 = clearly below competitors and hurts learning, retention or trust. P2 = polish."""

def parse(text):
    t = text.strip(); m = re.search(r'```(?:json)?\s*([\s\S]*?)```', t)
    if m: t = m.group(1)
    i, j = t.find('{'), t.rfind('}')
    return json.loads(t[i:j + 1])

def ask_json(system, content, max_tokens, tag, tools=None):
    t = ask(system, content, max_tokens, tag, tools)
    try: return parse(t)
    except Exception:
        t2 = ask('Return only valid JSON.', 'Turn this into ONE valid JSON object with the same content, nothing else:\n' + t[-60000:], 32000, tag + '-json')
        return parse(t2)

def run_part(name, fn):
    try:
        t0 = time.time(); r = fn(); LOG['parts'][name] = r
        print(f'== {name} done in {time.time()-t0:.0f}s', flush=True)
    except Exception as e:
        LOG['errors'].append(f'{name}: {e!r}'[:1500]); print('ERROR', name, e, flush=True); LOG['parts'][name] = None

# ---------- 1. code ----------
def part_code():
    src = open(os.path.join(APP, 'index.html')).read()
    sw = open(os.path.join(APP, 'sw.js')).read() if os.path.exists(os.path.join(APP, 'sw.js')) else ''
    man = open(os.path.join(APP, 'manifest.webmanifest')).read() if os.path.exists(os.path.join(APP, 'manifest.webmanifest')) else ''
    q = f"""Review the full source of the app (one HTML file with CSS and JS), its service worker and manifest.
Look for: real bugs (state, progress saving, resume after reload, unit switching, offline/caching, speech
recognition fallbacks on iPhone Safari and Android Chrome, audio playback), confusing UX in the flow,
accessibility (tap targets, contrast, labels, reduced motion), performance on a mid-range phone,
security/privacy (exposed keys or agent ids, data sent anywhere, localStorage), and what must change to pass
Apple App Store and Google Play review as a wrapped web app (minimum functionality, privacy labels, microphone
permission text, account deletion once accounts exist, subscriptions via in-app purchase).
Areas to score: code_quality, reliability, accessibility, performance, privacy_security, store_readiness.
{ISSUE_FMT}

<sw.js>\n{sw}\n</sw.js>\n<manifest>\n{man}\n</manifest>\n<index.html>\n{src}\n</index.html>"""
    r = ask_json(ROLE, q, 32000, 'code')
    norm = lambda x: re.sub(r'\s+', '', x or '')
    S = norm(src)
    for it in r.get('issues', []):
        ev = norm(it.get('evidence'))
        it['verified'] = bool(ev) and ev[:100] in S
    r['unverified'] = [it['id'] for it in r.get('issues', []) if not it['verified']]
    return r

# ---------- 2. design from screenshots ----------
def img_block(p):
    from PIL import Image
    im = Image.open(p).convert('RGB')
    if im.width > 400: im = im.resize((390, int(im.height * 390 / im.width)))
    if im.height > 1800: im = im.crop((0, 0, im.width, 1800))
    b = io.BytesIO(); im.save(b, 'JPEG', quality=82)
    return {'type': 'image', 'source': {'type': 'base64', 'media_type': 'image/jpeg', 'data': base64.b64encode(b.getvalue()).decode()}}

def part_design():
    files = sorted(glob.glob(os.path.join(SHOTS, '*.png')))
    if not files: raise RuntimeError('no screenshots')
    content = []
    for f in files:
        content.append({'type': 'text', 'text': 'Screenshot: ' + os.path.basename(f)[:-4]})
        content.append(img_block(f))
    errs = open(os.path.join(SHOTS, 'errors.txt')).read() if os.path.exists(os.path.join(SHOTS, 'errors.txt')) else ''
    content.append({'type': 'text', 'text': f"""These are iPhone-size (390x844) screenshots of a brand-new learner's first session:
onboarding, home path, a lesson (question, wrong and right feedback, speaking step), lesson complete, Talk tab,
a live call with Banty (call audio is mocked in the test), Review, Me, and the All levels card.
Page errors during the run: {errs or 'none'}.
Judge the visual design and UX against Duolingo, Busuu, Memrise and Speak screen by screen: clarity of the next
step, hierarchy, consistency, typography, spacing, colour use, delight and feeling of progress, empty states,
trust, and whether a new user would understand what to do in 3 seconds. Point to the exact screenshot name.
Areas to score: first_impression, onboarding, lesson_ux, feedback_and_delight, progress_and_motivation,
talk_experience, visual_consistency.
{ISSUE_FMT}"""})
    return ask_json(ROLE, content, 32000, 'design')

# ---------- 3. content ----------
def part_content():
    cd = os.path.join(APP, 'course')
    cmap = open(os.path.join(cd, 'map.json')).read()
    ids = json.load(open(os.path.join(cd, 'units', 'index.json')))
    ids = [i for i in ids if os.path.exists(os.path.join(cd, 'units', i + '.json'))]
    random.seed(RUN); by = {}
    for i in ids: by.setdefault(i[:2], []).append(i)
    pick = []
    for lv, lst in sorted(by.items()):
        pick += random.sample(lst, min(REQ.get('units_per_level', 2), len(lst)))
    units = ''.join(f'<unit id="{i}">\n' + open(os.path.join(cd, 'units', i + '.json')).read() + '\n</unit>\n' for i in pick)
    q = f"""Here is the course map for every level and {len(pick)} full units (of {len(ids)} written so far: {', '.join(ids)}).
Check like a senior ELT editor with Cambridge/CEFR experience: is each level's grammar and vocabulary right for
its CEFR band, does difficulty rise unit by unit, are topics useful for adults and general (no personal data,
no culture-specific or risky content), is anything repeated too much (the same question stem, the same phrase),
are the correct answers really correct and the wrong options clearly wrong, is the speaking practice enough,
and is the course big enough to compete with Busuu/Babbel (hours of study per level).
Areas to score: cefr_fit, progression, accuracy, variety, speaking_focus, course_size.
{ISSUE_FMT}

<map>\n{cmap}\n</map>\n{units}"""
    r = ask_json(ROLE, q, 48000, 'content'); r['sampled'] = pick; r['written'] = len(ids)
    return r

# ---------- 4. market ----------
def part_market():
    q = f"""Research what the leading apps ship TODAY (Duolingo, Busuu, Memrise, Babbel, Speak, Praktika, ELSA Speak,
Cambly): their speaking/AI features, lesson format, motivation systems, pricing in Canada/US, free tier, and what
reviewers complain about. Then say where Banterly can win (a sharp position) and what features it is missing that
users now expect. Areas to score: feature_parity, differentiation, pricing_position.
{ISSUE_FMT} Add a field "competitors": [{{"name": "...", "price": "...", "speaking": "...", "weak_spot": "..."}}]."""
    tools = [{'type': 'web_search_20250305', 'name': 'web_search', 'max_uses': 10}]
    try:
        return ask_json(ROLE, q, 16000, 'market', tools)
    except Exception as e:
        LOG['errors'].append(f'market with search failed, retried without: {e!r}'[:500])
        return ask_json(ROLE, q + '\n(No web access: use what you know and say how current it is.)', 16000, 'market-nosearch')

# ---------- 5. final ----------
def part_final():
    parts = {k: v for k, v in LOG['parts'].items() if v}
    q = f"""Four auditors reviewed Banterly (code, design from screenshots, course content, market).
Their findings as JSON:\n{json.dumps(parts, ensure_ascii=False)[:180000]}
Code issues with "verified": false had evidence that was NOT found in the source: treat them as doubtful and
leave them out unless another auditor confirms them.
{('PREVIOUS AUDIT REPORT (compare: list what is now fixed in "fixed_since_last", and do not repeat fixed items):\n' + PREV) if PREV else ''}
Merge them into ONE final audit. Remove duplicates, keep the strongest evidence, re-rank by impact on a
learner's success and on launch. Then write the report in simple English (the owner speaks English as a
second language): short sentences, no jargon without a short explanation.
Return ONLY JSON:
{{"verdict": "2-3 sentences: can it compete today, and what it needs",
 "overall": 0-10,
 "scorecard": [{{"area": "...", "banterly": 0-10, "duolingo": 0-10, "busuu": 0-10, "speak": 0-10, "note": "..."}}],
 "win_position": "one paragraph",
 "fix_now": [{{"id": "F1", "priority": "P0|P1", "title": "...", "where": "...", "fix": "...", "effort": "S|M|L"}}],
 "fix_later": [{{"id": "L1", "priority": "P1|P2", "title": "...", "fix": "..."}}],
 "before_launch": ["checklist item", "..."],
 "keep": ["strengths to protect"], "fixed_since_last": ["..."]}}"""
    return ask_json(ROLE, q, 24000, 'final')

def md(f):
    L = [f"# Banterly audit — {RUN}", '', f"**Overall: {f.get('overall')}/10**", '', f.get('verdict', ''), '',
         '## Scorecard', '', '| Area | Banterly | Duolingo | Busuu | Speak | Note |', '|---|---|---|---|---|---|']
    for s in f.get('scorecard', []):
        L.append(f"| {s.get('area')} | {s.get('banterly')} | {s.get('duolingo')} | {s.get('busuu')} | {s.get('speak')} | {s.get('note','')} |")
    L += ['', '## Where Banterly can win', '', f.get('win_position', ''), '', '## Fix now', '']
    for i in f.get('fix_now', []):
        L.append(f"- **{i.get('id')} [{i.get('priority')}, {i.get('effort')}] {i.get('title')}** — {i.get('where','')}. Fix: {i.get('fix')}")
    L += ['', '## Fix later', '']
    for i in f.get('fix_later', []): L.append(f"- **{i.get('id')} [{i.get('priority')}] {i.get('title')}** — {i.get('fix')}")
    L += ['', '## Before launch', ''] + [f'- [ ] {x}' for x in f.get('before_launch', [])]
    if f.get('fixed_since_last'): L += ['', '## Fixed since last audit', ''] + [f'- {x}' for x in f['fixed_since_last']]
    L += ['', '## Keep', ''] + [f'- {x}' for x in f.get('keep', [])]
    L += ['', f"_Cost: ${LOG['usd']:.2f}. Errors: {len(LOG['errors'])}_"]
    return '\n'.join(L)

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    jobs = {'code': part_code, 'design': part_design, 'content': part_content, 'market': part_market}
    with cf.ThreadPoolExecutor(4) as ex:
        list(ex.map(lambda kv: run_part(*kv), jobs.items()))
    run_part('final', part_final)
    json.dump(LOG, open(os.path.join(OUT, f'audit-{RUN}.json'), 'w'), indent=1, ensure_ascii=False)
    if LOG['parts'].get('final'):
        open(os.path.join(OUT, f'audit-{RUN}.md'), 'w').write(md(LOG['parts']['final']))
    print(f"TOTAL usd={LOG['usd']:.2f} errors={LOG['errors']}", flush=True)
