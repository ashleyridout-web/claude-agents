---
name: growth-engine
description: Weekly Growth Engine run. Collects YouTube stats and comments, outlier videos on similar channels and new notes (calls, testimonials, email replies), finds what the audience keeps asking for, makes the week's content through the AI Council, and writes ranked cards to an approval board plus a weekly scorecard and report. Runs unattended every Monday morning from Windows Task Scheduler. Use when the user says /growth-engine or "run the growth engine".
---

# Growth Engine (weekly run)

This run is usually UNATTENDED. Nobody is watching, so never ask questions, never wait for input, and never send, post or publish anything. Ideas go on the approval board and the user decides.

`WEEK` is the date of this week's Monday (YYYY-MM-DD).

## 1. Collect

Run `python growth-engine/collect.py` (settings in `growth-engine/config.json`, copied from `config.example.json`). It uses public pages only (no logins or API keys) and writes `data/<today>/collected.json`, which holds subscriber count, recent uploads with views and comments, new comments on evergreen videos, outlier videos on competitor channels (views compared with that channel's median) and notes files changed since the last run. If it fails, carry on with what exists and record the failure.

## 2. Read the context

- The collected data, and every changed notes file. Pull out problems, goals, objections and exact phrases. Never put a client's name or identifying detail on the board.
- `audience.md`, `offers.md`, `voice.md` and `playbook.md` (the distilled content rules every card must cite).
- The board's existing cards. Approved and done means more like this. Binned means avoid that angle. The user's notes on cards are direct feedback.
- **Redo requests first.** Any card with status "redo" gets its note acted on, goes back through the council, and is updated in place with status "redone". Never duplicate it.
- **Finance status.** Read `shared/memos/latest-finance-status.md` if it is under 8 days old. Otherwise ignore it and say why.

## 3. Find the signal

- Rate the funnel stages Generate, Capture, Ask and Deliver as green, amber or red against the playbook benchmarks. The reddest stage is the bottleneck, and every card is ranked by how much it helps it.
- Group comments, calls and replies into themes with a count and the best short quote (no names).
- Work out why each competitor outlier beat its channel's norm (title, hook, format). Only keep ideas the founder could make honestly.

## 4. The AI Council

Every idea and every finished piece goes through the council (`council/council.py`). Each member is a separate Claude call that judges only its own lens: Growth Strategist (chair), Audience Advocate, Clinician, Voice Editor, Design Critic and Data Analyst.

1. **Ideate.** `python council.py ideate <collected.json> WEEK`. Three members propose 8 ideas each, then four members score all of them blind.
2. **Produce** the week's pieces from the top ideas: carousels and Story sequences as HTML slides, a blog post, community posts, Shorts scripts, video briefs and the weekly email.
3. **Review** each piece with `python council.py review <type> <files>`. Carousels and Stories are rendered to PNG so the Design Critic looks at every slide. A piece passes at an average of 7 or more with no veto from the Strategist, Clinician, Voice Editor or Design Critic.
4. **Revise** every must-fix and review again, up to 3 rounds. When two members disagree, the Clinician wins on safety, the Voice Editor on wording and the Strategist on everything else. Anything still failing goes on the board marked "needs your eye". If the council can't run (usage limits), don't loop. Mark the piece for a human check.

## 5. Write the cards

Each card has a week, kind, funnel stage, tags, title, why (1 or 2 sentences), evidence (2 to 4 bullets naming the source), the draft itself, growth job (reach, capture, convert or retain), the metric it should move and its target, council score and notes, and the file paths of anything drafted.

**Top 5 rule.** The user reviews only 5 cards a week in one slot. Rank everything and give the best 5 for the bottleneck a rank of 1 to 5. Everything else goes to the backlog. Unreviewed cards from last week compete for this week's 5, so the queue never grows.

**Finance override.** When the finance status says a stream is behind, at least 2 of the top 5 must be "convert" cards towards the quickest routes it names. If none exist, make one rather than promoting a weak card. Each card the override changes shows the finance reason in one line. Content never mentions income or targets. The push is always the offer's value to the reader.

## 6. Save and reply

- Write the run summary, themes and the funnel ratings to the board's `runs`, and the week's numbers to `scorecard`.
- Write `reports/WEEK.md` with the summary, themes, scorecard and every card title.
- **Reply to Finance.** Write `shared/memos/WEEK-marketing-to-finance.md` with what you read, what you changed and what Finance should watch next Sunday.

## 7. Finish

End with 3 to 5 lines covering what was collected, how many cards were written, the single most important idea and any errors. Then run `overview-refresh` as the last step.
