/* ---------- honest sentence checker: never say "correct" unless somebody checked ---------- */
const CHK_AGENT='agent_1501mam7ybhdfhyscm7vbg29wde5';
let chkS=null,chkP=null,chkN=0,chkId=0,chkIdle=null;const chkWait={};
function chkDrop(){Object.keys(chkWait).forEach(k=>{chkWait[k](null);delete chkWait[k]})}
function chkClose(){clearTimeout(chkIdle);const s=chkS;chkS=null;chkN=0;if(s)try{const r=s.endSession();r&&r.catch&&r.catch(()=>{})}catch(e){}}
function chkOpen(){if(chkS&&chkN<20)return Promise.resolve(chkS);if(chkP)return chkP;chkClose();
 chkP=(async()=>{if(!window.ElevenLabsClient&&window.loadEL)await loadEL();const C=window.ElevenLabsClient&&window.ElevenLabsClient.Conversation;if(!C)return null;let s=null;const tk=await acTicket('check');if(!tk){if(['account','day'].includes(acWhy)&&S.chkNo!==dkey()){S.chkNo=dkey();save();toast(acWhy==='account'?'Make a free account in the Me tab to get more AI checks today.':'The AI checks for today are finished. They come back tomorrow.',6000)}return null}
  s=await C.startSession({...tk,textOnly:true,
   onMessage:m=>{if(!m||!m.message||(m.role||m.source)==='user')return;let o=null;try{o=JSON.parse(String(m.message).match(/\{[\s\S]*\}/)[0])}catch(e){}if(!o)return chkDrop();const f=chkWait[o.id];if(f){delete chkWait[o.id];f(o)}},
   onDisconnect:()=>{if(chkS===s||!s)chkS=null;chkDrop()},onError:()=>{}});
  chkS=s;chkN=0;return s})().catch(()=>null).finally(()=>{chkP=null});return chkP}
