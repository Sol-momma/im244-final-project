"""Step 7 (optional): a short sheet where each member judges 5 tweets on which the AI and the annotators disagree.
Run: python3 scripts/07_member_sheet.py          makes ../share/どちらが正しい_20件.xlsx (never overwrites)
     python3 scripts/07_member_sheet.py --score  counts the answers and prints a sentence for the report
The 20 tweets are a random draw. The sheet does not say which choice came from the AI. The sheet has tweet text,
so it stays outside git. The report does not need this step."""
import html, json, os, random, sys
from collections import Counter
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation
from common import *
OUT = os.path.join(os.environ.get("IM244_SHARE", "../share"), "どちらが正しい_20件.xlsx")
KEY = "data/private/member_sheet_key.json"
MEMBERS = ["門間壯宇", "岩瀨友香", "内田愛理", "今村雛乃"]
JA = {"Customer Service Issue": "客への対応が悪い", "Late Flight": "遅延", "Can't Tell": "理由が分からない", "Cancelled Flight": "欠航",
      "Lost Luggage": "荷物の紛失・遅れ", "Bad Flight": "機内の不満（席・食事など）", "Flight Booking Problems": "予約の問題",
      "Flight Attendant Complaints": "職員のふるまい", "longlines": "長い列", "Damaged Luggage": "荷物の破損"}
CHOICES = ["A", "B", "どちらでもよい", "どちらも違う"]
if "--score" in sys.argv:
    key, wb, votes, who = json.load(open(KEY)), load_workbook(OUT), Counter(), {}
    for m in MEMBERS:
        for r in wb[m].iter_rows(min_row=4, values_only=True):
            if r[0] and r[5]:
                assert r[5] in CHOICES, f"{m} {r[0]}: {r[5]}"
                votes[key[r[0]].get(r[5], {"どちらでもよい": "both", "どちらも違う": "neither"}.get(r[5]))] += 1; who[m] = who.get(m, 0) + 1
    n = sum(votes.values())
    if not n: raise SystemExit("No answers yet. The report is complete without them.")
    json.dump({"answered": n, "by_member": who, "votes": dict(votes)}, open("outputs/member_check.json", "w"), ensure_ascii=False, indent=1)
    print(who); print(f"Members of our team looked at {n} of 20 random disagreements without knowing which label came from the AI. They preferred the AI label in {votes['ai']}, the annotators' label in {votes['human']}, accepted both in {votes['both']} and neither in {votes['neither']}.")
    raise SystemExit
if os.path.exists(OUT): raise SystemExit(f"kept (already exists): {OUT}")
d = pd.read_csv("data/private/test_disagreements.csv", keep_default_na=False).sample(20, random_state=20150226)
ja = json.load(open("data/private/member_translations.json")); rng = random.Random(20150226)
wrap, yellow, grey = Alignment(wrap_text=True, vertical="top"), PatternFill("solid", fgColor="FFF2CC"), PatternFill("solid", fgColor="D9D9D9")
wb = Workbook(); wb.remove(wb.active); key = {}
for i, m in enumerate(MEMBERS):
    ws = wb.create_sheet(m)
    ws["A1"] = f"{m}さんの5件：客のいちばんの不満は、AとBのどちらだと思いますか。黄色い列で選んでください。"; ws["A1"].font = Font(bold=True)
    ws["A2"] = "正解はありません。迷ったら英文で決めてください（日本語訳はAIが作り、人は確認していません）。しなくてもレポートは完成します。"
    ws.append(["番号", "ツイート（英語）", "日本語訳（AI作成）", "A", "B", "どちらが正しいと思うか"])
    for c in ws[3]: c.font = Font(bold=True); c.fill = grey; c.alignment = wrap
    for r in d.iloc[i*5:i*5+5].itertuples():
        two = [("ai", r.ai), ("human", r.negativereason)]; rng.shuffle(two); key[r.id] = {"A": two[0][0], "B": two[1][0]}
        ws.append([r.id, None, ja[r.id], JA[two[0][1]], JA[two[1][1]], None]); n = ws.max_row
        ws.cell(n, 2).value = r.clean; ws.cell(n, 2).data_type = "s"; ws.cell(n, 6).fill = yellow; ws.row_dimensions[n].height = 80
        for c in ws[n]: c.alignment = wrap
    v = DataValidation(type="list", formula1='"' + ",".join(CHOICES) + '"', allow_blank=True); ws.add_data_validation(v); v.add("F4:F8")
    for col, w in zip("ABCDEF", (7, 52, 48, 20, 20, 24)): ws.column_dimensions[col].width = w
    ws.freeze_panes = "A4"
os.makedirs(os.path.dirname(OUT), exist_ok=True); wb.save(OUT); json.dump(key, open(KEY, "w")); print("made", OUT)
