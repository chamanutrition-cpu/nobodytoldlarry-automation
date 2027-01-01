
/* auto-update: when a newer version is online, reload at a safe moment */
(function(){const mine=+(((document.querySelector('meta[name=app-version]')||{}).content||'v0').slice(1));let busy=false;
async function check(){if(busy||!navigator.onLine)return;busy=true;try{const t=await (await fetch('sw.js?t='+Date.now(),{cache:'no-store'})).text();const m=t.match(/banterly-v(\d+)/);const live=m?+m[1]:0;
 if(live>mine){const safe=!document.querySelector('#lesson:not(.hide)')&&!document.body.classList.contains('calling');
  if(safe){let tried='';try{tried=sessionStorage.getItem('bl_upd')||''}catch(e){}if(tried==String(live)){busy=false;return}try{sessionStorage.setItem('bl_upd',String(live))}catch(e){}try{const reg=await navigator.serviceWorker?.getRegistration();await reg?.update()}catch(e){}location.replace(location.pathname+'?v='+live+tabNow())}else window.__updWait=1}}catch(e){}busy=false}
document.addEventListener('visibilitychange',()=>{if(document.visibilityState==='visible')check()});addEventListener('hashchange',()=>{if(window.__updWait)check()});setTimeout(check,2500)})();

/* daily reminder via the phone calendar (works without a server) */
(function(){function sheet(){if(document.getElementById('rmSheet'))return;const d=document.createElement('div');d.id='rmSheet';d.className='rmS';
 const times=['0700','0730','0800','1200','1230','1700','1800','1900','1930','2000','2030','2100'];const lab=t=>{let h=+t.slice(0,2),m=t.slice(2);const ap=h<12?'am':'pm';h=h%12||12;return h+':'+m+' '+ap};
 d.innerHTML='<div class="rpin"><h2>Remind me daily</h2><p class="muted small">Pick a time. Your phone calendar will remind you every day. You can delete it any time in the Calendar app.</p><div class="rmg">'+times.map(t=>'<button class="chip" data-t="'+t+'">'+lab(t)+'</button>').join('')+'</div><button class="ghost wide" id="rmClose" style="margin-top:12px">Not now</button></div>';
 document.body.appendChild(d);d.querySelector('#rmClose').onclick=()=>d.remove();d.addEventListener('click',e=>{if(e.target===d)d.remove()});
 d.querySelectorAll('[data-t]').forEach(b=>b.onclick=()=>{try{const st=JSON.parse(localStorage.ec_state||'{}');st.remindAt=b.dataset.t;localStorage.ec_state=JSON.stringify(st)}catch(e){}try{localStorage.bl_remind=b.dataset.t}catch(e){}
  window.blog&&blog('remind',b.dataset.t);location.href='remind/'+b.dataset.t+'.ics';d.remove();setTimeout(()=>{window.toast&&toast('Tap "Add" or "Add All" to save the reminder.',6000);place()},400)})}
window.openRemind=sheet;
function place(){let set='';try{set=localStorage.bl_remind||''}catch(e){}
 const g=document.getElementById('todayL');if(g&&!document.getElementById('rmLink')){const b=document.createElement('button');b.id='rmLink';b.className='linkbtn';b.style.margin='6px 0 0';b.onclick=sheet;g.after(b)}
 const l=document.getElementById('rmLink');if(l)l.textContent=set?'Daily reminder is on · change':'Remind me daily';
 const me=document.getElementById('rpMe');if(me&&!document.getElementById('rmMe')){const b=document.createElement('button');b.id='rmMe';b.className='ghost wide';b.textContent='Daily reminder';b.onclick=sheet;me.before(b)}}
setInterval(place,1500);place()})();

