"""Banterly report fixer. Runs in GitHub Actions when an issue titled "[App report] ..." is opened
(from the app's Report a problem button). It reads the report, finds the cause in the app,
makes the smallest safe fix, runs the app tests, pushes a branch and asks Osama to approve.
It never merges. Env: ANTHROPIC_API_KEY, GH_TOKEN, ISSUE_NUMBER, GITHUB_REPOSITORY."""
import json, os, re, sys, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
T = os.path.join(ROOT, 'tools', 'banterly'); APP = os.path.join(ROOT, 'docs', 'english')
N = os.environ['ISSUE_NUMBER']; REPO = os.environ.get('GITHUB_REPOSITORY', '')
MODEL = 'claude-opus-5-5'
import anthropic
CL = anthropic.Anthropic(api_key=os.environ['ANTHROPIC_API_KEY'], max_retries=4, timeout=1200)
USD = [0.0]

def ask(system, content, max_tokens=32000):
    with CL.messages.stream(model=MODEL, max_tokens=max_tokens, system=system, messages=[{'role': 'user', 'content': content}]) as s:
        m = s.get_final_message()
    USD[0] += (m.usage.input_tokens * 4 + m.usage.output_tokens * 20) / 1e6
    return ''.join(b.text for b in m.content if getattr(b, 'type', '') == 'text')

def parse(t):
    m = re.search(r'```(?:json)?\s*([\s\S]*?)```', t); t = m.group(1) if m else t
    return json.loads(t[t.find('{'):t.rfind('}') + 1])

def sh(*a, check=False):
    return subprocess.run(list(a), cwd=ROOT, capture_output=True, text=True, check=check)

def comment(text):
    sh('gh', 'issue', 'comment', N, '--body', text)

def run_tests():
    p = subprocess.run([sys.executable, os.path.join(T, 'tests', 'run_tests.py')], cwd=ROOT, capture_output=True, text=True, timeout=1800)
    return p.returncode == 0, (p.stdout + p.stderr)[-4000:]

def main():
    issue = json.loads(sh('gh', 'issue', 'view', N, '--json', 'title,body').stdout)
    report = (issue['title'] + '\n\n' + (issue['body'] or ''))[:12000]
    path = os.path.join(APP, 'index.html'); swp = os.path.join(APP, 'sw.js')
    base = open(path).read(); sw = open(swp).read()
    rules = ("You fix bugs in BANTERLY, a single-file English-speaking web app used mostly on iPhone Safari "
             "(installed to the home screen) and Android Chrome. Think about real-phone behaviour: iPhone silent switch "
             "and audio sessions, speech recognition sending results twice, user-gesture rules for sound, WebRTC calls. "
             "Keep the current design. Do not break saved progress (localStorage 'ec_state'). Make the smallest safe change. "
             "Never add keys, passwords or personal data. Simple English in all app text.")
    feedback = ''
    for attempt in range(2):
        q = f"""A tester sent this report from the app:
{report}

{feedback}
Find the cause in the app source below and fix it.
Return ONLY JSON: {{"cause": "1-2 simple sentences", "edits": [{{"old": "exact unique text from the file", "new": "replacement"}}],
 "summary": "what you changed, simple English", "how_to_check": "what to try on the phone", "confidence": "high|medium|low"}}
If the report is not a bug (or you cannot find it), return {{"cause": "...", "edits": [], "summary": "...", "how_to_check": "", "confidence": "low"}}.

App source:
{base}"""
        try:
            r = parse(ask(rules, q))
        except Exception as e:
            feedback = f'Your last answer was not valid JSON ({e}).'; continue
        if not r.get('edits'):
            comment(f"**Report checker:** {r.get('cause','')}\n\n{r.get('summary','')}\n\nNo change made. Cost ${USD[0]:.2f}.")
            return
        new = base
        try:
            for e in r['edits']:
                if new.count(e['old']) != 1: raise ValueError(f"text found {new.count(e['old'])} times: {e['old'][:80]!r}")
                new = new.replace(e['old'], e['new'])
        except Exception as e:
            feedback = f'Your edit failed: {e}. Copy the old text exactly.'; continue
        open(path, 'w').write(new)
        m = re.search(r'banterly-v(\d+)', sw)
        if m: open(swp, 'w').write(sw.replace(m.group(0), f'banterly-v{int(m.group(1)) + 1}'))
        ok, log = run_tests()
        if not ok:
            open(path, 'w').write(base); open(swp, 'w').write(sw)
            feedback = 'Your change made the app tests fail:\n' + log[-2500:]; continue
        br = f'fix/report-{N}'
        sh('git', 'config', 'user.name', 'banterly-bot'); sh('git', 'config', 'user.email', 'banterly-bot@users.noreply.github.com')
        sh('git', 'checkout', '-B', br); sh('git', 'add', 'docs/english/index.html', 'docs/english/sw.js')
        sh('git', 'commit', '-m', f"Fix app report #{N}: {r.get('summary','')[:60]}"); sh('git', 'push', '-f', 'origin', br)
        body = (f"Fixes #{N}\n\n**Cause:** {r.get('cause','')}\n\n**What changed:** {r.get('summary','')}\n\n"
                f"**Try it on your phone after merging:** {r.get('how_to_check','')}\n\nAll app tests passed. Merge = approve, Close = reject.")
        p = sh('gh', 'pr', 'create', '--base', 'main', '--head', br, '--title', f"Fix: {issue['title'].replace('[App report] ','')[:70]}", '--body', body)
        link = p.stdout.strip() if p.returncode == 0 else f'https://github.com/{REPO}/compare/main...{br}?expand=1'
        comment(f"**Report checker:** {r.get('cause','')}\n\n{r.get('summary','')}\n\nFix ready for your approval: {link}\n\n(confidence: {r.get('confidence','')}, cost ${USD[0]:.2f})")
        return
    comment(f"**Report checker:** I could not make a safe fix for this one. Claude will look at it in the next session.\n\n{feedback[:1500]}\n\nCost ${USD[0]:.2f}.")

if __name__ == '__main__':
    main()
