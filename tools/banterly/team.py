"""Banterly weekly agent team. Runs in GitHub Actions (banterly-team.yml).
Agents, in order:
  1. research  - searches the web: competitor news, what learners praise and hate in other English apps, ad and content trends.
  2. advisor   - reads research + the latest audit + the latest learner test + the launch plan facts and picks this week's
                 top product change and top growth actions.
  3. coder     - makes the product change on a new branch, runs the app tests, and opens a pull request.
                 It NEVER merges. Osama approves (merges) or closes it.
  4. marketing - writes this week's content pack: short video scripts, post drafts, forum answers, store text ideas, ad ideas.
                 Drafts only. Nothing is posted and no money is spent until Osama approves and the accounts exist.
  5. report    - one short weekly report in simple English (also opened as a GitHub issue so Osama gets a notification).
Reads tools/banterly/team-request.json. Writes tools/banterly/out/team-<run>/*.md and .json"""
import json, os, re, sys, time, glob, datetime, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import appsrc
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
T = os.path.join(ROOT, 'tools', 'banterly'); OUTROOT = os.path.join(T, 'out')
APP = os.path.join(ROOT, 'docs', 'english')
REQ = json.load(open(os.path.join(T, 'team-request.json')))
RUN = REQ.get('run') or datetime.datetime.utcnow().strftime('%Y%m%d')
OUT = os.path.join(OUTROOT, f'team-{RUN}'); os.makedirs(OUT, exist_ok=True)
MODEL = REQ.get('model', 'claude-opus-5-5')
BUDGET = float(REQ.get('max_usd', 25))          # hard stop for one weekly run
AGENTS = REQ.get('agents', ['research', 'advisor', 'coder', 'marketing', 'report'])
LOG = {'run': RUN, 'usd': 0.0, 'errors': [], 'done': []}
PRICE = {'claude-opus-5-5': (4.0, 20.0), 'claude-sonnet-5-5': (2.0, 10.0)}

import anthropic
CL = anthropic.Anthropic(api_key=os.environ['ANTHROPIC_API_KEY'], max_retries=4, timeout=1200)

class OverBudget(Exception): pass

def ask(system, content, max_tokens=16000, tag='', tools=None, model=None):
    if LOG['usd'] >= BUDGET: raise OverBudget(f'budget ${BUDGET} reached')
    m = model or MODEL
    kw = dict(model=m, max_tokens=max_tokens, system=system, messages=[{'role': 'user', 'content': content}])
    if tools: kw['tools'] = tools
    with CL.messages.stream(**kw) as s:
        msg = s.get_final_message()
    u = msg.usage; pi, po = PRICE.get(m, (4.0, 20.0))
    usd = (u.input_tokens * pi + u.output_tokens * po) / 1e6
    st = getattr(u, 'server_tool_use', None)
    if st and getattr(st, 'web_search_requests', 0): usd += st.web_search_requests * 0.01
    LOG['usd'] += usd
    print(f'[{tag}] in={u.input_tokens} out={u.output_tokens} usd={usd:.2f} total={LOG["usd"]:.2f}', flush=True)
    return ''.join(b.text for b in msg.content if getattr(b, 'type', '') == 'text')

def parse(text):
    t = text.strip(); m = re.search(r'```(?:json)?\s*([\s\S]*?)```', t)
    if m: t = m.group(1)
    i, j = t.find('{'), t.rfind('}')
    return json.loads(t[i:j + 1])

def ask_json(system, content, max_tokens, tag, tools=None):
    t = ask(system, content, max_tokens, tag, tools)
    try: return parse(t)
    except Exception:
        return parse(ask('Return only valid JSON.', 'Turn this into ONE valid JSON object with the same content:\n' + t[-60000:], 24000, tag + '-json'))

def save(name, text):
    open(os.path.join(OUT, name), 'w').write(text)

def latest(prefix, ext='.md', limit=30000):
    fs = sorted(glob.glob(os.path.join(OUTROOT, prefix + '*' + ext)), key=os.path.getmtime)
    return (os.path.basename(fs[-1]), open(fs[-1]).read()[:limit]) if fs else ('', '')

def prev_team(limit=12000):
    ds = sorted(d for d in glob.glob(os.path.join(OUTROOT, 'team-*')) if os.path.isdir(d) and not d.endswith(f'team-{RUN}'))
    if not ds: return ''
    f = os.path.join(ds[-1], 'report.md')
    return open(f).read()[:limit] if os.path.exists(f) else ''

