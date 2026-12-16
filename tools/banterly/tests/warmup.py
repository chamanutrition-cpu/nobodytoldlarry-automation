import asyncio
from playwright.async_api import async_playwright
async def m():
  async with async_playwright() as p:
    b=await p.chromium.launch();pg=await b.new_page(viewport={'width':390,'height':844});e=[]
    pg.on('pageerror',lambda x:e.append(str(x)))
    await pg.route('**cloudfront.net/**',lambda r:r.abort())
    await pg.goto('http://localhost:8765/english/');await pg.wait_for_timeout(800)
    for i in range(7):
      if not await pg.is_visible('#onb'):break
      opts=await pg.query_selector_all('.lvopt')
      if opts: await opts[min(2,len(opts)-1)].click()
      await pg.click('#onbBtn');await pg.wait_for_timeout(250)
    await pg.wait_for_timeout(500);await pg.evaluate("""(()=>{const y=new Date(Date.now()-864e5).toISOString().slice(0,10);const S=JSON.parse(localStorage.ec_state);S.phrases=['Sorry for the delay','Can you send it','I am on it'].map((x,i)=>({id:'t'+i,p:x,m:'m',box:1,due:y}));delete S.warmDay;localStorage.ec_state=JSON.stringify(S)})()""");await pg.reload();await pg.wait_for_timeout(1200)
    await pg.wait_for_timeout(800)
    print('today:', (await pg.inner_text('#todayL'))[:80].replace('\n',' | '))
    await pg.click('#goLesson');await pg.wait_for_timeout(700)
    print('hash', await pg.evaluate('location.hash'), 'banner', await pg.is_visible('.warmb'))
    for i in range(3):
      await pg.click('#fShow');await pg.click('#gG');await pg.wait_for_timeout(900)
    await pg.wait_for_timeout(800)
    print('lesson open', await pg.is_visible('#lesson'), 'warmDay set', await pg.evaluate('JSON.parse(localStorage.ec_state).warmDay'), 'errors', e)
    await b.close()
asyncio.run(m())
