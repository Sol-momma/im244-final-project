
"""Step 5: build the report draft (docx) from outputs/key_numbers.json and outputs/figures/.
Run: python3 scripts/05_build_report.py
It refuses to overwrite an existing report, because the team edits that file by hand."""
import re, os
out = "report/IM244C_FinalReport.docx"
if os.path.exists(out): raise SystemExit(f"{out} already exists and may contain hand-written text. Rename it first if you really want a fresh draft.")
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_COLOR_INDEX, WD_BREAK
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

doc = Document()
sec = doc.sections[0]
sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
for a in ("left_margin","right_margin","top_margin","bottom_margin"): setattr(sec, a, Cm(2.54))

def setfont(style, size, bold=None, italic=None):
    style.font.name = "Times New Roman"; style.font.size = Pt(size)
    rpr = style.element.get_or_add_rPr()
    rf = rpr.find(qn("w:rFonts"))
    if rf is None:
        rf = OxmlElement("w:rFonts"); rpr.append(rf)
    for k in ("w:ascii","w:hAnsi","w:eastAsia","w:cs"): rf.set(qn(k), "Times New Roman")
    for k in ("w:asciiTheme","w:hAnsiTheme","w:eastAsiaTheme","w:cstheme"):
        if rf.get(qn(k)) is not None: del rf.attrib[qn(k)]
    if bold is not None: style.font.bold = bold
    if italic is not None: style.font.italic = italic
    style.font.color.rgb = RGBColor(0,0,0)

setfont(doc.styles["Normal"], 12)
doc.styles["Normal"].paragraph_format.space_after = Pt(6)
doc.styles["Normal"].paragraph_format.line_spacing = 1.15
setfont(doc.styles["Heading 1"], 14, bold=True)
doc.styles["Heading 1"].paragraph_format.space_before = Pt(14)
doc.styles["Heading 1"].paragraph_format.space_after = Pt(6)
setfont(doc.styles["Heading 2"], 12, bold=True)
setfont(doc.styles["List Bullet"], 12)

PH = re.compile(r"(\[(?:要記入|要確認)[^\]]*\])")
def add_runs(p, text, bold=False, italic=False, size=None):
    for part in PH.split(text):
        if not part: continue
        r = p.add_run(part); r.bold = bold; r.italic = italic
        if size: r.font.size = Pt(size)
        if PH.fullmatch(part): r.font.highlight_color = WD_COLOR_INDEX.YELLOW
    return p
def para(text, bold=False, italic=False, align=None, style=None):
    p = doc.add_paragraph(style=style); add_runs(p, text, bold, italic)
    if align: p.alignment = align
    return p
def bullet(text): return para(text, style="List Bullet")
def h1(t): return doc.add_heading(t, level=1)
def h2(t): return doc.add_heading(t, level=2)
def shade(cell, color):
    tcPr = cell._tc.get_or_add_tcPr(); s = OxmlElement("w:shd")
    s.set(qn("w:val"),"clear"); s.set(qn("w:color"),"auto"); s.set(qn("w:fill"),color); tcPr.append(s)
def table(rows, widths=None, header=True, size=11):
    t = doc.add_table(rows=len(rows), cols=len(rows[0])); t.style = "Table Grid"; t.alignment = WD_TABLE_ALIGNMENT.CENTER; t.autofit = False
    if widths:
        for j,w in enumerate(widths): t.columns[j].width = Cm(w)
    for i,row in enumerate(rows):
        for j,val in enumerate(row):
            c = t.cell(i,j); c.text = ""
            p = c.paragraphs[0]; p.paragraph_format.space_after = Pt(2)
            add_runs(p, val, bold=(header and i==0), size=size)
            if header and i==0: shade(c, "D9D9D9")
            if widths: c.width = Cm(widths[j])
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return t
def box(text):
    t = doc.add_table(rows=1, cols=1); t.style = "Table Grid"; t.alignment = WD_TABLE_ALIGNMENT.CENTER
    c = t.cell(0,0); c.text = ""; shade(c, "FFF8DC")
    add_runs(c.paragraphs[0], text, size=11)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