/* folds: keep Home short */
(function(){const F={unitCheck:true,courseCard:true},PX={path:false};
function fold(){['unitCheck','courseCard'].forEach(id=>{const e=document.getElementById(id);if(!e)return;const avail=id==='unitCheck'&&document.querySelector('#ucCheck:not([disabled])');if(avail)F[id]=false;e.classList.toggle('folded',!!F[id]);e.dataset.fold=1;let x=e.querySelector(':scope>.fclose');if(!x){x=document.createElement('button');x.className='fclose';x.setAttribute('aria-label','Close');x.innerHTML=window.__icon?__icon('x'):'×';x.onclick=ev=>{ev.preventDefault();ev.stopPropagation();F[id]=true;e.classList.add('folded');e.scrollIntoView({block:'nearest',behavior:'smooth'})};e.appendChild(x)}x.classList.toggle('hide',!!F[id])});
 const pa=document.getElementById('path');if(pa){const rows=[...pa.querySelectorAll('.prow')];const c=rows.findIndex(r=>r.classList.contains('cur'));const ci=c<0?0:c;
  rows.forEach((r,i)=>r.classList.toggle('pfold',!PX.path&&(i>ci+2||i<ci-1)));{const v=rows.filter(r=>!r.classList.contains('pfold'));rows.forEach(r=>{r.classList.toggle('firstv',r===v[0]);r.classList.toggle('lastv',r===v[v.length-1])})}let mb=pa.querySelector('.pmore');const hidden=rows.filter(r=>r.classList.contains('pfold')).length;
  if(!mb&&rows.length){mb=document.createElement('button');mb.className='pmore linkbtn';pa.insertBefore(mb,pa.querySelector('#u2Out'))}if(mb){mb.textContent=PX.path?'Show less':'See the whole unit';home.classList.toggle('whole',PX.path);mb.onclick=e=>{e.preventDefault();PX.path=!PX.path;fold()}}}}
document.addEventListener('click',e=>{const f=e.target.closest&&e.target.closest('.folded');if(f){e.preventDefault();e.stopPropagation();F[f.id]=false;f.classList.remove('folded')}},true);
const home=document.getElementById('v-home');if(home)new MutationObserver(()=>requestAnimationFrame(fold)).observe(home,{childList:true,subtree:true});setTimeout(fold,200)})();

(function(){const IC={'#talk':'mic','#words':'rep','#read':'book','#listen':'head'};
 function deco(){document.querySelectorAll('.tiles .tile:not([data-ic])').forEach(t=>{const k=IC[t.getAttribute('href')]||(t.id==='tileShadow'?'speak':t.id==='tileDiary'?'pen':'spark');const ic=t.querySelector('.tico,.wd');if(ic&&window.__icon){const n=document.createElement('span');n.className='tico2';n.innerHTML=__icon(k);ic.replaceWith(n);t.dataset.ic=k}});
  const qr=document.querySelector('#goQuick .qi');if(qr&&!qr.dataset.ic&&window.__icon){qr.innerHTML=__icon('zap');qr.dataset.ic=1}}
 new MutationObserver(()=>requestAnimationFrame(deco)).observe(document.body,{childList:true,subtree:true});setTimeout(deco,300)})();

(function(){function peek(){const g=document.getElementById('goalCard'),b=document.querySelector('#brandB svg');if(g&&b&&!g.querySelector('.bpeek')){const d=document.createElement('div');d.className='bpeek';d.setAttribute('aria-hidden','true');d.appendChild(b.cloneNode(true));g.appendChild(d)}}setTimeout(peek,400);setTimeout(peek,2000)})();

