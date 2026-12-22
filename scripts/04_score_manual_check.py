"""Step 4: compare the human labels filled so far with the AI labels.
Run: python3 scripts/04_score_manual_check.py [--filled-by FILE_NUMBER=NAME ...]
Reads 分類_*.xlsx in ../share (or IM244_SHARE). Unfinished sheets are fine: only filled rows count.
The person is taken from the file name. If someone else filled a file, say so, e.g. --filled-by 2=門間壯宇,
so that nobody is credited with work they did not do.
A review labelled by two people counts once against the AI (So Momma's label first); agreement between people is separate.
Writes outputs/human_check_summary.json (no review text) and ../share/食い違い一覧.xlsx (with review text)."""
import argparse, glob, itertools, json, math, os, unicodedata
import pandas as pd

MEMBERS = ["門間壯宇", "岩瀨友香", "内田愛理", "今村雛乃"]  # also the order of preference for doubly labelled reviews
SHARE = os.environ.get("IM244_SHARE", "../share")
ap = argparse.ArgumentParser(); ap.add_argument("--filled-by", action="append", default=[], metavar="FILE_NUMBER=NAME")
override = dict(x.split("=", 1) for x in ap.parse_args().filled_by)
if set(override.values()) - set(MEMBERS): raise SystemExit(f"--filled-by: use one of {MEMBERS}")

ai = pd.read_csv("outputs/ai_labels_500.csv"); expected = set(ai[ai["in_manual_check"]]["review_id"])
frames, sheets, used = [], {}, set()
for path in sorted(glob.glob(os.path.join(SHARE, "分類_*.xlsx"))):
    part = unicodedata.normalize("NFC", os.path.basename(path)[:-5]).split("_")
    f = pd.read_excel(path, sheet_name="分類", keep_default_na=False)
    f.columns = ["no", "review_id", "original", "translation", "human", "note"]
    f["person"] = override.get(part[1], part[2]); used.add(part[1])
    if f["person"][0] not in MEMBERS: raise SystemExit(f"{path}: the name in the file name is not a member")
    f["human"] = f["human"].astype(str).str.split("｜").str[0].str.strip()
    if set(f["review_id"]) - expected: raise SystemExit(f"{path}: has reviews outside the 100-review check")
    filled = f["human"] != ""; n = int(filled.sum())
    in_order = bool(filled[:n].all())
    sheets["_".join(part)] = {"filled_by": f["person"][0] if n else None, "filled": n, "of": len(f), "filled_from_the_top": in_order}
    print(f"{'_'.join(part)}: {n} of {len(f)} filled" + (f" by {f['person'][0]}" if n else "") + ("" if in_order else "  (some rows were skipped)"))
    frames.append(f[filled])
if set(override) - used: raise SystemExit(f"--filled-by: no file number {sorted(set(override) - used)}")
h = pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()
if h.empty: raise SystemExit("No human labels yet. Nothing was written.")
unknown = set(h["human"]) - set(ai["ai_label_final"])
if unknown: raise SystemExit(f"Not one of the 10 labels: {sorted(unknown)}")
if h.duplicated(["person", "review_id"]).any(): raise SystemExit("One person labelled the same review in two files. Keep one.")

def rate(same, n, z=1.96):
    p = same / n; d = 1 + z*z/n; c = (p + z*z/(2*n)) / d; w = z * math.sqrt(p*(1-p)/n + z*z/(4*n*n)) / d
    return {"same": int(same), "n": int(n), "pct": round(100*p, 1), "ci95_low": round(100*(c-w), 1), "ci95_high": round(100*(c+w), 1)}
h["rank"] = h["person"].map(MEMBERS.index)
one = h.sort_values("rank").drop_duplicates("review_id").merge(ai, on="review_id", validate="one_to_one")
diff = one[one["human"] != one["ai_label_final"]].sort_values(["rank", "review_id"])
wide = h.pivot(index="review_id", columns="person", values="human"); between = {}
for a, b in itertools.combinations([x for x in MEMBERS if x in wide], 2):
    both = wide[[a, b]].dropna()
    if len(both): between[f"{a} / {b}"] = rate((both[a] == both[b]).sum(), len(both))
out = {"reviews_labelled": len(one), "of": len(expected),
       "labels_made_by_each_person": {k: int(v) for k, v in h["person"].value_counts().items()},
       "labels_counted_against_ai_by_person": {k: int(v) for k, v in one["person"].value_counts().items()},
       "agreement_with_ai_final_label": rate((one["human"] == one["ai_label_final"]).sum(), len(one)),
       "agreement_with_ai_before_fix": rate((one["human"] == one["ai_label_v3_before_fix"]).sum(), len(one)),
       "agreement_between_people": between or "no review was labelled by two people",
       "disagreements_human_vs_ai": {f"{a} vs {b}": int(n) for (a, b), n in diff.groupby(["human", "ai_label_final"]).size().sort_values(ascending=False).items()},
       "human_label_counts": {k: int(v) for k, v in one["human"].value_counts().items()},
       "sheets": sheets,
       "limit": None if len(one) == len(expected) else "Not all 100 reviews were labelled. The sheets are in review_id order within each group of 25, so the labelled part may not represent the 100."}
print(json.dumps(out, indent=1, ensure_ascii=False))
json.dump(out, open("outputs/human_check_summary.json", "w"), indent=1, ensure_ascii=False)
path = os.path.join(SHARE, "食い違い一覧.xlsx")
with pd.ExcelWriter(path) as w:
    diff[["person", "review_id", "original", "translation", "human", "ai_label_final", "ai_confidence", "note"]].to_excel(w, sheet_name="AIとの食い違い", index=False)
    pd.crosstab(one["human"], one["ai_label_final"]).to_excel(w, sheet_name="行が人・列がAI")
    wide[wide.notna().sum(axis=1) > 1].to_excel(w, sheet_name="2人が分類したレビュー")
print(f"wrote outputs/human_check_summary.json and {path} ({len(diff)} disagreements)")
