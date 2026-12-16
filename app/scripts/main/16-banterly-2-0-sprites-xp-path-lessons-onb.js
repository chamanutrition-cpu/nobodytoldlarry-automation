/* ===== Banterly 2.0: sprites, XP, path, lessons, onboarding ===== */
const ATL_SQ='https://d2ol7oe51mr4n9.cloudfront.net/user_3FohKdcf9NhijWIRCTsjqT5Oa7X/96f2be7d-0c08-4bea-bf29-98cc399fa0a9.webp',
 ATL_WD='https://d2ol7oe51mr4n9.cloudfront.net/user_3FohKdcf9NhijWIRCTsjqT5Oa7X/3f0591e6-9eaf-4c5f-a824-6933391b3105.webp',
 HERO='https://d2ol7oe51mr4n9.cloudfront.net/user_3FohKdcf9NhijWIRCTsjqT5Oa7X/98aec4d8-7d42-4801-902e-028a19da4c27.webp';
const SQN='sam chloe m_daily m_scene m_phone m_deep m_debate m_listen m_accent m_fix m_story m_fluency m_mission m_test m_small m_humour m_date trophy flame'.split(' '),
 WDN='u1 u2 u3 u4 u5 u6 read listen words onboard'.split(' ');
function sq(n){const i=SQN.indexOf(n);return `background-image:url(${ATL_SQ});background-position:${(i%5)/4*100}% ${Math.floor(i/5)/3*100}%`}
function wd(n){const i=WDN.indexOf(n);return `background-image:url(${ATL_WD});background-position:${(i%2)*100}% ${Math.floor(i/2)/4*100}%`}
const UNITS=[
{id:'u1',t:'Everyday Talk',lv:'A2+',c:'#F59E0B',c2:'#FEF3C7',img:'u1',d:'Sound natural in daily life',items:[
 {p:"How's it going?",m:'A friendly way to say "How are you?"',ex:"Hey Mike, how's it going?",good:"Hey, how's it going?",bad:"Hey, how it is going?"},
 {p:"Not bad, you?",m:'A short, natural answer to "How are you?"',ex:"Not bad, you? Busy week?",good:"Not bad, how about you?",bad:"I am fine thank you and you?"},
 {p:"I'm running late",m:'I will arrive later than planned',ex:"Sorry, I'm running late. I'll be there in ten minutes.",good:"I'm running a bit late.",bad:"I am late running a bit."},
 {p:"I'm on my way",m:'I am going there now',ex:"I'm on my way, see you soon!",good:"I'm on my way.",bad:"I'm in my way."},
 {p:"Sounds good",m:'Yes, I agree with the plan',ex:"Lunch at noon? Sounds good.",good:"Sounds good to me.",bad:"It sounds goods."},
 {p:"I'll let you know",m:'I will tell you later when I decide',ex:"I'm not sure yet. I'll let you know tonight.",good:"I'll let you know tomorrow.",bad:"I will let you to know tomorrow."},
 {p:"No worries",m:'It is okay, no problem',ex:"Sorry I'm late! — No worries.",good:"No worries at all.",bad:"No worry at all."},
 {p:"What do you do for a living?",m:'What is your job?',ex:"So, what do you do for a living?",good:"What do you do for a living?",bad:"What is your living job?"},
 {p:"I'm into...",m:'I really like and enjoy...',ex:"I'm really into hiking these days.",good:"I'm into fitness and travel.",bad:"I'm into to fitness."},
 {p:"Catch you later",m:'A casual way to say goodbye',ex:"Okay, I gotta go. Catch you later!",good:"Catch you later!",bad:"Catch you after."}]},
{id:'u2',t:'Around Town',lv:'B1',c:'#10B981',c2:'#D1FAE5',img:'u2',d:'Shops, cafés and services',items:[
 {p:"Could I get a...?",m:'A polite way to order something',ex:"Could I get a medium coffee, please?",good:"Could I get a large tea, please?",bad:"Give me one tea large."},
 {p:"Is this seat taken?",m:'Is someone already sitting here?',ex:"Excuse me, is this seat taken?",good:"Sorry, is this seat taken?",bad:"Sorry, this seat is taking?"},
 {p:"I'm just looking, thanks",m:'I do not need help right now',ex:"Can I help you? — I'm just looking, thanks.",good:"I'm just looking, thanks.",bad:"I'm only see, thanks."},
 {p:"Do you have this in...?",m:'Is there another size or colour?',ex:"Do you have this in a large?",good:"Do you have this in black?",bad:"You have this one in black?"},
 {p:"Can I pay by tap?",m:'Can I pay with my card by touching it?',ex:"Can I pay by tap, or is it cash only?",good:"Can I pay by tap?",bad:"Can I pay with tapping?"},
 {p:"Where's the nearest...?",m:'Where is the closest...?',ex:"Excuse me, where's the nearest pharmacy?",good:"Where's the nearest bus stop?",bad:"Where is the most near bus stop?"},
 {p:"I'd like to return this",m:'I want to give this back to the store',ex:"Hi, I'd like to return this. It doesn't fit.",good:"I'd like to return this, please.",bad:"I want to make return of this."},
 {p:"It's on sale",m:'It has a lower price right now',ex:"Grab it now, it's on sale this week.",good:"These boots are on sale.",bad:"These boots are in sale."},
 {p:"Keep the change",m:'You can keep the extra money',ex:"Here's twenty. Keep the change.",good:"Thanks, keep the change.",bad:"Thanks, keep the rest money."},
 {p:"Have a good one",m:'A friendly, casual way to say goodbye',ex:"Thanks a lot. Have a good one!",good:"Thanks, have a good one!",bad:"Thanks, have a good one day!"}]},
{id:'u3',t:'Work & Business',lv:'B1+',c:'#3B82F6',c2:'#DBEAFE',img:'u3',d:'Emails, calls and meetings',items:[
 {p:"I wanted to follow up on...",m:'I am checking again about something',ex:"Hi Sue, I wanted to follow up on my last order.",good:"I wanted to follow up on our call.",bad:"I wanted to follow our call."},
 {p:"Let me get back to you",m:'I will answer you later',ex:"Good question. Let me get back to you tomorrow.",good:"Let me get back to you on that.",bad:"Let me come back to you on that."},
 {p:"Could we push it to...?",m:'Could we move it to a later time?',ex:"Could we push the meeting to Friday?",good:"Could we push it to 3 p.m.?",bad:"Could we push it for 3 p.m.?"},
 {p:"I'm swamped",m:'I am very, very busy',ex:"I'm swamped this week. Can we talk Monday?",good:"I'm swamped today.",bad:"I'm very swamped of work."},
 {p:"Just to clarify...",m:'I want to make sure I understand',ex:"Just to clarify, the price includes shipping?",good:"Just to clarify, is that per bottle?",bad:"Just for clarify, is that per bottle?"},
 {p:"That works for me",m:'That time or plan is okay for me',ex:"Tuesday at ten? That works for me.",good:"That works for me.",bad:"That is working with me."},
 {p:"Can you walk me through it?",m:'Can you explain it step by step?',ex:"I'm new to this. Can you walk me through it?",good:"Can you walk me through the process?",bad:"Can you walk me in the process?"},
 {p:"Let's touch base",m:"Let's talk again briefly",ex:"Let's touch base next week.",good:"Let's touch base on Friday.",bad:"Let's touch the base on Friday."},
 {p:"I'll loop you in",m:'I will include you in the email or talk',ex:"I'll loop you in on the email with the supplier.",good:"I'll loop you in.",bad:"I'll loop you on."},
 {p:"Sorry for the delay",m:'Sorry I answered late',ex:"Sorry for the delay, here's the file.",good:"Sorry for the late reply.",bad:"Sorry for the late of reply."}]},
{id:'u4',t:'Phone & Problems',lv:'B1+',c:'#14B8A6',c2:'#CCFBF1',img:'u4',d:'Calls, bookings and fixing problems',items:[
 {p:"I'm calling about...",m:'The reason for my call is...',ex:"Hi, I'm calling about my order from last week.",good:"I'm calling about my bill.",bad:"I'm calling for about my bill."},
 {p:"Could you spell that?",m:'Please say the letters one by one',ex:"Sorry, could you spell that for me?",good:"Could you spell your last name?",bad:"Could you spelling your last name?"},
 {p:"You're breaking up",m:'I cannot hear you well on the phone',ex:"Sorry, you're breaking up. Can you say that again?",good:"Sorry, you're breaking up.",bad:"Sorry, your voice is broke."},
 {p:"Can I put you on hold?",m:'Can you wait on the phone for a moment?',ex:"Can I put you on hold for a minute?",good:"Sure, I can hold.",bad:"Sure, I can wait in hold."},
 {p:"I'd like to book an appointment",m:'I want to reserve a time',ex:"Hi, I'd like to book an appointment for Thursday.",good:"I'd like to book an appointment.",bad:"I'd like to take an appointment."},
 {p:"Is there anything you can do?",m:'Can you help me in some way?',ex:"Two weeks is a long delay. Is there anything you can do?",good:"Is there anything you can do?",bad:"Is there something what you can do?"},
 {p:"I was charged twice",m:'I paid two times by mistake',ex:"I checked my statement and I was charged twice.",good:"I was charged twice for this.",bad:"I was charge two times for this."},
 {p:"Could you slow down a bit?",m:'Please speak more slowly',ex:"Sorry, could you slow down a bit?",good:"Could you slow down a bit?",bad:"Could you speak more slow?"},
 {p:"Let me double-check",m:'Let me check again to be sure',ex:"Let me double-check the address.",good:"Let me double-check that.",bad:"Let me check double that."},
 {p:"I'll call you back",m:'I will phone you again later',ex:"I'm driving. I'll call you back in ten.",good:"I'll call you back later.",bad:"I'll call back you later."}]},
{id:'u5',t:'Small Talk & Humour',lv:'B2',c:'#F43F5E',c2:'#FFE4E6',img:'u5',d:'Chat, joke and connect',items:[
 {p:"Cold enough for you?",m:'A joking way to talk about very cold weather',ex:"Minus thirty today! Cold enough for you?",good:"Cold enough for you?",bad:"Is it enough cold for you?"},
 {p:"What are you up to?",m:'What are you doing or planning?',ex:"What are you up to this weekend?",good:"What are you up to tonight?",bad:"What are you up for tonight?"},
 {p:"That's hilarious",m:'That is very funny',ex:"He fell in the snow? That's hilarious.",good:"That's hilarious!",bad:"That's very hilarious funny!"},
 {p:"No way!",m:'Really? I am surprised',ex:"You met him at the gym? No way!",good:"No way! Really?",bad:"No way! Is true?"},
 {p:"I know, right?",m:'Yes, I agree with you completely',ex:"This snow is crazy. — I know, right?",good:"I know, right?",bad:"I know, isn't it?"},
 {p:"Fair enough",m:'Okay, that is reasonable',ex:"I can't come, I'm tired. — Fair enough.",good:"Fair enough.",bad:"It is enough fair."},
 {p:"I'm just kidding",m:'I am joking, it is not serious',ex:"You're late again! I'm just kidding.",good:"Relax, I'm just kidding.",bad:"Relax, I'm just kidding you."},
 {p:"Long time no see",m:'I have not seen you for a long time',ex:"Hey! Long time no see. How have you been?",good:"Long time no see!",bad:"Long time not seeing!"},
 {p:"How have you been?",m:'How is your life since we last met?',ex:"Long time no see! How have you been?",good:"How have you been?",bad:"How you have been?"},
 {p:"It was nice chatting with you",m:'A polite way to end a conversation',ex:"Well, it was nice chatting with you. Have a good one!",good:"It was nice chatting with you.",bad:"It was nice to chat to you with."}]},
{id:'u6',t:'Opinions & Ideas',lv:'B2+',c:'#8B5CF6',c2:'#EDE9FE',img:'u6',d:'Explain, agree and disagree',items:[
 {p:"The way I see it...",m:'In my opinion...',ex:"The way I see it, AI will change every job.",good:"The way I see it, it's a good deal.",bad:"How I see it, is a good deal."},
 {p:"On the other hand...",m:'Looking at the opposite side...',ex:"It's cheap. On the other hand, the quality is low.",good:"On the other hand, it takes time.",bad:"In the other hand, it takes time."},
 {p:"That depends on...",m:'The answer changes with...',ex:"Is it worth it? That depends on the price.",good:"That depends on the weather.",bad:"That depends of the weather."},
 {p:"I see your point, but...",m:'I understand you, but I disagree a little',ex:"I see your point, but it's too risky.",good:"I see your point, but I'm not sure.",bad:"I see your point, but I'm not agree."},
 {p:"To be honest...",m:'I will tell you what I really think',ex:"To be honest, I didn't like the movie.",good:"To be honest, I'm a bit tired.",bad:"To be honestly, I'm a bit tired."},
 {p:"Let me put it this way",m:'Let me explain it in a different way',ex:"Let me put it this way: it's not cheap.",good:"Let me put it this way.",bad:"Let me put it like this way."},
 {p:"It's not that simple",m:'It is more complicated than it looks',ex:"Just quit? It's not that simple.",good:"It's not that simple.",bad:"It's not so much simple."},
 {p:"What I mean is...",m:'I want to explain my idea better',ex:"What I mean is, we need more time.",good:"What I mean is, it's too early.",bad:"What I want to mean is, it's too early."},
 {p:"I couldn't agree more",m:'I agree 100%',ex:"Health comes first. — I couldn't agree more.",good:"I couldn't agree more.",bad:"I couldn't agree with more."},
 {p:"That's a good point",m:'You said something smart',ex:"That's a good point. I didn't think about that.",good:"That's a good point.",bad:"That's a good pointing."}]},
{id:'u7',t:'Travel & Getting Around',lv:'B1+',c:'#0EA5E9',c2:'#E0F2FE',img:'u2',d:'Airports, hotels and asking for help',items:[
 {p:"I have a reservation under...",m:'I booked a room or table with this name',ex:"Hi, I have a reservation under Garcia.",good:"I have a reservation under Kim.",bad:"I have a reservation on the name Kim."},
 {p:"Is breakfast included?",m:'Is breakfast part of the price?',ex:"Is breakfast included in the room rate?",good:"Is breakfast included?",bad:"Is included the breakfast?"},
 {p:"How do I get to...?",m:'Which way should I go to reach...?',ex:"Excuse me, how do I get to the train station?",good:"How do I get to the museum?",bad:"How I can go to the museum?"},
 {p:"Is it within walking distance?",m:'Can I walk there easily?',ex:"Is the beach within walking distance?",good:"Is it within walking distance?",bad:"Is it in walking distance far?"},
 {p:"My flight got cancelled",m:'The airline stopped my flight',ex:"My flight got cancelled, so I need a new one.",good:"My flight got cancelled.",bad:"My flight was cancel."},
 {p:"Could I get a window seat?",m:'Polite way to ask for a seat by the window',ex:"Could I get a window seat, please?",good:"Could I get a window seat, please?",bad:"Can you give me window seat?"},
 {p:"What time is check-out?",m:'When must I leave the hotel room?',ex:"What time is check-out tomorrow?",good:"What time is check-out?",bad:"At what hour is the check out?"},
 {p:"I think I'm lost",m:'I don\'t know where I am',ex:"Sorry, I think I'm lost. Is this Main Street?",good:"Sorry, I think I'm lost.",bad:"Sorry, I think I lost."},
 {p:"Can you recommend a good place to eat?",m:'Ask a local for a restaurant idea',ex:"Can you recommend a good place to eat around here?",good:"Can you recommend a good place to eat?",bad:"Can you recommend me a good place for eat?"},
 {p:"Is there a cheaper option?",m:'Ask for something that costs less',ex:"That's a bit much. Is there a cheaper option?",good:"Is there a cheaper option?",bad:"There is a more cheap option?"}]},
{id:'u8',t:'Health & Appointments',lv:'B1+',c:'#22C55E',c2:'#DCFCE7',img:'u4',d:'Doctors, pharmacies and feeling unwell',items:[
 {p:"I'm not feeling well",m:'I feel sick',ex:"I'm not feeling well, so I'll stay home today.",good:"I'm not feeling well today.",bad:"I'm not feeling good myself today."},
 {p:"I've had a headache since...",m:'My head has hurt from that time until now',ex:"I've had a headache since yesterday morning.",good:"I've had a headache since Monday.",bad:"I have a headache since Monday."},
 {p:"It hurts when I...",m:'I feel pain when I do this',ex:"It hurts when I walk up the stairs.",good:"It hurts when I bend my knee.",bad:"It is hurting me when I bend the knee."},
 {p:"Do I need a prescription?",m:'Do I need a doctor\'s paper to buy this medicine?',ex:"Do I need a prescription for this?",good:"Do I need a prescription for this?",bad:"I need a prescription for this one?"},
 {p:"How often should I take it?",m:'How many times a day do I use this medicine?',ex:"How often should I take it, and with food?",good:"How often should I take it?",bad:"How many often I should take it?"},
 {p:"Is that the earliest you have?",m:'Ask for the first free time',ex:"Thursday at nine? Is that the earliest you have?",good:"Is that the earliest you have?",bad:"This is the most early you have?"},
 {p:"I need to reschedule",m:'I need to change the time of my appointment',ex:"Hi, I need to reschedule my appointment.",good:"I need to reschedule my appointment.",bad:"I need to change the schedule of me."},
 {p:"I'm allergic to...",m:'This makes my body react badly',ex:"I'm allergic to penicillin.",good:"I'm allergic to nuts.",bad:"I have allergic to nuts."},
 {p:"I'm feeling a lot better",m:'My health has improved',ex:"Thanks for asking, I'm feeling a lot better.",good:"I'm feeling a lot better, thanks.",bad:"I'm feeling much more better."},
 {p:"Take care of yourself",m:'A kind goodbye to someone who is sick or tired',ex:"Get some rest and take care of yourself.",good:"Take care of yourself.",bad:"Take care for yourself."}]},
{id:'u9',t:'Making Friends',lv:'B2',c:'#EC4899',c2:'#FCE7F3',img:'u5',d:'Invite, connect and keep in touch',items:[
 {p:"We should hang out sometime",m:'Let\'s spend time together in the future',ex:"It was fun talking. We should hang out sometime.",good:"We should hang out sometime.",bad:"We should hang sometime out."},
 {p:"Are you free this weekend?",m:'Do you have time on Saturday or Sunday?',ex:"Are you free this weekend? There's a market downtown.",good:"Are you free this weekend?",bad:"You are free in this weekend?"},
 {p:"Want to grab a coffee?",m:'A casual invitation to meet',ex:"Want to grab a coffee after work?",good:"Want to grab a coffee after work?",bad:"You want to take a coffee with me?"},
 {p:"I'd love to, but...",m:'A polite way to say no',ex:"I'd love to, but I already have plans.",good:"I'd love to, but I'm busy tonight.",bad:"I would love, but I am busy tonight."},
 {p:"Rain check?",m:'Can we do it another time?',ex:"I'm so tired today. Rain check?",good:"Can I take a rain check?",bad:"Can I take a rain cheque for later time?"},
 {p:"How do you know...?",m:'How did you meet this person?',ex:"So how do you know Anna?",good:"How do you know Anna?",bad:"How you know Anna?"},
 {p:"We have a lot in common",m:'We like many of the same things',ex:"I love hiking too! We have a lot in common.",good:"We have a lot in common.",bad:"We have many in common."},
 {p:"Let's keep in touch",m:'Let\'s talk again in the future',ex:"Here's my number. Let's keep in touch.",good:"Let's keep in touch.",bad:"Let's keep in contact us."},
 {p:"It was great catching up",m:'It was nice to talk after some time',ex:"It was great catching up. Let's do it again soon.",good:"It was great catching up.",bad:"It was great to catch up us."},
 {p:"Count me in",m:'Yes, I want to join',ex:"A picnic on Sunday? Count me in!",good:"Count me in!",bad:"Count with me!"}]},
{id:'u10',t:'Stories & Experiences',lv:'B2',c:'#F97316',c2:'#FFEDD5',img:'u1',d:'Tell stories people want to hear',items:[
 {p:"You won't believe what happened",m:'A strong way to start a surprising story',ex:"You won't believe what happened at work today.",good:"You won't believe what happened.",bad:"You will not believe what was happened."},
 {p:"So, long story short...",m:'Here is the end of the story, quickly',ex:"So, long story short, we missed the bus.",good:"Long story short, we missed the bus.",bad:"Short story long, we missed the bus."},
 {p:"Out of nowhere...",m:'Suddenly, with no warning',ex:"Out of nowhere, a dog ran into the street.",good:"Out of nowhere, it started to rain.",bad:"From nowhere place, it started to rain."},
 {p:"It turned out that...",m:'Later we learned that...',ex:"It turned out that the shop was closed.",good:"It turned out that he was right.",bad:"It turned that he was right."},
 {p:"I've never been so...",m:'This was the most ... I have felt',ex:"I've never been so embarrassed in my life.",good:"I've never been so happy.",bad:"I never was so much happy."},
 {p:"The funny thing is...",m:'This part is surprising or funny',ex:"The funny thing is, I didn't even want to go.",good:"The funny thing is, nobody noticed.",bad:"The funny is that, nobody noticed."},
 {p:"Have you ever...?",m:'Ask about life experiences',ex:"Have you ever tried skydiving?",good:"Have you ever been to Mexico?",bad:"Did you ever been to Mexico?"},
 {p:"Back when I was...",m:'In the past, at that time of my life',ex:"Back when I was a student, I worked in a café.",good:"Back when I was a kid, I loved soccer.",bad:"Back when I were a kid, I loved soccer."},
 {p:"I was about to...",m:'I was going to do it very soon',ex:"I was about to leave when my phone rang.",good:"I was about to call you.",bad:"I was about calling you."},
 {p:"Anyway...",m:'Use it to go back to the main point',ex:"Anyway, the trip was amazing.",good:"Anyway, where was I?",bad:"Anyways, where I was?"}]},
{id:'u11',t:'Feelings & Reactions',lv:'B2',c:'#A855F7',c2:'#F3E8FF',img:'u6',d:'Say how you feel, kindly and clearly',items:[
 {p:"I'm a bit overwhelmed",m:'There is too much and I feel stressed',ex:"I'm a bit overwhelmed with work this week.",good:"I'm a bit overwhelmed right now.",bad:"I'm a bit overwhelming right now."},
 {p:"That must be hard",m:'Show you understand someone\'s problem',ex:"You're working two jobs? That must be hard.",good:"That must be really hard.",bad:"That must to be hard."},
 {p:"I'm so happy for you!",m:'Celebrate good news',ex:"You got the job? I'm so happy for you!",good:"I'm so happy for you!",bad:"I'm so happy about you!"},
 {p:"I didn't mean to...",m:'It was an accident, I\'m sorry',ex:"Sorry, I didn't mean to interrupt.",good:"I didn't mean to upset you.",bad:"I didn't mean upset you."},
 {p:"It's not a big deal",m:'It is not important, don\'t worry',ex:"Don't worry about the cup. It's not a big deal.",good:"It's not a big deal.",bad:"It's not big deal."},
 {p:"I'm fed up with...",m:'I am tired and annoyed by this',ex:"I'm fed up with this traffic.",good:"I'm fed up with the noise.",bad:"I'm fed up of the noise."},
 {p:"That's a relief",m:'I feel better because a worry is gone',ex:"The test was negative? That's a relief.",good:"Oh, that's a relief.",bad:"Oh, that's a relieve."},
 {p:"I'm looking forward to it",m:'I am excited about it in the future',ex:"The trip is next week. I'm looking forward to it!",good:"I'm really looking forward to it.",bad:"I'm looking forward to see it."},
 {p:"I can't stand...",m:'I really don\'t like...',ex:"I can't stand waiting in long lines.",good:"I can't stand loud music.",bad:"I can't stand to the loud music."},
 {p:"No hard feelings",m:'I am not angry with you',ex:"You chose the other team? No hard feelings.",good:"No hard feelings.",bad:"No hard feeling about."}]},
{id:'u12',t:'Meetings & Interviews',lv:'B2+',c:'#1D4ED8',c2:'#DBEAFE',img:'u3',d:'Speak up, explain and impress',items:[
 {p:"Could I add something?",m:'Polite way to join the discussion',ex:"Sorry, could I add something here?",good:"Could I just add something?",bad:"Can I to add something?"},
 {p:"Just to build on that...",m:'I want to add to what you said',ex:"Just to build on that, we could also test it first.",good:"Just to build on what you said...",bad:"Just to build in that..."},
 {p:"I'm not sure I follow",m:'I don\'t understand, please explain',ex:"Sorry, I'm not sure I follow. Could you explain?",good:"Sorry, I'm not sure I follow.",bad:"Sorry, I am not sure I'm following you."},
 {p:"My main strength is...",m:'The best thing about me at work is...',ex:"My main strength is solving problems under pressure.",good:"My main strength is teamwork.",bad:"My main strong is teamwork."},
 {p:"In my previous role...",m:'In my last job...',ex:"In my previous role, I managed a team of five.",good:"In my previous role, I led a small team.",bad:"In my before job, I led a small team."},
 {p:"I'm working on...",m:'I am trying to improve this',ex:"I'm working on my public speaking.",good:"I'm working on my time management.",bad:"I'm working at my time management."},
 {p:"That's a great question",m:'Buy time and sound positive in an interview',ex:"That's a great question. Let me think for a second.",good:"That's a great question.",bad:"That's a very good questioning."},
 {p:"Let's circle back to...",m:'Let\'s return to this topic later',ex:"Let's circle back to the budget next week.",good:"Let's circle back to that later.",bad:"Let's circle again back to that."},
 {p:"What are the next steps?",m:'What happens now?',ex:"Thanks for your time. What are the next steps?",good:"What are the next steps?",bad:"Which are the next steps?"},
 {p:"I'd be happy to...",m:'I am willing and glad to do it',ex:"I'd be happy to send you more details.",good:"I'd be happy to help.",bad:"I would be happy for help."}]}
];

