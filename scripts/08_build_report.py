"""Step 8: build the report (LaTeX) from the JSON files and figures in outputs/.
Run: python3 scripts/08_build_report.py, then scripts/09_tex_to_pdf.py for the PDF
It refuses to overwrite an existing report, because the team edits that file by hand."""
import json, re, os
out = "report/IM244C_FinalReport.tex"
if os.path.exists(out): raise SystemExit(f"{out} already exists and may contain hand-written text. Rename it first if you really want a fresh draft.")
from names import REASON, KIND, AIRLINE

TEX = [r"""% IM244C Final Report. First made by scripts/08_build_report.py. Compile with XeLaTeX or Tectonic.
\documentclass[12pt]{article}
\usepackage[a4paper,margin=2.54cm,footskip=1.1cm]{geometry}
\usepackage{fontspec,xeCJK,graphicx,float,longtable,array,enumitem,titlesec,fancyhdr,caption}
\usepackage[table]{xcolor}\definecolor{linkblue}{HTML}{0B57B7}
\usepackage{xurl}\urlstyle{same}
\usepackage[colorlinks,allcolors=linkblue,bookmarksopen,pdftitle={Which Complaint Should United Airlines Fix First? Evidence from Human and LLM Labels of Tweets}]{hyperref}
% Times New Roman and Songti are on a Mac; the other names are for Overleaf
\IfFontExistsTF{Times New Roman}{\setmainfont{Times New Roman}}{\setmainfont{TeX Gyre Termes}}
\IfFontExistsTF{Songti TC}{\setCJKmainfont{Songti TC}}{\setCJKmainfont{Noto Serif CJK TC}}
\renewcommand{\normalsize}{\fontsize{12bp}{13.8bp}\selectfont}
\newcommand{\sized}[1]{\fontsize{#1bp}{\dimexpr #1bp*12/10\relax}\selectfont}
\setlength{\parindent}{0pt}\setlength{\parskip}{5bp}\setlength{\emergencystretch}{3em}\clubpenalty=10000\widowpenalty=10000
\setlength{\tabcolsep}{5bp}\setlength{\LTpre}{6bp}\setlength{\LTpost}{6bp}\renewcommand{\arraystretch}{1.15}
\setlist[itemize]{leftmargin=1.2em,itemsep=4bp,parsep=0pt,topsep=0pt}
\titleformat{\section}{\fontsize{14bp}{17bp}\selectfont\bfseries}{\thesection.}{0.4em}{}
\titleformat{\subsection}{\normalsize\bfseries}{\thesubsection}{0.5em}{}
\titlespacing*{\section}{0pt}{12bp}{4bp}\titlespacing*{\subsection}{0pt}{8bp}{2bp}
\captionsetup{font={small,it},labelsep=period,skip=4bp}
\setlength{\intextsep}{6bp}
\pagestyle{fancy}\fancyhf{}\renewcommand{\headrulewidth}{0pt}\fancyfoot[C]{\sized{10}IM244C Final Report | Page \thepage}
\newcommand{\blank}[1]{{\setlength{\fboxsep}{1bp}\colorbox{yellow}{#1}}}  % still to be filled in
\newcolumntype{C}[1]{>{\raggedright\arraybackslash}p{\dimexpr 0.99\dimexpr #1cm\relax-2\tabcolsep-\arrayrulewidth\relax}}
\newcommand{\keep}{\par\penalty-100\ifdim\pagegoal<\maxdimen\ifdim\pagetotal<\pagegoal\ifdim\dimexpr\pagegoal-\pagetotal\relax<2.2cm\relax\newpage\fi\fi\fi}  % no heading alone at the end of a page
\newcommand{\tabcap}[1]{\par\penalty-100\ifdim\pagegoal<\maxdimen\ifdim\pagetotal<\pagegoal\ifdim\dimexpr\pagegoal-\pagetotal\relax<4.5cm\relax\newpage\fi\fi\fi{\captionof{table}{#1}}\vspace{-4bp}}  % caption above its table
\begin{document}"""]

PH = re.compile(r"(\[(?:要記入|要確認)[^\]]*\])")
NAMED = re.compile(r"\[\[([^|\]]+)\|([^\]]+)\]\]")  # [[words to click|address]]
URL = re.compile(r"(\[\[[^\]]+\]\]|https?://[^\s,\])]*[^\s,.\])])")
SPECIAL = {"\\": r"\textbackslash{}", "~": r"\textasciitilde{}", "^": r"\textasciicircum{}", **{c: "\\" + c for c in "&%$#{}"},
           "_": r"\_\allowbreak{}", "/": r"/\allowbreak{}"}
def plain(q): return re.sub(r"(^|(?<=[\s(]))'", "`", "".join(SPECIAL.get(c, c) for c in q))  # with opening quotes
def refs(t):
    """Make 'Section 5.3', 'Figure 2', 'Appendix C' and the cited studies clickable."""
    t = re.sub(r"\b(Section|Figure|Appendix) (\d(?:\.\d)?|[A-C])\b", r"\\hyperref[\1:\2]{\1 \2}", t)
    return re.sub(r"\b(Bhatt|Figure Eight|Gilardi|Gunarathne|Jimenez-Cruz|Ma|McHugh|Pangakis)( et al\.)?(, | \()(20\d\d)", r"\\hyperref[ref:\1\4]{\1\2\3\4}", t)
def tex(text, link=True):
    res = []
    for part in PH.split(text):
        if PH.fullmatch(part): res.append(r"\allowbreak{}".join(r"\blank{" + w + "}" for w in part.replace(" ", " \n").replace(" \n", "\\ \n").split("\n"))); continue
        for q in URL.split(part):
            if m := NAMED.fullmatch(q): res.append(r"\href{" + m[2] + "}{" + plain(m[1]) + "}"); continue
            if URL.fullmatch(q): res.append(r"\url{" + q + "}"); continue
            res.append(refs(plain(q)) if link else plain(q))
    return "".join(res)
