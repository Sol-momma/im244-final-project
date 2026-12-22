# IM244C final report: what are low-rated subscription-box reviews angry about?

[日本語](README.ja.md)

This is the repository of a team of four for IM244C Business Applications of Generative AI (Yuan Ze University, Fall 2026). It is written for a team member who opens it for the first time: what the report is about, what is finished, and what you need to write.

**Due 2026-12-23 23:59 (Taiwan time). Not submitted yet.** One person uploads to the Portal, once.

| Name | Student ID | Part |
|---|---|---|
| 門間壯宇 (So Momma) | 1121765 | Not decided (each member fills in) |
| 岩瀨友香 (Tomoka Iwase) | 1123565 | Not decided (each member fills in) |
| 内田愛理 (Airi Uchida) | 1121762 | Not decided (each member fills in) |
| 今村雛乃 (Hinano Imamura) | 1131663 | Not decided (each member fills in) |

The topic is agreed. The text is a draft from So Momma's side, and AI wrote most of it. Everything that should be the team's opinion is still blank.

## Purpose

The report helps a company that sells subscription boxes on Amazon (a monthly box of beauty, pet, snack or plant items) decide which problem to fix first with a limited budget.

The question is: what is the most common reason for complaint in 1-2 star reviews, and how often does each reason appear? There are 16,205 reviews, too many to read by hand, so a generative AI sorts them by reason, and we check whether its answers are right.

## What we found

An AI sorted 500 randomly chosen 1-2 star reviews into 10 reasons. No person has checked the labels yet.

![Share of each complaint reason](outputs/figures/fig1_complaints.png)

"Value for money" is the most common reason (33.4%), then "item quality or selection" (23.0%). The thin lines are 95% confidence intervals: the margin of error from reading only 500 reviews. For value for money it is 29.4-37.6%.

![Star ratings](outputs/figures/fig2_ratings.png)

4,067 of the 16,205 reviews (25.1%) have 1 or 2 stars.

![Share of low ratings by year](outputs/figures/fig3_by_year.png)

The share of 1-2 star reviews rose from 16.6% in 2017 to 29.1% in 2018, and has been 20.9-28.2% since 2019. The data does not show why.

Other numbers:

- 22.1% of 1-2 star reviews mention cancelling, against 3.2% of 4-5 star reviews.
- VADER, an older tool that scores mood from single words and came with the data, called 46.1% of the 1-2 star reviews positive.
- Every number is in [outputs/key_numbers.json](outputs/key_numbers.json).

These three charts are all the images. We looked through the source material and found no other shared images.

## What each member needs to do

1. Answer the questions in [ANSWERS_NEEDED.ja.md](ANSWERS_NEEDED.ja.md) (in Japanese) and fill the yellow parts of the [report](report/IM244C_FinalReport.docx) in your own words.
2. Sort 100 reviews by hand. Each member has a sheet of 25 reviews with their name in the file name (`分類_1_門間壯宇.xlsx` and so on). Get yours from So Momma and send it back when done. The sheets contain review text, so they are not in this repository. AI made the Japanese translations. Until everyone has finished, do not read Section 5 of the report, `outputs/` or `ai_files/`.
3. Write what you did in "Who Did What".
4. If you used AI yourself, add those chats and prompts to `ai_files/`.
5. Be ready to explain any number or line of code in the report.

If you already have your own draft or notes, show them to the team first.

## Requirements and current status

From the teacher's two documents: [submission instructions (12/9)](course-instructions/IM244_Final_project_instructions.txt) and [guidelines and rubric (12/4)](course-instructions/im244c_final_report_guidelines_and_grading_rubric.txt).

| Criterion (instructions, 100 points) | Status | Evidence and what is left |
|---|---|---|
| Business problem and data (10) | Partly done | Question, size, cleaning and limits are written. "Why it matters" is blank. The original data source is not verified |
| Analysis and results (25) | Partly done | Three charts and one table. A rerun matches [key_numbers.json](outputs/key_numbers.json). What the results mean for the seller is blank |
| Checking the AI (20) | Partly done | Five checks and six real cases (five AI errors, one error of the word rule) are written ([raw_outputs](ai_files/raw_outputs/)). The human check of 100 reviews is not done |
| Recommendations (15) | Partly done | The first action is So Momma's proposal (make the contents worth the price); the other members have not confirmed it. Cost, benefit, KPI (the number that shows success) and further actions are blank |
| Risks and limits (10) | Partly done | Privacy, bias and wrong answers are written. What not to trust the AI with is blank |
| AI files and honesty (10) | Partly done | Prompts, settings, raw answers and code are in [ai_files](ai_files/). The chat exists only as a condensed log, and whether that is accepted is not verified. Who did what is blank |
| Writing and layout (10) | Not verified | All four names and IDs are on the cover. There is no PDF yet, so page count and appearance are unchecked |

