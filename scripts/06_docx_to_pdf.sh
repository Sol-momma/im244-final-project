#!/bin/bash
# Step 6: export the report to PDF with Microsoft Word (macOS). Same result as File > Save As > PDF.
set -euo pipefail
cd "$(dirname "$0")/.."
in="$PWD/report/IM244C_FinalReport.docx"; out="$PWD/report/IM244C_FinalReport.pdf"
osascript - "$in" "$out" <<'A'
on run {i, o}
  tell application "Microsoft Word"
    open POSIX file i
    set d to active document
    save as d file name o file format format PDF
    close d saving no
  end tell
end run
A
pdfinfo "$out" | grep Pages
