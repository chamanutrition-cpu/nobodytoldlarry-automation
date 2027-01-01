/* ---------- record your own voice ---------- */
const VREC={ok:!!(navigator.mediaDevices&&navigator.mediaDevices.getUserMedia&&window.MediaRecorder)};
let vr=null;
async function recVoice({max=15,auto=true,onTick}={}){if(!VREC.ok)return null;stopAll();aSess('play-and-record');
 let ac=null;try{ac=new (window.AudioContext||window.webkitAudioContext)();if(ac.resume)ac.resume().catch(()=>{})}catch(e){ac=null}
 let stream;try{stream=await navigator.mediaDevices.getUserMedia({audio:{echoCancellation:true,noiseSuppression:true,autoGainControl:true}})}catch(e){try{ac&&ac.close()}catch(_){}toast('Allow the microphone so Lumbli can record your voice.',4000);return null}
 const type=['audio/mp4','audio/webm;codecs=opus','audio/webm','audio/ogg'].find(t=>{try{return MediaRecorder.isTypeSupported(t)}catch(e){return false}})||'';
 let mr;try{mr=new MediaRecorder(stream,type?{mimeType:type}:undefined)}catch(e){stream.getTracks().forEach(t=>t.stop());return null}
 const chunks=[];mr.ondataavailable=e=>{if(e.data&&e.data.size){chunks.push(e.data);bytes+=e.data.size}};
 let an=null;try{if(ac){if(ac.state!=='running')await ac.resume().catch(()=>{});an=ac.createAnalyser();an.fftSize=1024;ac.createMediaStreamSource(stream).connect(an)}}catch(e){an=null}
 const t0=performance.now();let spoke=!an,live=false,lastLoud=t0,raf=0,tm=0,done=false,bytes=0;
 return new Promise(res=>{
  const fin=()=>{stream.getTracks().forEach(t=>t.stop());try{ac&&ac.close()}catch(e){}vr=null;setTimeout(spkReset,150);const dur=(performance.now()-t0)/1000;
   res(chunks.length?{blob:new Blob(chunks,{type:mr.mimeType||type||'audio/mp4'}),dur,spoke:(an&&live)?spoke:bytes>3000,measured:!!(an&&live)}:null)};
  const stop=()=>{if(done)return;done=true;cancelAnimationFrame(raf);clearTimeout(tm);try{if(mr.state!=='inactive')mr.stop();else fin()}catch(e){fin()}};
  mr.onstop=fin;vr={stop};
  const buf=an?new Uint8Array(an.fftSize):null;
  const tick=()=>{let lvl=0;const now=performance.now();if(an){an.getByteTimeDomainData(buf);let s=0;for(let i=0;i<buf.length;i++){const x=(buf[i]-128)/128;s+=x*x}const rms=Math.sqrt(s/buf.length);lvl=rms;if(!live&&buf.some(v=>v!==128))live=true;if(rms>0.035){spoke=true;lastLoud=now}}
   onTick&&onTick((now-t0)/1000,lvl);
   if(auto&&live&&spoke&&now-lastLoud>1500)return stop();if(auto&&live&&!spoke&&now-t0>8000)return stop();raf=requestAnimationFrame(tick)};
  tm=setTimeout(stop,max*1000);try{mr.start(250)}catch(e){return stop()}tick()})}
function stopVoice(){if(vr)vr.stop()}

/* compare widget: native vs me */
function cmpHtml(id,label){return `<div class="cmp" id="${id}"><p class="cmpT">🎧 ${label||'Hear yourself next to the native speaker'}</p>
 <div class="cmprow"><button class="cbtn" data-c="nat">▶ Native</button><button class="cbtn" data-c="me" disabled>▶ Me</button><button class="cbtn" data-c="both" disabled>▶ Both</button></div>
 <button class="main wide crec" data-c="rec">🎙 Record &amp; compare</button><p class="cmsg"></p></div>`}
function cmpWire(id,playNative,onRec){const el=document.getElementById(id);if(!el)return;let me=null;
 const B=c=>el.querySelector(`[data-c="${c}"]`),msg=el.querySelector('.cmsg');
 if(!VREC.ok){B('rec').disabled=true;msg.textContent='Recording is not available in this browser.'}
 B('nat').onclick=()=>{stopVoice();playNative()};
 B('me').onclick=()=>me&&playBlob(me.blob);
 B('both').onclick=async()=>{if(!me)return;msg.textContent='Native first, then you…';await playNative();await new Promise(r=>setTimeout(r,300));await playBlob(me.blob);msg.textContent='Did you hear a difference? Record again to get closer.'};
 B('rec').onclick=async()=>{if(vr){stopVoice();return}const b=B('rec');b.textContent='⏹ Stop';b.classList.add('recing');msg.textContent='Recording… say it now. It stops when you stop talking.';
  const r=await recVoice({max:15,onTick:s=>{msg.textContent='Recording… '+Math.floor(s)+'s · tap ⏹ Stop when you finish'}});b.classList.remove('recing');b.textContent='🎙 Record again';
  if(!r||!r.spoke){msg.textContent='I could not hear anything. Try again a bit louder.';return}
  me=r;B('me').disabled=false;B('both').disabled=false;addSpeak(Math.max(1,r.dur-1.5));onRec&&onRec(r);
  msg.textContent='Here you are 👇 Then tap ▶ Both to hear the difference.';await playBlob(me.blob)}}