Rules to keep:

- The report is a PDF of at most 10 pages without the appendix. The 12/4 document asks for 8-15 pages, so 8-10 pages satisfies both.
- Missing AI files count as academic misconduct.
- A report written mainly by AI loses up to 15 marks, and unchecked numbers or facts up to 10 (12/4 document).

## What was checked, and mismatches found

Checked on 2026-12-22:

- The original scripts were rerun on the real data. All values in key_numbers.json matched, and the rebuilt report had the same text.
- The AI labelling was not repeated. The saved answers were used.

Mismatches in the draft report, for the team to decide on:

- It said review 13684 was sent to the manual check, but that review is not in the set of 100.
- It says 41 reviews were asked again. There were 41 questions about 40 reviews; one review was asked twice.
- Of 131 reviews with billing or cancellation words, the AI labelled only 11 as billing or cancellation. The report's table leaves this out.
- It says 236 reviews with repeated text are "listed as a limit", but the limits row does not mention them.

## Workflow

1. Count, clean and draw random samples (`scripts/01_prepare.py`)
2. The AI reads 60 reviews and proposes the reasons, then labels 500 reviews (three prompt versions, in [prompts.md](ai_files/prompts.md))
3. Where simple word rules disagree with the AI, ask it again; 17 labels were changed. Then count and draw charts (`scripts/02_analyze.py`)
4. People label 100 reviews and compare with the AI (`scripts/03_make_manual_check.py`, `04_score_manual_check.py`). **Not done**
5. Finish the report, export the PDF and build the zip (`scripts/05` to `07`). **Not done**

## How AI was used

- **Grok Bot** (2026-12-13): proposed the reasons, labelled 500 reviews, drafted the code and the report. See [chat_log.md](ai_files/chat_log.md). The log assumes a solo project; it is a record of that day, so it was left as it is. It also uses the old script names: 03 is now 04, and 04 is now 05.
- **Claude Code** (2026-12-22): organised this repository, changed the draft to a team of four, reran the analysis, wrote these pages and translated the 100 check reviews into Japanese. See [claude_code_work_record.md](ai_files/claude_code_work_record.md).

## Limits

- The data covers only people who wrote an Amazon review.
- Each review gets only one reason.
- There are no sales or cancellation figures, so the share of complaints is not the share of lost money.
- 168 of the 500 AI labels had a confidence below 0.5.

## Collecting the 100 human labels

1. Put the four sheets back in the `share/` folder next to this repository, without renaming them.
2. Run `python3 scripts/04_score_manual_check.py`. It stops while any label is missing and says whose. Add `--partial` to look at unfinished work.
3. The agreement rate goes to `outputs/human_check_summary.json`, and the list of labels that differ from the AI to `share/食い違い一覧.xlsx`.

## Data

`IM244 amazon 16205 reviews.xlsx`, handed out with Assignment 1. It contains user IDs and review text, and its redistribution terms are unknown, so it is not in git. See [data/README.md](data/README.md) for where to put it. The report and AI records contain only short quotes as examples of errors.

## How to rerun

```
pip install -r requirements.txt
python3 scripts/01_prepare.py
python3 scripts/02_analyze.py
python3 scripts/03_make_manual_check.py    # needs the translation file, which is not in git
python3 scripts/04_score_manual_check.py   # after the 100 reviews are labelled
bash scripts/06_docx_to_pdf.sh             # Mac with Word; not tested yet
python3 scripts/07_make_zip.py
```

`05_build_report.py` made the first draft. It stops if the report already exists, to protect text written by hand. You can also make the PDF with Save As in Word.

## What to submit

`07_make_zip.py` builds `dist/IM244C_FinalReport.zip` with the report PDF, the data, `ai_files/`, `scripts/` and `outputs/`. It stops if a blank is left, a member's ID or part is missing, the main text is over 10 pages, or the zip is over 21 MB.

## Remaining work

- [ ] Fill the blanks ([list of questions](ANSWERS_NEEDED.ja.md))
- [ ] Label the 100 reviews and write the agreement rate
- [ ] Each member writes their part in "Who Did What"
- [ ] Decide what to do about the mismatches above
- [ ] Decide whether to ask the teacher about the data source and the chat log
- [ ] Export the PDF and check its length and appearance
- [ ] Build the zip; one person uploads it to the Portal
