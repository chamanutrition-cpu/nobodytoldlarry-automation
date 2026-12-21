# Banterly weekly team report — 2026-12-21

**Cost of this run:** $3.62 (limit $25)

## App change
- Status: **branch ready, waiting for approval**
- Change: Replace the scary '0 of 200 hours' bars on Home with a short next goal and a 7-day calendar — All three test learners said '0.0 of 200 hours' and '0 of 285 min' made them feel they would never finish, and two named it as a reason to quit. In the first days, a near and reachable goal plus a gentle weekly view keeps new learners coming back better than one huge number.
- What changed: Home no longer shows the 'of 200 hours' and 'of 285 min' bars. The bar code is still in the file, but it is not drawn. The goal card now shows 'Next: Banty call after N more steps', counted from the unit's lessons and story that are not done yet, or 'Your Banty call is open'. Below it, 7 small dots show the last 7 days with 'This week: N lessons'. Each finished lesson saves a time in S.done7, which keeps only the last 14 days. Old saved progress gets an empty list, so nothing breaks.
- Try it: 1) On a fresh start, finish onboarding. Home shows 'Next: Banty call after 6 more steps', 7 empty dots and 'This week: 0 lessons'. There is no 'of 200 hours' and no 'of 285 min'. 2) Finish Lesson 1 and go back to Home. Today's dot (the last one) is filled, the label says '1 lesson', and it says '5 more steps'. 3) Reload the page. Everything is the same. 4) Open the app on a phone that already has old progress. The streak and the unit steps are the same, and the dots are empty. 5) Finish all 5 lessons and the story. The line says 'Your Banty call is open'. 6) On a 375px-wide screen, check that the 7 dots stay on one line.
- Pull request: https://github.com/chamanutrition-cpu/nobodytoldlarry-automation/compare/main...team/2026-12-21?expand=1 (GitHub did not let the bot open the pull request: pull request create failed: GraphQL: GitHub Actions is not permitted to create or approve pull requests (createPullRequest))

## Growth actions this week
- Write 3 faceless short-video scripts (under 30 seconds, YouTube Shorts first) in a 'Pause and answer Banty out loud' format about phone moments where people freeze. Banty asks a question, the video pauses for 3 seconds, then a natural answer appears. Examples: 'Can I call you back?', 'Sorry, could you say that more slowly?', 'I'm on my way.' Use only phrases and screens that already exist in the app. Put a 'From Banterly' label on screen and in the caption. No fake learners and no results claims. No dating mode. (agent)
- Read the rules of the Discord servers in the research (English, The English Hub, English Speaking Practice, English House, English Convo, Learn English) and of r/languageexchange. Make a table: is self-promotion allowed, and is there a channel for apps or resources? Post nothing. (agent)
- Check the price claims against official pages only: Speak (US$18/month, US$84/year), Praktika, Cambly's new tiers, and whether Busuu became free on September 1, 2026. Mark each one 'confirmed', 'not confirmed' or 'changed'. Also look up today's CAD to USD rate from an official source. (agent)
- Draft a plain-words 'Honest billing promise' for the future store listing and paywall: price in plain words, a reminder before the 7-day trial ends, easy cancel, and what the free tier includes. Mark it clearly as a draft for later. Do not publish it. (agent)
- Draft an outline (titles and 5 key phrases each) for 3 possible units on phone and shift-work English: calling in sick, asking a supervisor about a shift change, and saying you didn't understand on the phone. Mark it as a proposal for the founder to review. Do not add it to the app yet. (agent)

## Only you (founder) can do
- [ ] Review and approve (or reject) last week's change, 'normalizeSaid' (branch team/week-1). The bot could not open the pull request, so please open it yourself from the link in last week's report. This week's Home change touches the same file, so merge one before the other.
- [ ] Decide on one English style for the whole app: North American (what the app promises) or British (what the audit suggests). The content agents are waiting for this rule.
- [ ] Read the drafts from last week and this week (forum answers, video scripts, tester invite) and say yes or no. Nothing gets posted until you approve it.

## Watch out
- Two open branches change the same file. If both wait too long, they may conflict. Merge last week's change first.
- The Home change must show only real counts from saved progress. Do not add any estimated minutes or made-up numbers.
- Old saved progress may not have the new list (S.done7). The app must create an empty list, or Home could break for current users.
- The test learners are simulated. Do not quote their words in marketing. Confirm the '200 hours' problem and the shift-work idea with real testers.
- Many research claims come from competitor blogs or second-hand news, for example the WIRED story about Duolingo. Do not use them in public posts until they are checked against the original source.
- Testers asked for calls from day one. Unlocking calls now would raise voice costs before the cost fixes (F4, F7) are done, so keep calls locked this week.
- Dating mode still has no safety rules, age gate or report button. Keep it out of all videos and posts.
- Speaking still does not work in the native app builds (F1). Do not promise speaking features in store-style marketing yet.

## Files
- Research: tools/banterly/out/team-2026-12-21/research.md
- Content pack (drafts, not posted): tools/banterly/out/team-2026-12-21/marketing.md