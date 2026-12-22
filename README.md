# IM244C final report: what are low-rated subscription-box reviews angry about?

[日本語](README.ja.md)

## Goal

**One person uploads one zip to the Portal by 2026-12-23 23:59 (Taiwan time).** It has not been submitted yet.

- In the zip: the report PDF, the data and the AI files (the AI chats and prompts we used)
- Question of the report: what should a subscription-box company (a box of items every month) fix first?

## What you need to do

**Please do these in order by about 15:00 on 12/23.** Send what you write to So Momma.

- [ ] **Sort your 25 reviews.** Get the sheet with your name from So Momma (for example `分類_2_岩瀨友香.xlsx`), read the English or the Japanese translation, and pick one reason. Do as many as you can; So Momma plans to continue up to all 100.
- [ ] **Answer the questions, a few words each, in Japanese.** In [ANSWERS_NEEDED.ja.md](ANSWERS_NEEDED.ja.md), everyone answers 1-3. For 4-13, answer the ones you can.
- [ ] **Write your part.** In question 2 of the same file, write only what you really did.
- [ ] **Hand in your AI records.** If you used AI for this project, export the chats and send them. If you did not, say so.

Until you finish sorting, do not read the lower part of this page, the report, `outputs/` or `ai_files/`. Knowing the AI's answers would spoil the check.

Before we submit, everyone reads the finished report and makes sure they can explain the numbers.

## Team

| Name | Student ID | Part |
|---|---|---|
| 門間壯宇 (So Momma) | 1121765 | Not decided (each member fills in) |
| 岩瀨友香 (Tomoka Iwase) | 1123565 | Not decided (each member fills in) |
| 内田愛理 (Airi Uchida) | 1121762 | Not decided (each member fills in) |
| 今村雛乃 (Hinano Imamura) | 1131663 | Not decided (each member fills in) |

The topic is agreed. The text is a draft from So Momma's side, and AI wrote most of it. Everything that should be the team's opinion is still blank. If you have your own draft or notes, show them to the team.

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

## Requirements and current status

From the teacher's two documents: [submission instructions (12/9)](course-instructions/IM244_Final_project_instructions.txt) and [guidelines and rubric (12/4)](course-instructions/im244c_final_report_guidelines_and_grading_rubric.txt).

| Criterion (instructions, 100 points) | Status | Evidence and what is left |
|---|---|---|
| Business problem and data (10) | Partly done | Question, size, cleaning and limits are written. "Why it matters" is blank. The data source is confirmed ([source_check.json](outputs/source_check.json)) |
| Analysis and results (25) | Partly done | Three charts and one table. A rerun matches [key_numbers.json](outputs/key_numbers.json). What the results mean for the seller is blank |
| Checking the AI (20) | Partly done | Seven checks by scripts and AI, and six real cases (five AI errors, one error of the word rule) are written ([raw_outputs](ai_files/raw_outputs/)). The human check of 100 reviews is not done |
| Recommendations (15) | Partly done | The first action is So Momma's proposal (make the contents worth the price); the other members have not confirmed it. Cost, benefit, KPI (the number that shows success) and further actions are blank |
| Risks and limits (10) | Partly done | Privacy, bias and wrong answers are written. What not to trust the AI with is blank |
| AI files and honesty (10) | Partly done | Prompts, settings, raw answers and code are in [ai_files](ai_files/). The chat exists only as a condensed log, and whether that is accepted is not verified. Who did what is blank |
| Writing and layout (10) | Partly done | All four names and IDs are on the cover. The draft [PDF](report/IM244C_FinalReport.pdf) has 9 pages without the appendix. It must be rebuilt and checked again after the blanks are filled |

Rules to keep:

