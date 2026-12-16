/* ---------- natural voice for any phrase (ElevenLabs reader, cached on the phone) ---------- */
const READER_ID='agent_6201m9b283y1f0s8490s7ax4ps2c';
const ttsKey=t=>'tts/'+encodeURIComponent(String(t).trim().toLowerCase().slice(0,400));
function wav(chunks,rate){const parts=chunks.map(b=>{const s=atob(b),u=new Uint8Array(s.length);for(let i=0;i<s.length;i++)u[i]=s.charCodeAt(i);return u});const n=parts.reduce((a,p)=>a+p.length,0),buf=new ArrayBuffer(44+n),v=new DataView(buf);
 const w=(o,s)=>{for(let i=0;i<s.length;i++)v.setUint8(o+i,s.charCodeAt(i))};w(0,'RIFF');v.setUint32(4,36+n,true);w(8,'WAVE');w(12,'fmt ');v.setUint32(16,16,true);v.setUint16(20,1,true);v.setUint16(22,1,true);v.setUint32(24,rate,true);v.setUint32(28,rate*2,true);v.setUint16(32,2,true);v.setUint16(34,16,true);w(36,'data');v.setUint32(40,n,true);
 let o=44;parts.forEach(p=>{new Uint8Array(buf,o,p.length).set(p);o+=p.length});return new Blob([buf],{type:'audio/wav'})}
function fetchSpeech(text){return new Promise(res=>{let ws,chunks=[],idle=null,done=false,rate=16000;
 const finish=()=>{if(done)return;done=true;clearTimeout(idle);clearTimeout(hard);try{ws&&ws.close()}catch(e){}res(chunks.length?wav(chunks,rate):null)};
 const hard=setTimeout(finish,20000);
 try{ws=new WebSocket('wss://api.elevenlabs.io/v1/convai/conversation?agent_id='+READER_ID)}catch(e){return res(null)}
 ws.onopen=()=>{try{ws.send(JSON.stringify({type:'conversation_initiation_client_data'}))}catch(e){}};
 ws.onmessage=e=>{let m;try{m=JSON.parse(e.data)}catch(x){return}
  if(m.type==='conversation_initiation_metadata'){const f=(m.conversation_initiation_metadata_event||{}).agent_output_audio_format||'pcm_16000';rate=parseInt(f.split('_')[1])||16000;ws.send(JSON.stringify({type:'user_message',text:'READ: '+text}))}
  else if(m.type==='ping'){try{ws.send(JSON.stringify({type:'pong',event_id:m.ping_event.event_id}))}catch(x){}}
  else if(m.type==='audio'&&m.audio_event&&m.audio_event.audio_base_64){chunks.push(m.audio_event.audio_base_64);clearTimeout(idle);idle=setTimeout(finish,1500)}};
 ws.onerror=finish;ws.onclose=finish})}
async function speechBlob(text,fetchIt=true){const k=ttsKey(text);try{const c=await caches.open('banterly-voice');const r=await c.match(k);if(r)return await r.blob()}catch(e){}
 if(!fetchIt||!navigator.onLine||!window.PAID_TTS)return null;const b=await fetchSpeech(text);if(b){try{const c=await caches.open('banterly-voice');await c.put(k,new Response(b,{headers:{'content-type':'audio/wav'}}))}catch(e){}}return b}
function playBlob(b,rate=1){const tok=++playTok;return new Promise(res=>{try{AUD.pause();AUD.src=URL.createObjectURL(b);AUD.playbackRate=rate;AUD.onended=()=>res(tok===playTok);AUD.onerror=()=>res(false);const p=AUD.play();p&&p.catch(()=>res(false))}catch(e){res(false)}})}
async function cloudSay(text,rate=1){let t0=setTimeout(()=>{const pop=$('#wpop');pop.textContent='🔊 Getting the voice…';pop.classList.remove('hide');clearTimeout(pop._t);pop._t=setTimeout(()=>pop.classList.add('hide'),4000)},600);
 const b=await speechBlob(text);clearTimeout(t0);$('#wpop').classList.add('hide');return b?playBlob(b,rate):false}
let prefetching=false;
async function prefetchVoices(list){if(prefetching||!navigator.onLine)return;prefetching=true;for(const t of list.slice(0,12)){if(!(await speechBlob(t,false)))await speechBlob(t,true)}prefetching=false}
const phraseText=p=>p.p+(p.ex?'. '+p.ex:'');

