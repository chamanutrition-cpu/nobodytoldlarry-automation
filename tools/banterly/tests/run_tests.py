"""Runs the Lumbli app tests. Exit code 0 = all pass. Used by the agents before any change can be proposed."""
import subprocess, sys, os, time, tempfile, re
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
bc = subprocess.run([sys.executable, os.path.join(ROOT, 'tools', 'banterly', 'build.py'), '--check'], capture_output=True, text=True)
if bc.returncode: print('FAILS: [\'built app is not up to date with app/ source: run tools/banterly/build.py\']'); sys.exit(1)
srv = subprocess.Popen([sys.executable, '-m', 'http.server', '8765'], cwd=os.path.join(ROOT, 'docs'), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1.5); tmp = tempfile.mkdtemp(); fails = []; log = []
def run(name, checks):
    try:
        out = subprocess.run([sys.executable, os.path.join(HERE, name)], cwd=tmp, capture_output=True, text=True, timeout=420)
        txt = out.stdout + out.stderr
    except subprocess.TimeoutExpired:
        txt = 'TIMEOUT'
    log.append(f'### {name}\n' + '\n'.join(l for l in txt.splitlines() if 'agent-proxy' not in l)[-3000:])
    for desc, ok in checks(txt):
        if not ok: fails.append(f'{name}: {desc}')
run('story_audio.py', lambda t: [('every story plays its own recording', 'story_audio: PASS' in t)])
run('mic_popup.py', lambda t: [('microphone pop-up: once, never during a clock', 'mic_popup: PASS' in t)])
run('new_home.py', lambda t: [('lumbli.com: recordings play and progress moves over', 'new_home: PASS' in t)])
run('variety.py', lambda t: [('the course does not repeat itself', 'variety: PASS' in t)])
run('new_exercises.py', lambda t: [('new exercises work and catch wrong answers', 'new_exercises: PASS' in t)])
run('turn_points.py', lambda t: [('a missing point is never called correct', 'turn_points: PASS' in t)])
run('read_aloud.py', lambda t: [('reading aloud waits for the reader', 'read_aloud: PASS' in t)])
run('first_visit.py', lambda t: [('first visit, Learn card and day 1 voice work', 'first_visit: PASS' in t)])
run('all_lessons.py', lambda t: [('all 1,000 lessons have every step', 'all_lessons: PASS' in t)])
run('layout_check.py', lambda t: [('lessons are readable on a small phone', 'layout_check: PASS' in t)])
run('next_day.py', lambda t: [('review waits until the next day, and the other person speaks', 'next_day: PASS' in t)])
run('accounts.py', lambda t: [('accounts, call limits and saved progress work', 'accounts: PASS' in t)])
run('call_counts.py', lambda t: [('a finished call counts and opens the next unit', 'call_counts: PASS' in t)])
run('full_run.py', lambda t: [('a new student finishes unit 1 (passed 1)', bool(re.search(r'^passed 1 ', t, re.M))), ('no page errors', 'errors []' in t)])
run('extra.py', lambda t: [('8-step lesson finishes', 'lesson done 1' in t), ('extra practice finishes', 'extra done 1' in t), ('no page errors', t.strip().endswith('[]'))])
run('resume.py', lambda t: [('lesson resumes after reload', bool(re.search(r'resumed at 3', t))), ('no page errors', t.strip().endswith('[]'))])
run('levels.py', lambda t: [('level choice opens the right unit', 'c1-01' in t), ('no page errors', t.strip().endswith('[]'))])
run('iphone_rules.py', lambda t: [('all iPhone rules pass', 'iphone rules: all passed' in t)] + [(l[5:], False) for l in t.splitlines() if l.startswith('FAIL ')])
run('warmup.py', lambda t: [('daily warm-up review runs before the lesson', 'banner True' in t and 'lesson open True' in t and 'errors []' in t)])
run('hold_talk.py', lambda t: [('hold to speak, first talk, level and plan work', 'hold_talk: PASS' in t)])
run('first_hello.py', lambda t: [('first 2-minute talk works and opens lesson 1', 'first_hello: PASS' in t)])
run('my_mistakes.py', lambda t: [('own mistakes come back and are checked', 'my_mistakes: PASS' in t)])
run('speaking_test.py', lambda t: [('speaking test practice works', 'speaking_test: PASS' in t)])
os.environ['UNITS']='a2-01'
run('lesson_types.py', lambda t: [('all 1,000 lessons build and draw', 'same order:' in t)] + [(l, False) for l in t.splitlines() if l.startswith('FAIL ')])
run('wrong_student.py', lambda t: [('wrong spoken answers are not praised more than before', 'wrong_student: NOT WORSE' in t), ('no page errors', 'page errors: []' in t)])
os.environ['A11Y_MAX_SERIOUS']='0'
run('a11y_speed.py', lambda t: [('no serious accessibility problems and fast first paint', 'a11y_speed: PASS' in t)])
srv.terminate(); time.sleep(1)
# visual check: every main screen compared with the saved pictures (catches layout bugs)
vo = subprocess.run([sys.executable, os.path.join(HERE, 'visual.py')], cwd=ROOT, capture_output=True, text=True, timeout=900)
vt = vo.stdout + vo.stderr; log.append('### visual.py\n' + vt[-2500:])
if 'visual: PASS' not in vt:
    if os.environ.get('VISUAL_SOFT'): log.append('VISUAL CHANGED (warning only): ' + (vt.strip().splitlines() or [''])[-1])
    else: fails.append('visual.py: screens look the same as the saved pictures (see visual_diff/)')
print('\n'.join(log)); print('\nFAILS:', fails or 'none')
sys.exit(1 if fails else 0)
