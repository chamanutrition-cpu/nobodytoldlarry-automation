/* ---------- sound ---------- */
let toastT=null;
function toast(msg,ms=7000){window.blog&&blog('toast',msg);$('#toastMsg').textContent=msg;$('#toast').classList.remove('hide');clearTimeout(toastT);toastT=setTimeout(()=>$('#toast').classList.add('hide'),ms)}
$('#toastX').onclick=()=>$('#toast').classList.add('hide');
const AUD=new Audio();AUD.preload='auto';let unlocked=false;
function unlock(){if(unlocked)return;unlocked=true;try{AUD.src=SILENT;const p=AUD.play();p&&p.catch(()=>{})}catch(e){}}
document.addEventListener('pointerdown',unlock,{capture:true});document.addEventListener('touchstart',unlock,{capture:true,passive:true});
/* lumbli.com plays the recordings from the big storage site (1 GB of voice does not fit twice) */
const ABASE=/(^|\.)lumbli\.com$/.test(location.hostname)?'https://chamanutrition-cpu.github.io/nobodytoldlarry-automation/english/':'';
const PACKS={},PACKV={};/* PACKV: packs that are already here, for checks that cannot wait */
/* course/turn (the example answers) lives next to the app, everything else in the big storage */
function pack(n){return PACKS[n]||(PACKS[n]=fetch((n.includes('/turn/')?'':ABASE)+'audio/'+n+'.json').then(r=>r.ok?r.json():{}).catch(()=>({})).then(j=>PACKV[n]=j))}
let playTok=0;
function playData(b64,rate=1){const tok=++playTok;return new Promise(res=>{try{AUD.pause();AUD.src='data:audio/mpeg;base64,'+b64;AUD.playbackRate=rate;AUD.preservesPitch=true;AUD.webkitPreservesPitch=true;
 AUD.onended=()=>res(tok===playTok);AUD.onerror=()=>res(false);const p=AUD.play();p&&p.catch(()=>res(false))}catch(e){res(false)}})}
function stopAll(){playTok++;try{AUD.pause()}catch(e){};try{tts&&tts.stop()}catch(e){};try{speechSynthesis.cancel()}catch(e){}}
let AIDX=null,AIDXS=null;function aidx(){return AIDX||(AIDX=fetch(ABASE+'audio/index.json').then(r=>r.ok?r.json():{}).catch(()=>({})).then(j=>(AIDXS=j,j)))}
setTimeout(aidx,1200);
/* sync check: true/false when the index is loaded, null when not loaded yet */
function hasClip(t){if(!AIDXS)return null;if(AIDXS[anorm(t)])return true;const parts=String(t).match(/[^.!?]+[.!?]+["')]*|[^.!?]+$/g)||[];return parts.length>1&&parts.every(s=>AIDXS[anorm(s)])}
function anorm(t){return String(t||'').toLowerCase().replace(/\u2019/g,"'").replace(/\s+/g,' ').trim().replace(/[.!?\u2026]+$/,'')}
async function packClip(t){const k=anorm(t);if(!k)return null;const ix=await aidx();const n=ix[k];if(!n)return null;const p=await pack(n);if(!p)return null;if(p[t])return p[t];for(const key in p)if(anorm(key)===k)return p[key];return null}
/* play the real recorded voice when we have it: whole text, or every sentence of it */
async function packSay(text,rate=1){let c=await packClip(text);if(c)return playData(c,rate);
 const parts=String(text).match(/[^.!?]+[.!?]+["')]*|[^.!?]+$/g)||[];if(parts.length<2)return false;const clips=[];
 for(const s of parts){const x=await packClip(s.trim());if(!x)return false;clips.push(x)}
 for(const x of clips){if(!await playData(x,rate))return false}return true}
let muteHint=0;
async function fallbackSay(text,rate=1){window.blog&&blog('say',text);const hc=hasClip(text);
 /* not recorded: the phone voice must start inside the tap (iPhone rule), so no waiting before it */
 if(hc!==true){if(!window.PAID_TTS&&await browserSay(text,rate))return true;return cloudSay(text,rate)}
 if(await packSay(text,rate))return true;if(!muteHint){muteHint=1;setTimeout(()=>toast('Using the phone voice. If you hear nothing, turn off silent mode.',5000),300)}if(!window.PAID_TTS){if(await browserSay(text,rate))return true;return cloudSay(text,rate)}if(await cloudSay(text,rate))return true;return browserSay(text,rate)}
function browserSay(text,rate=1){return new Promise(async res=>{if(tts){try{await tts.speak(text,{rate});return res(true)}catch(e){}}
 if('speechSynthesis' in window){try{if(!(call&&!call.done))aSess('playback');const ss=speechSynthesis;if(ss.speaking||ss.pending)ss.cancel();try{ss.resume()}catch(_){}const u=new SpeechSynthesisUtterance(text);u.lang='en-US';const vv=ss.getVoices().filter(v=>/^en[-_]US/i.test(v.lang));const pv=vv.find(v=>/Samantha|Ava|Allison|Google US/i.test(v.name))||vv[0];if(pv)u.voice=pv;u.rate=rate;let st=false;u.onstart=()=>st=true;u.onend=()=>res(true);u.onerror=()=>res(st);speechSynthesis.speak(u);setTimeout(()=>{if(!st&&!speechSynthesis.speaking)res(false)},2500);return}catch(e){}}res(false)})}
async function play(packName,key,text,rate=1){const p=await pack(packName);const b=p&&p[key];let ok=false;
 if(b)ok=await playData(b,rate);else if(text)ok=await fallbackSay(text,rate);
 if(!ok&&b&&AUD.error)toast('Sound could not play. Turn the volume up and check silent mode, then tap again.');return ok}
function wordPack(w){for(const p of PASSAGES)if(p.text.toLowerCase().includes(w))return 'w'+p.n;return 'wpairs'}
async function sayWord(w){w=wkey(w);if(!w)return;const pk=wordPack(w);let p=await pack(pk);if(!p[w]){p=await pack('wpairs');}
 if(p[w])return playData(p[w],0.95);for(const q of PASSAGES.concat(u2Lib())){const pp=await pack('w'+q.n);if(pp[w])return playData(pp[w],0.95)}return fallbackSay(w,0.8)}

