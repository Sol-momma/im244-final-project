# Work record: Claude Code, 2026-12-22 and 23

This is a summary written by the AI. The chats themselves are in [chat/](chat/README.md).

Tool and model: Claude Code with Claude Opus 5.6, also for the labelling agents. So Momma's requests came through another AI agent that organised the work; most of its instructions were written in Japanese.

## Why the data was changed

The first version of this project used Amazon reviews of subscription boxes. On 2026-12-22 So Momma decided to change the data (「データを変えて」). The first version is kept in the git branch `amazon-version`. None of its AI answers or numbers are used in this report, so its AI files are not in this folder.

## Requests, in order

1. Use the Twitter US Airline Sentiment data and answer: which complaint should a US airline (mainly United, compared with five others) fix first?
2. Decide how to treat repeated tweets, and count the reasons with the human labels, by airline and by day.
3. Choose 100 negative tweets for tuning and 500 for the test at random, without overlap. Give the labelling agents only an ID and the text. Improve the prompt once, run the test once, save and hash the answers, then compare. Change nothing after seeing the result.
4. Report agreement, kappa, precision, recall, the confusion matrix and errors. Say that the "human" labels come from Crowdflower's annotators, not from the team.
5. Use AI to split the biggest reason into finer problems, for United and for all airlines, and say how far this was checked.
6. Make 3-4 figures, the report (at most 10 pages), a short optional sheet for the members, the READMEs and at most eight questions. Leave recommendations, conclusion, reflection and parts blank.
7. Put the data file in the zip as well as the link, without account names and places, and check that it gives the same numbers.
8. Fix the points of the second review (2026-12-23): wording, hidden data, prompt record, missing chat, AI use statement.
9. Write the main recommendation and the conclusion. An AI agent proposed them; So Momma read them and agreed. The organizer agent passed them on. The other members have not been asked in this chat.

## What the AI did