def para(text, italic=False, size=None, lead=None):
    t = (r"\textbf{" + tex(lead) + "} " if lead else "") + tex(text)
    if italic: t = r"\textit{" + t + "}"
    if size: t = r"{\sized{" + str(size) + "}" + t + r"\par}"
    TEX.append("\n" + t)
def bullet(text):
    if TEX[-1] == r"\end{itemize}": TEX.pop()
    else: TEX.append("\n" + r"\begin{itemize}")
    TEX.extend([r"\item " + tex(text), r"\end{itemize}"])
def h1(t):
    m = re.match(r"\d+\. (.*)", t)
    if m: TEX.append("\n" + r"\keep\section{" + tex(m[1], False) + r"}\label{Section:" + t[0] + "}")
    else: TEX.append("\n" + r"\keep\section*{" + tex(t, False) + r"}\phantomsection\addcontentsline{toc}{section}{" + tex(t, False) + "}" + (r"\label{Appendix:" + t[9] + "}" if t.startswith("Appendix") else ""))
def h2(t): TEX.append("\n" + r"\keep\subsection{" + tex(re.sub(r"^\d\.\d ", "", t), False) + r"}\label{Section:" + t[:3] + "}")
def cap(t): TEX.append("\n" + r"\tabcap{" + tex(t) + "}")
def ref(t):
    who, year = re.match(r"([^,.]+)", t)[1], re.search(r"\((20\d\d)\)", t)[1]
    TEX.append("\n" + r"{\phantomsection\label{ref:" + who + year + r"}\sized{10}\setlength{\parskip}{3bp}\hangindent=1.2cm\hangafter=1 " + tex(t, False) + r"\par}")
def table(rows, widths, size=11):
    line = lambda r: " & ".join(r) + r" \\ \hline"
    TEX.extend(["\n" + r"{\sized{" + str(size) + r"}\begin{longtable}{|" + "|".join(f"C{{{w}}}" for w in widths) + r"|}\hline",
                r"\rowcolor[gray]{0.85}" + line([r"\textbf{" + tex(c) + "}" for c in rows[0]]) + r"\endhead",
                *[line([tex(c) for c in r]) for r in rows[1:]], r"\end{longtable}\addtocounter{table}{-1}}"])
def box(title, *lines):
    TEX.extend(["\n" + r"\begin{center}\fcolorbox{black}{yellow!10}{\begin{minipage}{0.96\linewidth}\sized{11}\setlength{\parskip}{2bp}",
                r"\textbf{" + tex(title) + "}", *["\n" + tex(l) for l in lines], r"\end{minipage}}\end{center}"])

N, A, S = (json.load(open(f"outputs/{f}.json")) for f in ("key_numbers", "ai_vs_human_test", "service_detail"))
D1, D2, SI = (json.load(open(f"outputs/{f}.json")) for f in ("ai_vs_human_dev_v1", "ai_vs_human_dev_v2", "service_sample"))
U, R = N["airlines"]["United"], N["reasons"]; UR = U["reasons"]; CS, LF, CT = "Customer Service Issue", "Late Flight", "Can't Tell"
UK, OK, ALLK = S["groups"]["United"], S["groups"]["Other five"], S["all_six_weighted"]
PW, L, C = S["phone_words_all_service_tweets"], A["labels"], A["confusion_rows_human_cols_ai"]
pc = lambda v: f"{v['pct']}%"
ci = lambda v: f"{v['pct']}% ({v['ci_low']}-{v['ci_high']}%)"
contact = UK["phone_unreachable"]["count"] + UK["no_reply_online"]["count"]; contact_pct = f"{100*contact/300:.1f}%"
stay = lambda r: f"{100*UF[r]['count']/UR[r]['count']:.1f}%"  # United: share of a reason on which all annotators agreed
contact_all = f"{100*contact/300*UR[CS]['count']/UR[CS]['n']:.1f}%"  # phone and reply problems in all negative tweets of United, an estimate
trial = UK["no_reply_online"]["count"] + UK["problem_not_solved"]["count"]; trial_pct = f"{100*trial/300:.1f}%"; trial_all = f"{100*trial/300*UR[CS]['count']/UR[CS]['n']:.1f}%"  # what the first trial is about
jet = N["delta_rows_naming_jetblue"]
UF = N["united_only_full_agreement"]; ph = lambda a: S["by_airline"][a]["phone_unreachable"]; of = lambda v: f"{v['pct']}%, {v['count']} of {v['n']}"
FIGS = []
def fig(name, cap, w):
    FIGS.append(name)
    TEX.append("\n" + r"\begin{figure}[H]\centering\includegraphics[width=" + str(w) + r"in]{../outputs/figures/" + name + r".png}" + "\n"
               + r"\caption{" + tex(re.sub(r"^Figure \d+\. ", "", cap)) + r"}\label{Figure:" + str(len(FIGS)) + r"}\end{figure}")

# Cover
TITLE = "Which Complaint Should United Airlines Fix First? Evidence from Human and LLM Labels of Tweets"
TEX.append(r"\thispagestyle{fancy}\vspace*{2.5cm}\begin{center}{\fontsize{18bp}{23bp}\selectfont\bfseries " + tex(TITLE) + r"\par}\vspace{16bp}")
for t in ("IM244C Business Applications of Generative AI (生成式人工智慧之商業應用)", "Final Project Report | Instructor: Priyanka Chand Bhatt", "Yuan Ze University | Team report | December 2026"):
    TEX.append(tex(t) + r"\par")