S.xp=S.xp||{};S.goal=S.goal||30;S.path=S.path||{u:1,l:0,best:{}};S.onb=S.onb||0;
const xpToday=()=>S.xp[dkey()]||0;
function addXP(n,show=true){if(!n)return;const k=dkey();S.xp[k]=(S.xp[k]||0)+n;S.days[k]=S.days[k]||{};S.days[k].xp=S.xp[k];save();if(show){const d=document.createElement('div');d.className='xpfloat';d.textContent='+'+n+' XP';document.body.appendChild(d);setTimeout(()=>d.remove(),1500)}}
/* sounds + haptics */
function joinRes(rs){let out='';for(const x of rs){const t=((x[0]&&x[0].transcript)||'').trim();if(!t)continue;const a=out.toLowerCase(),b=t.toLowerCase();if(!out||b.startsWith(a))out=t;else if(a.endsWith(b))continue;else out+=' '+t}
 let w=out.split(/\s+/);const k=x=>x.toLowerCase().replace(/[^a-z0-9']/g,'');for(let n=0;n<3&&w.length>=2&&w.length%2===0;n++){const h=w.length/2;if(w.slice(0,h).map(k).join(' ')===w.slice(h).map(k).join(' '))w=w.slice(0,h);else break}return w.join(' ').trim()}
let AC=null;function tone(fs,dur=.12,type='sine',vol=.12){try{if(!(call&&!call.done)&&navigator.audioSession&&navigator.audioSession.type!=='playback')aSess('playback');AC=AC||new (window.AudioContext||window.webkitAudioContext)();if(AC.state!=='running'&&AC.resume)AC.resume().catch(()=>{});let t=AC.currentTime+.02;fs.forEach(f=>{const o=AC.createOscillator(),g=AC.createGain();o.type=type;o.frequency.value=f;g.gain.setValueAtTime(.0001,t);g.gain.exponentialRampToValueAtTime(vol,t+.012);g.gain.exponentialRampToValueAtTime(.0008,t+dur*1.6);o.connect(g);g.connect(AC.destination);o.start(t);o.stop(t+dur*1.7);t+=dur*.85})}catch(e){}}
document.addEventListener('pointerdown',()=>{try{AC=AC||new (window.AudioContext||window.webkitAudioContext)();if(AC.state!=='running')AC.resume().catch(()=>{})}catch(e){}},{capture:true,passive:true});
const sfx={ok:()=>{tone([784,1175],.13,'triangle',.3);window.haptic&&haptic('ok');navigator.vibrate&&navigator.vibrate(18)},bad:()=>{tone([294,247],.15,'triangle',.18);window.haptic&&haptic('bad');navigator.vibrate&&navigator.vibrate([40,40,40])},win:()=>{tone([523,659,784,1046],.13,'triangle',.28)}};window.__sfx=sfx;window.__ac=()=>AC;
function confetti(){const c=document.createElement('div');c.className='confetti';const cols=['#6246EA','#EC4899','#F5B700','#10B981','#3B82F6','#FF7A59'];for(let i=0;i<60;i++){const p=document.createElement('i');p.style.left=Math.random()*100+'%';p.style.background=cols[i%cols.length];p.style.animationDelay=Math.random()*.6+'s';p.style.animationDuration=1.8+Math.random()*1.4+'s';c.appendChild(p)}document.body.appendChild(c);setTimeout(()=>c.remove(),3600)}
const shuffle=a=>{a=[...a];for(let i=a.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[a[i],a[j]]=[a[j],a[i]]}return a};
const nrm=t=>String(t).toLowerCase().replace(/[’']/g,"'").replace(/[^a-z0-9' ]+/g,' ').replace(/\s+/g,' ').trim();
function normalizeSaid(text){return String(text??'').toLowerCase().replace(/[\u2019\u2018\u02bc]/g,"'").replace(/[\u201c\u201d]/g,'"').replace(/[.,!?\u2026]+(?=\s|$|")/g,'').replace(/\s+/g,' ').trim()}
const core=p=>p.replace(/\.\.\.|…/g,'').replace(/[?!.]+$/,'').trim();
