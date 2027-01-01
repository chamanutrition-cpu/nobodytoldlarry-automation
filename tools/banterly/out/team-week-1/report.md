# Banterly weekly team report — week-1

**Cost of this run:** $3.26 (limit $25)

## App change
- Status: **branch ready, waiting for approval**
- Change: Stop marking correct spoken answers as wrong — The learner test found 2 phrases (a2-15 and b1-26) whose answer patterns do not match their own phrase. The audit found that curly apostrophes from phone dictation break more patterns, so a learner who says the right thing is told they are wrong. Our audience wants feedback they can trust, and the research says 'too kind' or wrong scoring is the biggest complaint about rival apps.
- What changed: I added one function, normalizeSaid(), that cleans what the learner says or types: curly quotes become straight, end punctuation goes, and extra spaces go. The app now uses it before every spoken score and every phrase check, and it also makes curly apostrophes straight inside all phrase patterns when a unit loads. The patterns for a2-15 ('isn't / is not working') and b1-26 ('haven't / have not unpacked') are fixed when those units load. Open the app with ?selftest=1 to see a console check of every unit.
- Try it: 1) On a computer, open the app with ?selftest=1 at the end of the address. Open the console. Each unit should show '0 phrase(s) fail', and the last line should say 'done: 0'. 2) On your phone, open a unit lesson and do a 'Make it yours' or 'Role-play' step. Answer with dictation, or type a sentence with a curly apostrophe like “I can’t make it” in a writing task. It should score the same as with a straight apostrophe. 3) Do a 'Say it out loud' step and check that the green and red words still look the same as before. Also check that your saved progress is still there.
- Pull request: https://github.com/chamanutrition-cpu/nobodytoldlarry-automation/compare/main...team/week-1?expand=1 (GitHub did not let the bot open the pull request: pull request create failed: GraphQL: GitHub Actions is not permitted to create or approve pull requests (createPullRequest))

## Growth actions this week
- Draft 5 helpful answers to the question 'I understand English but freeze when I speak'. Each answer gives practical tips: learn chunks like 'I'm not sure, but I think…' and 'Can I call you back?', start with short phone phrases, and use shadowing. Each answer ends with a clear line: 'I'm from Banterly, an app we are building for this problem.' Also list which subreddits (r/EnglishLearning, r/learnEnglish, r/languagelearning) and Quora spaces allow this, after reading each one's rules. Post nothing yet. (agent (founder approves before anything is posted))
- Write scripts for 3 short videos (under 30 seconds) in the 'Banty fixes a common mistake' format. Example: 'I wait for the bus' → 'I'm waiting for the bus'. Use real phrases and real screens from the current app. Each video has a 'From Banterly' label on screen and in the caption. Use no fake learners and no made-up results. (agent)
- Write a short, clearly labelled invite to find 5 to 10 real adult testers at A2–B1 who 'freeze when speaking', especially newcomers to Canada and the US. Include a simple feedback form with 5 questions: Did it help you speak? Where did you get stuck? Would you keep going? What job do you do? What would make you stay? Ask for no personal data beyond an email they choose to give. (agent drafts; founder approves where and whether to share)
- Check the main research claims (Speak's speech-recognition complaints, Praktika's refund complaints) against the original App Store, Google Play and Trustpilot pages. Mark each claim as 'confirmed' or 'not confirmed'. (agent)

## Only you (founder) can do
- [ ] Decide on one English style: North American, as the app promises, or British, as the audit suggests. Right now the app mixes both, and the content agents need one clear rule.
- [ ] Read and approve (or reject) the 5 forum answer drafts and the 3 video scripts. Nothing gets posted without your OK.
- [ ] Decide if you want to find real testers this month and where to share the invite. Use the app's channels, not your personal accounts.

## Watch out
- The fake-learner feedback is from simulated people, not real users. Do not quote it in marketing, and confirm it with real testers.
- Many research sources are rival-app blogs that may be biased. Do not use their numbers or claims in public until they are checked.
- Many subreddits ban self-promotion. Posting without reading the rules can get the Banterly account banned.
- Dating mode has no safety rules, age gate or report button yet (audit F5). Keep it out of all videos and posts until that is fixed.
- Speaking still does not work in the native app builds (audit F1), and live voice is expensive (F4, F7). Do not promise speaking features in store-style marketing yet.
- Testers want calls unlocked from day one. That would raise voice costs before the cost fixes are done, so do not unlock calls this week.

## Files
- Research: tools/banterly/out/team-week-1/research.md
- Content pack (drafts, not posted): tools/banterly/out/team-week-1/marketing.md