TEX.append(r"\end{center}\vspace{10bp}")
NAME = {"1121765": "門間壯宇 (So Momma)", "1123565": "岩瀨友香 (Tomoka Iwase)", "1121762": "内田愛理 (Airi Uchida)", "1131663": "今村雛乃 (Hinano Imamura)"}
table([["Name", "Student ID"]] + [[n, i] for i, n in NAME.items()], widths=[7, 4], size=12)
# Contents with links, on the cover so that it takes no extra page
TEX.append(r"\vspace{14bp}\begin{center}\begin{minipage}{12cm}{\bfseries Contents}\par\setcounter{tocdepth}{1}\setlength{\parskip}{0pt}\makeatletter\renewcommand*{\l@section}{\vspace{3bp}\@dottedtocline{1}{0pt}{1.5em}}\@starttoc{toc}\makeatother\end{minipage}\end{center}")
TEX.append(r"\newpage")

h1("Executive Summary")
para(f"The data set has {U['negative']['count']:,} negative tweets to United from about one week of February 2015. An airline cannot fix every complaint at once.", lead="Problem.")
para("Which complaint should United fix first, and what exactly goes wrong there?", lead="Question.")
para(f"We used {N['tweets']:,} [[public tweets|https://www.kaggle.com/datasets/crowdflower/twitter-airline-sentiment]] to six US airlines whose complaint reasons were labelled by paid people. We ranked the complaints with these human labels. A large language model (LLM) then looked inside the largest group, where no human labels exist. We tested it on {A['n']} new tweets with the ten main reasons; its labels inside customer service could not be tested in this way.", lead="Method.")
para(f"Customer service is the most common reason at United ({pc(UR[CS])}), ahead of late flights ({pc(UR[LF])}). The lead almost disappears where all annotators agreed ({pc(UF[CS])} against {pc(UF[LF])}). Inside customer service at United, the largest clear problem is only {pc(UK['problem_not_solved'])}, and {pc(UK['unclear'])} of the tweets do not say what went wrong (LLM labels). At US Airways, Southwest and American, about half of the service complaints are about the phone; at United it is {pc(ph('United'))}.", lead="Findings.")
para(f"The LLM chose the same reason as the annotators in {pc(A['agree'])} of the test tweets (kappa {A['kappa']:.2f}) and chose 'customer service' too often. We therefore rank complaints with the human labels.", lead="Verification.")
para(f"Start with customer service, as a small trial: one person handles each case until it is solved, with a time limit for the first reply. This choice rests on our judgement that United can change its own service sooner than it can change delays; the data does not prove it. The trial covers problems in only about {trial_all} of United's negative tweets (an estimate), so it should be measured before it is expanded.", lead="Recommendation.")
para("customer complaints; airlines; Twitter; large language models; annotation", lead="Keywords.")

h1("1. Business Problem")
h2("1.1 The decision")
para("United is our main case because it has the most tweets in the data. Its managers must decide which complaint gets a limited budget first. If they choose badly, unhappy customers may leave, and people may contact the airline again about the same problem. We did not check these two effects with data.")
h2("1.2 Earlier studies and the gap")
para("Some studies of this data set classify whether a tweet is positive or negative (for example Jimenez-Cruz et al., 2024). Ma et al. (2019) studied tweets about United's overbooking crisis of 2017 and suggest that the way United handled it may have upset people more than the overbooking itself. Two studies of airline replies on Twitter come closer to our decision. From September 2014 to May 2015, United answered 40.10% of the complaints, after 101.81 minutes on average, which is fifth of seven airlines on both measures (Gunarathne et al., 2018). A survey asked people who had talked with one US airline (not named) on Twitter. They were more likely to feel better when the problem was solved (odds ratio 3.98; above 1 means more likely) and less likely when they were handed to another department (0.63). The average reply time in the conversation had no significant effect. Service complaints were harder to repair than complaints about delays or bags (Gunarathne et al., 2017).")
para("In one study an LLM labelled tweets and news more accurately than crowd workers (Gilardi et al., 2023), but the quality of LLMs changes from task to task, so each use must be validated against human labels (Pangakis et al., 2023).")
h2("1.3 Questions and contribution")
para("None of the studies above asks which complaint one airline should fix first. This report does. It ranks the complaints with human labels, tests how certain the first place is, looks inside the largest group with an LLM, and measures where that LLM is wrong.")
para("RQ1. Which reason for complaint is the most common at United, and is its lead certain?")
para("RQ2. What exactly goes wrong inside the largest group?")
para("RQ3. How far can an LLM be trusted to label these complaints?")
para("In the four levels of analytics from Week 1 of this course, RQ1 is descriptive and RQ2 is diagnostic. Our recommendation is prescriptive, but we have no predictive step: the data cannot show what a change would achieve. That is why we recommend a trial.")

