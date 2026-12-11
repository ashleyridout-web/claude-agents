---
name: overview-refresh
description: Refreshes the one-page overview of every tracker (business and money, content and growth, job search, home). Reads each tracker's database and the latest reports read only, rewrites the overview's snapshot file and republishes it. Use when the user says /overview-refresh or "refresh the overview", and as the last step of the weekly finance and Growth Engine runs.
---

# Refresh the overview

The overview is a published page made of two files.
- `index.html` is the design. Never change it during a refresh.
- `data.json` is the snapshot. A refresh rewrites only this file, keeping exactly the same keys and shapes. Read the current file first and use it as the template.

Read only everywhere except `data.json` and the publish. Never write to a source tracker.

## 1. Read the sources

Each tracker is its own page with its own database. Ids live in `config/trackers.md`.

| Key | Source | What to rebuild |
|---|---|---|
| worklist | to-do tracker, `tasks` | counts by priority, category and status; every open task |
| website | website launch checklist, `steps` | progress per stage, next 5 steps |
| content | content tracker, `posts` | posted and scheduled per platform, daily counts for 60 days |
| growth | Growth Engine board, `cards` `runs` `scorecard` | this week's top 5, funnel ratings, latest themes |
| jobs | job tracker, `jobs` | live applications and counts by status |
| finance | newest finance report and log | each stream against target as a %, forecast, tax dates, alerts |
| learning | SQL Lab and CRM Lab progress | tasks solved, missions run, coach scores |

Set `generated` to today, and record where each figure came from and how fresh it is. Never invent a figure. Use null with a note.

## 2. Rewrite the curated parts

- `attention`, 8 to 14 items, each with a level and a section. The levels are critical (money or deadline risk now), warning (do this week) and stale (a tracker that needs updating before it can be trusted). Drop anything resolved.
- `events`, dated items for the next 8 weeks (bills, invoices due, tax dates, scheduled posts, launches). Drop past ones.
- Every panel keeps its link to its tracker.

## 3. Publish

Write `data.json`, read the live version id, then publish only `data.json` (patch mode keeps `index.html`).

## 4. Report

One or two lines: refreshed, this month's % of target, and how many items are critical.
