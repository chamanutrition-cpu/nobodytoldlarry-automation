"""Live test of the real sentence checker, through the real app code. Costs about US$1. Runs in GitHub (banterly-checker workflow).
Gate: at least 95% of wrong sentences caught, at most 5% of correct sentences marked wrong. Writes out/checker-live.json."""
import os, sys, json, asyncio, time, subprocess
from playwright.async_api import async_playwright
H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(H, '..', '..', '..'))
A = 'Your manager asks about your week. Answer in your own words.'; B = 'Tell a friend about your plans.'; C = 'Talk about your job or your day.'
W = [(A, "i am swamped because my boss give me many works"), (A, "i'm swamped this week and i no have time"), (A, "i have swamped with orders since monday"), (B, "i will to go to the park with my friends tomorrow"), (B, "tomorrow i going to visit my sister"), (B, "we are going at the beach in saturday"),
 (C, "yesterday i go to work at eight"), (C, "she don't like her job because is very hard"), (C, "i work here since five years"), (C, "i am agree with my manager about this"), (C, "he have two childrens and one dog"), (C, "i didn't went to work yesterday"), (C, "my boss said me to come early"), (C, "i am working in warehouse and i lift the boxs"),
 (C, "there is many people in my team"), (C, "i need informations about my shift"), (C, "i enjoy to work with my team"), (C, "can you explain me the new system"), (C, "i'm here for to learn english"), (C, "it depends of the day"), (C, "i have 30 years and i work in a hotel"), (C, "the work is more easy than before"), (C, "i am boring in the afternoon because no customers"),
 (C, "banana window seven quickly the under blue yes"), (C, "swamped tomorrow the report happy going chair"), (A, "that's work for me but i can't on friday"), (A, "let me get back you tomorrow about the meeting"), (A, "could we push it on friday because i'm busy"), (A, "i wanted to follow up the report from last week"), (A, "sorry for the late i was in a meeting"),
 (C, "my sister cook dinner every day for us"), (C, "i lost the bus this morning so i came late"), (C, "how much hours do you work"), (C, "i am living in canada since 2023"), (C, "she is more tall than me"), (C, "the childrens was happy yesterday"), (B, "next week i will visiting my parents"), (C, "i must to finish this today"), (C, "he asked me where do i live"), (C, "i no understand what he say"), (C, "i went to home after work"), (C, "we discussed about the problem"), (C, "please send me the email in monday"), (C, "i look forward to meet you"), (C, "i have a lot of works to do")]
R = [(A, "i'm swamped this week because we have a big order"), (A, "honestly i'm swamped but friday works for me"), (A, "it's been a busy week and i worked late on tuesday"), (B, "i'm going to visit my sister tomorrow"), (B, "we're going to the beach on saturday if the weather is nice"), (B, "maybe i'll stay home and cook something"), (B, "i'm meeting two friends for coffee after work"),
 (C, "i start work at eight and finish at four"), (C, "yesterday i went to work by bus"), (C, "i've worked here for five years"), (C, "i agree with my manager about this"), (C, "he has two children and a dog"), (C, "i didn't go to work yesterday because i was sick"), (C, "my boss told me to come early"), (C, "i work in a warehouse and i lift boxes all day"), (C, "there are a lot of people on my team"),
 (C, "um i work in a hotel and uh i clean the rooms"), (C, "i like working with my team"), (C, "can you explain the new system to me"), (C, "it depends on the day"), (C, "i'm 30 and i work in a hotel"), (C, "the work is easier than before"), (C, "i get bored in the afternoon because there are no customers"), (C, "i have a stomach ache so i need to leave early"),
 (A, "that works for me but i can't come on friday"), (A, "let me get back to you tomorrow about the meeting"), (A, "could we push it to friday because i'm busy today"), (A, "i wanted to follow up on the report from last week"), (A, "sorry for the delay i was in a meeting"), (A, "can you walk me through it one more time"),
 (C, "my sister cooks dinner for us every day"), (C, "i missed the bus this morning so i was late"), (C, "how many hours do you work"), (C, "i've been living in canada since 2023"), (C, "she's taller than me"), (C, "the kids were happy yesterday"), (B, "next week i'll be visiting my parents"), (C, "i have to finish this today"), (C, "he asked me where i live"), (C, "i don't understand what he's saying"), (C, "i went home after work"), (C, "we talked about the problem"), (C, "please send me the email on monday"), (C, "i look forward to meeting you"), (C, "yeah no worries take your time")]
REQ = json.load(open(os.path.join(H, '..', 'checker-request.json'))); SITE = REQ.get('site') or 'http://localhost:8766/english/'; W = W[:REQ.get('n', 999)]; R = R[:REQ.get('n', 999)]
async def run():
    srv = subprocess.Popen([sys.executable, '-m', 'http.server', '8766'], cwd=os.path.join(ROOT, 'docs'), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1.5); out = []
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(); pg = await b.new_page(); await pg.goto(SITE); await pg.wait_for_timeout(2500)
            for want, L in ((False, W), (True, R)):
                for t, s in L:
                    t0 = time.time(); r = await pg.evaluate("([q,s])=>__bc({q,ph:[3],ex:''},s)", [t, s]); out.append(dict(said=s, want_ok=want, got=r, sec=round(time.time() - t0, 1))); print('OK ' if r and r['ok'] == want else 'BAD', s, '=>', r, out[-1]['sec'])
            await b.close()
    finally: srv.terminate()
    return out
o = asyncio.run(run()); w = [x for x in o if not x['want_ok']]; r = [x for x in o if x['want_ok']]; none = sum(x['got'] is None for x in o)
caught = sum(bool(x['got']) and not x['got']['ok'] for x in w) / len(w); wrong = sum(bool(x['got']) and not x['got']['ok'] for x in r) / len(r); sec = sorted(x['sec'] for x in o)
S = dict(caught_pct=round(100 * caught), correct_marked_wrong_pct=round(100 * wrong), no_answer=none, median_sec=sec[len(sec)//2], slowest_sec=sec[-1]); print(S)
json.dump(dict(summary=S, results=o), open(os.path.join(H, '..', 'out', 'checker-live.json'), 'w'), indent=1); sys.exit(0 if caught >= .95 and wrong <= .05 and none <= 1 else 1)