h1("2. Data")
h2("2.1 Source")
days = [d for d in N["days"] if N["days"][d]["tweets"] > 100]
para(f"We used [[Twitter US Airline Sentiment|https://www.kaggle.com/datasets/crowdflower/twitter-airline-sentiment]] (Figure Eight, 2019; licence CC BY-NC-SA 4.0), a public data set on Kaggle. We downloaded [[a copy from Hugging Face|https://huggingface.co/datasets/osanseviero/twitter-airline-sentiment]]. It has {N['raw_rows']:,} tweets to six airlines from {N['first_time'][:10]} to {N['last_time'][:10]}. Paid annotators marked each tweet as positive, neutral or negative and gave each negative tweet one of ten reasons. We used the columns tweet_id, airline_sentiment, negativereason, their two confidence values, airline, text and tweet_created. Our zip has all rows in data/submission/Tweets_submission.csv, without names and places.")
h2("2.2 Cleaning")
cap("Cleaning log.")
table([["Problem found","How many","Decision and reason"],
 ["Repeated tweet_id", f"{N['repeated_tweet_ids']} rows, all American", f"Kept the row with the highest annotator confidence, because the text is the same. {N['tweets']:,} tweets are left, {N['negative']:,} of them negative ({pc(N['sentiment']['negative'])})."],
 ["Wrong airline name", f"{jet['count']:,} of {jet['n']:,} 'Delta' tweets", "The text names JetBlue. We kept the rows and call the group 'JetBlue (marked Delta)'."],
 ["Damaged text", f"{pc(N['label_words_in_text']['negative_tweets'])} of negative tweets", "'late' and 'cancel' had been replaced by the label names, even inside words ('reLate Flightd'). We changed them back before the LLM test, so that the text does not give away the answer."],
 ["Unsure labels", f"{pc(N['reason_confidence']['below_0.5'])} of negative tweets", "Confidence of the reason is below 0.5. We kept them and repeated the ranking with only the tweets on which all annotators agreed."],
], widths=[3.2,4,8.8], size=10)
h2("2.3 What the data cannot tell us")
para("The tweets cover one week of 2015 and only people who tweeted. Twitter users are not all passengers, and complaints today may differ. We do not know how the tweets were collected. Weather or other events of that week may have changed the mix. There are no costs, sales or passenger numbers, so we cannot calculate a real return on investment (Section 6.3 uses assumed numbers).")

h1("3. GenAI Workflow")
para("We used Claude Code (Claude Opus 5.6) because it can run scripts and start separate agents. Every number from our data comes from a script, following the Week 4 rule 'compute first, then describe'.")
cap("Workflow from data to answer.")
table([["Step","What the AI did","How it was checked"],
 ["1. Prepare","Wrote and ran Python scripts that clean and count","Run again from the files in our zip: same results (rerun_check.txt)"],
 ["2. Tune",f"Two agents, one for each prompt version, labelled the same {D1['n']} random negative tweets","Compared with the human labels"],
 ["3. Test",f"Five new agents labelled {A['n']} other tweets once with v2","Section 5"],
 ["4. Look closer","Six new agents sorted 600 service complaints into nine problems","Second reading and word search (Section 5.3)"],
 ["5. Write","Drafted the figures, tables and English text","Numbers compared with the script output"],
], widths=[2.4,7.6,6], size=10)
cx = lambda d: d["confusion_rows_human_cols_ai"]["Cancelled Flight"][CS]
para(f"In tuning and test, the agents opened only the instructions and a file with IDs and tweet texts, not the human labels; their logs show this. Prompt v1 gave each reason a short definition. It agreed with the annotators in {D1['agree']['count']} of 100 tweets and called {cx(D1)} of {D1['labels']['Cancelled Flight']['human']} cancelled flights 'customer service'. In v2 we repaired the damaged words, rewrote some definitions and added four rules. Agreement rose to {D2['agree']['count']} of 100, and {cx(D2)} of the {D1['labels']['Cancelled Flight']['human']} were still wrong in this way. We made these changes at once and used only 100 tweets, so we cannot say which one helped, or rule out chance (95% intervals {D1['agree']['ci_low']}-{D1['agree']['ci_high']}% and {D2['agree']['ci_low']}-{D2['agree']['ci_high']}%). The rules of v2 are:", lead="How we improved the prompt.")
rules = open("ai_files/prompts/classify_v2.md").read().split("Rules, in this order:\n")[1].split("\n\n")[0]
para(rules.replace("\n", " "), italic=True, size=10)

h1("4. Analysis and Findings")
h2("4.1 Customer service comes first at United, but its lead is not certain (RQ1)")
para(f"At United, {ci(UR[CS])} of the negative tweets are about customer service and {ci(UR[LF])} about late flights. Lost or late bags are {pc(UR['Lost Luggage'])}, against {pc(R['Lost Luggage'])} for all six airlines. In {pc(UR[CT])} the annotators could not tell the reason. Customer service is also first on each of the {len(days)} days with more than 100 tweets, so the order does not come from one bad day (Appendix C).")
fig("fig5_lead", "The lead of customer service at United almost disappears where all annotators agreed. Human labels, 95% intervals; number of tweets in brackets.", 4.1)
fig("fig1_reasons", "Customer service leads at United and at all six airlines. Human labels, 95% intervals.", 4.0)
para(f"The lead depends on which labels we trust (Figure 1). In the {UF[CS]['n']} United tweets on which all annotators agreed, customer service has {UF[CS]['count']} ({pc(UF[CS])}) and late flights {UF[LF]['count']} ({pc(UF[LF])}), which is almost level. This group is not typical: annotators agreed on {stay(LF)} of the late-flight tweets but only {stay(CS)} of the service tweets, so late flights are more likely to remain in it. For United this means that size alone does not decide what to fix first.")
para(f"Customer service is first at five of the six airlines; at JetBlue (marked Delta) late flights are first with {pc(N['airlines']['Delta']['reasons'][LF])} (Figure 5 in Appendix C). It is thus not only a problem of United.")
h2("4.2 United has no single service problem, unlike three other airlines (RQ2)")
para(f"'Customer service' is too wide to act on. The LLM therefore read {SI['sample']['United']} of United's {SI['population']['United']} service complaints and {SI['sample']['Other five']} of the {SI['population']['Other five']:,} at the other airlines (the same text counts once), and chose one of nine problems for each. It knew that people had labelled all of them as customer service. Claude wrote the nine problems after reading {SI['pilot']} other complaints, which are not counted.")
fig("fig3_service_detail", "Phone problems are the largest group at the other five airlines together, but not at United. LLM labels, 95% intervals; no human labels exist at this level.", 4.0)
bullet(f"United: reached but not solved {pc(UK['problem_not_solved'])}; refunds, fees or rules {pc(UK['money_or_rules'])}; no answer by phone {pc(UK['phone_unreachable'])}; no written reply {pc(UK['no_reply_online'])}. In {pc(UK['unclear'])} the tweet does not say what went wrong. One change will therefore not solve most service complaints.")
bullet(f"Other airlines: not getting through by phone is {ci(OK['phone_unreachable'])}. It comes mainly from US Airways, Southwest and American (Figure 4). A word search without AI on all service complaints gives the same picture. JetBlue and Virgin America are close to United, but their samples are very small.")
fig("fig6_phone", "Phone problems are common at three airlines, but not at United. In brackets: complaints read by the LLM; complaints in the word search. 95% intervals.", 4.0)

