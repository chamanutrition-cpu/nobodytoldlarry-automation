/* Tabs. In an iPhone Home Screen app a change of #address makes iOS forget the microphone permission and ask again
   (webkit.org/b/215884), so there the tab lives in a variable and the address never changes. */
(function(){var v=window.__iosApp!==undefined?window.__iosApp:navigator.standalone===true,cur=location.hash;
window.tabNow=function(){return v?cur:location.hash};
window.setTab=function(h){if(!v){location.hash=h;return}if(h.charAt(0)!=='#')h='#'+h;if(h===cur)return;cur=h;window.dispatchEvent(new Event('hashchange'));window.scrollTo(0,0)};
if(v)document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('a[href^="#"]');if(!a||e.defaultPrevented)return;e.preventDefault();window.setTab(a.getAttribute('href'))})})();
