/* ---------- hold to speak: in a call, Lumbli hears you only while you hold the button (or after one quick tap, until the next tap) ---------- */
const HT={soon:null,on:false,lock:false,tr:[],st:'',t:0,beat:null,tail:null,back:null};
const holdMode=()=>!!(call&&!call.done&&!call.opt.reading);
function holdMic(on){HT.on=on;HT.tr=HT.tr.filter(t=>t.readyState!=='ended');HT.tr.forEach(t=>{try{t.enabled=on}catch(e){}})}
/* every microphone the voice library opens during a call starts closed; silence keeps flowing, so Lumbli knows when you stopped */
try{const md=navigator.mediaDevices,g0=md.getUserMedia.bind(md);md.getUserMedia=async c=>{const s=await g0(c);if(holdMode())s.getAudioTracks().forEach(t=>{HT.tr.push(t);t.enabled=HT.on});return s}}catch(e){}
function holdUI(st){HT.st=st;const b=$('#callHold');callEl.dataset.turn=st;b.disabled=st==='wait'||st==='off';b.setAttribute('aria-pressed',HT.on);$('#callHint').textContent=st==='hold'?(HT.lock?'Tap when you finish':'Let go when you finish'):st==='talk'||st==='think'?' ':st==='wait'||st==='off'?' ':'Hold and speak'}
function holdOn(){if(!holdMode()||HT.on)return;clearTimeout(HT.tail);clearTimeout(HT.back);clearTimeout(HT.soon);HT.lock=false;HT.t=Date.now();holdMic(true);holdUI('hold');callStatus('I\'m listening…');window.haptic&&haptic('tap');
 holdBeat()}
/* "the learner is busy": Lumbli waits. Sent while the button is down, for the first 10 seconds of your turn (time to think), and while you read aloud.
   Without it he answers about 2 seconds after the last sound, so letting go of the button gets a quick answer. */
function holdAct(){try{conv&&conv.sendUserActivity&&conv.sendUserActivity()}catch(e){}}
function holdBeat(sec){clearInterval(HT.beat);const end=sec?Date.now()+sec*1000:Infinity;holdAct();HT.beat=setInterval(()=>{if(Date.now()>end||!holdMode())return clearInterval(HT.beat);holdAct()},900)}
const outVol=()=>{try{return conv&&conv.getOutputVolume?conv.getOutputVolume():0}catch(e){return 0}},inVol=()=>{try{return conv&&conv.getInputVolume?conv.getInputVolume():0}catch(e){return 0}};
/* reading room: the microphone is open, so a pause between two sentences must not end the turn */
setInterval(()=>{if(!call||call.done||!call.opt.reading||!conv||call.closing)return;const t=Date.now();if(inVol()>.02)HT.rd=t;if(t-(HT.rd||0)<5000)holdAct()},900);
function holdOff(quiet){if(!HT.on)return;clearInterval(HT.beat);HT.lock=false;clearTimeout(HT.tail);HT.tail=setTimeout(()=>holdMic(false),250);HT.on=false;if(quiet)return;holdUI('think');callStatus('Lumbli is thinking…');clearTimeout(HT.back);HT.back=setTimeout(()=>{if(HT.st==='think'&&holdMode()){holdUI('you');callStatus('I did not hear you. Hold and speak again.')}},9000)}
function holdReady(me){if(call===me&&holdMode()&&HT.st==='wait')holdUI('talk')}
function holdTurn(me,mode){if(!holdMode())return;if(me.closing){holdOff(true);holdUI('off');return}clearTimeout(HT.back);clearTimeout(HT.soon);
 /* a finger on the button always wins. Lumbli also pauses between his sentences, so "your turn" waits a moment */
 if(HT.on&&!HT.lock)return;if(mode==='speaking'){if(HT.on)holdOff(true);holdUI('talk')}else if(!HT.on){let q=HT.st==='talk'||HT.st==='wait'?6:0;const go=()=>{if(!holdMode()||HT.on||me.closing)return;if(q>0){q=outVol()>.01?6:q-1;HT.soon=setTimeout(go,150);return}holdUI('you');callStatus('Your turn');holdBeat(10)};go()}}
{const b=$('#callHold');let id=null;
 b.addEventListener('pointerdown',e=>{if(b.disabled)return;e.preventDefault();if(HT.on&&HT.lock){holdOff();return}id=e.pointerId;try{b.setPointerCapture(id)}catch(x){}holdOn()});
 const up=e=>{if(id===null||e.pointerId!==id)return;id=null;if(!HT.on)return;if(Date.now()-HT.t<350&&e.type==='pointerup'){HT.lock=true;holdUI('hold');return}holdOff()};
 b.addEventListener('pointerup',up);b.addEventListener('pointercancel',up);b.addEventListener('contextmenu',e=>e.preventDefault());['touchstart','selectstart'].forEach(n=>b.addEventListener(n,e=>e.preventDefault(),{passive:false}));
 /* keyboard and screen readers: one press starts, the next one stops */
 b.addEventListener('click',e=>{if(e.detail!==0||b.disabled)return;if(HT.on)holdOff();else{holdOn();HT.lock=true;holdUI('hold')}});
 document.addEventListener('visibilitychange',()=>{if(document.hidden&&HT.on)holdOff()})}
const startCall1=startCall;startCall=function(who,opt={}){clearInterval(HT.beat);clearTimeout(HT.tail);clearTimeout(HT.back);HT.tr=[];HT.on=HT.lock=false;holdUI('wait');return startCall1(who,opt)};window.startCall=startCall;
const finishCall1=finishCall;finishCall=function(me){clearTimeout(HT.soon);clearInterval(HT.beat);clearTimeout(HT.back);HT.on=HT.lock=false;HT.tr=[];holdUI('off');return finishCall1(me)};window.finishCall=finishCall;
window.__hold=()=>({on:HT.on,lock:HT.lock,mic:HT.tr.map(t=>t.enabled)});window.__fplan=()=>({next:planNext(),cu:S.cu,lvk:S.lvk,plan:S.plan});window.__fpass=()=>{S.us[S.cu].passed=1};