- Wrote and ran all scripts in `scripts/`.
- Found three problems in the data: 155 repeated tweet IDs; 2,218 of 2,222 "Delta" tweets that name JetBlue; and "late" and "cancel" replaced by label names inside the text. It called the group "JetBlue (marked Delta)" and changed the words back before the second tuning run and the test.
- Wrote the prompts in `prompts/` and the plan in `analysis_plan.md`. The plan was committed before each run (commits ba66f77 and 9f26a06).
- Started 14 labelling agents: 2 for tuning, 5 for the test, 6 for the finer labels and 1 for a second reading. Their answers are in `raw_outputs/`, with hashes in `SHA256.txt`. Their logs in `chat/labelling_agents/` show that they opened only the instructions and the input file.
- Wrote the English draft of the report, the figures, the READMEs and the questions.
- Two reviews arranged by the organizer agent did not pass the first draft. The numbers were right, but some sentences said more than the data shows. Claude Code checked each point again, corrected the text and added the chats. No AI labelling was repeated.
- Made the data for the zip with `12_make_submission_data.py`, and ran the analysis again with only that data (`rerun_check.txt`).
- Two more reviews by AI agents did not pass the second version either. The calculations were right. Claude Code corrected "about the same size", hid more numbers and names in the data, wrote down both versions of the task text, and added the chat of So Momma and the organizer agent. The labels were not changed.
- Wrote the agreed recommendation and conclusion in English in the report.
- Filled the first trial, costs, benefits, KPI, second recommendation, why it matters and what not to leave to AI. The organizer agent proposed them and So Momma approved them (organizer_chat.md, entries 102 and 103, 2026-12-23). These details were not in the approved text; AI added them: the reason, cost, expected benefit, KPI and "no target yet" of the second recommendation, the estimate of about 6.2% (the two trial problems are 72 of 300 service complaints, times 681 of 2,633 negative tweets of United), the sentence that the phone problem comes after the trial, and the link to the 68.0% agreement. The other members have not been asked in this chat.
- After a third review by two AI agents (one passed the report, one did not), hid more names of people in the data, added the 6.2% to the summary, and wrote the hashes of the two tuning files into `SHA256.txt`. Those two were hashed on 2026-12-23, after the comparison; the other 12 before it.
- Put So Momma's reflection and part into the report (2026-12-23). The organizer agent drafted the reflection in Japanese and So Momma approved it ("ok"). The organizer agent passed on the facts of So Momma's part. Claude Code translated both into English. The mistake in the reflection is real: the organizer agent said "about one month" and later corrected it to about one week (organizer_chat.md, entries 85 and 98).
- Changed the report from Word to LaTeX on 2026-12-23, because So Momma asked for it. The words and numbers are the same as in the Word version; only the layout changed.
- Changed the structure of the report on 2026-12-23, because So Momma asked for it: only names and student IDs in the table on the cover, a structure closer to published papers, a stricter review, and a reflection that includes the course. Claude Code read published papers on airline tweets and on LLM labels, and put their parts (earlier studies, research questions, a cleaning log, limits) into the order that the course asks for. The numbers of our analysis did not change. The figures from the earlier studies were compared with the original papers.
- Let two more AI agents review the new version, one as a strict marker and one as a fact checker. Claude Code corrected most points. Examples: two next steps that did not agree, a wrong description of prompt v1, and sentences about earlier studies that said too much.
- Added in this revision, without a decision by So Momma on each point: the earlier studies, the share of solved cases as the main KPI, the ROI formula, and the rule not to expand the trial if the main KPI does not improve.
- Wrote the reflection in English. So Momma gave the points: AI makes mistakes, where it made them this time, do not trust everything, be careful, and what the course was about. "Surprised that it sounded confident" and "decide how to check first" come from the reflection that So Momma approved earlier. The sentences about the course come from the slides of Weeks 1-4 and So Momma's own coursework. The slides after Week 4 were not available to the AI.
- Drafted the reflections of the other three members in Japanese and English, because So Momma asked for it and said that they had said similar things on LINE. Claude Code has not seen those messages. So Momma told Claude Code to put the drafts into the report. This chat does not show whether the three members have read and agreed to them.
- Added three figures (the lead at United, phone problems by airline, complaints per day) from the same output files, and visible links to the data, the sections and the references, because So Momma asked for links and more charts. No analysis was run again with AI.
- Compared the report with more published papers, because So Momma asked for the same structure as public papers: Korfiatis et al. (2019) and Ma et al. (2019), read in the parts on abstract, implications and limitations, and the headings of Boughanmi et al. (2025) and an arXiv paper on app feedback (2507.08250). Added from them: keywords, a contribution statement, implications for managers, and limitations with future research. The order of the main sections still follows the course. Ma et al. is now cited.
- Added an example of the return on investment. So Momma asked for it; Claude Code chose the numbers. They are assumptions and the report says so.
- Wrote ten ideas for a reflection. So Momma asked to divide them among the other three members and to put them into the report as examples. The answers that So Momma sent say that the members keep them and add one point each.
- Prepared a message for each member with five tweets to judge and questions on their part, their AI tools and their reflection. - Put the members' answers into the report (20 judgements, the sections they read, one added point in each reflection). So Momma sent them in one text and said that it puts together the answers of each member. The first version of that text also had a note, written by an AI: it said that the answers on the sections, other work and AI tools were stand-in text, and that the judgements could contain the AI's own view. So Momma sent it again without the note. Claude Code relies on So Momma's word and has not seen the members' own messages. The reasons given for each choice are not used in the report.
- Translated 20 tweets into Japanese for the members' sheet. No person has checked the translations.

## What the AI did not do

- The report no longer calls the 20 judgements a check by hand. So Momma also asked Claude Code to think of a different use for each member; it did not do this, and wrote only the uses that So Momma named. This is a yellow blank. It did not check anything in the name of a team member.
- It did not send, publish or submit anything.
