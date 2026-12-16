/* ---------- warm-up phrases (before a call + Help panel) ---------- */
const RESCUE=[["Sorry, could you say that again?","When you didn't catch it"],["Could you say it more slowly, please?","When it's too fast"],["What do you mean by…?","When one word is new"],["Give me a second to think.","When you need time"],["How do you say … in English?","When a word is missing"]];
const WARM={
'Daily Chat':[["Not much, just the usual.","Answer to 'What's up?'"],["It's been a long day, honestly.","Talk about your day"],["I'm thinking about…","Share a plan"],["What about you?","Keep it going"]],
'Real-Life Scenes':[["I was wondering if you could help me.","Polite start"],["I'd like to…","Say what you need"],["Is there any way to…?","Ask for a solution"],["That doesn't seem right to me.","Polite complaint"]],
'Phone Call':[["Hi, I'm calling about…","Open the call"],["Could you spell that for me?","Names and emails"],["Sorry, you're breaking up.","Bad connection"],["Let me make sure I got that right.","Check details"]],
'Deep Talk':[["The way I see it…","Give your view"],["On the other hand…","Show the other side"],["That depends on…","Add nuance"],["Let me put it this way…","Explain again"]],
'Debate':[["I see your point, but…","Disagree politely"],["That's true to some extent.","Agree a little"],["Here's the thing…","Make a strong point"],["Can you give me an example?","Push back"]],
'Listening Drill':[["Could you play that once more?","Ask to repeat"],["I caught the first part.","Say what you heard"],["Wanna = want to","Fast speech"],["Gonna = going to","Fast speech"]],
'Accent Drills':[["very / berry","v and b"],["think / sink","th and s"],["ship / sheep","short and long i"],["PHO-to-graph","Word stress"]],
'Fix My Mistakes':[["I've lived here for two years.","Present perfect"],["I'm good at it.","Preposition 'at'"],["She told me to wait.","tell + to"],["Can you tell me where it is?","Question word order"]],
'Story Builder':[["So, it all started when…","Start a story"],["All of a sudden…","Surprise"],["After that…","Next event"],["In the end…","Finish the story"]],
'Fluency 4-3-2':[["Let me tell you about…","Start"],["The main thing is…","Key point"],["Long story short…","Shorten it"],["Anyway…","Move on"]],
'Mission Debrief':[["It went better than I expected.","Positive"],["I got a bit nervous when…","Be honest"],["I didn't know what to say when…","Ask for help"],["Next time I'll…","Plan"]],
'Speaking Test':[["Let me think for a second.","Buy time"],["If I had the chance, I'd…","Hypothetical"],["What I mean is…","Rephrase"],["In my experience…","Give examples"]],
'Small Talk':[["Busy day today, huh?","Easy opener"],["How's your day going?","Friendly question"],["Oh nice! How was it?","Keep it going"],["Well, nice chatting with you!","Polite exit"]],
'Humour Lab':[["I'm not a morning person, clearly.","Light self-joke"],["This line is moving slower than my Wi-Fi.","Friendly exaggeration"],["Ha, fair enough!","React to a joke"],["You're not wrong!","Play along"]],
'Dating & Flirting':[["Is this seat taken?","Easy opener"],["I like your style.","Light compliment"],["Want to grab a coffee sometime?","Ask someone out"],["No worries, nice talking to you!","Handle a 'no'"]],
'Texting':[["Hey, it was great meeting you!","First text"],["Are you free this weekend?","Suggest a plan"],["Haha, that's hilarious","React"],["Sounds good, see you then!","Confirm"]],
'Party Hello':[["Mind if I join you?","Join a group"],["How do you all know each other?","Group question"],["Wait, what happened next?","Show interest"],["I'm gonna grab a drink, catch you later.","Exit"]],
'Barbershop Chat':[["Just a trim, please.","Ask for a cut"],["Busy today?","Easy opener"],["Got any plans for the weekend?","Small talk"],["Looks great, thanks!","Finish"]]};
function warmFor(title){for(const k in WARM)if(title&&title.toLowerCase().startsWith(k.toLowerCase()))return WARM[k];return WARM['Daily Chat']}
function warmHtml(list,quiet){return list.map(([p,m])=>`<button class="warm" ${quiet?'':`data-say="${esc(p.replace(/…/g,'...'))}"`}><b>${esc(p)}</b><span>${esc(m)}</span></button>`).join('')}

