"""Step 3: make one sheet per team member for the human check, 25 reviews each, no overlap.
Run: python3 scripts/03_make_manual_check.py
Writes 分類_1_門間壯宇.xlsx ... 分類_4_今村雛乃.xlsx, and 分類_1b_門間壯宇_残り75件.xlsx (the other three
members' 75 reviews in that order, for So Momma to go through as far as time allows), to ../share (or the folder in IM244_SHARE), outside git.
The sheets never contain the AI's label, its confidence or a mark for doubted reviews. The split is the random
sample order and each sheet is sorted by review_id, so the order says nothing about the AI's answers.
Existing files are never overwritten."""
import html, json, math, os, re
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation

SHARE = os.environ.get("IM244_SHARE", "../share")
MEMBERS = ["門間壯宇", "岩瀨友香", "内田愛理", "今村雛乃"]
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
GUIDE = [
    "{name}さんの担当は25件です。4人の担当に重なりはありません。",
    "「分類」シートの黄色い列で、レビュー1件につき「いちばんの不満の理由」を1つ選びます。迷ったら右の列にメモを書きます（書かなくてもかまいません）。",
    "日本語訳はAI（Claude）が作りました。人は確認していません。迷ったら英語の原文で判断してください。",
    "AIの分類はこのファイルに入っていません。全員が終わるまで、レポートの第5章と、リポジトリの outputs/ と ai_files/ は見ないでください。",
    "分類をAIに聞かないでください。ほかの人とも、終わるまで答えを見せ合わないでください。",
]
GUIDE_1B = [
    "これは、岩瀨さん25件、内田さん25件、今村さん25件の担当分を、この順に並べた75件です。{name}さんが自分の目で分類するための表です。",
    "上から順に1件ずつ進めてください。途中でやめてもかまいません。埋まった件数だけで集計します。飛ばしたり、選びやすいものだけを選んだりしないでください。",
] + GUIDE[1:]
RULES = [
    "ルール1：届いた時点で壊れていた、つぶれていた、枯れていた、乾ききっていた、期限切れだった物があれば、ほかの不満があっても damaged_or_dead。",
    "ルール2：それ以外で具体的な問題（届かない・遅い、請求・解約、健康、説明と違う、同じ物）が書かれていれば、value_for_money よりそちらを選ぶ。",
    "ルール2b：注文や箱が届いていなければ、問い合わせ対応も悪かったとしても missing_or_late。",
    "ルール3：value_for_money は、値段や値打ちが主な不満のときだけ。",
    "ルール4：other_or_unclear は、理由が書かれていないときだけ。",
]
HEADERS = ["No", "review_id", "英語の原文", "日本語訳（AI作成）", "分類（1つ選ぶ）", "迷った点のメモ"]
WIDTHS = [5, 10, 70, 62, 44, 30]
YELLOW, GREY = PatternFill("solid", fgColor="FFF2CC"), PatternFill("solid", fgColor="D9D9D9")
WRAP = Alignment(wrap_text=True, vertical="top")

criteria = json.load(open("ai_files/config/criteria_v3_final.json", encoding="utf-8"))["criteria"]
assert set(criteria) == set(MEANING_JA)
OPTIONS = [f"{key}｜{short}" for key, (short, _) in MEANING_JA.items()]
sample = pd.read_csv("outputs/sample_500.csv", keep_default_na=False)
check = sample[sample["in_manual_check"]].reset_index(drop=True)
ja = json.load(open("outputs/translations_ja_100.json", encoding="utf-8"))
assert len(check) == 100 and set(ja) == set(check["review_id"].astype(str))

def clean(s): return html.unescape(re.sub(r"<br\s*/?>", "\n", s)).strip()
def lines(s, per_line): return sum(max(1, math.ceil(len(x) / per_line)) for x in s.split("\n"))

def write(path, name, rows, guide=GUIDE):
    if os.path.exists(path):
        print("kept (already exists):", path); return
    wb = Workbook(); g = wb.active; g.title = "はじめに"
    def put(values, bold=False, fill=None):
        g.append(values)
        for c in g[g.max_row]:
            c.alignment = WRAP; c.font = Font(bold=bold)
            if fill: c.fill = fill
    put([f"100件の手作業の分類：{name}"], bold=True)
    for t in guide: put([t.format(name=name)])
    put(["優先ルール（AIに渡した指示 v3 と同じ）"], bold=True)
    for t in RULES: put([t])
    for r in range(1, g.max_row + 1):
        g.merge_cells(start_row=r, start_column=1, end_row=r, end_column=3); g.row_dimensions[r].height = 34 if len(str(g.cell(r, 1).value)) > 60 else 18
    put(["10種類の理由（プルダウンに出る名前）", "意味", "AIに渡した英語の定義"], bold=True, fill=GREY)
    for o, (key, (_, meaning)) in zip(OPTIONS, MEANING_JA.items()): put([o, meaning, criteria[key]]); g.row_dimensions[g.max_row].height = 34
    top = g.max_row - len(OPTIONS) + 1
    for col, w in zip("ABC", (46, 62, 70)): g.column_dimensions[col].width = w

    ws = wb.create_sheet("分類"); ws.append(HEADERS)
    for n, r in enumerate(rows.itertuples(), 1):
        t = ja[str(r.review_id)]
        en = f"[{clean(r.title)}]\n{clean(r.text)}"; jp = f"［{t['title_ja']}］\n{t['text_ja']}"
        ws.append([n, r.review_id])
        for col, v in ((3, en), (4, jp)):
            c = ws.cell(n + 1, col); c.value = v; c.data_type = "s"  # never read a review as a formula
        ws.row_dimensions[n + 1].height = min(409, 16 * max(lines(en, 72), lines(jp, 31)) + 6)
        ws.cell(n + 1, 5).fill = YELLOW; ws.cell(n + 1, 6)
    for col, w in zip("ABCDEF", WIDTHS): ws.column_dimensions[col].width = w
    for row in ws.iter_rows(max_col=6):
        for c in row: c.alignment = WRAP
    for c in ws[1]: c.font = Font(bold=True); c.fill = GREY
    ws.freeze_panes = "C2"
    dv = DataValidation(type="list", formula1=f"'はじめに'!$A${top}:$A${g.max_row}", allow_blank=True)
    dv.showErrorMessage = True; dv.errorTitle = "分類"; dv.error = "一覧から1つ選んでください"
    ws.add_data_validation(dv); dv.add(f"E2:E{ws.max_row}")
    wb.save(path); print("wrote:", path, len(rows), "reviews")

os.makedirs(SHARE, exist_ok=True)
parts = [check.iloc[25*k:25*(k+1)].sort_values("review_id") for k in range(4)]
for k, name in enumerate(MEMBERS): write(os.path.join(SHARE, f"分類_{k+1}_{name}.xlsx"), name, parts[k])
write(os.path.join(SHARE, f"分類_1b_{MEMBERS[0]}_残り75件.xlsx"), MEMBERS[0], pd.concat(parts[1:]), GUIDE_1B)
