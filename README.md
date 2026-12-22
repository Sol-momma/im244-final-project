# IM244C final report: which customer complaint should an airline fix first?

[日本語](README.ja.md)

**We changed the data. You no longer need to sort the 25 reviews.**

## Goal

**One person uploads one zip to the Portal by 2026-12-23 23:59 (Taiwan time).** It has not been submitted yet.

- In the zip: the report PDF, where to get the data, and the AI files (prompts and AI answers)
- Question of the report: which customer complaint should a US airline (mainly United) fix first?

## What you need to do

**Please finish by about 15:00 on 12/23.** Send what you write to So Momma.

- [ ] **Answer the eight questions, a few words each, in Japanese:** [ANSWERS_NEEDED.ja.md](ANSWERS_NEEDED.ja.md). For 1-7, answer the ones you can. Everyone answers 8.
- [ ] **Hand in your AI records,** only if you used AI for this project yourself.
- [ ] **If you have time, judge five tweets.** Use the sheet with your name in `どちらが正しい_20件.xlsx`, which you get from So Momma. The report is complete without it.
- [ ] **Read the [report](report/IM244C_FinalReport.pdf) before we submit,** and make sure you can explain the numbers.

## Team

| Name | Student ID | Part |
|---|---|---|
| 門間壯宇 (So Momma) | 1121765 | Not decided (each member fills in) |
| 岩瀨友香 (Tomoka Iwase) | 1123565 | Not decided (each member fills in) |
| 内田愛理 (Airi Uchida) | 1121762 | Not decided (each member fills in) |
| 今村雛乃 (Hinano Imamura) | 1131663 | Not decided (each member fills in) |

AI (Claude Code) made the draft and the analysis on So Momma's side. The recommendations, conclusion, reflection and parts are still blank.

## What we found

We looked at 9,084 negative tweets sent to six US airlines in February 2015. The reasons were labelled by Crowdflower's paid annotators.

![Reasons for complaints](outputs/figures/fig1_reasons.png)

- Customer service is the most common complaint: 25.9% at United and 31.7% at all six airlines. Late flights are second.
- Customer service is first at five of the six airlines.

An AI sorted 600 of the service complaints into nine problems. There are no human labels to compare these with.

![Problems behind customer service](outputs/figures/fig3_service_detail.png)

- At the other five airlines, 48.0% are about not getting through by phone.
- At United this is 11.0%, and no single problem stands out. "No answer by phone or in writing" is 22.0% together, and "reached, but not solved" is 13.0%.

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

1. Put the answers into English and fill the yellow parts of the [report](report/IM244C_FinalReport.docx).
2. Rebuild the PDF with `python3 scripts/09_docx_to_pdf.py` and look at it. The limit is 10 pages without the appendix (now 9).
3. So Momma exports the Claude Code chat into `ai_files/`. Missing AI files count as academic misconduct.
4. Build the zip with `python3 scripts/10_make_zip.py`. It stops while a blank is left.
5. One person uploads it to the Portal.

Add `--with-data` in step 4 to put the data file in the zip. Without it, the zip has the link and the download script; the course accepts either. The data licence is CC BY-NC-SA 4.0 (credit, no commercial use, same licence for changed versions), and the file has account names and places.

## How to rerun

```
pip install -r requirements.txt
python3 scripts/01_get_data.py          # download the data
python3 scripts/02_prepare.py           # remove repeats, count, draw samples
python3 scripts/03_score_ai.py test     # compare the AI with the annotators
python3 scripts/04_sample_service.py    # sample the service complaints
python3 scripts/05_score_service.py     # count what is behind them
python3 scripts/06_figures.py           # charts
python3 scripts/09_docx_to_pdf.py       # PDF (macOS)
```

`07` makes the five-tweet sheet; it needs a translation file that is not in git. `08` made the first draft and stops if the report exists, to protect text written by hand. The AI's answers are saved in [ai_files/raw_outputs](ai_files/raw_outputs/), so the AI does not have to run again.

Tweet text and account names are not in git; see [data/README.md](data/README.md). The earlier version (Amazon reviews) is in the branch `amazon-version`.