h1("5. Verification")
h2("5.1 How well the LLM agrees with people (RQ3)")
para(f"The reference is the label of the paid annotators, not of our team, and it is not the truth either. We fixed the prompt, the sample and the measures before the test, saved the answers, and changed nothing afterwards. Scripts and Claude Code ran these checks, not people.")
sub = lambda t, v: [t, f"{v['agree']['count']} of {v['agree']['n']}", ci(v["agree"]), f"{v['kappa']:.2f}"]
cap("Agreement between the LLM and the annotators. Kappa corrects for chance (1 = perfect, 0 = chance).")
table([["Test tweets","Same label","Agreement (95% interval)","Kappa"], sub("All", A),
 sub("All annotators agreed", A["human_full_agreement"]), sub("Annotators did not all agree", A["human_partial_agreement"]), sub("United only", A["united"]),
 sub("LLM confidence 0.8 or more", A["ai_confidence_0.8_or_more"]), sub("LLM confidence below 0.8", A["ai_confidence_below_0.8"])], widths=[6,3,4.6,2.4], size=10)
same2 = A["human_order"][:2] == A["ai_order"][:2]; assert same2
para(f"The LLM matched the annotators in {pc(A['agree'])} of the tweets. A rule that always answers 'customer service' would reach {pc(L[CS]['human_share'])}. A kappa of {A['kappa']:.2f} is 'moderate' on Cohen's scale but 'weak' on the stricter scale of McHugh (2012), so the LLM cannot replace people here. The LLM agrees more often where people also agree with each other. With LLM labels the first two reasons stay the same, but customer service grows from {pc(L[CS]['human_share'])} to {pc(L[CS]['ai_share'])} and late flights from {pc(L[LF]['human_share'])} to {pc(L[LF]['ai_share'])}. The LLM thus makes the first group look larger than it is. Its most common mistake is to choose 'customer service' (Figure 7 in Appendix C, with precision and recall for each reason).")
CONF = ("fig4_confusion", f"The LLM's most common mistake is to choose 'customer service'. Annotators' label (rows) and LLM label (columns), {A['n']} test tweets.", 4.5)
if os.path.exists("outputs/member_check.json"):
    H = json.load(open("outputs/member_check.json")); V = H["votes"]
    para(f"The {len(H['by_member'])} members of our team judged {H['answered']} random tweets on which the LLM and the annotators disagreed, with the help of AI tools (Section 8.3). The sheet did not say which label came from the LLM. The answers preferred the LLM's label in {V.get('ai', 0)}, the annotators' in {V.get('human', 0)}, accepted both in {V.get('both', 0)} and neither in {V.get('neither', 0)}. So {V.get('both', 0)+V.get('neither', 0)} of the tweets do not fit exactly one label. This is not an independent human check: AI tools may prefer the same labels as our LLM, and the sample is small.", lead="Second look with AI.")
else: para("[要記入: result of the 20 tweets judged by our team]", lead="Second look with AI.")
h2("5.2 Mistakes of the AI, and what we did")
para(f"v2 agreed in {D2['agree']['count']}% of the tuning tweets but in {A['agree']['pct']:.0f}% of the new ones. A prompt can look better on the tweets it was tuned on, although this difference could also be chance.")
cap("Mistakes that we found. Tweets are described in our own words.")
table([["What the AI did","Human label or fact","What we did"],
 ["Called a long wait on the phone about a cancelled flight 'customer service' (tuning)","Cancelled flight","Fixed: with v2 the label matched"],
 [f"Called {C[CT][CS]} of {L[CT]['human']} 'can't tell' tweets 'customer service' (test). Our rule 4 may have caused this","Can't tell","Not fixed, because the test was already done. We rank with human labels"],
 [f"Called {C['Flight Booking Problems'][CS]} of {L['Flight Booking Problems']['human']} booking problems 'customer service' (test)","Booking problem","Not fixed; same reason"],
 ["Told So Momma that the data covers 'about one month'","About one week (16-24 February)","Corrected from the dates in the file"],
 ["Wrote that service and late flights are 'about the same size' at United",f"{pc(UR[CS])} against {pc(UR[LF])}; almost level only with full agreement","Corrected after an AI reviewer compared the sentence with the numbers"],
], widths=[7,4.2,4.8], size=10)
h2("5.3 The nine service problems have a weaker check")
rt, pwc = S["read_twice"], S["phone_word_check"]
para(f"A second agent read {rt['n']} of the 600 complaints again and gave the same label in {pc(rt['same'])}. This shows that the LLM is consistent, not that it is right. Of the {pwc['labelled_phone']} tweets labelled as phone problems, {pwc['both']} contain a phone word such as 'hold' or 'call'; the other {pwc['labelled_phone_without_word']} do not, so some of these labels may be wrong.")

