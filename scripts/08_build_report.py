"""Step 8: build the report (docx) from the JSON files and figures in outputs/.
Run: python3 scripts/08_build_report.py
It refuses to overwrite an existing report, because the team edits that file by hand."""
import json, re, os
out = "report/IM244C_FinalReport.docx"
if os.path.exists(out): raise SystemExit(f"{out} already exists and may contain hand-written text. Rename it first if you really want a fresh draft.")
from names import REASON, KIND, AIRLINE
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

fp = sec.footer.paragraphs[0]; fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
def fld(p, instr):
    r = p.add_run(); a = OxmlElement("w:fldChar"); a.set(qn("w:fldCharType"),"begin"); r._r.append(a)
    r2 = p.add_run(); i = OxmlElement("w:instrText"); i.set(qn("xml:space"),"preserve"); i.text = instr; r2._r.append(i)
    r3 = p.add_run(); e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"),"end"); r3._r.append(e)
fp.add_run("IM244C Final Report | Page "); fld(fp, "PAGE")
for r in fp.runs: r.font.size = Pt(10); r.font.name = "Times New Roman"

from docx.shared import Inches
N, A, S = (json.load(open(f"outputs/{f}.json")) for f in ("key_numbers", "ai_vs_human_test", "service_detail"))
D1, D2, SI = (json.load(open(f"outputs/{f}.json")) for f in ("ai_vs_human_dev_v1", "ai_vs_human_dev_v2", "service_sample"))
U, R = N["airlines"]["United"], N["reasons"]; UR = U["reasons"]; CS, LF, CT = "Customer Service Issue", "Late Flight", "Can't Tell"
UK, OK, ALLK = S["groups"]["United"], S["groups"]["Other five"], S["all_six_weighted"]
PW, L, C = S["phone_words_all_service_tweets"], A["labels"], A["confusion_rows_human_cols_ai"]
pc = lambda v: f"{v['pct']}%"
ci = lambda v: f"{v['pct']}% ({v['ci_low']}-{v['ci_high']}%)"
contact = UK["phone_unreachable"]["count"] + UK["no_reply_online"]["count"]; contact_pct = f"{100*contact/300:.1f}%"
jet = N["delta_rows_naming_jetblue"]
def fig(name, cap, w=5.6):
    doc.add_picture(f"outputs/figures/{name}.png", width=Inches(w)); doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    p = para(cap, italic=True, align=WD_ALIGN_PARAGRAPH.CENTER)
    for r in p.runs: r.font.size = Pt(10)

# Cover
for _ in range(3): doc.add_paragraph()
p = para("Which Customer Complaint Should an Airline Fix First? Reading Tweets to United and Five Other US Airlines with Generative AI", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)
for r in p.runs: r.font.size = Pt(18)
para("IM244C Business Applications of Generative AI (生成式人工智慧之商業應用)", align=WD_ALIGN_PARAGRAPH.CENTER)
para("Final Project Report | Instructor: Priyanka Chand Bhatt | Yuan Ze University, Fall 2026", align=WD_ALIGN_PARAGRAPH.CENTER)
doc.add_paragraph()
table([["Item","Entry"],["Submission type","Team (4 members)"],
 ["Member","門間壯宇 (So Momma), Student ID 1121765"],["Member","岩瀨友香 (Tomoka Iwase), Student ID 1123565"],
 ["Member","内田愛理 (Airi Uchida), Student ID 1121762"],["Member","今村雛乃 (Hinano Imamura), Student ID 1131663"],
 ["Date","December 2026"]], widths=[5,11])
doc.add_page_break()

h1("Executive Summary")
bullet(f"Problem: an airline gets more complaints than it can fix at once. United received {U['negative']['count']:,} negative tweets in about one week of February 2015. Which complaint should it fix first?")
bullet(f"Finding: customer service is the most common reason, both at United ({pc(UR[CS])}) and at all six airlines ({pc(R[CS])}). Late flights come second ({pc(UR[LF])} and {pc(R[LF])}). These are labels made by paid human annotators.")
bullet(f"What is behind it: at the other five airlines, {pc(OK['phone_unreachable'])} of the service complaints are about not getting through by phone. At United it is {pc(UK['phone_unreachable'])}; its service complaints are spread over several problems. These are AI labels.")
bullet(f"Checking the AI: on {A['n']} new tweets the AI gave the same reason as the annotators in {pc(A['agree'])} (kappa {A['kappa']}). It used 'customer service' too often, but the first and second reasons stayed the same.")
box("Top recommendation: United should first ________, measured by ________. [要記入: 質問1と4]")

