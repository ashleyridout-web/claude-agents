# Claude agents and skills

The scheduled Claude Code agents I use to run my health business, Precision Wellbeing. Each one is a Claude Code skill (a markdown playbook the agent follows) plus small Python scripts. They run on a timer from Windows Task Scheduler and report back for approval, and nothing gets published or sent without me.

The versions here are rewritten for sharing. Names, account ids, prices, targets and client details are taken out, and every figure in `examples/` is made up.

## The agents

| Agent | When it runs | What it does |
| --- | --- | --- |
| [Finance agent](skills/finance-agent/SKILL.md) | Sunday evening | Reads the accounting app read only, sorts money in by revenue stream, forecasts the month against target, checks the tax reserve, VAT threshold and costs, and writes a weekly report |
| [Growth Engine](skills/growth-engine/SKILL.md) | Monday 9am, unattended | Collects YouTube comments and stats, competitor outlier videos and new call notes, finds what the audience keeps asking for, makes the week's content and puts the 5 best ideas on an approval board |
| [Overview refresh](skills/overview-refresh/SKILL.md) | After each of the above | Reads every tracker and rebuilds a one-page overview of the business, content, job search and home admin |

## How they work together

```
Sunday                                   Monday
Finance agent                            Growth Engine
  reads the accounts                       reads latest-finance-status.md
  writes latest-finance-status.md  --->    if a revenue stream is behind, re-ranks
  (status, stream behind, quickest         the week's top 5 towards the offers
   routes to close the gap)                that close the gap fastest
                                           writes a reply memo  ---+
Next Sunday                                                        |
Finance agent reads the reply and checks  <------------------------+
whether that stream actually moved
```

The two agents talk only through small files in a shared folder (`examples/` has one of each). Finance never touches content, and Marketing never sees the accounts, but each week's content priorities follow the money and each week's finance report checks whether the content worked.

## The AI Council

Every idea and every finished piece from the Growth Engine goes through `council/council.py`. Each council member is a separate Claude call with its own brief in `council/roles/`, judging one lens only.

| Member | Judges | Veto |
| --- | --- | --- |
| Growth Strategist (chair) | One growth job, one call to action, a measurable target | Yes |
| Audience Advocate | Real audience language and questions | |
| Clinician | Safety, no cure claims, sourced numbers | Yes |
| Voice Editor | Sounds like me, house writing rules | Yes |
| Design Critic | Looks at every rendered slide | Yes |
| Data Analyst | Evidence behind each idea | |

- **Ideation.** Three members propose 8 ideas each, then four members score all of them blind, without knowing who proposed what.
- **Review.** Carousels and Stories are rendered to PNG with Playwright so the Design Critic sees what a viewer sees. A piece passes at an average of 7 out of 10 with no veto.
- **Revision.** Up to 3 rounds. Each member is shown its own must-fix list from last round and the other members' fixes, so it can't ask to undo them.
- **Failure handling.** If a member can't run (for example a usage limit), the piece is marked incomplete rather than scored zero, and it goes to me as "needs your eye".

## Guardrails

- Unattended runs never ask questions, never wait for input and never post, publish or send anything.
- The Finance agent is read only in the accounting app and never logs in for me.
- Clients appear by initials only, everywhere.
- Each scheduled run gets a fixed list of allowed tools (`scheduling/run-growth-engine.bat`).
- I review only 5 cards a week, so the agent has to rank, and last week's unreviewed cards compete with new ones instead of piling up.

## Files

| Path | What it is |
| --- | --- |
| `skills/` | The three agent playbooks |
| `council/council.py` | The AI Council (ideate, render, review) |
| `council/roles/` | One brief per council member |
| `growth-engine/collect.py` | Weekly collector. Public YouTube data through yt-dlp, no logins or API keys |
| `growth-engine/config.example.json` | Channels and folders to watch |
| `scheduling/` | The Task Scheduler launcher |
| `examples/` | A finance status file and a Marketing reply, with made-up figures |

## Running it

Needs [Claude Code](https://claude.com/claude-code), Python 3, `pip install yt-dlp playwright` and `playwright install chromium`.

1. Copy the folders in `skills/` to `~/.claude/skills/`.
2. Copy `growth-engine/config.example.json` to `config.json` and add your channels.
3. Point a Windows Task Scheduler task at `scheduling/run-growth-engine.bat`.

Built with Claude Code.
