/* Gentle movement (Airlearn idea #2): drifting clouds, floating phrases,
   Lumbli breathing, and a "getting ready" peek after onboarding. All of it is
   decoration (aria-hidden) and switches off with reduced motion. */
(function(){
var CLOUD='<svg viewBox="0 0 120 52" aria-hidden="true"><path d="M22 48a17 17 0 0 1 3-33 23 23 0 0 1 43-7 17 17 0 0 1 29 11 14 14 0 0 1 2 29z"/></svg>';
function el(tag,cls,html){var e=document.createElement(tag);e.className=cls;if(html)e.innerHTML=html;e.setAttribute('aria-hidden','true');return e}
function clouds(n){var w=el('div','mcl');for(var i=0;i<n;i++){var c=el('span','mc mc'+i,CLOUD);w.appendChild(c)}return w}
function chips(list){var w=el('div','mchips');list.forEach(function(t,i){var c=el('span','mchip mchip'+i);c.textContent=t;w.appendChild(c)});return w}

/* 1. sky band with drifting clouds behind the top of every screen */
function sky(){if(document.getElementById('skyfx'))return;var s=el('div','');s.id='skyfx';s.appendChild(clouds(3));document.body.insertBefore(s,document.body.firstChild)}

/* 2. Talk hero: phrases float around Lumbli */
function talkHero(){var h=document.getElementById('talkHeroB');if(!h||h.querySelector('.mchips'))return;h.appendChild(chips(['Hi!','Sure!','No worries']))}

/* 3. Welcome screen: big Lumbli in the sky with greetings around him */
function welcome(){var I=document.getElementById('onbIn');if(!I||!I.querySelector('#onbName')||I.querySelector('.obhero'))return;
 var h=el('div','obhero');h.appendChild(clouds(3));
 h.appendChild(chips(['Hi!',"How's it going?",'Nice to meet you','Hey there']));
 if(window.bantyPose){var b=window.bantyPose('cheer','bp-ob');h.appendChild(b)}
 var wd=I.querySelector('.wd');if(wd)wd.style.display='none';
 I.insertBefore(h,I.firstChild)}

/* 4. after onboarding: Lumbli peeks over a cloud while the plan gets ready */
window.readyPeek=function(done){var r=window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches;
 if(r){done&&done();return}
 var o=el('div','');o.id='readyfx';o.removeAttribute('aria-hidden');o.setAttribute('role','status');
 var stage=el('div','rpstage');if(window.bantyPose)stage.appendChild(window.bantyPose('cheer','bp-peek'));
 stage.appendChild(el('div','rpcloud','<svg viewBox="0 0 400 90" preserveAspectRatio="none"><path d="M0 90V62c18-4 30-2 40 4 6-24 34-36 58-26 14-22 48-26 66-6 18-10 40-4 50 10 16-10 38-8 50 6 14-14 40-14 54 2 22-8 40 0 82 4v44z"/></svg>'));
 o.appendChild(stage);var t=document.createElement('p');t.textContent='Getting your plan ready…';o.appendChild(t);
 document.body.appendChild(o);
 setTimeout(function(){t.remove();o.setAttribute('aria-hidden','true');o.classList.add('out');done&&done()},1700);
 setTimeout(function(){o.remove()},2300)};

function small(){document.querySelectorAll('.obhero.obsm:empty').forEach(function(h){h.appendChild(clouds(3));if(window.bantyPose)h.appendChild(window.bantyPose(h.classList.contains('obbell')?'bell':'trophy','bp-ob'))})}
function run(){sky();talkHero();welcome();small()}
var q=0;new MutationObserver(function(){if(q)return;q=requestAnimationFrame(function(){q=0;run()})}).observe(document.body,{childList:true,subtree:true});
setTimeout(run,200);
})();