- The report is a PDF of at most 10 pages without the appendix. The 12/4 document asks for 8-15 pages, but we follow the later 12/9 instructions. An item-by-item comparison is in [REQUIREMENTS_CHECK.ja.md](REQUIREMENTS_CHECK.ja.md) (Japanese).
- Missing AI files count as academic misconduct.
- A report written mainly by AI loses up to 15 marks, and unchecked numbers or facts up to 10 (12/4 document).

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
- The dataset has no formal licence. Its maintainers say it was [shared primarily for research](https://huggingface.co/datasets/McAuley-Lab/Amazon-Reviews-2023/discussions/1).
- Each review gets only one reason.
- There are no sales or cancellation figures, so the share of complaints is not the share of lost money.
- 168 of the 500 AI labels had a confidence below 0.5.

## Collecting the 100 human labels

1. Put the four sheets, and So Momma's sheet for the other 75 reviews (`分類_1b_門間壯宇_残り75件.xlsx`), in the `share/` folder next to this repository, without renaming them. They contain review text, so they are not in this repository. AI made the Japanese translations.
2. Run `python3 scripts/04_score_manual_check.py`. It counts only the filled rows, so unfinished sheets are fine. If someone other than the named member filled a sheet, add for example `--filled-by 2=門間壯宇` (2 is the file number).
3. The number of labels, who made them, the agreement rate and its 95% interval go to `outputs/human_check_summary.json`, and the list of labels that differ from the AI to `share/食い違い一覧.xlsx`.

## Data

`IM244 amazon 16205 reviews.xlsx`, handed out with Assignment 1. Its original source is [Amazon Reviews 2023](https://amazon-reviews-2023.github.io/), category Subscription_Boxes: all 16,205 rows are in the public file. The dataset has no formal licence, and it contains user IDs and review text, so it is not in git. See [data/README.md](data/README.md) for where to put it. The report and AI records contain only short quotes as examples of errors.

## How to rerun

```
pip install -r requirements.txt
python3 scripts/01_prepare.py
python3 scripts/02_analyze.py
python3 scripts/03_make_manual_check.py    # needs the translation file, which is not in git
python3 scripts/04_score_manual_check.py   # after labels are filled in
python3 scripts/06_docx_to_pdf.py          # macOS; Word is not needed
python3 scripts/07_make_zip.py
python3 scripts/08_check_source.py PATH    # needs the public file; see data/README.md
```

`05_build_report.py` made the first draft. It stops if the report already exists, to protect text written by hand. Edit the report in Word, save it, and run 06 to turn it into a PDF.

## What to submit

`07_make_zip.py` builds `dist/IM244C_FinalReport.zip` with the report PDF, the data, `ai_files/`, `scripts/` and `outputs/`. It stops if a blank is left, a member's ID or part is missing, the main text is over 10 pages, or the zip is over 21 MB.

## Remaining work

- [ ] Fill the blanks ([list of questions](ANSWERS_NEEDED.ja.md))
- [ ] Label the 100 reviews and write the real count, who did them and the agreement rate
- [ ] Each member writes their part in "Who Did What"
- [ ] Export the original AI chats, or ask the teacher whether the condensed log is enough
- [ ] Rebuild the PDF after filling the blanks, and check its length and appearance
- [ ] Build the zip; one person uploads it to the Portal

## What was checked, and errors already fixed

Checked on 2026-12-22:

- The original scripts were rerun on the real data. All values in key_numbers.json matched, and the rebuilt report had the same text.
- The course file was compared with the public Amazon Reviews 2023 file. All 16,205 rows matched on nine fields, including the text and the user ID. The other 11 public reviews have no text.
- The AI labelling was not repeated. The saved answers were used.

These errors in the first draft have **all been fixed**. Nothing is left to do here:

- Review 13684 was said to be in the manual check. It is in neither the 100 nor the 500; it was one of the 60 reviews used to design the labels.
- "41 reviews were asked again" is really 41 questions about 40 reviews.
- Of 131 reviews with billing or cancellation words, the AI labelled only 11 that way. This was missing from the table and was added.
- 236 reviews with repeated text were said to be listed as a limit but were not. They are now.
- "Most" of the 168 low-confidence labels were said to be other_or_unclear. It is 55, so the text now says "the largest group".
- "3 reviews have empty text" was wrong. They say only "None", "n/a" or "NA", and our script read that as empty. No other number changed.
- "user_id dropped before any AI step" is not supported by the records. The text now says the labelling model was given only titles and text.