h1("6. Recommendations")
para("We recommend two actions. The first is only a trial, because our data cannot show its effect.")
h2("6.1 Two actions")
cap("Two actions, in order of priority. Costs and benefits are assumptions, because the data has no costs.")
table([["Action","Linked finding","Cost","Expected benefit","KPI and target"],
 ["1. Customer service: in one part of the messages to United, set a time limit for the reply and let one person handle each case until it is solved",f"{pc(UR[CS])} of complaints. No written reply {pc(UK['no_reply_online'])} and not solved {pc(UK['problem_not_solved'])} of service complaints (LLM labels)","Staff and training","Fewer service complaints and fewer repeated contacts","Main: share of cases solved at the first contact. Also: time to the first reply. Measure today first. Provisional target, our assumption: one tenth better in 3 months (for example from 50% to 55% solved)"],
 ["2. Late flights: tell passengers early and offer another flight",f"Second most common: {pc(UR[LF])}","A notice system and staff","Fewer complaints about late flights","Time from knowing about a delay to telling passengers; share of late-flight complaints. No target yet"]], widths=[3.7,3.1,1.9,2.6,4.7], size=10)
h2("6.2 Implications for managers")
para("United decides itself how it answers customers, while delays also depend on weather and crowded airports. This is a judgement, not a result of our data. Earlier research shows a need: United left about 60% of the complaints on Twitter without an answer. It also gives a warning: at another study's airline, service complaints were harder to repair (Section 1.2). This is one more reason for a trial.", lead="Why customer service first.")
para("In the survey of Section 1.2, a solved problem had the strongest positive link with feeling better, and a handoff had a negative one. This supports giving each case to one person, and it is why the share of solved cases is our main KPI. Reply time inside a conversation had no significant effect; the time limit is there so that people get an answer at all.", lead="What to watch.")
h2("6.3 What to expect, and an example of the ROI")
para(f"The two problems in the trial are {trial_pct} of United's service complaints, but only about {trial_all} of all its negative tweets (an estimate). Phone and written-reply problems together are only about {contact_all} (an estimate), so late flights stay the second priority. If the main KPI improves, United can add phone support; if not, it should not expand the trial.")
# Assumed numbers for the example. None of them comes from the data
cases, contact_cost, trial_cost, before, after, low = 10000, 5, 2000, 50, 55, 52
gain = lambda x: cases*(x-before)//100*contact_cost
roi = lambda x: round(100*(gain(x)-trial_cost)/trial_cost)
even = 100*trial_cost/(cases*contact_cost)
para(f"All numbers here are assumed; none comes from our data. A trial handles {cases:,} cases, every unsolved case leads to one more contact, a contact costs ${contact_cost}, and the trial costs ${trial_cost:,} more than today's service. If the solved share rises from {before}% to {after}%, {cases*(after-before)//100} contacts and ${gain(after):,} are saved. ROI = (${gain(after):,} - ${trial_cost:,}) / ${trial_cost:,} = {roi(after)}%. If it rises only to {low}%, the ROI is {roi(low)}%. The trial pays for itself if the share rises by at least {even:g} points. United should put its own numbers into this formula.", lead="Example.")

h1("7. Risks and Responsible AI")
h2("7.1 Risks and controls")
cap("Risks in this project and how we controlled them.")
table([["Risk","In this project","Control"],
 ["Privacy","Tweets can be found by their ID and may name people","The agents did not get account names of private users. In the data in our zip we hid the names and contact details that we found, after the AI had read the tweets; some may remain. We quote no tweets"],
 ["Bias","People who tweet are not all passengers. The LLM overuses 'customer service'","We do not call the shares 'all customers'. The ranking uses human labels"],
 ["Wrong answers",f"The LLM differed from the annotators in {A['n']-A['agree']['count']} of {A['n']} tweets, and in {100-A['ai_confidence_0.8_or_more']['agree']['pct']:.1f}% even when its confidence was 0.8 or more","Test on new tweets, mistakes listed, intervals shown. The LLM's own confidence is not used as proof"],
 ["Known data","The data set is popular, so the model may have seen its labels in training","We cannot rule this out. Agreement on new data may be lower"],
], widths=[2.4,6,7.6], size=10)
para("We would not let the AI make the final decision on a refund or deal with an angry customer. A person should decide when a mistake can cost money or trust. This is a judgement.")

h2("7.2 Limitations and future research")
para("We studied one week and one platform, and the ranking is a count, not a measure of harm or cost. Customer service may look larger than it is, because people who cannot get through by phone may be more likely to write on Twitter; we did not test this guess. The nine service problems have no human labels. Future work could use newer data from several platforms, let two people label the service problems, and add cost and customer loyalty to the ranking.")

# Who did what: at most two lines for each member here (about 90 letters). Longer details go to DETAILS and are printed in Appendix B
PART = {"1121765": "Prepared this report for the team with Claude, decided to change the data, approved the conclusion, coordinated the team, and judged 5 tweets with AI", "1123565": "Judged 5 tweets where the LLM and the annotators disagreed, with Gemini; read Section 5", "1121762": "Judged 5 tweets where the LLM and the annotators disagreed, with ChatGPT; read Section 2", "1131663": "Judged 5 tweets where the LLM and the annotators disagreed, with ChatGPT; read Sections 6 and 7"}
DETAILS = {"1121765": "Prepared this report for the team. Decided to change the data. Asked to check whether the data is reliable and can be submitted. Read and approved the conclusion and the recommendations. Gave the points for the reflection. Contacted the team, arranged the GitHub repository, and coordinated the analysis and the writing, which were done with Claude."}
TEX.append(r"\par\ifdim\pagegoal<\maxdimen\ifdim\dimexpr\pagegoal-\pagetotal\relax<4.5cm\relax\newpage\fi\fi")  # keep the heading with its table
h1("Who Did What")
table([["Student ID","Name","Part done"]] + [[i, n, PART[i]] for i, n in NAME.items()], widths=[2.2,4.8,9], size=10)

