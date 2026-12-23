"""Step 10: check everything, then build dist/IM244C_FinalReport.zip for the Portal.
Run: python3 scripts/10_make_zip.py           the zip to submit; stops while anything is unfinished
     python3 scripts/10_make_zip.py --draft   a zip with DRAFT in its name; blanks are allowed, nothing else
The zip has the link to the data and the changed copy from step 12 (data/submission/), never the original file. Needs pdftotext and pdfinfo (brew install poppler)."""
import glob, os, re, subprocess, sys, zipfile

MEMBERS = {"1121765": "門間壯宇", "1123565": "岩瀨友香", "1121762": "内田愛理", "1131663": "今村雛乃"}
TEX, PDF = "report/IM244C_FinalReport.tex", "report/IM244C_FinalReport.pdf"
DATA = [f"data/submission/{n}" for n in ("README.md", "Tweets_submission.csv", "tuning_100.csv", "test_500.csv", "service_600.csv", "service_pilot_40.csv")]
DRAFT = "--draft" in sys.argv
TOP = "IM244C_FinalReport" + ("_DRAFT_do_not_submit" if DRAFT else "")
OUT = f"dist/{TOP}.zip"
MAX_PAGES, MAX_MB = 10, 21
BLANK = re.compile(r"\[要記入|\[要確認|\[未確認|未定（各自が記入）|_{3,}|\bTODO\b|\bTBD\b")
problems, unfilled = [], []

def squash(s): return re.sub(r"\s+", "", s)
def blanks(name, text):
    found = BLANK.findall(text)
    if found: unfilled.append(f"{name}: {len(found)} blanks left ({', '.join(sorted({f.strip('[') for f in found}))})")

if os.path.exists(TEX):
    src = open(TEX, encoding="utf-8").read()
    blanks(TEX, src)
    rows = [[c.strip() for c in re.split(r"(?<!\\)&", r)] for r in re.findall(r"^(.*?) *\\\\ \\hline", src, re.M)]
    for sid, name in MEMBERS.items():
        if not any(len(r) == 2 and name in r[0] and r[1] == sid for r in rows): problems.append(f"cover: {name} {sid} is missing")
        part = [r[2] for r in rows if len(r) == 3 and r[0] == sid]
        if len(part) != 1 or not part[0]: problems.append(f"Who Did What: no entry for {sid}")
    for r in rows:
        if "" in r: problems.append(f"{TEX}: empty table cell in row '{' | '.join(r)[:60]}'")
else: problems.append(f"{TEX} not found")

if os.path.exists(PDF):
    if os.path.exists(TEX) and os.path.getmtime(PDF) < os.path.getmtime(TEX): problems.append("the PDF is older than the .tex: run scripts/09_tex_to_pdf.py again")
    pages = subprocess.run(["pdftotext", "-layout", PDF, "-"], check=True, capture_output=True, text=True).stdout.split("\f")[:-1]
    blanks(PDF, "\n".join(squash(p) for p in pages))
    for sid in MEMBERS:
        if sid not in squash(pages[0]): problems.append(f"PDF page 1: student ID {sid} is missing")
    app = [i for i, p in enumerate(pages) if i and "AppendixA:" in squash(p)]  # page 1 has the contents
    main = app[0] if app else len(pages)
    print(f"PDF: {len(pages)} pages, {main} before the appendix (limit {MAX_PAGES})")
    if main > MAX_PAGES: problems.append(f"main text is {main} pages, limit {MAX_PAGES}")
else: problems.append(f"{PDF} not found: run scripts/09_tex_to_pdf.py")

files = [PDF, TEX, "scripts/ZIP_README.md"] + DATA
for top in ("data/README.md", "requirements.txt", "ai_files", "human_check", "scripts", "outputs"):
    if os.path.isfile(top): files.append(top); continue
    for root, _, names in os.walk(top):
        files += [os.path.join(root, n) for n in names if not n.startswith((".", "~$")) and "__pycache__" not in root]
for need in ("ai_files/work_record.md", "ai_files/analysis_plan.md", "ai_files/prompts/classify_v2.md", "ai_files/raw_outputs/test_1.json", "ai_files/rerun_check.txt",
             "ai_files/chat/README.md", "ai_files/chat/main_chat.md", "ai_files/chat/organizer_chat.md", "ai_files/chat/settings_loaded.md", *DATA):
    if not os.path.exists(need): problems.append(f"{need} not found")
agents = glob.glob("ai_files/chat/labelling_agents/*.md")
if len(agents) != 14: problems.append(f"ai_files/chat/labelling_agents: {len(agents)} of 14 chats")
for f in files:
    if f.startswith("ai_files/") and f.endswith(".md") and "/chat/" not in f:  # the chats quote the blank marks
        blanks(f, open(f, encoding="utf-8").read())

for f in DATA[1:]:
    if not os.path.exists(f): continue
    with open(f, encoding="utf-8") as h: head = h.readline().strip().split(",")
    if {"name", "tweet_coord", "tweet_location", "user_timezone"} & set(head): problems.append(f"{f} has account names or places")
if DRAFT and unfilled: print("DRAFT. Do not submit. Still to fill:", *unfilled, sep="\n - ")
else: problems += unfilled

if problems:
    print("STOPPED. No zip was made. Fix these first:")
    for p in problems: print(" -", p)
    sys.exit(1)

os.makedirs("dist", exist_ok=True)
with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
    for f in sorted(set(files)): z.write(f, f"{TOP}/" + (os.path.basename(f) if f == PDF else "README.md" if f == "scripts/ZIP_README.md" else f))
mb = os.path.getsize(OUT) / 1e6
if mb > MAX_MB:
    os.remove(OUT); sys.exit(f"STOPPED. The zip is {mb:.1f} MB, over the {MAX_MB} MB limit. It was removed.")
print(f"Made {OUT}: {len(set(files))} files, {mb:.1f} MB (limit {MAX_MB} MB). " + ("This is a draft: do not submit it." if DRAFT else "Upload it by hand."))
