# Lumbli weekly team report — 2026-12-28

**Cost of this run:** $3.70 (limit $25)

## Known problems not fixed yet: 39
- **P0** Banty corrected English that was already right in a call (stomach pain) (since 2026-12-18, found by call checker)
- **P0** Make speaking work in every build, and fail safely (since 2026-12-16, found by auditor)
- **P0** Ask for the microphone in onboarding, and add native permission text (since 2026-12-16, found by auditor)
- **P0** Stop losing progress while the unit loads or when saving fails (since 2026-12-16, found by auditor)
- **P0** Stop opening paid AI sessions just to read sentences aloud (since 2026-12-16, found by auditor)
- **P0** Safety rules for dating and humour, an age gate, and a 'Report' button (since 2026-12-16, found by auditor)
- **P0** Never ask for the learner's real personal data in calls or lessons (since 2026-12-16, found by auditor)
- **P0** Make each live voice minute affordable before you set a price (since 2026-12-16, found by auditor)
- **P0** Fix the features that break inside the native app, and the back button (since 2026-12-16, found by auditor)
- **P0** Place learners at the right level, and fix the first B1 unit (since 2026-12-16, found by auditor)
- The full list is in tools/banterly/findings.json

## App change
- Status: **branch ready, waiting for approval**
- Change: Respect the level the learner picks, and say so honestly (audit F9, part 1) — Today an A2 learner picks A2 but silently lands in B1 'Work & Business' while the header still says A2. A2 is our core buyer, and two test learners were confused by this on day 1. A wrong first lesson is the fastest way to lose a new learner.
- What changed: cStart now starts a new learner at the first unit of the level they picked (A2 → a2-01, B1 → b1-01, C1 → c1-01). If that level has no ready unit, a small sheet says so and offers 'Start there' or 'Choose another level'. Nothing moves until the learner taps, and cStart never moves someone who already has progress. The header and the unit card now show the level from the real current unit, and ?selftest=1 also lists map units that are not in AVAIL.
- Try it: 1) Open a private window and go through onboarding. Pick A2: Home shows an A2 unit, and the header and unit card say A2. Do it again with B1 and with C1. 2) In a new private window, start onboarding. Before the last step, open the console and type: Object.keys(__AVAIL).filter(i=>i.startsWith('a2')).forEach(i=>delete __AVAIL[i]) . Pick A2 and finish. The sheet 'A2 units are coming soon…' appears. Nothing changes until you tap 'Start there' or 'Choose another level'. 3) On your normal phone profile with progress, reload: same unit, same progress. 4) Open the app with ?selftest=1 and look at the console: you see a 'map vs AVAIL' line and still 'done: 0'.
- Pull request: https://github.com/chamanutrition-cpu/nobodytoldlarry-automation/compare/main...team/2026-12-28?expand=1 (GitHub did not let the bot open the pull request: pull request create failed: GraphQL: GitHub Actions is not permitted to create or approve pull requests (createPullRequest))

## Growth actions this week
- Draft polite messages to the moderators of r/EnglishLearning and r/learningenglish, and to the 'English Speaking Practice' Discord. Each message asks if Banterly may share helpful 'I understand but freeze' tips that say clearly they are from Banterly. Send nothing. (agent (founder approves before anything is sent))
- Research the gaps from last week. Read the rules of 5 Quora spaces and 5 Facebook groups for adult English learners. Note for each one whether it allows posts from a brand and how big it is. Mark each fact as 'checked' or 'not sure'. (agent)
- Write 3 more short video scripts (under 30 seconds) on the theme 'phrases that buy you time when you freeze': 'Can I call you back?', 'That's a good question, let me think', and 'Sorry, could you say that again?'. Put the hook in the first 3 seconds and text on screen. Use real app screens. Show a 'From Banterly' label. Use no fake learners and no results. (agent)
- Turn last week's tester invite into a ready-to-use form with the 5 questions, plus one line saying that Banterly is an early app and testers are real volunteers. Ask for an email only if the tester wants to give one. (agent drafts; founder approves where to share it)

## Only you (founder) can do
- [ ] Review and merge last week's branch (team/week-1, the fix for speaking scores). GitHub did not let the bot open the pull request, so please open it yourself from the link in the report.
- [ ] Choose one English style for all content: North American (as the app promises) or British. The content agents are still waiting for this decision.
- [ ] Approve or reject last week's forum answers and video scripts, and say where (if anywhere) to share the tester invite. Use Banterly accounts only.

## Watch out
- The level fix must not reset or move learners who already have progress. Test on an old profile before merging.
- A2 has only 20 units. A2 learners will reach the end sooner, and the 'next unit coming soon' screen (F22) is not built yet.
- Two P0 issues with calls are still open: Banty corrected right English, and Banty's hello was cut off. Do not show calls in videos until they are fixed.
- Dating mode still has no safety rules, age gate or report button (F5). Keep it out of all posts, videos and tester invites.
- Speaking still does not work in native builds (F1), and voice is expensive (F4, F7). Do not promise speaking in store-style marketing or unlock calls earlier.
- Research numbers from rival-app blogs and the feedback from simulated learners must not be used in public posts.

## Files
- Research: tools/banterly/out/team-2026-12-28/research.md
- Content pack (drafts, not posted): tools/banterly/out/team-2026-12-28/marketing.md