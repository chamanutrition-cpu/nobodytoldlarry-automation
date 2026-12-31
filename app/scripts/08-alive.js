/* Lumbli comes alive: a front-facing Lumbli made of 4 frames (mouth closed / half / open, and blink).
   - Call screen: big Lumbli, mouth follows his real voice level, rings follow your voice.
   - Lessons: the small Lumbli blinks and moves his mouth while a phrase is playing.
   - Reactions: hop on a right answer, shake on a wrong one, tap Lumbli for a bounce and a line.
   - Once a day on opening the app, Lumbli pops up and says hi. */
(function(){
var F=['talk0','talk1','talk2','blink'],RM=window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches;
F.forEach(function(n){var i=new Image();i.src='img/banty/'+n+'.webp'});
function live(cls){var d=document.createElement('div');d.className='lb '+(cls||'');d.setAttribute('aria-hidden','true');d.dataset.f='0';
 F.forEach(function(n,k){var i=document.createElement('img');i.src='img/banty/'+n+'.webp';i.alt='';i.className='lbf lbf'+k;i.draggable=false;d.appendChild(i)});
 d._nb=performance.now()+1500+Math.random()*2500;return d}
window.liveBanty=live;

/* who is talking? */
var aud=null,_play=HTMLMediaElement.prototype.play;
HTMLMediaElement.prototype.play=function(){aud=this;return _play.apply(this,arguments)};
function lessonTalking(){try{if(window.speechSynthesis&&speechSynthesis.speaking)return true}catch(e){}return !!(aud&&!aud.paused&&!aud.ended)}
function conv(){try{return window.__conv&&__conv()}catch(e){return null}}

/* call stage */
function stage(){var c=document.getElementById('call');if(!c)return null;var s=document.getElementById('bstage');
 if(c.classList.contains('hide')){if(s)s.remove();c.classList.remove('has-stage');return null}
 if(!s){s=document.createElement('div');s.id='bstage';s.setAttribute('aria-hidden','true');
  s.innerHTML='<span class="ring r1"></span><span class="ring r2"></span>';s.appendChild(live('lb-call'));
  var log=document.getElementById('callLog');c.insertBefore(s,log);c.classList.add('has-stage')}
 return s}

/* lessons: swap the small header Lumbli for the live one */
function lesson(){document.querySelectorAll('.bty').forEach(function(b){if(b.querySelector('.lb'))return;var first=b.firstElementChild;if(!first||first.tagName==='P')return;
 var l=live('lb-sm');first.replaceWith(l)})}

/* animation loop */
var ov=0,iv=0,pk=.15,last=0;
function tick(t){requestAnimationFrame(tick);if(t-last<60)return;last=t;
 var s=stage(),c=conv(),av=document.getElementById('callAv');
 if(s){var speaking=av&&av.classList.contains('playing'),o=0,i=0;
  try{if(c){o=c.getOutputVolume?c.getOutputVolume():0;i=c.getInputVolume?c.getInputVolume():0}}catch(e){}
  if(speaking&&!o)o=Math.random()<.3?0:Math.random()*.3; /* no level available: natural flapping */
  ov=ov*.35+o*.65;iv=iv*.6+(speaking?0:i)*.4;pk=Math.max(.06,pk*.985,ov);
  var r=ov/pk,lb=s.querySelector('.lb'),want=speaking?(r<.38?0:r<.85?1:2):-1;
  if(want!==lb._talk&&(t-(lb._ts||0)>130||want===-1)){lb._talk=want;lb._ts=t}
  s.classList.toggle('speaking',!!speaking);s.classList.toggle('listening',!speaking&&iv>.03);
  s.style.setProperty('--iv',Math.min(1,iv*3).toFixed(3))}
 var lt=lessonTalking();
 document.querySelectorAll('.lb').forEach(function(lb){var f=0;
  if(lb.classList.contains('lb-call')){f=lb._talk>=0?lb._talk:0}
  else if(lt&&lb.classList.contains('lb-sm')||lb._say>t){if(t-(lb._ts||0)>140){lb._sf=Math.random()<.45?0:(Math.random()<.75?1:2);lb._ts=t}f=lb._sf||0}
  if(f===0&&!RM){if(t>lb._nb){lb._be=t+130;lb._nb=t+2200+Math.random()*3800}if(lb._be>t)f=3}
  if(lb.dataset.f!==String(f))lb.dataset.f=f})}
requestAnimationFrame(tick);

/* reactions */
function pop(el,cls){if(!el||RM)return;el.classList.remove(cls);void el.offsetWidth;el.classList.add(cls);setTimeout(function(){el.classList.remove(cls)},700)}
function react(){document.querySelectorAll('.fbb').forEach(function(f){if(f._r)return;f._r=1;var ok=f.classList.contains('ok');pop(f.querySelector('.bpose,.bp-fb,svg'),ok?'hop':'shake')})}
var LINES=["Let's go!","You've got this!","Nice to see you!","One more?","Keep going!","I'm proud of you!","Practice makes progress!"];
function say(el,text){var r=el.getBoundingClientRect(),b=document.createElement('div');b.className='bsay';b.textContent=text;b.setAttribute('role','status');
 document.body.appendChild(b);var x=Math.min(innerWidth-12-b.offsetWidth,Math.max(12,r.left+r.width/2-b.offsetWidth/2));
 b.style.left=x+'px';b.style.top=Math.max(8,r.top-b.offsetHeight-8)+'px';setTimeout(function(){b.classList.add('out')},1600);setTimeout(function(){b.remove()},2000)}
document.addEventListener('click',function(e){var el=e.target.closest&&e.target.closest('.bpose,.lb');if(!el||el.closest('#bstage'))return;
 if(el.closest('button,a,.lvopt'))return;
 pop(el,'hop');if(window.haptic)try{haptic('light')}catch(_){}
 if(el.classList.contains('lb'))el._say=performance.now()+900;
 say(el,LINES[Math.floor(Math.random()*LINES.length)])});

/* hello once a day */
function hello(){if(tabNow()&&tabNow()!=='#home')return;var S={};try{S=JSON.parse(localStorage.ec_state||'{}')}catch(e){}if(!S.onb)return;
 var d=new Date().toDateString();try{if(localStorage.bl_hi===d)return;localStorage.bl_hi=d}catch(e){return}
 if(document.getElementById('call')&&!document.getElementById('call').classList.contains('hide'))return;
 var w=document.createElement('div');w.id='bhello';w.setAttribute('role','status');var l=live('lb-hi');l._say=performance.now()+1700;
 var b=document.createElement('div');b.className='bhb';var h=new Date().getHours();
 b.textContent=(h<12?'Good morning':h<18?'Hi':'Good evening')+(S.name?', '+S.name:'')+'! Ready for today?';
 w.appendChild(b);w.appendChild(l);document.body.appendChild(w);
 w.addEventListener('click',function(){w.classList.add('out')});
 addEventListener('hashchange',function(){w.remove()},{once:true});setTimeout(function(){w.classList.add('out')},3600);setTimeout(function(){w.remove()},4300)}
/* no pop-up hello: it covered the lesson card */

var q=0;new MutationObserver(function(){if(q)return;q=requestAnimationFrame(function(){q=0;lesson();react()})}).observe(document.body,{childList:true,subtree:true});
})();
