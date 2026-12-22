# Work record: Claude Code, 2026-12-22

This is a summary written by the AI. It is not a chat export. The original session is on So Momma's computer, and So Momma has to export it if the course needs the chat itself.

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

## What the AI did

- Wrote and ran all scripts in `scripts/`.
- Found three problems in the data: 155 repeated tweet IDs; 2,218 of 2,222 "Delta" tweets that name JetBlue; and "late" and "cancel" replaced by label names inside the text. It called the group "JetBlue (marked Delta)" and changed the words back before the second tuning run and the test.
- Wrote the prompts in `prompts/` and the plan in `analysis_plan.md`. The plan was committed before each run (commits ba66f77 and 9f26a06).
- Started 14 labelling agents: 2 for tuning, 5 for the test, 6 for the finer labels and 1 for a second reading. Their answers are in `raw_outputs/`, with hashes in `SHA256.txt`. Their logs show that they opened only the instructions and the input file.
- Wrote the English draft of the report, the figures, the READMEs and the questions.
- Translated 20 tweets into Japanese for the members' sheet. No person has checked the translations.

## What the AI did not do

- It did not write the team's recommendations, conclusion, reflection or parts, and it did not check anything in the name of a team member.
- It did not send, publish or submit anything.
