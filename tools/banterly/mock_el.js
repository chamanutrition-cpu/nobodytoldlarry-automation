
window.ElevenLabsClient={Conversation:{startSession:async(o)=>{window.__o=o;window.__ctx=[];
 const conv={endSession:async()=>{window.__ended=(window.__ended||0)+1;o.onDisconnect&&o.onDisconnect()},sendContextualUpdate:t=>window.__ctx.push(t),setMicMuted:m=>window.__muted=m,sendUserMessage:t=>{(window.__sent=window.__sent||[]).push(t)}};
 setTimeout(()=>{o.onConnect&&o.onConnect({});o.onModeChange({mode:'speaking'});o.onMessage({message:'Hi! Ready to practise?',role:'agent',source:'ai'});o.onModeChange({mode:'listening'})},50);
 window.__conv=conv;return conv}}};
