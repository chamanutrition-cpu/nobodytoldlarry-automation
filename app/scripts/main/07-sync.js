/* ---------- sync ---------- */
const val=(dc,k)=>{let x=Array.isArray(dc)?dc.find(e=>e&&(e.data_collection_id===k||e.id===k)):dc?.[k];if(x&&typeof x==='object')x=x.value;return x==null?'':x};
const setNote=t=>$$('[data-syncnote]').forEach(e=>e.textContent=t);
let syncing=false;
async function syncNow(quiet){if(syncing)return;if(!mcp){if(!quiet)setNote('Sync needs your ElevenLabs connector. Ask Claude in your chat: "sync my English sessions".');return}
 syncing=true;$$('[data-sync]').forEach(b=>{b.disabled=true;b.textContent='…'});setNote('Syncing…');let added=0,sess=0,pending=0;
 try{for(const [agent,id] of [['sam',SAM_ID],['chloe',CHLOE_ID]]){
  const r=await mcp.callTool('ElevenLabs','agents_list_conversations',{agent_id:id,data_collection_ids:DC,page_size:30},{cache:false});
  const list=(r.payload&&(r.payload.conversations||r.payload.items))||[];
  for(const c of list){const cid=c.conversation_id;if(!cid||S.syncedIds.includes(cid))continue;
   const dc=c.data_collection_results,started=(c.start_time_unix_secs||0)*1000;
   if((!dc||!Object.keys(dc).length)&&Date.now()-started<864e5){pending++;continue}
   const dur=Math.round((c.call_duration_secs||0)/6)/10,date=dkey(new Date(started||Date.now()));S.syncedIds.push(cid);if(dur<0.5)continue;
   S.sessions.push({id:cid,agent,date,dur,mode:String(val(dc,'mode')),topic:String(val(dc,'topic')||c.call_summary_title||''),fluency:+val(dc,'fluency_score')||null,level:String(val(dc,'level_estimate')).trim()});sess++;
   S.days[date]=S.days[date]||{};S.days[date].talk=(S.days[date].talk||0)+1;
   String(val(dc,'new_phrases')).split('\n').forEach(l=>{const [p,m,e]=l.split('||').map(x=>(x||'').trim());const pp=p.replace(/[.]$/,'');if(pp&&pp.length<90&&!S.phrases.some(x=>x.p.toLowerCase()===pp.toLowerCase())){S.phrases.push({id:Math.random().toString(36).slice(2),p:pp,m,ex:e,box:0,due:addDays(dkey(),1),src:'Lumbli'});added++}});
   String(val(dc,'corrections')).split('\n').forEach(l=>{const mt=l.match(/said:\s*(.+?)\s*=>\s*better:\s*(.+?)\s*(?:\|\s*type:\s*(.+))?$/i);if(mt)S.mistakes.push({said:mt[1],better:mt[2],type:(mt[3]||'other').trim().toLowerCase(),date})});
   String(val(dc,'mispronounced_words')).split(/,(?![^()]*\))/).forEach(w=>{const mt=w.trim().match(/^([A-Za-z'’-]+)\s*(?:\(([^)]*)\))?/);if(mt)addWord(mt[1],mt[2]||'')});}}
  S.syncedIds=S.syncedIds.slice(-500);S.mistakes=S.mistakes.slice(-300);S.syncOK=Date.now();save();
  setNote(sess?`Synced ${sess} talk${sess>1?'s':''}: ${added} new phrase${added===1?'':'s'} in Words.`:pending?'Your last talk is still being analysed. Try again in a minute.':'Everything is up to date.');if(sess)toast(`✅ ${added} new phrases added to Words.`);renderHome();
 }catch(e){const c=e&&e.code;setNote(c==='server_not_connected'?'Add ElevenLabs in claude.ai Settings → Connectors, then tap Sync.':c==='needs_reauth'?'Reconnect ElevenLabs in claude.ai Settings → Connectors.':c==='not_in_manifest'||c==='approval_required'?'Tap Sync again and choose Allow for ElevenLabs.':'Could not reach ElevenLabs. Try again in a minute.')}
 syncing=false;$$('[data-sync]').forEach(b=>{b.disabled=false;b.textContent='Sync'})}
$$('[data-sync]').forEach(b=>b.onclick=()=>syncNow(false));
document.addEventListener('visibilitychange',()=>{if(document.visibilityState==='visible'&&S.syncOK&&S.lastOpen&&Date.now()-S.lastOpen<3*36e5)setTimeout(()=>syncNow(true),1500)});