h1("8. Conclusion")
h2("8.1 Answer")
para(f"United should start with customer service. It is somewhat larger than late flights ({pc(UR[CS])} against {pc(UR[LF])}), but almost level where all annotators agreed, so the choice also rests on our judgement that United can improve its own service sooner. The next steps are to measure today's values, run the trial in one part of the messages, and expand it only if it works. Late flights come next.")
h2("8.2 The course and this project: our reflections")
para(lead="So Momma.", text=f"This course began with one habit: ask, get, verify, decide. Week 1 taught us to start from a business question and then choose the tool, so this report starts from United's decision. Week 2 was about understanding and cleaning data before asking an AI about it; here we found {N['repeated_tweet_ids']} repeated rows and a wrong airline name. Week 3 opened the language model itself and showed that it chooses words that are likely, not words that are true. Week 4 was about automatic reports and warned that fluent is not the same as correct, so we compared our text with the numbers. In one exercise I labelled ten reviews myself, and both AI tools disagreed with me on two of them. In the mid-term we had to make an AI fail on purpose, explain why, and correct it.")
para("In this project the AI failed without any help from us, and I was surprised how confident it sounded. It told me that the data covered about one month, but it was about one week. It wrote that customer service and late flights were about the same size at United, although over all tweets they are not. It also put too many tweets into 'customer service'. The dates in the file, the numbers and the human labels showed these mistakes. AI is fast and useful, but it does make mistakes, so I should not trust everything it says. I need to be careful and check it. Next time, I want to decide how to check before I start using AI.")
para(lead="Tomoka Iwase.", text=f"The AI agreed with the human labels in only {pc(A['agree'])} of the test tweets, which is too low to trust it without checking. Its text sounds natural even when it is wrong, so easy to read and correct are two different things. A better prompt raised the agreement from {D1['agree']['count']} to {D2['agree']['count']} of 100 tweets, but on new tweets it was {pc(A['agree'])} again. I learned not to trust an improvement on a few examples too much. When I judged five tweets with Gemini, one could be about the seat or about service, and two fit neither label, so it is natural that AI and people differ.")
para(lead="Airi Uchida.", text=f"The data itself had mistakes: almost all tweets marked Delta were really about JetBlue. We should doubt the data before we analyse it. The human labels have limits too. All annotators agreed on only {A['human_full_agreement']['agree']['n']} of the {A['n']} test tweets, so it is hard to say what the right answer is. Public tweets can also contain names and contact details, so we should decide what to hide before we give data to an AI. One tweet that I judged with ChatGPT looked like a late flight at first, but it was about a change of time without notice. It is hard to choose one answer for a short text.")
para(lead="Hinano Imamura.", text="AI can sort many tweets quickly, so people should use the time they save for checking. It chose 'customer service' too often, so we need to look at the direction of its mistakes and not only at their number. The numbers alone could not decide between customer service and late flights; a person has to choose and give a reason. Even if AI writes the text, we are the ones who submit it, so we should not include a number that we cannot explain. One tweet that I judged with ChatGPT was about a long wait and also about rude staff, and I could not choose one label. This showed me why people need to read the tweets themselves.")
h2("8.3 AI use statement")
para(f"So Momma used Claude, Tomoka Iwase used Gemini, and Airi Uchida and Hinano Imamura used ChatGPT. The three members used these tools to check English and to judge tweets, and So Momma's five tweets were also judged with AI (Section 5.1). For the work in this report we used Claude Code (Claude Opus 5.6): it wrote and ran the scripts, labelled tweets, made the figures, and drafted the analysis, the recommendations and this text in English. So Momma's requests went through another AI agent for most of the work, which also arranged reviews by AI agents (chat/organizer_chat.md). AI proposed the recommendations, the conclusion and the limits of the AI, and So Momma read and approved them. AI also added parts that were not in the approved text (list in Appendix A). So Momma gave the points of So Momma's reflection, and AI wrote it out. AI drafted the reflections of the other three members, and each member added one point. AI also helped to write up the members' answers. All figures from our data were checked by scripts against the data file. The files are listed in Appendix A. The team is responsible for what we submit.")
h1("References")
ref("Bhatt, P. C. (2026). IM244C Business applications of generative AI [Lecture slides, Weeks 1-4, and final project instructions]. Yuan Ze University.")
ref("Figure Eight. (2019). Twitter US airline sentiment (Version 4) [Data set]. Kaggle. https://www.kaggle.com/datasets/crowdflower/twitter-airline-sentiment (copy used: https://huggingface.co/datasets/osanseviero/twitter-airline-sentiment)")
ref("Gilardi, F., Alizadeh, M., & Kubli, M. (2023). ChatGPT outperforms crowd workers for text-annotation tasks. Proceedings of the National Academy of Sciences, 120(30), e2305016120. https://doi.org/10.1073/pnas.2305016120")
ref("Gunarathne, P., Rui, H., & Seidmann, A. (2017). Whose and what social media complaints have happier resolutions? Evidence from Twitter. Journal of Management Information Systems, 34(2), 314-340. https://doi.org/10.1080/07421222.2017.1334465")
ref("Gunarathne, P., Rui, H., & Seidmann, A. (2018). When social media delivers customer service: Differential customer treatment in the airline industry. MIS Quarterly, 42(2), 489-520. https://doi.org/10.25300/MISQ/2018/14290")
ref("Jimenez-Cruz, R., Ruiz-Soto, G., & Gonzalez-Mendoza, M. (2024). US airlines Twitter opinion analysis: Classifying positive or negative comments. Research in Computing Science, 153(12), 119-127.")
ref("Ma, J., Tse, Y. K., Wang, X., & Zhang, M. (2019). Examining customer perception and behaviour through social media research - An empirical study of the United Airlines overbooking crisis. Transportation Research Part E: Logistics and Transportation Review, 127, 192-205. https://doi.org/10.1016/j.tre.2019.05.004")
ref("McHugh, M. L. (2012). Interrater reliability: The kappa statistic. Biochemia Medica, 22(3), 276-282. https://doi.org/10.11613/BM.2012.031")
ref("Pangakis, N., Wolken, S., & Fasching, N. (2023). Automated annotation with generative AI requires validation. arXiv. https://arxiv.org/abs/2306.00176")

