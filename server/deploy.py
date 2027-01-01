"""Builds or updates the Lumbli server on Supabase. Runs only in GitHub Actions, where the keys live. Prints no keys.
server/request.json: {"run":"name","step":"check"|"install"|"live"|"owner","max_plan":"free"}"""
import json, os, re, secrets, subprocess, sys, time, requests
R = json.load(open('server/request.json')); API = 'https://api.supabase.com/v1/'; T = os.environ.get('SUPABASE_ACCESS_TOKEN', ''); OUT = {'run': R['run'], 'step': R['step'], 'log': []}
def say(*a): t = ' '.join(map(str, a)); print(t, flush=True); OUT['log'].append(t)
def done(ok): OUT['ok'] = ok; os.makedirs('server/out', exist_ok=True); json.dump(OUT, open(f"server/out/{R['run']}.json", 'w'), indent=1); sys.exit(0)
def api(m, p, **k):
    r = requests.request(m, API + p, headers={'authorization': 'Bearer ' + T}, timeout=90, **k)
    if not r.ok: raise RuntimeError(f'{m} {re.sub("[a-z]{20}", "<project>", p)}: {r.status_code} {r.text[:200]}')
    return r.json() if r.text else None
def main():
    if not T: say('The secret SUPABASE_ACCESS_TOKEN is missing.'); return False
    orgs = api('GET', 'organizations'); allp = api('GET', 'projects'); P = next((p for p in allp if p['name'].lower() == 'lumbli'), None)
    for o in orgs: o['plan'] = api('GET', 'organizations/' + (o.get('slug') or o['id'])).get('plan')
    say('plans:', [o['plan'] for o in orgs], '| projects:', len(allp), 'active:', sum(p['status'].startswith('ACTIVE') for p in allp), '| lumbli:', P['status'] if P else 'not there yet')
    if R['step'] == 'check': return True
    if not P:
        o = next((o for o in orgs if o['plan'] == 'free'), None)
        if not o: say('No free organization. A new project would cost money, so I stopped.'); return False
        pw = secrets.token_urlsafe(30); print('::add-mask::' + pw)
        P = api('POST', 'projects', json={'name': 'lumbli', 'organization_id': o['id'], 'region': 'ca-central-1', 'db_pass': pw}); say('project made in Canada (Montreal)')
    ref = P.get('ref') or P['id']
    for _ in range(40):
        if api('GET', 'projects/' + ref)['status'] == 'ACTIVE_HEALTHY': break
        time.sleep(15)
    else: say('The project did not wake up in 10 minutes.'); return False
    url = f'https://{ref}.supabase.co'
    if R['step'] == 'owner':  # the founder's own account gets the owner plan. Works only while there is exactly one account with an email.
        q = lambda t: api('POST', f'projects/{ref}/database/query', json={'query': t}); n = q("select count(*)::int n from auth.users where email is not null and email <> '' and not is_anonymous")[0]['n']
        if n != 1: say('accounts with an email:', n, '- I change the plan only when there is exactly one'); return False
        q("insert into public.people(id,plan) select id,'owner' from auth.users where email is not null and email <> '' and not is_anonymous on conflict (id) do update set plan='owner'"); say('owner plan: ok'); return True
    api('POST', f'projects/{ref}/database/query', json={'query': open('server/schema.sql').read()}); say('database rules: ok')
    api('POST', f'projects/{ref}/secrets', json=[{'name': 'ELEVENLABS_API_KEY', 'value': os.environ['ELEVENLABS_API_KEY']}])
    os.makedirs('/tmp/sb/supabase/functions', exist_ok=True); subprocess.run('cp -r server/functions/api /tmp/sb/supabase/functions/ && printf \'project_id = "lumbli"\n\' > /tmp/sb/supabase/config.toml', shell=True, check=True)
    d = subprocess.run(f'npx -y supabase@2 functions deploy api --project-ref {ref} --no-verify-jwt --use-api', shell=True, cwd='/tmp/sb', capture_output=True, text=True)
    if d.returncode: say('server function failed:', d.stderr[-400:].replace(ref, '<project>')); return False
    say('server function: ok')
    a = {'site_url': 'https://lumbli.com', 'external_anonymous_users_enabled': True, 'external_email_enabled': True, 'mailer_otp_length': 6, 'mailer_otp_exp': 900, 'rate_limit_anonymous_users': 20}
    mail = os.environ.get('RESEND_API_KEY')
    if mail:
        t = '<div style="font-family:Arial,sans-serif;font-size:17px;color:#17142B"><p>Hi!</p><p>Your Lumbli code is:</p><p style="font-size:34px;font-weight:bold;letter-spacing:6px;color:#CF3A10">{{ .Token }}</p><p>It works for 15 minutes. If you did not ask for it, you can ignore this email.</p></div>'
        a.update(smtp_host='smtp.resend.com', smtp_port='465', smtp_user='resend', smtp_pass=mail, smtp_admin_email='hello@lumbli.com', smtp_sender_name='Lumbli', rate_limit_email_sent=100)
        for k in ('magic_link', 'confirmation'): a[f'mailer_templates_{k}_content'] = t; a[f'mailer_subjects_{k}'] = 'Your Lumbli code: {{ .Token }}'
    api('PATCH', f'projects/{ref}/config/auth', json=a); say('sign in: ok |', 'email sender: ok' if mail else 'email sender: RESEND_API_KEY is missing, codes cannot be sent yet')
    ks = api('GET', f'projects/{ref}/api-keys'); pub = next((k['api_key'] for k in ks if k.get('type') == 'publishable'), None) or next(k['api_key'] for k in ks if k['name'] == 'anon')
    # a visit from a stranger: guest, permission, one check ticket, save, delete
    h = {'apikey': pub, 'content-type': 'application/json'}; time.sleep(5); s = requests.post(url + '/auth/v1/signup', headers=h, json={'data': {}}, timeout=60).json()
    if not s.get('access_token'): say('guest sign in failed:', str(s)[:200]); return False
    f = lambda b: requests.post(url + '/functions/v1/api', headers={**h, 'authorization': 'Bearer ' + s['access_token'], 'origin': 'https://lumbli.com'}, json=b, timeout=60)
    steps = {'no permission yet': f({'a': 'start', 'kind': 'hello'}).json().get('no') == 'consent', 'permission': f({'a': 'consent', 'v': 1}).json().get('ok') == 1, 'check ticket': str(f({'a': 'start', 'kind': 'check'}).json().get('url', '')).startswith('wss://'),
      'hello ticket': bool(f({'a': 'start', 'kind': 'hello'}).json().get('token')), 'no call for a guest': f({'a': 'start', 'kind': 'coach'}).json().get('no') == 'account', 'save': f({'a': 'push', 'base': 0, 'state': {'x': 1}}).json().get('rev') == 1, 'delete': f({'a': 'delete', 'sure': 'DELETE'}).json().get('ok') == 1,
      'tables are locked': requests.get(url + '/rest/v1/progress?select=*', headers={**h, 'authorization': 'Bearer ' + s['access_token']}, timeout=60).status_code in (401, 403, 404)}
    say('visit test:', steps)
    if not all(steps.values()): return False
    if R['step'] == 'live':
        if not mail: say('Not switched on: codes cannot be sent without the email sender.'); return False
        json.dump({'url': url, 'key': pub}, open('docs/english/server.json', 'w')); subprocess.run('cp server/privacy.html docs/english/privacy.html', shell=True, check=True); say('server.json written: the app uses accounts after the next publish')
    return True
try: r = main()
except Exception as e: say('ERROR', str(e)[:400]); r = False
done(r)
