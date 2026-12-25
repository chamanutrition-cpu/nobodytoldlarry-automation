/* Locked-feature teasers (Airlearn idea #4): an empty section shows a picture,
   what unlocks it, and one button, instead of "Nothing yet." */
(function(){
var T=[
 {box:'fluBars',pose:'phone',chips:['7/10','8/10'],title:'Your speaking score',
  text:'Have one talk with Lumbli. He gives you a score out of 10 after every call.',lock:'Unlocks after 1 talk',btn:'Talk to Lumbli',href:'#talk'},
 {box:'wpmBars',pose:'read',chips:['120 wpm','150 wpm'],title:'Your reading speed',
  text:'Read one short text out loud. We count your words per minute and show your progress here.',lock:'Unlocks after 1 reading',btn:'Read a text',href:'#read'}
];
function apply(){T.forEach(function(t){var b=document.getElementById(t.box);if(!b)return;var card=b.closest('.card');if(!card)return;
 var empty=/Nothing yet/.test(b.textContent);
 var tz=card.querySelector('.tz');
 if(!empty){if(tz){tz.remove();card.classList.remove('tzcard')}return}
 if(tz)return;
 card.classList.add('tzcard');
 var d=document.createElement('div');d.className='tz';
 var pic=document.createElement('div');pic.className='tzpic';pic.setAttribute('aria-hidden','true');
 t.chips.forEach(function(c,i){var s=document.createElement('span');s.className='mchip mchip'+i;s.textContent=c;pic.appendChild(s)});
 if(window.bantyPose)pic.appendChild(window.bantyPose(t.pose,'bp-tz'));
 d.appendChild(pic);
 d.insertAdjacentHTML('beforeend','<span class="tzlock"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 10V8a5 5 0 0 1 10 0v2h1a1 1 0 0 1 1 1v9a1 1 0 0 1-1 1H6a1 1 0 0 1-1-1v-9a1 1 0 0 1 1-1zm2 0h6V8a3 3 0 0 0-6 0z"/></svg>'+t.lock+'</span><h3>'+t.title+'</h3><p>'+t.text+'</p><a class="btn main wide" href="'+t.href+'">'+t.btn+'</a>');
 card.insertBefore(d,card.firstChild)})}
var q=0;new MutationObserver(function(){if(q)return;q=requestAnimationFrame(function(){q=0;apply()})}).observe(document.body,{childList:true,subtree:true});
function sgoal(){var g=document.getElementById('goalCard');if(!g)return;var S={};try{S=JSON.parse(localStorage.ec_state||'{}')}catch(e){}
 var goal=S.streakGoal;var row=g.querySelector('.sgoal');if(!goal){if(row)row.remove();return}
 var n=parseInt((document.getElementById('stStreak')||{}).textContent,10)||0,done=n>=goal;
 var txt=done?'You reached your '+goal+'-day goal!':(n?'Day '+n+' of your '+goal+'-day streak goal':'Practise today to start your '+goal+'-day goal');
 if(!row){row=document.createElement('div');row.className='sgoal';row.innerHTML='<span class="sgf" aria-hidden="true"><svg viewBox="0 0 48 56"><path d="M24 2c4 10 16 16 16 31a16 16 0 0 1-32 0c0-7 3-11 6-14 0 5 2 8 5 9-1-12 3-20 5-26z"/></svg></span><span class="sgt"></span><span class="sgbar"><i></i></span>';g.appendChild(row)}
 var w=Math.min(100,Math.round(n/goal*100))+'%';if(row.querySelector('.sgt').textContent!==txt)row.querySelector('.sgt').textContent=txt;var bar=row.querySelector('.sgbar i');if(bar.style.width!==w)bar.style.width=w}
var qOpen=false;
function qfold(){var g=document.getElementById('goalCard'),L=document.getElementById('todayL');if(!g||!L)return;
 var rows=L.querySelectorAll('.qrow'),done=L.querySelectorAll('.qchest.got').length,claim=L.querySelector('.qclaim');
 var open=qOpen||!!claim;g.classList.toggle('qcol',!open);
 var b=g.querySelector('.qtog');if(!b){b=document.createElement('button');b.className='qtog linkbtn';b.type='button';b.onclick=function(){qOpen=!qOpen;qfold()};g.insertBefore(b,L)}
 var txt=open?'Hide quests':"See today's quests ("+done+' of '+rows.length+')';if(b.textContent!==txt)b.textContent=txt;b.setAttribute('aria-expanded',open?'true':'false');b.classList.toggle('hide',!!claim)}
var _a=apply;apply=function(){_a();sgoal();qfold()};
setTimeout(apply,300);
})();