TEX.append(r"\newpage")
h1("Appendix A: AI Use Log")
table([["#","Step","Prompt","Result file"],
 ["1","Tuning, 100 tweets, first version","prompts/classify_v1.md","raw_outputs/dev_v1.json"],
 ["2","Tuning, same 100 tweets","prompts/classify_v2.md","raw_outputs/dev_v2.json"],
 ["3","Test, 500 tweets, five agents","prompts/classify_v2.md","raw_outputs/test_1.json to test_5.json"],
 ["4","Nine service problems, 600 tweets, six agents","prompts/service_detail_v1.md","raw_outputs/service_main_1.json to service_main_6.json"],
 ["5","Second reading, 120 of the 600 tweets","prompts/service_detail_v1.md","raw_outputs/service_again.json"],
 ["6","Scripts, figures, draft report, search for earlier studies","chat/main_chat.md","scripts/, outputs/, report/"],
 ["7","Chats of steps 1-5","prompts/subagent_task.md","chat/labelling_agents/ (14 files)"],
 ["8","Topic, choice of data, main recommendation; reviews by AI agents","chat/organizer_chat.md","Sections 4, 6 and 8"],
 ["-","Second look at 20 tweets, four members with AI tools","-","human_check/answers.json"],
 ["9","Settings that were loaded","chat/settings_loaded.md","-"]], widths=[0.8,4.6,5,5.6], size=10)
para(f"Parts that AI added without an approval of each point: the reason, cost, benefit and KPI of the second recommendation, the estimate of {trial_all}, and that the phone comes later. In the last revision AI also added the earlier studies, the main KPI, the ROI formula with its assumed numbers, the limitations and the rule for not expanding the trial.")
para("An earlier version of this project used other data (Amazon reviews). So Momma changed the data on 2026-12-22. Nothing from that version is used here.")
para("Files in the AI folder: chat/ (the Claude Code chat; the chat of So Momma and the organizer agent, with the reports of the AI reviewers; the 14 labelling agents; the settings they loaded; private parts are hidden and marked), work_record.md (a short summary), rerun_check.txt, analysis_plan.md, prompts/ (classify_v1, classify_v2, service_detail_v1, subagent_task), raw_outputs/ (every AI answer, with SHA256.txt). The scripts written by the AI are in scripts/. The tweets with their AI labels are in data/submission/.")
h1("Appendix B: Contribution")
para("See the table 'Who Did What' after Section 7. More details:")
table([["Name","Details"]] + [[NAME[i], t] for i, t in DETAILS.items()], widths=[5.4,10.6], size=10)
TEX.append(r"\newpage")
h1("Appendix C: Further Results")
fig("fig2_airlines", "Customer service is first at five of the six airlines. Share of negative tweets (%), human labels.", 5.1)
rowsd = [["Day (Feb. 2015)"] + [str(int(d[-2:])) for d in days]]
for lab, k in (("All negative", None), ("Customer service", CS), ("Late flight", LF), ("Cancelled flight", "Cancelled Flight")):
    rowsd.append([lab] + [f"{(N['days'][d]['negative'] if k is None else N['days'][d]['reasons'].get(k, 0)):,}" for d in days])
rowsd.append(["United, negative"] + [f"{N['days_united'][d]['negative']:,}" for d in days]); rowsd.append(["United, service"] + [f"{N['days_united'][d]['reasons'][CS]:,}" for d in days]); rowsd.append(["United, late flight"] + [f"{N['days_united'][d]['reasons'][LF]:,}" for d in days])
assert all(max(N[g][d]["reasons"], key=N[g][d]["reasons"].get) == CS for g in ("days", "days_united") for d in days)
fig("fig7_days", "Customer service is first on each day shown. Negative tweets at all six airlines, human labels.", 4.7)
cap("Negative tweets per day, human labels. Days with more than 100 tweets. The last day ends at about noon. The number about doubles on 22 and 23 February; the data does not say why.")
table(rowsd, widths=[4]+[1.5]*len(days), size=10)
fig(*CONF)
cap("The LLM's labels against the annotators' in the test. Precision: how often the LLM's label matches. Recall: how many of the annotators' labels the LLM found. The last rows have few tweets.")
table([["Reason","Annotators","LLM","Precision","Recall"]] + [[REASON[l], str(L[l]["human"]), str(L[l]["ai"]), pc(L[l]["precision"]), pc(L[l]["recall"])] for l in A["human_order"]], widths=[5,2.6,2.6,2.9,2.9], size=10)
os.makedirs(os.path.dirname(out), exist_ok=True); open(out, "w", encoding="utf-8").write("\n".join(TEX + [r"\end{document}", ""])); print("saved")
