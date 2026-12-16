/* Airlearn ideas #1 and #5: big Banty scenes at the top of each tab,
   and a "new phrase" card hanging on a pin with teacher Banty pointing at it. */
(function(){
function scene(name,alt){var i=new Image();i.src='img/scenes/'+name+'.webp';i.alt='';i.setAttribute('aria-hidden','true');i.className='scn';i.width=960;i.height=540;i.decoding='async';return i}

function home(){var v=document.getElementById('v-home'),g=document.getElementById('goalCard');if(!v||!g||v.querySelector('.scnband'))return;
 var b=document.createElement('div');b.className='scnband';b.appendChild(scene('learn'));g.parentNode.insertBefore(b,g);document.documentElement.classList.add('has-scn')}

function banner(card,name){if(!card||card.classList.contains('scncard'))return;card.classList.add('scncard');var w=document.createElement('div');w.className='scnw';w.appendChild(scene(name));card.insertBefore(w,card.firstChild);return w}

function tabs(){
 banner(document.querySelector('#v-words .unit'),'review');
 banner(document.querySelector('#v-progress>.card:first-of-type'),'me');
 var h=document.querySelector('#v-talk .bhero');if(h&&!h.classList.contains('scncard')){var w=banner(h,'talk');
  var c=document.querySelector('#talkHeroB .mchips');if(w&&c)w.appendChild(c)}
}

/* lesson: "say it" phrase on a hanging card, teacher Banty pointing */
function lesson(){var body=document.getElementById('lBody');if(!body)return;var card=body.querySelector('.lph');
 var t=null;try{var L=window.__ls&&__ls();t=L&&!L.fin&&L.q[L.i]?L.q[L.i].t:null}catch(e){}
 var teach=body.querySelector('.bp-teach');
 if(!card||t!=='say'){if(teach)teach.remove();return}
 if(!card.classList.contains('hang')){card.classList.add('hang');
  var pin=document.createElement('span');pin.className='hpin';pin.setAttribute('aria-hidden','true');card.insertBefore(pin,card.firstChild);
  var lab=document.createElement('span');lab.className='hlab';lab.textContent='New phrase';card.insertBefore(lab,pin.nextSibling)}
 if(!teach&&window.bantyPose){teach=window.bantyPose('teach','bp-teach');body.appendChild(teach)}}

function run(){home();tabs();lesson()}
var q=0;new MutationObserver(function(){if(q)return;q=requestAnimationFrame(function(){q=0;run()})}).observe(document.body,{childList:true,subtree:true});
setTimeout(run,250);
['learn','review','talk','me'].forEach(function(n,k){setTimeout(function(){var i=new Image();i.src='img/scenes/'+n+'.webp'},2500+k*400)});
})();
