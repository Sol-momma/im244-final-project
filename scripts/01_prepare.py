"""Step 1: load the 16,205 reviews, keep 1-2 star reviews, draw samples.
Run: python3 scripts/01_prepare.py  (from the repository root)"""
import pandas as pd, json, os
RAW = os.environ.get("IM244_RAW", "data/raw/IM244 amazon 16205 reviews.xlsx")
os.makedirs("outputs", exist_ok=True)
d = pd.read_excel(RAW, sheet_name="Reviews", keep_default_na=False)  # "None", "n/a", "NA" are real review text
print("rows, cols:", d.shape)
d["text"] = d["text"].fillna("").astype(str)
d["title"] = d["title"].fillna("").astype(str)
print("empty text rows:", (d["text"].str.strip()=="").sum())
print("duplicate review_id:", d["review_id"].duplicated().sum())
print("exact duplicate title+text:", d.duplicated(subset=["title","text"]).sum())
low = d[d["rating"]<=2].copy()
print("1-2 star reviews:", len(low))
low = low[low["text"].str.strip()!=""]
print("1-2 star with text:", len(low))
low.drop(columns=["user_id"]).to_csv("outputs/low_reviews_all.csv", index=False)
# taxonomy-discovery sample (not used for counting)
disc = low.sample(60, random_state=7)
# classification sample: 500 random low reviews, excluding the discovery sample
rest = low.drop(disc.index)
samp = rest.sample(500, random_state=2026).reset_index(drop=True)
samp["in_manual_check"] = samp.index < 100
def rec(r): return {"review_id": int(r.review_id), "rating": int(r.rating), "title": r.title[:200], "text": r.text[:1500]}
json.dump([rec(r) for r in disc.itertuples()], open("outputs/discovery_60.json","w"), ensure_ascii=False, indent=1)
json.dump([rec(r) for r in samp.itertuples()], open("outputs/sample_500.json","w"), ensure_ascii=False, indent=1)
samp[["review_id","rating","title","text","in_manual_check"]].to_csv("outputs/sample_500.csv", index=False)
print("text truncated at 1500 chars in sample:", (samp["text"].str.len()>1500).sum())
