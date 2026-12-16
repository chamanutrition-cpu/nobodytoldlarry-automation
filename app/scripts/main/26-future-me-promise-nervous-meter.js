/* ---------- Future me + promise + nervous meter ---------- */
const FUT=[
{k:'work',e:'💼',t:'Confident at work',s:'Meetings, interviews and calls with colleagues',m:['sam','Job Interview','Job interview practice'],g:'feel confident speaking English at work (meetings, interviews, calls)'},
{k:'social',e:'☕',t:'Making friends',s:'Chatting with neighbours, coworkers and new people',m:['chloe','Small Talk','Small talk in a coffee line'],g:'make friends and chat easily with new people'},
{k:'phone',e:'📞',t:'Phone calls without stress',s:'Doctors, banks, customer service',m:['sam','Phone Call','Phone call practice'],g:'handle phone calls without stress (appointments, banks, customer service)'},
{k:'travel',e:'✈️',t:'Travelling easily',s:'Hotels, airports, restaurants, asking for help',m:['sam','Real-Life Scenes','Real-life scene: hotel check-in with a problem'],g:'travel easily in English (hotels, airports, restaurants)'},
{k:'study',e:'🎓',t:'Studying and exams',s:'Class discussions, presentations, speaking tests',m:['sam','Speaking Test','Placement interview'],g:'speak well in class, presentations and speaking exams'},
{k:'dating',e:'💛',t:'Dating and social life',s:'Parties, dates, being yourself in English',m:['chloe','Dating & Flirting',"Dating practice at a friend's party"],g:'feel relaxed and like themselves on dates and at parties'}];
const PROM=[['☕','After my morning coffee','0800'],['🚌','On my way to work or school','0830'],['🥪','In my lunch break','1230'],['🍽️','After dinner','1930'],['🌙','Before bed','2130']];
const futOf=()=>S.future&&FUT.find(f=>f.k===S.future);
function renderFut(){const el=$('#futCard');if(!el)return;const f=futOf(),p=S.promise!=null?PROM[S.promise]:null;
 if(!f){el.innerHTML=`<div class="futrow"><span class="fe">🌟</span><div style="flex:1"><b>Picture your future English self</b><span class="small muted" style="display:block">Learners with a clear goal keep going longer. It takes 20 seconds.</span></div></div><button class="main wide" id="futSet" style="margin-top:10px">Set my goal</button>`;$('#futSet').onclick=()=>onboard(2,{only:1});return}
 el.innerHTML=`<div class="futrow"><span class="fe">${f.e}</span><div style="flex:1;min-width:0"><span class="pill">Future you</span><b style="display:block;font:800 19px Bricolage Grotesque,system-ui,sans-serif;margin-top:4px">${esc(f.t)}</b>${p?`<span class="small muted" style="display:block">${p[0]} ${esc(p[1])} → 5 minutes of Banterly</span>`:''}</div><button class="ghost sm" id="futEdit" aria-label="Change goal">✎</button></div>
 <div class="row" style="margin-top:10px;gap:8px;flex-wrap:nowrap"><button class="main" id="futGo" style="flex:1">Practise for it</button>${p?'<button class="ghost" id="futCal" style="flex:1">📅 Daily reminder</button>':''}</div>`;
 $('#futEdit').onclick=()=>onboard(2,{only:1});$('#futGo').onclick=()=>openSheet(f.m[0],f.m[1],f.m[2]);if($('#futCal'))$('#futCal').onclick=()=>calReminder()}
function calReminder(){const p=PROM[S.promise||0],d=new Date(),ymd=d.getFullYear()+String(d.getMonth()+1).padStart(2,'0')+String(d.getDate()).padStart(2,'0'),st=new Date().toISOString().replace(/[-:]/g,'').slice(0,15)+'Z',url=location.href.split('#')[0];
 const ics=['BEGIN:VCALENDAR','VERSION:2.0','PRODID:-//Banterly//EN','BEGIN:VEVENT','UID:banterly-'+Date.now()+'@banterly.app','DTSTAMP:'+st,'DTSTART:'+ymd+'T'+p[2]+'00','DURATION:PT10M','RRULE:FREQ=DAILY','SUMMARY:Banterly: '+p[1]+' - 5 minutes of English','DESCRIPTION:Your promise: '+p[1]+'. Open Banterly: '+url,'URL:'+url,'BEGIN:VALARM','TRIGGER:PT0M','ACTION:DISPLAY','DESCRIPTION:Time for Banterly','END:VALARM','END:VEVENT','END:VCALENDAR'].join('\r\n');
 const b=new Blob([ics],{type:'text/calendar'}),a=document.createElement('a');a.href=URL.createObjectURL(b);a.download='banterly-reminder.ics';document.body.appendChild(a);a.click();setTimeout(()=>{URL.revokeObjectURL(a.href);a.remove()},4000);
 toast('Open the file and tap "Add" to put a daily reminder in your calendar.',6000)}
const NERV=['😌','🙂','😐','😟','😰'];
function nervHtml(id,sel){return `<div class="nerv" id="${id}">${NERV.map((e,i)=>`<button data-n="${i+1}" class="${sel===i+1?'on':''}" aria-label="${i+1} of 5">${e}<span>${i+1}</span></button>`).join('')}</div>`}
function nervWire(id,cb){$$('#'+id+' [data-n]').forEach(b=>b.onclick=()=>{$$('#'+id+' button').forEach(x=>x.classList.remove('on'));b.classList.add('on');cb(+b.dataset.n)})}
function nervTrend(){const a=(S.nerves||[]).filter(x=>x.a);if(a.length<2)return '';const first=a.slice(0,3),last=a.slice(-3),avg=l=>l.reduce((s,x)=>s+x.a,0)/l.length,f=avg(first),l=avg(last);
 return l<f?`You feel calmer after talks than when you started (${f.toFixed(1)} → ${l.toFixed(1)} out of 5). 😌`:''}