ABOUT = """BANTERLY is a new English speaking-practice app for adults who can read English but freeze when speaking.
Course A1 to C2: levels > chapters > units; each unit has 5 short lessons (about 5 minutes, 8 steps), a story,
practice, a checkpoint and live voice calls with Banty, the coral mascot and AI voice coach (small talk, job interview,
humour, dating conversation, Life in North America). North American English. Installable web app today; iPhone and
Android store versions, accounts and a subscription are planned before launch (planned public launch: autumn 2027,
soft launch summer 2027). Planned price: about CA$17.99/month or CA$94.99/year with a 7-day free trial and a free tier.
Main competitors: Duolingo, Busuu, Babbel, Memrise, Speak, Praktika, ELSA Speak, Cambly.
The founder works alone and on a small budget, with AI agents doing most of the work."""

RULES = """Rules for every agent (never break them):
- Keep the app general. Never use the founder's personal information. Never invent facts, numbers, reviews or quotes.
- No fake accounts, fake reviews, fake learners or sock-puppet posts. Every post, forum answer or ad says it is from Banterly.
- Follow each platform's rules (Reddit, Quora, TikTok, Instagram, YouTube, App Store, Google Play).
- No money is spent and nothing is posted or published without the founder's approval.
- Never touch API keys, passwords or payment details.
- Write in simple English (the founder's second language): short sentences, common words."""

# ---------------- 1. research ----------------
def research():
    tools = [{'type': 'web_search_20250305', 'name': 'web_search', 'max_uses': int(REQ.get('searches', 15))}]
    q = f"""{ABOUT}

You are the research agent. Search the web for fresh, real information (prefer the last 3 months) on:
1. What learners praise and complain about in English speaking apps (Duolingo, Speak, Praktika, ELSA, Busuu, Cambly) -
   app store reviews, Reddit threads, articles. Give the patterns, not long quotes.
2. New features, prices or launches by these competitors.
3. What kind of short videos and ads work now for language and English-learning apps (TikTok, Instagram, YouTube Shorts).
4. Where adult English learners ask questions online (subreddits, forums, communities) and what they ask most.
5. One or two new ideas from outside language apps that could help learners keep a daily habit.
For each finding give the source link. Mark anything you are not sure about.
Return markdown with sections 1-5 and a final section 'Top 5 takeaways for Banterly'."""
    r = ask('You are a careful market researcher. Cite sources with links. ' + RULES, q, 16000, 'research', tools)
    save('research.md', r); return r

def findings():
    try: L = [x for x in json.load(open(os.path.join(T, 'findings.json'))) if x.get('status') == 'open']
    except Exception: return []
    return sorted(L, key=lambda x: x.get('p', 'P9'))

# ---------------- 2. advisor ----------------
def advisor(res):
    an, audit = latest('audit-'); ln, learner = latest('learner-test-')
    q = f"""{ABOUT}

You are the advisor. Pick what the team does THIS WEEK. Think like a strong product lead at a top language app.

This week's research:
{res[:30000]}

Latest app audit ({an}):
{audit}

Latest fake-learner test ({ln}):
{learner}

OPEN FINDINGS (nothing may be forgotten; your product change should fix one of these, P0 first, unless you explain why not):
{json.dumps(findings())}

Last week's team report (avoid repeating work that was already done or rejected):
{prev_team() or '(first week)'}

Return ONLY JSON:
{{"product_change": {{"title": "short", "why": "2 sentences", "what": "exact change a developer can make in the single-file app
   docs/english/index.html (one change, small enough to do safely in one pull request, testable)",
   "done_when": "how to check it works"}},
 "backup_change": {{same shape, used if the first one fails}},
 "growth_actions": [{{"action": "...", "who": "agent or founder", "why": "..."}}],   (3 to 5 items)
 "content_theme": "theme for this week's videos and posts",
 "founder_todo": ["at most 3 things only the founder can do this week, in simple English"],
 "risks": ["..."]}}
The product change must improve learning, the first days of a new learner, or keeping learners coming back.
Do not choose things that need accounts, payments or a server (they are planned later)."""
    r = ask_json('You are a senior product and growth advisor. ' + RULES, q, 12000, 'advisor')
    save('advisor.json', json.dumps(r, indent=1)); return r

