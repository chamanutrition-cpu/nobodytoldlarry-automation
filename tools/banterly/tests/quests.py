import asyncio
from playwright.async_api import async_playwright
async def m():
  async with async_playwright() as p:
    b=await p.chromium.launch();pg=await b.new_page(viewport={'width':390,'height':844},is_mobile=True,has_touch=True,device_scale_factor=2);e=[]
    pg.on('pageerror',lambda x:e.append(str(x)))
    await pg.route('**cloudfront.net/**',lambda r:r.abort())
    await pg.goto('http://localhost:8765/english/');await pg.wait_for_timeout(800)
    for i in range(7):
      if not await pg.is_visible('#onb'):break
      o=await pg.query_selector_all('.lvopt')
      if o: await o[min(2,len(o)-1)].click()
      await pg.click('#onbBtn');await pg.wait_for_timeout(250)
    await pg.wait_for_timeout(500)
    await pg.evaluate("""(()=>{const z=new Date(),k=new Date(z-z.getTimezoneOffset()*6e4).toISOString().slice(0,10);const S=JSON.parse(localStorage.ec_state);S.days=S.days||{};S.days[k]={lesson:1};S.warmDay=k;localStorage.ec_state=JSON.stringify(S)})()""")
    await pg.reload();await pg.wait_for_timeout(1200)
    
    n=await pg.evaluate("document.querySelectorAll('.qclaim').length");print('claimable',n)
    if n: await pg.click('.qclaim',force=True);await pg.wait_for_timeout(1500)
    print('opened',await pg.evaluate("document.querySelectorAll('.qchest.got').length"),'errors',e)
    
    await b.close()
asyncio.run(m())
