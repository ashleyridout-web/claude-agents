@echo off
rem Opened by Windows Task Scheduler every Monday at 9am.
rem Runs the Growth Engine skill unattended with a fixed list of allowed tools,
rem so it can read, write its own files and run its scripts, but nothing else.
title Growth Engine weekly run
cd /d "%~dp0.."
claude "/growth-engine" --permission-mode acceptEdits --allowedTools "Read" "Write" "Edit" "Glob" "Grep" "ToolSearch" "Bash(python growth-engine/collect.py:*)" "Bash(python council/council.py:*)" "Bash(mkdir:*)" "Bash(ls:*)" "Bash(date:*)" "Skill(growth-engine)" "Skill(overview-refresh)"