def outline(lines):
    para("Outline (たたき台, not final text):", bold=True)
    for l in lines: bullet(l)
def figures(lines):
    para("Figures / tables to make:", bold=True)
    for l in lines: bullet(l)

fp = sec.footer.paragraphs[0]; fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
def fld(p, instr):
    r = p.add_run(); a = OxmlElement("w:fldChar"); a.set(qn("w:fldCharType"),"begin"); r._r.append(a)
    r2 = p.add_run(); i = OxmlElement("w:instrText"); i.set(qn("xml:space"),"preserve"); i.text = instr; r2._r.append(i)
    r3 = p.add_run(); e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"),"end"); r3._r.append(e)
fp.add_run("IM244C Final Report | Page "); fld(fp, "PAGE")
for r in fp.runs: r.font.size = Pt(10); r.font.name = "Times New Roman"


import json
N = json.load(open("outputs/key_numbers.json"))
C = json.load(open("outputs/source_check.json"))
F = "outputs/figures/"
from docx.shared import Inches
def fig(path, cap, w=5.8):
    doc.add_picture(path, width=Inches(w)); doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    p = para(cap, italic=True, align=WD_ALIGN_PARAGRAPH.CENTER)
    for r in p.runs: r.font.size = Pt(10)
S = {r["label"]: r for r in N["complaint_shares"]}
fp.runs[0].text = "IM244C Final Report | Page "

# Cover
for _ in range(3): doc.add_paragraph()
p = para("What Makes Subscription-Box Customers Unhappy? Classifying 1-2 Star Amazon Reviews with Generative AI", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)
for r in p.runs: r.font.size = Pt(18)
para("IM244C Business Applications of Generative AI (生成式人工智慧之商業應用)", align=WD_ALIGN_PARAGRAPH.CENTER)
para("Final Project Report | Instructor: Priyanka Chand Bhatt | Yuan Ze University, Fall 2026", align=WD_ALIGN_PARAGRAPH.CENTER)
doc.add_paragraph()
table([["Item","Entry"],["Submission type","Team (4 members)"],
 ["Member","門間壯宇 (So Momma), Student ID 1121765"],
 ["Member","岩瀨友香 (Tomoka Iwase), Student ID 1123565"],
 ["Member","内田愛理 (Airi Uchida), Student ID 1121762"],
 ["Member","今村雛乃 (Hinano Imamura), Student ID 1131663"],
 ["Date","[要記入: submission date, by 2026-12-23]"]], widths=[5,11])
doc.add_page_break()

h1("Executive Summary")
bullet(f"Problem: a subscription-box seller wants to know which problem to fix first. {N['low_reviews']:,} of {N['total_reviews']:,} Amazon reviews ({N['low_share_pct']}%) give 1 or 2 stars.")
bullet(f"Finding: in a random sample of {N['sample_n']} low-rated reviews labelled by a GenAI model, the top complaint reasons were value for money ({S['value_for_money']['pct']}%) and item quality or selection ({S['item_quality_or_selection']['pct']}%). Damaged, missing and billing problems together were {round(S['damaged_or_dead']['pct']+S['missing_or_late']['pct']+S['billing_or_cancellation']['pct'],1)}%.")
bullet(f"Checking the AI: the model ignored an explicit rule in several reviews (e.g. 'Box was damaged' labelled other). A keyword cross-check plus a second question changed {N['recheck_relabelled']} labels; 100-review human check: [要記入: result, or say that it was not done].")
V = f"{S['value_for_money']['pct']}%"
AGREE = "[要確認: 門間さんの案。班員の同意と、100件の確認で順位が変わらないかを確かめたら、この注を消す]"
box(f"Top recommendation: Value for money is the most common complaint ({V} of {N['sample_n']} sampled 1-2 star reviews, labelled by AI), so the business should first make the contents of the box worth the price, measured by ________. [要記入: KPI] {AGREE}")