h1("1. Business Problem")
para("Business: a large US airline. We take United as the main case, because it has the most tweets in the data, and compare it with five other airlines. Decision: with a limited budget, which customer complaint should United fix first? Question: what do customers complain about most, and what exactly goes wrong in the biggest group?")
box("Why this matters to the airline (2-3 sentences): ________ [要記入: 質問5]")

h1("2. Data")
days = [d for d in N["days"] if N["days"][d]["tweets"] > 100]
table([["Item","Description"],
 ["Source","Twitter US Airline Sentiment (Figure Eight, formerly Crowdflower), https://www.kaggle.com/datasets/crowdflower/twitter-airline-sentiment, licence CC BY-NC-SA 4.0. We used the copy at https://huggingface.co/datasets/osanseviero/twitter-airline-sentiment."],
 ["Size and period", f"{N['raw_rows']:,} tweets to six US airlines, {N['first_time'][:10]} to {N['last_time'][:10]}, 15 columns. The first day has 4 tweets and the last day ends at about noon."],
 ["Labels in the data", f"Paid annotators marked each tweet as positive, neutral or negative, and gave negative tweets one of ten reasons. They all agreed on the reason in only {pc(N['reason_confidence']['full_agreement'])} of the negative tweets (negativereason_confidence = 1)."],
 ["Columns used","tweet_id, airline_sentiment, negativereason, both confidence columns, airline, text, tweet_created"],
 ["Repeated tweets", f"{N['repeated_tweet_ids']} rows repeat a tweet_id, all from American; {N['identical_rows']} of them are fully identical. We kept one row per tweet: the one with the highest annotator confidence, because the text is the same and only the labels differ. This leaves {N['tweets']:,} tweets, {N['negative']:,} of them negative ({pc(N['sentiment']['negative'])})."],
 ["Wrong airline name", f"{jet['count']:,} of the {jet['n']:,} tweets marked 'Delta' name JetBlue in the text. We therefore call this group 'JetBlue (marked Delta)'."],
 ["Damaged text", f"In the file, 'late' and 'cancel' were replaced by the label names 'Late Flight' and 'Cancelled Flight', even inside words ('reLate Flightd'). This affects {pc(N['label_words_in_text']['negative_tweets'])} of the negative tweets. We changed the words back before the AI test, so that the text does not give away the answer."],
 ["What it cannot tell","Only people who tweeted, in one week of 2015. We do not know how the tweets were collected, so counts are not all complaints. Weather or other events of that week may have changed the mix; we did not check this. There are no costs, sales or passenger numbers."],
], widths=[3,13], size=10)

h1("3. How We Used AI")
table([["Step","Tool","What it did","How it was checked"],
 ["1. Prepare","Claude Code, Python (pandas)","Wrote and ran the scripts that download, clean and count","Counts compared with the raw file; whole run repeated from a clean copy"],
 ["2. Tune the prompt","Claude Code agent",f"Labelled {D1['n']} random negative tweets with prompt v1, then v2","Compared with the human labels"],
 ["3. Test","5 new Claude Code agents",f"Labelled {A['n']} other tweets once with v2","Section 5"],
 ["4. Look closer","6 new agents, 1 more for a second reading","Sorted 600 service complaints into nine problems","Second reading, word search (Section 5)"],
 ["5. Write","Claude Code","Figures, tables and the English text of this draft","Every number is read from the script output"],
], widths=[2.6,3.7,5.4,4.3], size=10)
para("Why this tool: Claude Code runs scripts and can start separate agents. Each labelling agent was told to open only the instructions and a file with an ID and the tweet text. The agents' logs show that none of them opened a file with the human labels. The model was Claude Opus 5.6.")
para(f"How the prompt improved: v1 only named the ten reasons and agreed with the annotators in {D1['agree']['count']} of 100 tweets. It often chose 'customer service' when a flight had been cancelled and the customer was also on hold. v2 added rules, and agreement rose to {D2['agree']['count']} of 100 (we repaired the damaged words at the same time). The four rules of v2:")
rules = open("ai_files/prompts/classify_v2.md").read().split("Rules, in this order:\n")[1].split("\n\n")[0]
para(rules.replace("\n", " "), italic=True)
for r in doc.paragraphs[-1].runs: r.font.size = Pt(10)