# ---------------- 3. coder ----------------
def git(*a, check=True):
    return subprocess.run(['git', *a], cwd=ROOT, check=check, capture_output=True, text=True)

def run_tests():
    p = subprocess.run([sys.executable, os.path.join(T, 'tests', 'run_tests.py')], cwd=ROOT, capture_output=True, text=True, timeout=2400, env=dict(os.environ, VISUAL_SOFT='1'))
    return p.returncode == 0, (p.stdout + p.stderr)[-6000:]

def apply_edits(src, edits):
    for e in edits:
        old, new = e.get('old', ''), e.get('new', '')
        n = src.count(old)
        if not old or n != 1: raise ValueError(f'edit text found {n} times: {old[:100]!r}')
        src = src.replace(old, new)
    return src

def coder(adv):
    snap = appsrc.snapshot(); sw = os.path.join(APP, 'sw.js'); base_sw = open(sw).read()
    result = {'status': 'not started'}
    for key in ('product_change', 'backup_change'):
        ch = adv.get(key)
        if not ch: continue
        feedback = ''
        for attempt in range(2):
            q = f"""You are the coder for BANTERLY. The app source is split into files (marked === FILE: path ===); they are joined in order into one web page. Make this ONE change:
{json.dumps(ch, indent=1)}
{feedback}
Rules: keep the current design (Look A: Plus Jakarta Sans, violet-to-peach background, glass cards, Banty coral).
Do not break existing features, saved progress (localStorage 'ec_state') or tests. Simple English in all app text.
Keep the change as small as possible. Each "old" text must appear exactly once in all files together.
Return ONLY JSON: {{"edits": [{{"old": "exact text copied from a file, unique, 1-30 lines", "new": "replacement"}}],
 "summary": "what you changed, 2-3 simple sentences", "how_to_check": "what the founder should try on his phone"}}

The source:
{appsrc.bundle()}"""
            try:
                r = ask_json('You are a careful senior front-end developer. ' + RULES, q, 32000, f'coder-{key}-{attempt}')
                appsrc.apply_edits(r.get('edits', [])); appsrc.bump_version(); appsrc.build()
            except OverBudget: raise
            except Exception as e:
                appsrc.restore(snap); open(sw, 'w').write(base_sw)
                feedback = f'Your last answer failed: {e}. Copy the old text exactly.'; continue
            ok, log = run_tests()
            if ok:
                result = {'status': 'ready', 'change': ch, 'summary': r.get('summary', ''), 'how_to_check': r.get('how_to_check', ''), 'edits': len(r.get('edits', []))}
                return open_pr(result)
            appsrc.restore(snap); open(sw, 'w').write(base_sw); appsrc.build()
            feedback = 'Your last change made the app tests fail. Test log:\n' + log[-3000:]
            result = {'status': 'tests failed', 'change': ch, 'log': log[-1500:]}
    return result

def open_pr(res):
    if not REQ.get('open_pr', True) or not os.environ.get('GH_TOKEN'):
        res['status'] = 'ready (no pull request: off or no token)'; return res
    br = f'team/{RUN}'
    git('config', 'user.name', 'banterly-bot'); git('config', 'user.email', 'banterly-bot@users.noreply.github.com')
    git('checkout', '-B', br)
    git('add', 'app', 'docs/english/index.html', 'docs/english/sw.js')
    git('commit', '-m', f"team {RUN}: {res['change'].get('title','change')}")
    git('push', '-f', 'origin', br)
    body = (f"**What changed:** {res['summary']}\n\n**Why:** {res['change'].get('why','')}\n\n"
            f"**Try it:** {res['how_to_check']}\n\nAll app tests passed. Merge = approve. Close = reject.\n\n"
            f"_Made by the Banterly coder agent (weekly run {RUN})._")
    p = subprocess.run(['gh', 'pr', 'create', '--base', 'main', '--head', br, '--title', f"Banterly: {res['change'].get('title','weekly change')}", '--body', body],
                       cwd=ROOT, capture_output=True, text=True)
    res['pr'] = (p.stdout or p.stderr).strip()
    git('checkout', 'main', check=False)
    if p.returncode == 0: res['status'] = 'pull request waiting for approval'
    else:
        repo = os.environ.get('GITHUB_REPOSITORY', '')
        res['status'] = 'branch ready, waiting for approval'
        res['pr'] = f'https://github.com/{repo}/compare/main...{br}?expand=1 (GitHub did not let the bot open the pull request: {res["pr"][:200]})'
    return res