h1("1. Business Problem")
para("Business: sellers of subscription boxes on Amazon (beauty, pet, snack, collectible and plant boxes). Decision: which one service problem to fix first with a limited budget. Question: what is the main reason given in 1-2 star reviews, and how often does each reason appear?")
para(f"We used the same file as Assignment 1 (Conversational Analytics), but this project does not classify sentiment. It starts from the {N['low_reviews']:,} low-rated reviews, estimates the reasons for the complaints from a random sample of {N['sample_n']}, and uses them to decide what the company should fix first.")
box("Why this matters to the business (2-3 sentences): ________ [要記入: 班の言葉で]")

h1("2. Data")
table([
 ["Item","Description"],
 ["Source",f"Course portal, IM244 Assignment 1 'Conversational Analytics' zip: IM244 amazon 16205 reviews.xlsx (sheet Reviews). Original source: Amazon Reviews 2023, category Subscription_Boxes (Hou et al., 2024; https://amazon-reviews-2023.github.io/). A script compared the two files: all {C['course_rows_found_in_public']:,} rows are in the public file of {C['public_rows']:,} reviews. The other {C['public_rows_not_in_course']} have no text (outputs/source_check.json)."],
 ["Period", f"{N['date_min']} to {N['date_max']}"],
 ["Size", f"{N['total_reviews']:,} reviews, 13 columns (review_id, rating, title, text, date, helpful_vote, verified_purchase, asin, parent_asin, user_id, vader_compound, vader_label, mentions_cancel)"],
 ["Ratings", ", ".join(f"{k} star: {v:,}" for k, v in N["rating_counts"].items())],
 ["Used", f"{N['low_reviews']:,} reviews with 1-2 stars (all have text). Columns: rating, title, text, date, vader_label, mentions_cancel"],
 ["Cleaning", "No review has empty text (three say only 'None', 'n/a' or 'NA'). The labelling model was given only the title and text, not user_id. 236 reviews repeat an earlier review's exact title and text; they were kept (none are in the 500-review sample). Text cut at 1,500 characters for the AI (5 sampled reviews were longer)."],
 ["Sample", f"60 random reviews (seed 7) to design the labels, kept out of the count; then {N['sample_n']} random 1-2 star reviews (seed 2026) for labelling; the first 100 of them form the manual-check set."],
 ["Limits","Amazon reviewers only; one main reason per review; no sales or churn data, so the share of complaints is not the share of lost revenue; the sample gives about plus or minus 4 percentage points for the biggest label; the 236 repeated reviews are still counted in the totals for all 16,205 reviews; the dataset has no formal licence."],
], widths=[3,13])
fig(F+"fig2_ratings.png", f"Figure 1. Star ratings of all {N['total_reviews']:,} reviews. {N['low_reviews']:,} ({N['low_share_pct']}%) have 1 or 2 stars.", 4.6)

h1("3. GenAI Workflow: How We Used AI")
table([
 ["Step","Tool","What it did","Who checked"],
 ["Data prep","Python (pandas), code written with an AI assistant","Count, clean, sample (scripts/01_prepare.py)","[要記入: 誰が実行して確認したか]"],
 ["Label design","AI assistant (Grok Bot)","Proposed 9 labels from 60 reviews; 10th label added after an error","[要記入]"],
 ["Labelling","Grok Bot decision model, choice question","One main reason per review, 8 reviews per call, probabilities returned","Keyword cross-check, second question; manual check: [要記入: done or not done]"],
 ["Re-check","Same model, yes/no question","Answered 41 yes/no questions about 40 flagged reviews","Script applies threshold 0.7"],
 ["Charts","Python (matplotlib)","Figures 1-3","Numbers in outputs/key_numbers.json"],
], widths=[2.6,3.8,6,3.6])
para("Why these tools: ________ [要記入: この道具を使った理由]")
para("Prompt improvement (full text of every version in ai_files/prompts.md):")
table([
 ["Version","Change","Why"],
 ["v1","Pick one main reason; specific problem before 'not worth it'","First version"],
 ["v2","Priority rules: damage first, specific problem before value, 'other' only if no reason","v1 called a 'broken, dehydrated plant' misleading_description"],
 ["v3 (final)","Added customer_service label and rule 'order never arrived = missing_or_late'","v2 called 'order never arrived, support ignored us' value_for_money"],
], widths=[2.2,8,5.8])

