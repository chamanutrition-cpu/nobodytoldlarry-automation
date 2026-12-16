/* ---------- Voice diary (saved only on this phone) ---------- */
const VDB={p:null,open(){return this.p||(this.p=new Promise((res,rej)=>{const r=indexedDB.open('banterly',1);r.onupgradeneeded=()=>{if(!r.result.objectStoreNames.contains('voice'))r.result.createObjectStore('voice',{keyPath:'id'})};r.onsuccess=()=>res(r.result);r.onerror=()=>rej(r.error)}))},
 async tx(mode,fn){const db=await this.open();return new Promise((res,rej)=>{const t=db.transaction('voice',mode),st=t.objectStore('voice');let out;const q=fn(st);if(q)q.onsuccess=()=>{out=q.result};t.oncomplete=()=>res(out);t.onerror=()=>rej(t.error)})},
 put(o){return this.tx('readwrite',s=>s.put(o))},all(){return this.tx('readonly',s=>s.getAll()).then(a=>(a||[]).sort((x,y)=>x.t-y.t))},del(id){return this.tx('readwrite',s=>s.delete(id))}};
const DIARY=["Tell me about your week. What happened?","What was the best moment of your week, and why?","Describe your perfect weekend.","What is something you learned recently?","Talk about a person you admire.","Describe the place where you live.","What is a goal you have right now? How will you reach it?","Tell a funny or strange story that happened to you.","What do you do on a normal workday?","If you could change one thing in your city, what would it be?","Talk about your favourite food and how to make it.","What would you do with an extra hour every day?"];
const diaryPrompt=()=>DIARY[isoWeek()%DIARY.length];
async function openDiary(){LS={kind:'diary',q:[],i:0,done:0,errs:0,t0:Date.now(),total:1};$('#lesson').classList.remove('hide');document.body.style.overflow='hidden';foot('');$('#lPbar').style.width='0%';
 let list=[];try{list=await VDB.all()}catch(e){}
 const wk='W'+isoWeek(),doneWk=list.some(x=>x.w===wk);
 $('#lBody').innerHTML=`<p class="lq">Voice diary 🎙</p><p class="small muted" style="margin-top:-6px">Once a week, talk for up to 60 seconds. In a few weeks, play your first recording next to your newest — and hear how much you improved. Recordings stay only on this phone.</p>
 <div class="lph" style="flex-direction:column;align-items:flex-start;gap:4px"><span class="pill">This week's topic</span><b>${esc(diaryPrompt())}</b></div>
 <div class="qtimer" style="margin:6px auto 0;width:96px;height:96px"><svg viewBox="0 0 64 64" style="width:96px;height:96px"><circle cx="32" cy="32" r="28" fill="none" stroke="#E4DEFF" stroke-width="6"/><circle id="dArc" cx="32" cy="32" r="28" fill="none" stroke="#EC4899" stroke-width="6" stroke-linecap="round" stroke-dasharray="0 176" transform="rotate(-90 32 32)"/></svg><b id="dSec">60</b></div>
 <button class="mic" id="dRec">🎙️</button><p class="center small muted" id="dMsg">${doneWk?'You already recorded this week. You can record again.':'Tap the mic and start talking.'}</p>
 ${list.length>=2?`<button class="main wide" id="dThen" style="background:linear-gradient(135deg,#EC4899,#8B5CF6)">✨ Then vs now: ${esc(dayLabel(list[0].d))} → ${esc(dayLabel(list[list.length-1].d))}</button>`:''}
 <div class="card" style="text-align:left;margin-top:14px"><b>Your recordings</b>${list.length?list.slice().reverse().map(x=>`<div class="ph-row"><button class="hear sm" data-vid="${x.id}">▶</button><div style="flex:1"><b>${esc(dayLabel(x.d))}</b><div class="small muted">${Math.round(x.dur)}s · ${esc(x.p)}</div></div><button class="ghost sm" data-vdel="${x.id}" aria-label="Delete">🗑</button></div>`).join(''):'<p class="small muted" style="margin:6px 0 0">No recordings yet. Your first one is the most important — it shows where you started.</p>'}</div>`;
 const byId=id=>list.find(x=>x.id===id);
 $$('#lBody [data-vid]').forEach(b=>b.onclick=()=>{const x=byId(b.dataset.vid);x&&playBlob(x.blob)});
 $$('#lBody [data-vdel]').forEach(b=>b.onclick=async()=>{if(!b.dataset.sure){b.dataset.sure=1;b.textContent='Delete?';return}await VDB.del(b.dataset.vdel);openDiary()});
 if($('#dThen'))$('#dThen').onclick=async()=>{const a=list[0],z=list[list.length-1];$('#dMsg').textContent='▶ First recording ('+dayLabel(a.d)+')…';await playBlob(a.blob);$('#dMsg').textContent='▶ Now ('+dayLabel(z.d)+')…';await new Promise(r=>setTimeout(r,500));await playBlob(z.blob);$('#dMsg').textContent='Hear the difference? Keep going! 💪'};
 $('#dRec').onclick=async()=>{if(vr){stopVoice();return}const m=$('#dRec');m.classList.add('rec');m.textContent='⏹';$('#dMsg').textContent='Recording… tap ⏹ when you finish.';
  const r=await recVoice({max:60,auto:false,onTick:s=>{const a=$('#dArc');if(a){a.setAttribute('stroke-dasharray',(Math.min(60,s)/60*176).toFixed(1)+' 176');$('#dSec').textContent=Math.max(0,60-Math.floor(s))}}});
  m.classList.remove('rec');m.textContent='🎙️';
  if(!r||r.dur<3){$('#dMsg').textContent='That was too short. Try again and talk for at least 10 seconds.';return}
  const first=!list.some(x=>x.w===wk);await VDB.put({id:'v'+Date.now(),t:Date.now(),d:dkey(),w:wk,p:diaryPrompt(),dur:r.dur,blob:r.blob});
  try{const all=await VDB.all();while(all.length>20){const x=all.splice(1,1)[0];await VDB.del(x.id)}}catch(e){}
  addSpeak(r.dur*.8);mark('diary');if(first){addXP(15);confetti();sfx.win()}save();openDiary()};
 setBtn('Done',false,closeLesson)}

