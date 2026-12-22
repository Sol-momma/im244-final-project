"""Step 7: check everything, then build dist/IM244C_FinalReport.zip for the Portal.
Run: python3 scripts/07_make_zip.py
It writes no zip while anything is unfinished. Needs pdftotext and pdfinfo (brew install poppler)."""
import glob, os, re, subprocess, sys, zipfile
from docx import Document

MEMBERS = {"1121765": "門間壯宇", "1123565": "岩瀨友香", "1121762": "内田愛理", "1131663": "今村雛乃"}
DOCX, PDF = "report/IM244C_FinalReport.docx", "report/IM244C_FinalReport.pdf"
RAW = "data/raw/IM244 amazon 16205 reviews.xlsx"
OUT = "dist/IM244C_FinalReport.zip"
MAX_PAGES, MAX_MB = 10, 21
BLANK = re.compile(r"\[要記入|\[要確認|\[未確認|未定（各自が記入）|_{3,}|\bTODO\b|\bTBD\b")
problems = []

def squash(s): return re.sub(r"\s+", "", s)
def blanks(name, text):
    found = BLANK.findall(text)
    if found: problems.append(f"{name}: {len(found)} blanks left ({', '.join(sorted({f.strip('[') for f in found}))})")

if os.path.exists(DOCX):
    d = Document(DOCX)
    cells = [[c.text.strip() for c in r.cells] for t in d.tables for r in t.rows]
    blanks(DOCX, "\n".join([p.text for p in d.paragraphs] + [c for r in cells for c in r]))
    for sid, name in MEMBERS.items():
        if not any(sid in c and name in c for r in cells for c in r): problems.append(f"cover: {name} {sid} is missing")
        part = [r[2] for r in cells if len(r) == 3 and r[0] == sid]
        if len(part) != 1 or not part[0]: problems.append(f"Who Did What: no entry for {sid}")
    for i, r in enumerate(cells):
        if any(c == "" for c in r): problems.append(f"{DOCX}: empty table cell in row '{' | '.join(r)[:60]}'")
else: problems.append(f"{DOCX} not found")

if os.path.exists(PDF):
    if os.path.exists(DOCX) and os.path.getmtime(PDF) < os.path.getmtime(DOCX): problems.append("the PDF is older than the docx: export it again")
    pages = subprocess.run(["pdftotext", "-layout", PDF, "-"], check=True, capture_output=True, text=True).stdout.split("\f")[:-1]
    blanks(PDF, "\n".join(squash(p) for p in pages))
    for sid in MEMBERS:
        if sid not in squash(pages[0]): problems.append(f"PDF page 1: student ID {sid} is missing")
    app = [i for i, p in enumerate(pages) if "AppendixA:" in squash(p)]
    main = app[0] if app else len(pages)
    print(f"PDF: {len(pages)} pages, {main} before the appendix (limit {MAX_PAGES})")
    if main > MAX_PAGES: problems.append(f"main text is {main} pages, limit {MAX_PAGES}")
else: problems.append(f"{PDF} not found: run scripts/06_docx_to_pdf.sh or save as PDF in Word")

files = [PDF, RAW]
share = sorted(glob.glob(os.path.join(os.environ.get("IM244_SHARE", "../share"), "*.xlsx")))
if not os.path.exists("outputs/human_check_summary.json"): print("NOTE: no result of the human check. The report must say it was not done.")
for top in ("data/README.md", "ai_files", "scripts", "outputs"):
    if os.path.isfile(top): files.append(top); continue
    for root, _, names in os.walk(top):
        files += [os.path.join(root, n) for n in names if not n.startswith((".", "~$")) and "__pycache__" not in root]
for need in ("ai_files/prompts.md", "ai_files/chat_log.md", "ai_files/config/AGENTS.md", "ai_files/raw_outputs/main_v3_sample500.json", RAW):
    if not os.path.exists(need): problems.append(f"{need} not found")
for f in files:
    if f.startswith("ai_files/") and f.endswith(".md"): blanks(f, open(f, encoding="utf-8").read())

if problems:
    print("STOPPED. No zip was made. Fix these first:")
    for p in problems: print(" -", p)
    sys.exit(1)

os.makedirs("dist", exist_ok=True)
with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
    for f in share: z.write(f, "IM244C_FinalReport/human_check/" + os.path.basename(f))
    for f in sorted(set(files)): z.write(f, "IM244C_FinalReport/" + (os.path.basename(f) if f == PDF else f))
mb = os.path.getsize(OUT) / 1e6
if mb > MAX_MB:
    os.remove(OUT); sys.exit(f"STOPPED. The zip is {mb:.1f} MB, over the {MAX_MB} MB limit. It was removed.")
print(f"Made {OUT}: {len(set(files)) + len(share)} files, {mb:.1f} MB (limit {MAX_MB} MB). Upload it by hand.")