crit = json.load(open("ai_files/config/criteria_v3_final.json", encoding="utf-8"))
para("Key prompt (v3, final), sent with each review and the 10 label definitions:")
para(crit["instruction_template"].replace("`", ""), italic=True)
for r_ in doc.paragraphs[-1].runs: r_.font.size = Pt(10)

h1("4. Results")
fig(F+"fig1_complaints.png", f"Figure 2. Main complaint reason in {N['sample_n']} sampled 1-2 star reviews, AI label after the fix in Section 5, with 95% Wilson intervals.", 5.6)
table([["Reason","Count","Share","95% CI","Estimated in all 4,067"]]+[[r["label"],str(r["count"]),f"{r['pct']}%",f"{r['ci_low']}-{r['ci_high']}%",f"{r['est_all_low_reviews']:,}"] for r in N["complaint_shares"]], widths=[5,2,2,3,4], size=10)
bullet(f"Cancellation words: {N['low_mentions_cancel_pct']}% of 1-2 star reviews mention cancelling, versus {N['high_mentions_cancel_pct']}% of 4-5 star reviews (column mentions_cancel).")
by = N["by_year"]
bullet("Share of 1-2 star reviews by year: " + ", ".join(f"{y} {v['low_pct']}%" for y, v in by.items()) + ".")
fig(F+"fig3_by_year.png", f"Figure 3. Share of 1-2 star reviews by year. Lowest in 2017 ({by['2017']['low_pct']}%), highest in 2018 ({by['2018']['low_pct']}%). The data does not show why.", 4.6)
box("What these results mean for the seller (3-4 sentences): The biggest group is ________, which means ________. The smaller groups (damaged, missing, billing) matter because ________. [要記入: 班の言葉で]")

