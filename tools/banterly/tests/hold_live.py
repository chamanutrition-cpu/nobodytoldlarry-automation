"""Live test of hold-to-speak with a real voice call (about US$0.15): a robot voice holds the button, pauses 3 seconds in the middle, lets go.
Passes when Lumbli waits during the pause, answers soon after the button is released, and hears nothing while the button is up. Writes out/hold-live.json."""
import os, sys, json, asyncio, time, subprocess
from playwright.async_api import async_playwright
H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(H, '..', '..', '..')); W = '/tmp/hold.wav'
subprocess.run('sudo apt-get update -qq; sudo apt-get install -y -qq espeak-ng ffmpeg', shell=True, stdout=subprocess.DEVNULL)
for i, t in enumerate(['I wake up at six and I drive to work', 'and in the evening I cook dinner for my family']): subprocess.run(['espeak-ng', '-v', 'en-us', '-s', '140', '-w', f'/tmp/p{i}.wav', t], check=True)
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', '/tmp/p0.wav', '-i', '/tmp/p1.wav', '-filter_complex', '[0]apad=pad_dur=3[a];[1]apad=pad_dur=1[b];[a][b]concat=n=2:v=0:a=1', '-ar', '48000', '-ac', '1', W], check=True)
dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', W], capture_output=True, text=True).stdout)
async def run():
    srv = subprocess.Popen([sys.executable, '-m', 'http.server', '8766'], cwd=os.path.join(ROOT, 'docs'), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1.5); ev = []; out = {}
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(args=['--use-fake-ui-for-media-stream', '--use-fake-device-for-media-stream', '--use-file-for-fake-audio-capture=' + W, '--autoplay-policy=no-user-gesture-required'])
            x = await b.new_context(viewport=dict(width=390, height=844), permissions=['microphone']); g = await x.new_page(); await g.goto('http://localhost:8766/english/'); await g.wait_for_timeout(2500)
            await g.click('.lvopt >> nth=1'); await g.click('#onbBtn'); await g.wait_for_timeout(300); await g.click('#onbBtn'); await g.wait_for_timeout(1500)
            await g.evaluate("location.hash='#talk'"); await g.wait_for_timeout(800); await g.click('#helloTalk [data-hello=open]'); await g.click('#helloGo')
            await g.evaluate("""()=>{const t0=performance.now();window.__ev=[];let l='';setInterval(()=>{const c=document.querySelector('#call'),s=c.dataset.turn+'|'+document.querySelector('#callAv').classList.contains('playing')+'|'+[...document.querySelectorAll('#callLog .bub')].map(x=>x.className.slice(4)+': '+x.textContent).join(' / ');if(s!==l){l=s;__ev.push([Math.round(performance.now()-t0),s])}},50)}""")
            async def wait(st, s):
                t = time.time()
                while time.time() - t < s:
                    if await g.evaluate("document.querySelector('#call').dataset.turn") == st: return time.time() - t
                    await g.wait_for_timeout(50)
                return None
            out['ready'] = await wait('you', 40); n = lambda: g.evaluate("document.querySelectorAll('#callLog .me').length"); ai = lambda: g.evaluate("document.querySelectorAll('#callLog .ai').length")
            await g.wait_for_timeout(5000); out['heard_while_up'] = await n(); a0 = await ai()
            bx = await g.locator('#callHold').bounding_box(); await g.mouse.move(bx['x'] + 50, bx['y'] + 50); await wait('you', 15); a0 = await ai(); await g.mouse.down(); out['mic_down'] = await g.evaluate('__hold()')
            await g.wait_for_timeout(int(dur * 1000)); out['spoke_during_hold'] = (await ai()) - a0; await g.mouse.up(); t = time.time(); await g.wait_for_timeout(500); out['mic_up'] = await g.evaluate('__hold()')
            out['answer_after'] = await wait('talk', 15); await g.wait_for_timeout(1500); out['heard'] = await g.evaluate("[...document.querySelectorAll('#callLog .me')].map(x=>x.textContent)"); out['events'] = await g.evaluate('__ev')
            await g.click('#callEnd'); await g.wait_for_timeout(1500); await b.close()
    finally: srv.terminate()
    return out
o = asyncio.run(run()); bad = []
if not o.get('ready'): bad.append('call did not start')
if o.get('heard_while_up'): bad.append('heard something while the button was up')
if o.get('spoke_during_hold'): bad.append('Lumbli spoke during the hold')
if o.get('answer_after') is None or o['answer_after'] > 5: bad.append('slow or no answer after letting go')
if not any('work' in h.lower() for h in o.get('heard', [])) : bad.append('words not heard')
o['problems'] = bad; json.dump(o, open(os.path.join(H, '..', 'out', 'hold-live.json'), 'w'), indent=1); print(json.dumps(o, indent=1)); sys.exit(1 if bad else 0)