/* Lumbli poses everywhere (img/banty/<pose>.webp) */
(function(){const P=n=>'img/banty/'+n+'.webp';
function img(n,cls){const i=new Image();i.src=P(n);i.alt='';i.className='bpose '+(cls||'');i.setAttribute('aria-hidden','true');i.decoding='async';return i}
window.bantyPose=img;
function place(){
 const set=(sel,n,cls)=>{const host=document.querySelector(sel);if(host&&!host.querySelector(':scope>.bpose'))host.appendChild(img(n,cls))};
 set('#v-words .unit','read','bp-banner');
 set('#v-progress>.card:first-of-type','trophy','bp-banner');
 set('#v-read .unit','read','bp-banner');set('#v-listen .unit','think','bp-banner');
 const th=document.getElementById('talkHeroB');if(th&&!th.querySelector('.bpose')){th.innerHTML='';th.appendChild(img('phone','bp-hero'))}
 const g=document.getElementById('goalCard');if(g){const pk=g.querySelector('.bpeek');const d=(S_done());const want=d?'cheer':(document.documentElement.classList.contains('winter')?'winter':'bell');if(pk&&pk.dataset.p!==want){pk.innerHTML='';pk.appendChild(img(want));pk.dataset.p=want}}
 document.querySelectorAll('.fbb.ok svg,.fbb.bad svg').forEach(s=>{const ok=s.closest('.fbb').classList.contains('ok');s.replaceWith(img(ok?'cheer':'oops','bp-fb'))});
 document.querySelectorAll('.fin .banty,.fin .sq').forEach(s=>{if(!s.dataset.bp){s.dataset.bp=1;s.replaceWith(img('trophy','bp-fin'))}});
 const fl=document.querySelector('#flash .card.center');if(fl&&!fl.querySelector('.bpose')){const e=fl.firstElementChild;if(e&&/font-size:56px/.test(e.getAttribute('style')||'')){e.replaceWith(img(/No phrases/.test(fl.textContent)?'think':'sleep','bp-empty'))}}
 const wb=document.querySelector('.warmb');if(wb&&!wb.querySelector('.bpose'))wb.appendChild(img('think','bp-warm'));
}
function S_done(){try{const t=document.querySelectorAll('#todayL .tdr');return t.length&&[...t].every(x=>x.classList.contains('ok'))}catch(e){return false}}
let q=0;new MutationObserver(()=>{if(q)return;q=requestAnimationFrame(()=>{q=0;place()})}).observe(document.body,{childList:true,subtree:true});setTimeout(place,300);
['cheer','oops','think','sleep','phone','read','trophy','bell','winter','teach'].forEach(n=>{const i=new Image();i.src=P(n)});
})();

/* seasonal theme: winter (Dec to Feb) */
(function(){const m=new Date().getMonth();return;/* no snow over the words */
 function snow(){if(document.getElementById('snowfx')||matchMedia('(prefers-reduced-motion: reduce)').matches)return;const d=document.createElement('div');d.id='snowfx';d.setAttribute('aria-hidden','true');
  for(let i=0;i<16;i++){const f=document.createElement('i');const s=4+Math.random()*6;f.style.cssText=`left:${Math.random()*100}%;width:${s}px;height:${s}px;animation-duration:${9+Math.random()*9}s;animation-delay:-${Math.random()*15}s;opacity:${.45+Math.random()*.45}`;d.appendChild(f)}document.body.appendChild(d)}
 function cap(){const u=document.querySelector('#v-home .unit');if(u&&!u.querySelector(':scope>.snowcap')){const c=document.createElement('div');c.className='snowcap';c.setAttribute('aria-hidden','true');c.innerHTML='<svg viewBox="0 0 360 30" preserveAspectRatio="none"><path d="M0 14c18-14 40-14 58 0 10 8 18 14 30 6 14-10 30-14 46-2 12 9 22 12 36 2 18-12 40-12 58 2 9 7 20 9 32 0 16-12 40-14 58-2 10 7 20 12 30 4 6-5 9-8 12-10V0H0z" fill="#fff"/></svg>';u.prepend(c)}}
 snow();new MutationObserver(()=>requestAnimationFrame(cap)).observe(document.getElementById('v-home')||document.body,{childList:true,subtree:true});setTimeout(cap,500);setTimeout(cap,2500);
})();