# ---------------- 4. marketing ----------------
def marketing(res, adv):
    q = f"""{ABOUT}

You are the marketing agent. This week's theme: {adv.get('content_theme', 'speaking without freezing')}
Growth actions from the advisor: {json.dumps(adv.get('growth_actions', []))}
Research notes: {res[:15000]}

Write this week's content pack in markdown (drafts for approval):
1. 5 short vertical video scripts (20-40 seconds): hook in the first 2 seconds, Banty and a learner situation,
   one useful English phrase, a soft call to action. Add a one-line visual description for each scene, ready for
   image/video generation (warm hand-drawn storybook style, coral/cream/teal).
2. 3 Instagram/TikTok captions with hashtags.
3. 3 helpful forum answers for real, common questions adult English learners ask (say the question, then the answer;
   the answer must be useful on its own and say 'I work on Banterly' if the app is mentioned at all).
4. 2 ad ideas (one TikTok, one Meta) with hook, body, call to action - for later, when the app is live.
5. App store text idea: a 30-character subtitle and 3 screenshot captions.
Keep everything honest: no fake results, no 'fluent in 7 days', no fake testimonials."""
    r = ask('You are a creative but honest growth marketer for consumer apps. ' + RULES, q, 14000, 'marketing')
    save('marketing.md', r); return r

# ---------------- 5. report ----------------
def report(adv, code, mk):
    lines = [f'# Banterly weekly team report — {RUN}', '',
             f"**Cost of this run:** ${LOG['usd']:.2f} (limit ${BUDGET:.0f})", '']
    op = findings()
    if op:
        lines += [f'## Known problems not fixed yet: {len(op)}'] + [f"- **{x['p']}** {x['title']} (since {x['first_seen']}, found by {x['found_by']})" for x in op if x['p'] == 'P0'] + ['- The full list is in tools/banterly/findings.json', '']
    if code:
        lines += ['## App change', f"- Status: **{code.get('status')}**"]
        if code.get('change'): lines.append(f"- Change: {code['change'].get('title','')} — {code['change'].get('why','')}")
        if code.get('summary'): lines.append(f"- What changed: {code['summary']}")
        if code.get('how_to_check'): lines.append(f"- Try it: {code['how_to_check']}")
        if code.get('pr'): lines.append(f"- Pull request: {code['pr']}")
        lines.append('')
    if adv:
        lines += ['## Growth actions this week'] + [f"- {g.get('action')} ({g.get('who')})" for g in adv.get('growth_actions', [])] + ['']
        lines += ['## Only you (founder) can do'] + [f'- [ ] {t}' for t in adv.get('founder_todo', [])] + ['']
        if adv.get('risks'): lines += ['## Watch out'] + [f'- {t}' for t in adv['risks']] + ['']
    lines += ['## Files', f'- Research: tools/banterly/out/team-{RUN}/research.md',
              f'- Content pack (drafts, not posted): tools/banterly/out/team-{RUN}/marketing.md']
    if LOG['errors']: lines += ['', '## Problems'] + [f'- {e}' for e in LOG['errors']]
    txt = '\n'.join(lines); save('report.md', txt)
    if os.environ.get('GH_TOKEN') and REQ.get('issue', True):
        subprocess.run(['gh', 'issue', 'create', '--title', f'Banterly weekly report {RUN}', '--body', txt], cwd=ROOT)
    return txt

def step(name, fn, *a):
    if name not in AGENTS: return None
    try:
        r = fn(*a); LOG['done'].append(name); return r
    except Exception as e:
        LOG['errors'].append(f'{name}: {e!r}'[:800]); print('ERROR', name, e, flush=True); return None

if __name__ == '__main__':
    res = step('research', research) or ''
    adv = step('advisor', advisor, res) or {}
    code = step('coder', coder, adv) if adv else None
    mk = step('marketing', marketing, res, adv) or ''
    step('report', report, adv, code, mk)
    save('log.json', json.dumps(LOG, indent=1))
    print(json.dumps(LOG, indent=1))