h1("5. Checking the AI")
para("The checks below were done with scripts and AI assistants, not by people. All results come from the files named.")
table([
 ["Check","Result","File"],
 ["Prompt v1 vs v3 on the same 100 reviews", f"Same label in {N['v1_v3_agree']} of {N['v1_v3_n']}. Most changes moved into other_or_unclear (item_quality -> other: 8).", "raw_outputs/check100_v1.json"],
 ["Keyword cross-check (damage words)", f"{N['kw_damaged_or_dead_hits']} reviews; AI agreed in {N['kw_damaged_or_dead_ai_agrees_before_fix']} before the fix, {N['kw_damaged_or_dead_ai_agrees']} after", "outputs/keyword_vs_ai_disagreements.csv"],
 ["Keyword cross-check (missing words)", f"{N['kw_missing_or_late_hits']} reviews; AI agreed in {N['kw_missing_or_late_ai_agrees_before_fix']} before, {N['kw_missing_or_late_ai_agrees']} after", "same"],
 ["Keyword cross-check (billing or cancellation words)", f"{N['kw_billing_or_cancellation_hits']} reviews; AI agreed in {N['kw_billing_or_cancellation_ai_agrees']}. These were not asked again. The rule also matches reviews that only mention cancelling or a refund.", "same"],
 ["Model confidence", f"{N['conf_below_05']} of {N['sample_n']} labels below 0.5 (median {N['conf_median']}); the largest group was other_or_unclear ({N['conf_below_05_by_label'].get('other_or_unclear',0)})", "raw_outputs/main_v3_sample500.json"],
 ["VADER (older sentiment model in the file)", f"Called {N['low_vader_positive']:,} of {N['low_reviews']:,} 1-2 star reviews ({N['low_vader_positive_pct']}%) 'positive'", "data column vader_label"],
 ["Recalculation", "Scripts 01 and 02 were rerun on the original file by Claude Code on 2026-12-22. Every value in key_numbers.json was the same.", "outputs/key_numbers.json"],
], widths=[4.0,7.4,4.6], size=10)
h2("AI errors found and what was changed")
table([
 ["Review","What the AI said","What the review says","Fix"],
 ["9777","misleading_description (v1)","'Completely broken plant, and the other plant was dehydrated'","Rule 1 in prompt v2: fixed"],
 ["13684","value_for_money (v1, v2, v3)","Gift order never arrived; support confused","Rule 2b added in v3: NOT fixed. It is one of the 60 label-design reviews, so it is not in the 500-review sample or the 100-review check"],
 ["1593","other_or_unclear, conf 0.19","'Box was damaged ...'","Second question p=0.85: relabelled damaged_or_dead"],
 ["15414","value_for_money, conf 0.97","'Missing pieces, couldn't even complete the project'","Second question p=0.97: relabelled missing_or_late"],
 ["11998","repeated_items","'sends me dead flowers' (second time)","Second question also missed it (p=0.18): still wrong; it is in the 100-review check"],
 ["2704 (keyword)","value_for_money","'cheaply made and easily broken' (broke in use)","Keyword rule was wrong here; AI label kept"],
], widths=[2.0,4.2,5.4,4.4], size=10)
para(f"Fix applied: for the 41 cases where the keyword rule and the AI disagreed, the model was asked a yes/no question (41 questions about 40 different reviews, because one review was flagged by two rules); if p >= 0.7 the specific label replaced the first one ({N['recheck_relabelled']} labels changed). The AI errors above were found by the AI assistant reading the flagged reviews, not by a person.")
box("Manual check: the sheets had the original review and a Japanese translation made by Claude, and did not show the AI labels. We labelled ____ of 100 reviews ourselves (1121765: ____, 1123565: ____, 1121762: ____, 1131663: ____). Agreement with the AI: ____% (95% interval ____ to ____%; scripts/04_score_manual_check.py). The AI was most often wrong about ________. [要記入: outputs/human_check_summary.json の数字と、実際に記入した人の件数を書く。していなければ「していない」と書く] If fewer than 100: The sheets were filled from the top, in review_id order within each group of 25, so the labelled part may not represent all 100 reviews. [要記入: 100件そろったら、この1文を消す]")

h1("6. Recommendations")
table([["#","Action","Linked finding","Cost (estimate, assumption)","Expected benefit (ROI)","KPI and target","Priority"],
 ["1",f"Make the contents of the box worth the price {AGREE}",f"Value for money is the most common complaint: {V} of {N['sample_n']} (AI labels)","[要記入]","[要記入]","[要記入]","1"],
 ["2","[要記入]","[要記入]","[要記入]","[要記入]","[要記入]","[要記入]"]], widths=[0.8,3.3,2.9,2.6,2.3,2.3,1.8], size=10)

h1("7. Risks and Limits")
table([
 ["Risk","In this project","Control"],
 ["Privacy","Reviews include user_id","The labelling model was given only titles and text; the raw file and full review text are kept out of git"],
 ["Data rights","The dataset has no formal licence; its maintainers say it was shared primarily for research (McAuley-Lab, 2024)","Used only for this course; the raw file is not in git"],
 ["Bias","Only people who write Amazon reviews; long angry reviews may differ","Random sample; report intervals; do not read shares as revenue loss"],
 ["Wrong answers","Model ignored explicit rules and was sometimes confident and wrong (15414, conf 0.97)","Keyword cross-check and second question; 100-review human check: [要記入: done or not done]"],
], widths=[2.8,6.6,6.6], size=10)
box("What we would not trust the AI to do here: ________ [要記入: 班の言葉で]")

