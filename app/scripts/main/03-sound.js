/* ---------- sound ---------- */
let toastT=null;
function toast(msg,ms=7000){window.blog&&blog('toast',msg);$('#toastMsg').textContent=msg;$('#toast').classList.remove('hide');clearTimeout(toastT);toastT=setTimeout(()=>$('#toast').classList.add('hide'),ms)}
$('#toastX').onclick=()=>$('#toast').classList.add('hide');
const AUD=new Audio();AUD.preload='auto';let unlocked=false;
function unlock(){if(unlocked)return;unlocked=true;try{AUD.src=SILENT;const p=AUD.play();p&&p.catch(()=>{})}catch(e){}}
document.addEventListener('pointerdown',unlock,{capture:true});document.addEventListener('touchstart',unlock,{capture:true,passive:true});
const PACKS={};
function pack(n){return PACKS[n]||(PACKS[n]=fetch('audio/'+n+'.json').then(r=>r.ok?r.json():{}).catch(()=>({})))}
let playTok=0;
function playData(b64,rate=1){const tok=++playTok;return new Promise(res=>{try{AUD.pause();AUD.src='data:audio/mpeg;base64,'+b64;AUD.playbackRate=rate;AUD.preservesPitch=true;AUD.webkitPreservesPitch=true;
 AUD.onended=()=>res(tok===playTok);AUD.onerror=()=>res(false);const p=AUD.play();p&&p.catch(()=>res(false))}catch(e){res(false)}})}
function stopAll(){playTok++;try{AUD.pause()}catch(e){};try{tts&&tts.stop()}catch(e){};try{speechSynthesis.cancel()}catch(e){}}
async function fallbackSay(text,rate=1){window.blog&&blog('say',text);if(!window.PAID_TTS){if(await browserSay(text,rate))return true;return cloudSay(text,rate)}if(await cloudSay(text,rate))return true;return browserSay(text,rate)}
function browserSay(text,rate=1){return new Promise(async res=>{if(tts){try{await tts.speak(text,{rate});return res(true)}catch(e){}}
 if('speechSynthesis' in window){try{if(!(call&&!call.done))aSess('playback');const ss=speechSynthesis;if(ss.speaking||ss.pending)ss.cancel();try{ss.resume()}catch(_){}const u=new SpeechSynthesisUtterance(text);u.lang='en-US';const vv=ss.getVoices().filter(v=>/^en[-_]US/i.test(v.lang));const pv=vv.find(v=>/Samantha|Ava|Allison|Google US/i.test(v.name))||vv[0];if(pv)u.voice=pv;u.rate=rate;let st=false;u.onstart=()=>st=true;u.onend=()=>res(true);u.onerror=()=>res(st);speechSynthesis.speak(u);setTimeout(()=>{if(!st&&!speechSynthesis.speaking)res(false)},2500);return}catch(e){}}res(false)})}
async function play(packName,key,text,rate=1){const p=await pack(packName);const b=p&&p[key];let ok=false;
 if(b)ok=await playData(b,rate);else if(text)ok=await fallbackSay(text,rate);
 if(!ok&&b&&AUD.error)toast('Sound could not play. Turn the volume up and check silent mode, then tap again.');return ok}
function wordPack(w){for(const p of PASSAGES)if(p.text.toLowerCase().includes(w))return 'w'+p.n;return 'wpairs'}
async function sayWord(w){w=wkey(w);if(!w)return;const pk=wordPack(w);let p=await pack(pk);if(!p[w]){p=await pack('wpairs');}
 if(p[w])return playData(p[w],0.95);for(const q of PASSAGES.concat(u2Lib())){const pp=await pack('w'+q.n);if(pp[w])return playData(pp[w],0.95)}return fallbackSay(w,0.8)}

