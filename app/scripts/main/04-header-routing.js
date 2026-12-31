/* ---------- header & routing ---------- */
function realDay(d){return !!d&&['lesson','checkpoint','talk','review','quick','shadow','readrec','diary'].some(x=>d[x])}
function streak(){let k=dkey(),n=0;if(!realDay(S.days[k]))k=addDays(k,-1);while(realDay(S.days[k])){n++;k=addDays(k,-1)}return n}
function level(){const t=S.tests.at(-1),s=[...S.sessions].reverse().find(x=>x.level);return (s&&(!t||s.date>t.date))?s.level:(t?t.level:'?')}
function renderHeader(){$('#stStreak').textContent=streak();$('#stLevel').textContent=level()!=='?'?level():(S.lvk?String(S.lvk).replace('+',''):'Level ?');
 const h=new Date().getHours(),v=tabNow().slice(1),T={talk:'Talk with Lumbli',read:'Read',listen:'Listen',words:'Review',progress:'Me',test:'Level test'};$('#hello').textContent=T[v]||(h<12?'Good morning':h<18?'Good afternoon':'Good evening')+(S.name?', '+S.name:'');
 if(typeof weekDots==='function')weekDots();$('#dateLine').textContent=T[v]?'':' · '+new Date().toLocaleDateString('en-CA',{weekday:'long',month:'long',day:'numeric'})}
const VIEWS=['home','talk','read','listen','words','progress','test'];
function route(){const v=VIEWS.includes(tabNow().slice(1))?tabNow().slice(1):'home';stopAll();if(call&&call.done)closeCall();
 $$('.view').forEach(s=>s.classList.toggle('hide',s.id!=='v-'+v));
 const tab=v==='test'?'progress':v;$$('nav.tabs a').forEach(a=>{if(a.getAttribute('href')==='#'+tab)a.setAttribute('aria-current','page');else a.removeAttribute('aria-current')});
 if(v==='home')renderHome();if(v==='talk')todayCall();if(v==='words')renderWords();if(v==='progress')renderProgress();if(v==='test')renderTest();if(v==='listen'){pack('listen');pack('wpairs')}
 renderHeader();window.scrollTo(0,0)}
addEventListener('hashchange',route);

