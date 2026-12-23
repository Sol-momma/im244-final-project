# IM244C final report: which customer complaint should an airline fix first?

[日本語](README.ja.md)

**We changed the data. You no longer need to sort the 25 reviews.**

## Goal

**One person uploads one zip to the Portal by 2026-12-23 23:59 (Taiwan time).** It has not been submitted yet.

- In the zip: the report PDF, the data file and where we got it, and the AI files (chats, prompts and AI answers)
- Question of the report: which customer complaint should a US airline (mainly United) fix first?

## What you need to do

**Please finish by about 15:00 on 12/23.** Send what you write to So Momma.

- [ ] **Answer the eight questions, a few words each, in Japanese:** [ANSWERS_NEEDED.ja.md](ANSWERS_NEEDED.ja.md). Only question 8 of the other three members is left. For question 7, AI drafts are in Section 8.2 of the report; please check yours.
- [ ] **Hand in your AI records,** if you used Gemini, ChatGPT or Claude for this project. Also say in a few words what you used it for. Without the chats we break the course rule.
- [x] **Judge five tweets.** Use the sheet with your name in `どちらが正しい_20件.xlsx`, which you get from So Momma. The report is complete without it.
- [ ] **Read the [report](report/IM244C_FinalReport.pdf) before we submit,** and make sure you can explain the numbers.

## Team

| Name | Student ID | Part |
|---|---|---|
| 門間壯宇 (So Momma) | 1121765 | Decided to change the data, approved the conclusion and recommendations, contacted the team, coordinated the work done with Claude |
| 岩瀨友香 (Tomoka Iwase) | 1123565 | Judged 5 tweets, read Section 5 |
| 内田愛理 (Airi Uchida) | 1121762 | Judged 5 tweets, read Section 2 |
| 今村雛乃 (Hinano Imamura) | 1131663 | Judged 5 tweets, read Sections 6 and 7 |

AI (Claude Code) made the draft and the analysis on So Momma's side. An AI also proposed the main recommendation and the conclusion, and So Momma read them and agreed. AI also proposed the first trial, costs, benefits, KPI and the second recommendation, and So Momma approved them. So Momma gave the points of So Momma's reflection and AI wrote it. AI drafted the reflections of the other three; each of them needs to check their own before we submit. So Momma used Claude. The parts of the other three and the judgements on the tweets come from the four members' answers, which So Momma put together. So Momma's five tweets were judged with AI.

## What we suggest

United should start with customer service. Overall it is a somewhat larger complaint than late flights (25.9% against 19.9%), but the two are almost level (28.2% and 26.7%) in the 908 tweets on which all annotators agreed. In our judgement, United can improve it by itself and sooner. It should first try a time limit for replies, and one person for each case until it is solved, in one part of the messages. Then it should measure the effect and expand. Late flights come second: tell passengers early and offer another flight. The reason is a judgement, not a result of the data.

## What we found

We looked at 9,084 negative tweets sent to six US airlines in February 2015. The reasons were labelled by Crowdflower's paid annotators.

![Reasons for complaints](outputs/figures/fig1_reasons.png)

- Customer service is the most common complaint: 25.9% at United and 31.7% at all six airlines. Late flights are second.
- At United the lead is not certain. In the 908 tweets on which all annotators agreed, customer service is 28.2% and late flights are 26.7%. Late-flight tweets are more likely to be among these 908.
- Customer service is first at five of the six airlines.

An AI sorted 600 of the service complaints into nine problems. There are no human labels to compare these with.

![Problems behind customer service](outputs/figures/fig3_service_detail.png)

- Not getting through by phone is common at three airlines: US Airways 58.3%, Southwest 49.0% and American 47.0%.
- It is 11.0% at United. JetBlue (14.8% of 27 tweets) and Virgin America (14.3% of 7) are close to United, but these samples are very small.
- At United no single problem stands out. "Could not get through by phone, or got no written reply" is 22.0% (about 5.7% of all negative tweets of United), and "reached, but not solved" is 13.0%. In 28.7% the tweet does not say what went wrong.

The chart by airline is [here](outputs/figures/fig2_airlines.png). Of the 2,222 tweets marked "Delta" in the data, 2,218 name JetBlue, so the charts say "JetBlue (marked Delta)".

## Was the AI right?

The AI labelled 500 other tweets, and we compared its answers with the annotators'.

- It gave the same answer in 68.0%, and in 86.8% of the 205 tweets on which all annotators agreed.
- It chose "customer service" too often (AI 41.8%, annotators 35.2%). The first two reasons stay the same.

## Limits

- One week in 2015, and only people who tweeted. We did not check the effect of weather or other events.
- No cost or sales data.
- The data set is well known, so the AI may have seen the labels in training.

## Steps to submission

1. Put the answers into English and fill the `[要記入…]` parts (yellow in the PDF) of the [report](report/IM244C_FinalReport.tex), a LaTeX file.
2. Rebuild the PDF with `python3 scripts/09_tex_to_pdf.py` and look at it. The limit is 10 pages without the appendix (now 10). We checked with stand-in text that it stays 10 when each of the other three members has two lines for the part and there are up to two lines about the other AI tools. Longer parts go into the table in Appendix B. Without LaTeX on the computer, upload `report/` and `outputs/figures/` to Overleaf and choose XeLaTeX (not tested).
3. Complete the AI chats. The Claude Code chat is in [ai_files/chat](ai_files/chat/README.md) up to the time written there; export it again after the last change. The chat with the organizer agent is only in the zip, not on GitHub, until So Momma has read and approved it. Any chats of the members are not there yet. Missing AI files count as academic misconduct.
4. Build the zip with `python3 scripts/10_make_zip.py`. It stops while a blank is left, or the chats or the data are missing. With `--draft` it makes a zip with DRAFT in its name even if there are blanks. Do not submit that one.
5. One person uploads it to the Portal.

The data in the zip has all rows, but no account names or places, and the contact details and private people's names that we found in the text are hidden. Some may remain. `python3 scripts/12_make_submission_data.py` makes it from the original file. The changes, the source and the licence (CC BY-NC-SA 4.0) are in [data/submission/README.md](data/submission/README.md).

## How to rerun

```
pip install -r requirements.txt
python3 scripts/01_get_data.py          # download the data (not needed in the zip)
python3 scripts/02_prepare.py           # remove repeats, count, draw samples
python3 scripts/03_score_ai.py test     # compare the AI with the annotators
python3 scripts/04_sample_service.py    # sample the service complaints
python3 scripts/05_score_service.py     # count what is behind them
python3 scripts/13_score_members.py    # the members' answers on 20 tweets
python3 scripts/06_figures.py           # charts
python3 scripts/09_tex_to_pdf.py        # PDF, needs LaTeX (MacTeX, or brew install tectonic)
```

`07` makes the five-tweet sheet; it needs a translation file that is not in git. `08` made the first draft and stops if the report exists, to protect text written by hand. The AI's answers are saved in [ai_files/raw_outputs](ai_files/raw_outputs/), so the AI does not have to run again.

`11` exports the chats, and only works on So Momma's computer.

Tweet text and account names are not in git, except four short quotes without names in an older version of the report (commit `58d4d8f`). See [data/README.md](data/README.md). The earlier version (Amazon reviews) is in the branch `amazon-version`.