h1("4. Results")
h2("Customer service is the biggest complaint")
fig("fig1_reasons", f"Figure 1. Reasons for negative tweets, human labels, with 95% intervals.", 5.1)
para(f"At United, customer service is first with {ci(UR[CS])}, then late flights with {ci(UR[LF])}. Lost or late bags are {pc(UR['Lost Luggage'])}, against {pc(R['Lost Luggage'])} for all six airlines. In {pc(UR[CT])} of United's negative tweets the annotators could not tell the reason. If we keep only tweets on which all annotators agreed, customer service is still first for the six airlines ({pc(N['reasons_only_full_agreement'][CS])}).")
fig("fig2_airlines", "Figure 2. Share of each reason within an airline's negative tweets (%), human labels.", 5.1)
para(f"Customer service is first at five of the six airlines. The exception is JetBlue (marked Delta), where late flights are first ({pc(N['airlines']['Delta']['reasons'][LF])}). American has the highest share of service complaints ({pc(N['airlines']['American']['reasons'][CS])}).")
rowsd = [["Day (Feb. 2015)"] + [str(int(d[-2:])) for d in days]]
for lab, k in (("All negative", None), ("Customer service", CS), ("Late flight", LF), ("Cancelled flight", "Cancelled Flight")):
    rowsd.append([lab] + [f"{(N['days'][d]['negative'] if k is None else N['days'][d]['reasons'].get(k, 0)):,}" for d in days])
rowsd.append(["United, negative"] + [f"{N['days_united'][d]['negative']:,}" for d in days]); rowsd.append(["United, service"] + [f"{N['days_united'][d]['reasons'][CS]:,}" for d in days])
assert all(max(N[g][d]["reasons"], key=N[g][d]["reasons"].get) == CS for g in ("days", "days_united") for d in days)
table(rowsd, widths=[4]+[1.5]*len(days), size=10)
para("Table 1. Negative tweets per day. Customer service is first on every one of these days, for all airlines and for United, so the result does not depend on one bad day. The number of tweets doubles on 22 and 23 February; the data does not say why.")
h2("What exactly goes wrong in customer service?")
para(f"'Customer service' is too wide to act on. The AI therefore read a random sample of these complaints: {SI['sample']['United']} of United's {SI['population']['United']} and {SI['sample']['Other five']} of the other airlines' {SI['population']['Other five']:,}. It chose one of nine problems for each tweet.")
fig("fig3_service_detail", "Figure 3. Problems behind the customer-service complaints. AI labels with 95% intervals; no human labels exist at this level.", 5.1)
bullet(f"Other airlines: not getting through by phone is by far the largest problem, with {ci(OK['phone_unreachable'])}. For all six airlines together it is about {pc(ALLK['phone_unreachable'])}.")
bullet(f"United: no single problem stands out. Staff were reached but did not solve the problem in {pc(UK['problem_not_solved'])}; refunds, fees or rules are {pc(UK['money_or_rules'])}; the phone and missing written replies are {pc(UK['phone_unreachable'])} each. The last two together, 'the customer cannot get an answer', are {contact_pct}.")
bullet(f"A simple word search without AI shows the same gap: phone words appear in {pc(PW['United'])} of United's service complaints, against {pc(PW['US Airways'])} at US Airways, {pc(PW['American'])} at American and {pc(PW['Southwest'])} at Southwest.")
bullet(f"In {pc(UK['unclear'])} of United's service complaints the tweet does not say what went wrong.")
box("What these results mean for United (3-4 sentences): ________ [要記入: 質問1と2の理由]")