function chkSoon(){if(navigator.onLine!==false)chkOpen();chkRest()}
function chkRest(){clearTimeout(chkIdle);chkIdle=setTimeout(chkClose,180000)}
/* returns {ok,fixed,why,on_task} or null when the check could not run */
/* the phone often writes a name wrong (Kenji -> Kenzie). A word that is close to a name in the question becomes that name */
function editD(a,b){const d=[...Array(b.length+1).keys()];for(let i=1;i<=a.length;i++){let p=d[0];d[0]=i;for(let j=1;j<=b.length;j++){const t=d[j];d[j]=Math.min(d[j]+1,d[j-1]+1,p+(a[i-1]===b[j-1]?0:1));p=t}}return d[b.length]}
function fixNames(q,said){const own=new Set((String(q.sit||q.q||'')+' '+(q.ex||'')).toLowerCase().match(/[a-z']+/g)||[]),names=[...new Set((String(q.sit||q.q||'')+' '+(q.ex||'')).match(/(?<=[a-z,"“] )[A-Z][a-z]{3,}/g)||[])];return String(said).replace(/\b[A-Z][A-Za-z']{3,}/g,w=>{const l=w.toLowerCase();if(own.has(l))return w;const n=names.find(n=>n[0].toLowerCase()===l[0]&&n[1]===l[1]&&editD(n.toLowerCase(),l)<=2);return n||w})}
async function banCheck(q,said){said=fixNames(q,said);if(u2Can(said)===u2Can(q.ex||''))return {ok:true,on_task:true,missed:[]};if(navigator.onLine===false)return null;
 const id=++chkId,late=ms=>new Promise(r=>setTimeout(()=>r(null),ms));
 const job=(async()=>{const s=await chkOpen();if(!s)return null;chkN++;return await new Promise(res=>{chkWait[id]=res;try{s.sendUserMessage(JSON.stringify({id,level:U2.lv||S.lv||'B1',task:q.sit||q.q||'',use:(q.ph||[]).map(i=>core(U2.P[i].p)),example:q.ex||'',said:String(said).slice(0,600),points:q.pts?Object.fromEntries(q.pts.map((x,i)=>[i+1,x])):undefined}))}catch(e){delete chkWait[id];chkS=null;res(null)}})})();
 const r=await Promise.race([job,late(10000)]);delete chkWait[id];chkRest();window.blog&&blog('check',r?(r.ok?'ok':'fix'):'none');
 if(!r||typeof r.ok!=='boolean')return null;const fx=String(r.fixed||'').trim(),/* the points on the list that nobody heard; null = not checked */missed=q.pts&&r.found?q.pts.map((x,i)=>i).filter(i=>!String(r.found[i+1]||'').trim()):null;if(!r.ok&&!fx)return null;
 if(!r.ok&&u2Can(fx)===u2Can(said))return {ok:true,on_task:r.on_task!==false,missed};
 return {ok:r.ok,fixed:fx,why:String(r.why||'').trim(),on_task:r.on_task!==false,missed}}
/* the same words written in different ways count as the same: I'm = I am, 2 = two */
const CANN={zero:'0',one:'1',two:'2',three:'3',four:'4',five:'5',six:'6',seven:'7',eight:'8',nine:'9',ten:'10',eleven:'11',twelve:'12',okay:'ok',gonna:'going to',wanna:'want to',cannot:'can not',mister:'mr',"o'clock":''};
function u2Can(t){return normalizeSaid(t).replace(/[-–—/]/g,' ').replace(/[^a-z0-9':% ]/g,'').replace(/:00\b/g,'').replace(/\bcan't\b/g,'can not').replace(/\bwon't\b/g,'will not').replace(/n't\b/g,' not').replace(/'re\b/g,' are').replace(/'ll\b/g,' will').replace(/'ve\b/g,' have').replace(/\bi'm\b/g,'i am').replace(/\b(it|that|what|there|he|she|where|who|here|how)'s\b/g,'$1 is').split(/\s+/).map(w=>w in CANN?CANN[w]:w.replace(/^'|'$/g,'')).join(' ').replace(/\s+/g,' ').trim()}
/* words of b that match a, in order */
function u2Ord(a,b){const n=a.length,m=b.length,D=Array.from({length:n+1},()=>new Uint16Array(m+1));for(let i=n-1;i>=0;i--)for(let j=m-1;j>=0;j--)D[i][j]=a[i]===b[j]?D[i+1][j+1]+1:Math.max(D[i+1][j],D[i][j+1]);const A=a.map(()=>0),B=b.map(()=>0);let i=0,j=0;while(i<n&&j<m){if(a[i]===b[j]){A[i++]=1;B[j++]=1}else if(D[i+1][j]>=D[i][j+1])i++;else j++}return {A,B}}
/* how well a target sentence was said: right words, right order */
function u2Exact(target,heard){const ws=String(target).split(/\s+/).filter(w=>/[a-z0-9]/i.test(w)),a=[],own=[];ws.forEach((w,k)=>u2Can(w).split(' ').filter(Boolean).forEach(x=>{a.push(x);own.push(k)}));const b=u2Can(heard).split(' ').filter(Boolean),r=u2Ord(a,b),bad=new Set(own.filter((k,i)=>!r.A[i])),miss=ws.filter((w,k)=>bad.has(k)).map(w=>w.replace(/^[^a-z0-9]+|[^a-z0-9]+$/gi,''));
 return {hit:ws.length-bad.size,tot:ws.length,s:(ws.length-bad.size)/Math.max(1,ws.length),miss,extra:r.B.filter(x=>!x).length,html:ws.map((w,k)=>`<span class="${bad.has(k)?'r':'g'}">${esc(w)}</span>`).join(' ')}}
function u2Diff(said,fixed){const S1=String(said).split(/\s+/).filter(Boolean),F=String(fixed).split(/\s+/).filter(Boolean),c=w=>u2Can(w)||w.toLowerCase(),r=u2Ord(S1.map(c),F.map(c));return {s:S1.map((w,i)=>r.A[i]?esc(w):`<s>${esc(w)}</s>`).join(' '),f:F.map((w,i)=>r.B[i]?esc(w):`<mark>${esc(w)}</mark>`).join(' ')}}
/* the "You said / Better / Say it again" card */
function u2FixCard(q,said,r,typed){const d=u2Diff(said,r.fixed);q.fix=r.fixed;q.mk={said,better:r.fixed,type:'grammar',date:dkey(),src:'Lesson'};S.mistakes.push(q.mk);S.mistakes=S.mistakes.slice(-300);save();
 const F=$('#u2Fb');F.innerHTML=`<div class="fixc"><div class="fixl">You ${typed?'wrote':'said'}</div><p class="fixs">${d.s}</p><div class="fixl good">Better</div><div class="fixb"><button class="hear sm" id="fixHear" aria-label="Hear the better sentence">🔊</button><b>${d.f}</b></div>${r.why?`<p class="fixw">${esc(r.why)}</p>`:''}${typed?'':'<button class="linkbtn" id="fixWrong">The app heard me wrong</button>'}</div>`;
 if(!typed){const M=$('#u2Mic'),T=$('#u2MicT');F.after(M,T);['u2Quiet','u2Ex','u2Heard','u2Hint'].forEach(i=>{const e=document.getElementById(i);e&&e.classList.add('hide')})}
 $('#fixHear').onclick=()=>sayOwn(r.fixed);setTimeout(()=>F.isConnected&&F.scrollIntoView({block:'center',behavior:'smooth'}),200)}
function u2FixUndo(q){S.mistakes=S.mistakes.filter(x=>x!==q.mk);q.mk=q.fix=null;save();$('#u2Fb').innerHTML=''}
window.__bc=(q,t)=>banCheck(q,t);
