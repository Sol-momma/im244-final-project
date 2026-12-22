# AI work log (assistant chat, condensed), 2026-12-13 JST

This is the log of the AI assistant (Grok Bot) session that did the data and labelling steps. The assistant's own conversation is not exportable as a share link from here; this file lists every step, the prompt used and the file it produced, in order. [要記入: if you have your own ChatGPT/Gemini/Claude chats for this project, export them into this folder]

| # | Step | Who | Input | Output file |
|---|---|---|---|---|
| 1 | Downloaded "IM244 assignment.zip" from the course portal (Assignment 1 attachment) | assistant (script) | portal | data/raw (box only) |
| 2 | Load, count, sample (seed 7 discovery 60, seed 2026 sample 500) | assistant wrote and ran scripts/01_prepare.py | xlsx | outputs/sample_500.csv |
| 3 | Taxonomy from 60 discovery reviews | assistant (AI) | outputs/discovery_60.json | config/criteria_v1.json |
| 4 | Pilot v1 / v2 / v3 on 8 reviews | decision model | prompts.md 2-4 | raw_outputs/pilot_*.json |
| 5 | Main labelling, 500 reviews, 63 model calls x 8 reviews | decision model | prompt v3 | raw_outputs/main_v3_sample500.json |
| 6 | v1 rerun on manual-check 100 | decision model | prompt v1 | raw_outputs/check100_v1.json |
| 7 | Keyword cross-check, 144-161 disagreements listed | assistant wrote regex in scripts/02_analyze.py | labels | outputs/keyword_vs_ai_disagreements.csv |
| 8 | Read flagged reviews; found label errors (see report Section 5) | assistant (AI reading, NOT human) | csv | report |
| 9 | Re-ask 41 flagged reviews with yes/no questions, relabel 17 | decision model + script | prompts.md 6 | raw_outputs/recheck_yesno.json |
| 10 | Manual-check sheet with AI suggestions, human column empty | script | | outputs/manual_check_100.xlsx |
| 11 | Report scaffold and numbers | assistant | outputs/key_numbers.json | report draft |