h1("5. Checking the AI")
para(f"The reference is the label of Crowdflower's paid annotators, not of our team. It is not the truth either: in {pc(N['reason_confidence']['below_0.5'])} of the negative tweets the confidence of the reason is below 0.5. The checks were run by scripts and Claude Code, not by hand. We fixed the prompt, the sample and the measures before the test, saved the AI's answers, and changed nothing afterwards.")
sub = lambda t, v: [t, f"{v['agree']['count']} of {v['agree']['n']}", ci(v["agree"]), f"{v['kappa']:.2f}"]
table([["Test tweets","Same label","Agreement (95% interval)","Kappa"], sub("All", A),
 sub("All annotators agreed (confidence = 1)", A["human_full_agreement"]), sub("Annotators did not all agree", A["human_partial_agreement"]), sub("United only", A["united"]),
 sub("AI confidence 0.8 or more", A["ai_confidence_0.8_or_more"]), sub("AI confidence below 0.8", A["ai_confidence_below_0.8"])], widths=[6,3,4.6,2.4], size=10)
para("Table 2. Agreement between the AI and the annotators. Kappa corrects for agreement by chance (1 = perfect, 0 = chance).")
table([["Reason","Annotators","AI","Precision","Recall"]] + [[REASON[l], str(L[l]["human"]), str(L[l]["ai"]), pc(L[l]["precision"]), pc(L[l]["recall"])] for l in A["human_order"]], widths=[5,2.6,2.6,2.9,2.9], size=10)
para("Table 3. Precision: how often the AI's label matches the annotators. Recall: how many of the annotators' labels the AI found. The last rows have few tweets.")
same2 = A["human_order"][:2] == A["ai_order"][:2]; assert same2
para(f"Does the answer change with AI labels? The first two reasons stay the same: customer service {pc(L[CS]['human_share'])} (annotators) and {pc(L[CS]['ai_share'])} (AI), late flights {pc(L[LF]['human_share'])} and {pc(L[LF]['ai_share'])}. The AI makes the first group look larger than it is, so we use the human labels for the ranking.")
fig("fig4_confusion", f"Figure 4. Annotators' label (rows) and AI label (columns) for the {A['n']} test tweets.", 5.1)
h2("What the AI got wrong, and what we changed")
table([["Case","Annotators","AI","What happened"],
 ["'on hold, for a flight they cancelled' (tuning)","Cancelled flight","Customer service","v1 error. Rule 1 in v2 fixed it."],
 ["'your whole organization is a joke' (test)","Can't tell","Customer service",f"Our rule 4 pushed vague anger into customer service: {C[CT][CS]} of {L[CT]['human']} 'can't tell' tweets. Not fixed, because the test was already done."],
 ["'Your rebook website is crashed' (test)","Booking problem","Customer service",f"The AI chose the 1.5 hours on hold. It called {C['Flight Booking Problems'][CS]} of {L['Flight Booking Problems']['human']} booking problems 'customer service'. Not fixed."],
 ["'still have not heard anything from anyone' (test)","Lost or late bag","Customer service","The tweet alone does not mention a bag. The AI cannot know this."],
], widths=[5,2.6,2.8,5.6], size=10)
para(f"v2 agreed in {D2['agree']['count']}% of the tuning tweets but {A['agree']['pct']:.0f}% of the new ones. A prompt looks better on the tweets it was tuned on, which is why we tested it on others.")
rt, pwc = S["read_twice"], S["phone_word_check"]
para(f"The nine service problems have a weaker check, because there is no human label. A second agent read {rt['n']} of the 600 tweets again and gave the same label in {pc(rt['same'])}. This shows that the AI is consistent, not that it is right. Of the {pwc['labelled_phone']} tweets labelled as phone problems, {pwc['both']} contain a phone word such as 'hold' or 'call'; many of the other {pwc['labelled_phone_without_word']} speak of waiting for 'an agent'.")

h1("6. Recommendations")
table([["#","Action","Linked finding","Cost (assumption)","Expected benefit","KPI and target"],
 ["1","[要記入: 質問1]","[要記入: 選んだ理由の数字]","[要記入: 質問3]","[要記入: 質問3]","[要記入: 質問4]"],
 ["2","[要記入: 質問2]","[要記入: 選んだ理由の数字]","[要記入: 質問3]","[要記入: 質問3]","[要記入: 質問4]"]], widths=[0.8,3.6,3.2,2.8,2.8,2.8], size=10)