h1("Who Did What")
table([["Student ID","Name","Part done"],
 ["1121765","門間壯宇 (So Momma)","[要記入: 未定（各自が記入）]"],
 ["1123565","岩瀨友香 (Tomoka Iwase)","[要記入: 未定（各自が記入）]"],
 ["1121762","内田愛理 (Airi Uchida)","[要記入: 未定（各自が記入）]"],
 ["1131663","今村雛乃 (Hinano Imamura)","[要記入: 未定（各自が記入）]"]], widths=[2.6,5.4,8], size=10)

h1("8. Conclusion")
box(f"Our one-sentence conclusion: The most common complaint is value for money ({V} of {N['sample_n']} sampled 1-2 star reviews, labelled by AI), so the seller should make the contents of the box worth the price. {AGREE}")
box("Next steps: ________ [要記入: 班の言葉で]")
box("Reflection (2-3 sentences): What surprised us about the AI was ________. Next time we would ________. [要記入: 班の言葉で]")
para("AI folder: prompts.md, chat_log.md, claude_code_work_record.md, config/ (criteria_v1, v2, v3_final, AGENTS.md), raw_outputs/ (pilot, main, check100, recheck), generated_code/classify_cells.ts. Code: scripts/01-08. Data: data/raw/ in the zip, source in data/README.md.")
para("AI use statement: We used the Grok Bot assistant and its decision model for label design, review labelling, code drafting and the first report draft, Claude Code for organising the files, adapting the scripts and draft to a team, rerunning the analysis, comparing the data with its public source, translating the 100 check reviews into Japanese and putting our answers into English, and Python for counting and charts. [要記入: add any AI tool a member used, or delete this note] All figures were checked against the review file and outputs/key_numbers.json. The analysis and recommendations are our own. [要確認: keep the last sentence only after the team has written Sections 4, 6 and 8]")
h1("References")
para("Hou, Y., Li, J., He, Z., Yan, A., Chen, X., & McAuley, J. (2024). Bridging language and items for retrieval and recommendation. arXiv:2403.03952. https://arxiv.org/abs/2403.03952 (Dataset: Amazon Reviews 2023, https://amazon-reviews-2023.github.io/)")
para("McAuley-Lab. (2024, March 8). Dataset license? [Online forum post]. Hugging Face. https://huggingface.co/datasets/McAuley-Lab/Amazon-Reviews-2023/discussions/1")
para("Bhatt, P. C. (2026). IM244 final project instructions [Course handout]. Yuan Ze University.")

doc.add_page_break()
h1("Appendix A: AI Use Log")
table([["#","Step (tool)","Prompt / question","Output file"],
 ["1","Label design (Grok Bot)","Read 60 reviews, propose labels","config/criteria_v1.json"],
 ["2","Pilot v1, v2, v3, 8 reviews each (Grok Bot decision model)","prompts.md items 2-4","raw_outputs/pilot_*.json"],
 ["3","Main labelling, 500 reviews (same model)","prompt v3","raw_outputs/main_v3_sample500.json"],
 ["4","v1 on 100 check reviews (same model)","prompt v1","raw_outputs/check100_v1.json"],
 ["5","Second question, 41 questions about 40 reviews (same model)","yes/no questions, prompts.md item 6","raw_outputs/recheck_yesno.json"],
 ["6","File organisation, rerun, data source check, translation of 100 reviews, English wording of our answers (Claude Code)","claude_code_work_record.md","outputs/translations_ja_100.json, outputs/source_check.json, scripts/03-08"]], widths=[0.8,4.5,6,4.7], size=10)
para("Chat records: ai_files/chat_log.md (condensed log of the Grok Bot session) and ai_files/claude_code_work_record.md (summary of the Claude Code session). [要確認: 元のチャットを書き出して ai_files に入れたら、この文を直す]")
h1("Appendix B: Contribution")
para("See the table 'Who Did What' after Section 7.")

os.makedirs(os.path.dirname(out), exist_ok=True); doc.save(out); print("saved")
