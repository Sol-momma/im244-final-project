"""Step 4 (after all members fill their sheet): compare the human labels with the AI labels.
Run: python3 scripts/04_score_manual_check.py
Reads 分類_*.xlsx in ../share (or IM244_SHARE) and prints the agreement rate. It stops while a label is missing;
add --partial to look at unfinished work, which writes nothing.
Writes outputs/human_check_summary.json (no review text) and, next to the sheets, 食い違い一覧.xlsx (with review text)."""
import glob, json, os, sys, unicodedata
import pandas as pd

SHARE = os.environ.get("IM244_SHARE", "../share"); partial = "--partial" in sys.argv
ai = pd.read_csv("outputs/ai_labels_500.csv")
expected = set(ai[ai["in_manual_check"]]["review_id"])
frames = []
for path in sorted(glob.glob(os.path.join(SHARE, "分類_*.xlsx"))):
    f = pd.read_excel(path, sheet_name="分類", keep_default_na=False)
    f.columns = ["no", "review_id", "original", "translation", "human", "note"]
    f["member"] = unicodedata.normalize("NFC", os.path.basename(path)[:-5]).split("_")[2]
    f["human"] = f["human"].astype(str).str.split("｜").str[0].str.strip()
    print(f"{f['member'][0]}: {(f['human'] != '').sum()} of {len(f)} filled")
    frames.append(f)
if not frames: raise SystemExit(f"No 分類_*.xlsx in {SHARE}")
h = pd.concat(frames, ignore_index=True)
if h["review_id"].duplicated().any(): raise SystemExit("The same review is in two files. Keep one file per member.")
if set(h["review_id"]) != expected: raise SystemExit(f"The files do not cover the 100 reviews: {len(expected - set(h['review_id']))} missing, {len(set(h['review_id']) - expected)} unexpected.")
unknown = set(h["human"]) - {""} - set(ai["ai_label_final"])
if unknown: raise SystemExit(f"Not one of the 10 labels: {sorted(unknown)}")
empty = h[h["human"] == ""]
if len(empty) and not partial: raise SystemExit(f"STOPPED. {len(empty)} reviews have no label yet: " + ", ".join(f"{m} {n}" for m, n in empty["member"].value_counts().items()))
m = h[h["human"] != ""].merge(ai, on="review_id", validate="one_to_one")
if m.empty: raise SystemExit("No labels yet.")

def rate(col, d=m): k = int((d["human"] == d[col]).sum()); return {"same": k, "of": len(d), "pct": round(100*k/len(d), 1)}
diff = m[m["human"] != m["ai_label_final"]]
pairs = diff.groupby(["human", "ai_label_final"]).size().sort_values(ascending=False)
out = {"labelled": len(m), "agreement_final_label": rate("ai_label_final"), "agreement_before_fix": rate("ai_label_v3_before_fix"),
       "by_member": {n: rate("ai_label_final", d) for n, d in m.groupby("member")},
       "disagreements_human_vs_ai": {f"{a} vs {b}": int(n) for (a, b), n in pairs.items()}}
print(json.dumps(out, indent=1, ensure_ascii=False))
if partial: raise SystemExit("--partial: nothing was written")
json.dump(out, open("outputs/human_check_summary.json", "w"), indent=1, ensure_ascii=False)
path = os.path.join(SHARE, "食い違い一覧.xlsx")
with pd.ExcelWriter(path) as w:
    diff[["member", "review_id", "original", "translation", "human", "ai_label_final", "ai_confidence", "note"]].to_excel(w, sheet_name="食い違い", index=False)
    pd.crosstab(m["human"], m["ai_label_final"]).to_excel(w, sheet_name="行が人・列がAI")
print(f"wrote outputs/human_check_summary.json and {path} ({len(diff)} disagreements)")