para(f"Numbers for this decision (United): customer service {pc(UR[CS])}, late flights {pc(UR[LF])}, lost or late bags {pc(UR['Lost Luggage'])} of negative tweets. Within customer service: no answer by phone or in writing {contact_pct}, reached but not solved {pc(UK['problem_not_solved'])}, refunds, fees or rules {pc(UK['money_or_rules'])}. The data has no costs, so cost and benefit are assumptions.")

h1("7. Risks and Limits")
table([["Risk","In this project","What we did"],
 ["Privacy","Tweets have account names and places, and can be found by their ID","The labelling agents saw only the text, with the names of private accounts hidden. Text, names and IDs are not in our repository; quotes here are short"],
 ["Bias","People who tweet are not all passengers. One week in 2015. The AI overuses 'customer service'","We do not call the shares 'all customers'. The ranking uses human labels"],
 ["Wrong answers",f"The AI disagreed with the annotators in {A['n']-A['agree']['count']} of {A['n']} tweets, and in {100-A['ai_confidence_0.8_or_more']['agree']['pct']:.1f}% even when its confidence was 0.8 or more","Test on new tweets, errors listed, intervals shown"],
 ["Known data","The data set is public and popular, so the model may have seen its labels in training","We cannot rule this out. The real agreement on new data may be lower"],
 ["AI labels without a reference","The nine service problems were not checked by a person","Marked as AI labels wherever they are used"],
], widths=[3,6.6,6.4], size=10)
box("What we would not trust the AI to do here: ________ [要記入: 質問6]")

h1("Who Did What")
table([["Student ID","Name","Part done"]] + [[i, n, "[要記入: 質問8]"] for i, n in (("1121765","門間壯宇 (So Momma)"),("1123565","岩瀨友香 (Tomoka Iwase)"),("1121762","内田愛理 (Airi Uchida)"),("1131663","今村雛乃 (Hinano Imamura)"))], widths=[2.6,5.4,8], size=10)

h1("8. Conclusion")
box("Our conclusion (1-2 sentences): ________ [要記入: 質問1の答えから]")
box("What surprised us about the AI, and our next step: ________ [要記入: 質問7]")
para("Files in the AI folder: work_record.md (requests, in order, and what the AI did), analysis_plan.md, prompts/ (classify_v1, classify_v2, service_detail_v1, subagent_task), raw_outputs/ (every AI answer, with SHA256.txt). The scripts written by the AI are in scripts/.")
para("AI use statement: We used Claude Code (Claude Opus 5.6) for writing and running the scripts, labelling tweets, making the figures and drafting this report in English. [要記入: add any AI tool a member used, or delete this note] All figures were checked against the data file and the script output in outputs/. The analysis and recommendations are our own. [要確認: keep the last sentence only after the team has written the blanks in Sections 1, 4, 6 and 8]")
h1("References")
para("Bhatt, P. C. (2026). IM244C final project instructions [Course handout]. Yuan Ze University.")
para("Figure Eight. (2019). Twitter US airline sentiment (Version 4) [Data set]. Kaggle. https://www.kaggle.com/datasets/crowdflower/twitter-airline-sentiment")

doc.add_page_break()
h1("Appendix A: AI Use Log")
table([["#","Step","Prompt","Result file"],
 ["1","Tuning, 100 tweets, first version","prompts/classify_v1.md","raw_outputs/dev_v1.json"],
 ["2","Tuning, same 100 tweets","prompts/classify_v2.md","raw_outputs/dev_v2.json"],
 ["3","Test, 500 tweets, five agents","prompts/classify_v2.md","raw_outputs/test_1.json to test_5.json"],
 ["4","Nine service problems, 600 tweets, six agents","prompts/service_detail_v1.md","raw_outputs/service_main_1.json to service_main_6.json"],
 ["5","Second reading, 120 of the 600 tweets","prompts/service_detail_v1.md","raw_outputs/service_again.json"],
 ["6","Scripts, figures, draft report","work_record.md","scripts/, outputs/, report/"]], widths=[0.8,5.6,4.6,5], size=10)
para("An earlier version of this project used other data (Amazon reviews). So Momma changed the data on 2026-12-22. Nothing from that version is used here.")
h1("Appendix B: Contribution")
para("See the table 'Who Did What' after Section 7.")
os.makedirs(os.path.dirname(out), exist_ok=True); doc.save(out); print("saved")
