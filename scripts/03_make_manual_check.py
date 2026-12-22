"""Step 3: make the sheets for the human check of 100 reviews. No AI answer is shown in them.
Run: python3 scripts/03_make_manual_check.py
Writes outputs/manual_check_100.xlsx (all 100) and outputs/manual_check_part1.xlsx ... part4.xlsx (25 each).
Use either the single file or the four parts. Existing files are never overwritten."""
import json, os
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation

MEANING_JA = {
    "value_for_money": ("値段に見合わない", "高い、量が少ない、小さいなど、値段と中身の釣り合いがいちばんの不満"),
    "item_quality_or_selection": ("中身の質・選び方", "安っぽい、役に立たない、好みや相手（人・ペット）に合わない、つまらないなど、中身そのものがいちばんの不満"),
    "damaged_or_dead": ("壊れていた・枯れていた", "届いた時点で壊れていた、つぶれていた、漏れていた、枯れていた、期限切れだった"),
    "missing_or_late": ("届かない・足りない・遅い", "箱や中身が届かない、足りない、飛ばされた、とても遅れた"),
    "billing_or_cancellation": ("請求・解約", "思わぬ請求、解約後の請求、自動更新、解約しにくい、返金や返品を断られた、長い契約を強いられた"),
    "misleading_description": ("説明と違う", "サイズや中身が商品ページの説明や約束と違った"),
    "repeated_items": ("同じ物がまた届いた", "前と同じ物、またはよく似た物がまた入っていた"),
    "health_or_safety": ("健康・安全", "アレルギー、肌荒れ、体調不良、危険な物、体に悪い物"),
    "customer_service": ("問い合わせ対応", "販売者やサポートの対応が悪い、返事がないことがいちばんの不満"),
    "other_or_unclear": ("その他・はっきりしない", "不満の理由が書かれていない、または上のどれにも当てはまらない"),
}
RULES_JA = [
    "1件のレビューにつき、いちばんの不満の理由を1つだけ選びます（黄色の列のセルを押すと一覧が出ます）。",
    "AIの答えはこのファイルに入っていません。outputs/ai_labels_500.csv と ai_files/raw_outputs/ には入っているので、終わるまで開かないでください。",
    "AIにも選んでもらわないでください。人が確かめたと書くための作業です。",
    "迷ったときは、AIに渡したのと同じ次の順で決めます。",
    "(1) 届いた時点で壊れていた・枯れていた・期限切れなら、ほかの不満があっても「壊れていた・枯れていた」。",
    "(2) それ以外で具体的な問題（届かない、請求・解約、健康、説明と違う、同じ物）が書かれていれば、「値段に見合わない」よりそちらを選ぶ。",
    "(2b) 注文や箱が届いていなければ、問い合わせ対応が悪くても「届かない・足りない・遅い」。",
    "(3) 「値段に見合わない」は、値段との釣り合いが主な不満のときだけ。",
    "(4) 「その他・はっきりしない」は、理由が書かれていないときだけ。",
    "終わったら上書き保存し、python3 scripts/04_score_manual_check.py を実行します。",
]

criteria = json.load(open("ai_files/config/criteria_v3_final.json", encoding="utf-8"))["criteria"]
assert set(criteria) == set(MEANING_JA)
sample = pd.read_csv("outputs/sample_500.csv", keep_default_na=False)
check = sample[sample["in_manual_check"]].reset_index(drop=True)
assert len(check) == 100

HEADERS = ["No", "review_id", "stars", "title", "text", "HUMAN_label", "note"]
WIDTHS = [6, 10, 7, 30, 90, 46, 30]
yellow = PatternFill("solid", fgColor="FFF2CC")
wrap = Alignment(wrap_text=True, vertical="top")

def write(path, rows, first_no):
    if os.path.exists(path):
        print("kept (already exists):", path); return
    wb = Workbook(); ws = wb.active; ws.title = "check"
    ws.append(HEADERS)
    for n, r in enumerate(rows.itertuples(), first_no):
        ws.append([n, r.review_id, r.rating, None, None, None, None])
        for col, value in ((4, r.title), (5, r.text)):
            c = ws.cell(ws.max_row, col); c.value = value; c.data_type = "s"  # never read a review as a formula
    for i, w in enumerate(WIDTHS): ws.column_dimensions["ABCDEFG"[i]].width = w
    for row in ws.iter_rows():
        for c in row: c.alignment = wrap
    for c in ws[1]: c.font = Font(bold=True)
    for row in range(1, ws.max_row + 1): ws.cell(row, 6).fill = yellow
    ws.freeze_panes = "D2"
    lab = wb.create_sheet("labels")
    lab.append(["選択肢（この列が一覧に出る）", "意味", "AIに渡した英語の定義"])
    for key, (short, meaning) in MEANING_JA.items(): lab.append([f"{key}｜{short}", meaning, criteria[key]])
    how = wb.create_sheet("やり方")
    for line in RULES_JA: how.append([line])
    for sheet, widths in ((lab, [46, 70, 80]), (how, [120])):
        for i, w in enumerate(widths): sheet.column_dimensions["ABC"[i]].width = w
        for row in sheet.iter_rows():
            for c in row: c.alignment = wrap
    dv = DataValidation(type="list", formula1=f"labels!$A$2:$A${len(MEANING_JA)+1}", allow_blank=True)
    dv.showErrorMessage = True; dv.error = "一覧から1つ選んでください"
    ws.add_data_validation(dv); dv.add(f"F2:F{ws.max_row}")
    wb.save(path); print("wrote:", path, len(rows), "reviews")

write("outputs/manual_check_100.xlsx", check, 1)
for k in range(4): write(f"outputs/manual_check_part{k+1}.xlsx", check.iloc[25*k:25*(k+1)], 25*k+1)
