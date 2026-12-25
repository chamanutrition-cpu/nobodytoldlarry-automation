"""Lumbli call checker. Reads real Lumbli calls from ElevenLabs and flags problems.
Rule checks (free): hello cut off, Lumbli talking too long, slow replies, very short calls, learner confusion, tool errors.
AI check (Claude Sonnet, small cost): coaching quality per call (level fit, corrections, tone).
Writes tools/banterly/out/calls-<date>.md/.json and opens a GitHub issue when something needs fixing.
Env: ELEVENLABS_API_KEY, ANTHROPIC_API_KEY (optional), GH_TOKEN (optional). Reads tools/banterly/call-check.json."""
import json, os, re, sys, time, datetime, subprocess, urllib.request
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
T = os.path.join(ROOT, 'tools', 'banterly'); OUT = os.path.join(T, 'out')
CFG = json.load(open(os.path.join(T, 'call-check.json'))) if os.path.exists(os.path.join(T, 'call-check.json')) else {}
AGENT = CFG.get('agent_id', 'agent_2201m9b26zkzfq1r03jc805j19jc')
HOURS = float(CFG.get('hours', 26))
KEY = os.environ['ELEVENLABS_API_KEY']
DAY = datetime.datetime.utcnow().strftime('%Y-%m-%d')

def el(path):
    req = urllib.request.Request('https://api.elevenlabs.io' + path, headers={'xi-api-key': KEY})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read())

def words(t): return len(re.findall(r"[A-Za-z']+", t or ''))

CONFUSED = re.compile(r"\b(what\?|sorry\?|pardon|can you repeat|say (it|that) again|i don'?t understand|too fast|slow(er)? down)\b", re.I)

def check(conv):
    allm = conv.get('transcript', []) or []
    tr = [m for m in allm if (m.get('message') or '').strip()]
    meta = conv.get('metadata', {}) or {}
    dur = meta.get('call_duration_secs') or 0
    issues = []
    agent = [m for m in tr if m.get('role') == 'agent']
    user = [m for m in tr if m.get('role') == 'user']
    if agent and agent[0].get('interrupted') and (agent[0].get('time_in_call_secs') or 0) < 8:
        nxt = next((m for m in tr if m.get('role') == 'user'), None)
        issues.append(('high', 'hello cut off', f"Lumbli's first sentence was interrupted (next user turn at {nxt and nxt.get('time_in_call_secs')}s: {nxt and (nxt.get('message') or '')[:60]!r})"))
    long_turns = [m for m in agent if words(m.get('message')) > 70]
    if long_turns:
        issues.append(('medium', 'Lumbli talks too long', f"{len(long_turns)} turn(s) over 70 words, longest {max(words(m['message']) for m in long_turns)} words"))
    slow = []
    for m in agent:
        mt = ((m.get('conversation_turn_metrics') or {}).get('metrics') or {})
        v = (mt.get('convai_ttf_audio_since_silence') or {}).get('elapsed_time')
        if v is None:
            v = sum((mt.get(k) or {}).get('elapsed_time') or 0 for k in ('convai_llm_service_ttfb', 'convai_tts_service_ttfb'))
        if v and v > 2.5: slow.append(round(v, 1))
    if slow: issues.append(('medium', 'slow replies', f"{len(slow)} reply(ies) took over 2.5s after the learner stopped, slowest {max(slow)}s"))
    if 0 < dur < 40 and len(user) <= 2:
        issues.append(('medium', 'very short call', f'{dur}s with {len(user)} learner turn(s): learner may have given up'))
    conf = [m['message'] for m in user if CONFUSED.search(m.get('message') or '')]
    if len(conf) >= 2: issues.append(('medium', 'learner confused', f'{len(conf)} times, e.g. {conf[0][:60]!r}'))
    for m in allm:
        for tc in m.get('tool_results') or []:
            if tc.get('is_error'): issues.append(('high', 'tool error', f"{tc.get('tool_name')}: {str(tc.get('result_value'))[:100]}"))
    tools = [tc.get('tool_name') for m in allm for tc in (m.get('tool_calls') or [])]
    if dur >= 180 and 'save_session_notes' not in tools:
        issues.append(('medium', 'notes not saved', f'{dur}s call ended without save_session_notes, so no fixes reached the app'))
    return issues, tr, dur

def ai_review(calls):
    if not os.environ.get('ANTHROPIC_API_KEY') or not calls or not CFG.get('ai', True): return None
    import anthropic
    cl = anthropic.Anthropic(api_key=os.environ['ANTHROPIC_API_KEY'], max_retries=3)
    txt = []
    for c in calls[:8]:
        lines = [f"{m.get('time_in_call_secs')}s {m.get('role')}: {(m.get('message') or '')[:400]}" for m in c['tr'][:60]]
        txt.append(f"### call {c['id']} ({c['dur']}s)\n" + '\n'.join(lines))
    q = ("You review calls between Lumbli (an AI English speaking coach in the Lumbli app) and English learners. "
         "For each call say in simple English: did Lumbli match the learner's level, keep turns short, let the learner talk most, "
         "correct gently and usefully, stay safe and kind? List concrete problems with the exact moment, and one fix for Lumbli's prompt "
         "or the app for each. End with 'Top 3 fixes'. Be honest and short.\n\n" + '\n\n'.join(txt))
    m = cl.messages.create(model='claude-sonnet-5-5', max_tokens=4000, messages=[{'role': 'user', 'content': q}])
    return ''.join(b.text for b in m.content if getattr(b, 'type', '') == 'text')

def main():
    since = int(time.time() - HOURS * 3600)
    lst = el(f'/v1/convai/conversations?agent_id={AGENT}&call_start_after_unix={since}&page_size=50').get('conversations', [])
    calls = []
    for c in lst:
        try:
            full = el(f"/v1/convai/conversations/{c['conversation_id']}")
            iss, tr, dur = check(full)
            calls.append({'id': c['conversation_id'], 'title': c.get('call_summary_title', ''), 'dur': dur, 'issues': iss, 'tr': tr})
        except Exception as e:
            print('skip', c.get('conversation_id'), e)
    review = ai_review(calls)
    high = [(c, i) for c in calls for i in c['issues'] if i[0] == 'high']
    md = [f'# Lumbli calls check — {DAY}', '', f'Calls in the last {HOURS:.0f} hours: **{len(calls)}**', '']
    for c in calls:
        md.append(f"## {c['title'] or 'Call'} — {c['dur']}s (`{c['id']}`)")
        md += [f"- **{s}** · {k}: {d}" for s, k, d in c['issues']] or ['- no rule problems']
        md.append('')
    if review: md += ['## Coaching review', review]
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, f'calls-{DAY}.md'), 'w').write('\n'.join(md))
    json.dump([{k: v for k, v in c.items() if k != 'tr'} for c in calls], open(os.path.join(OUT, f'calls-{DAY}.json'), 'w'), indent=1)
    print('\n'.join(md))
    if calls and (high or (review and CFG.get('issue_on_review', False))) and os.environ.get('GH_TOKEN'):
        subprocess.run(['gh', 'issue', 'create', '--title', f'Lumbli calls check {DAY}: {len(high)} problem(s)', '--body', '\n'.join(md)[:60000]], cwd=ROOT)

if __name__ == '__main__':
    main()
