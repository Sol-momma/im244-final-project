"""Step 2: combine AI labels with the data, compute every number used in the report, draw charts.
Run after the AI labelling step: python3 scripts/02_analyze.py"""
import pandas as pd, json, re, math, os
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
plt.rcParams["font.family"] = "DejaVu Serif"
RAW = os.environ.get("IM244_RAW", "data/raw/IM244 amazon 16205 reviews.xlsx")
os.makedirs("outputs/figures", exist_ok=True)
N = {}
d = pd.read_excel(RAW, sheet_name="Reviews", keep_default_na=False)  # "None", "n/a", "NA" are real review text
d["text"] = d["text"].fillna("").astype(str); d["title"] = d["title"].fillna("").astype(str)
N["total_reviews"] = len(d)
rc = d["rating"].value_counts().sort_index(); N["rating_counts"] = {int(k): int(v) for k, v in rc.items()}
low = d[d["rating"] <= 2].copy(); N["low_reviews"] = len(low); N["low_share_pct"] = round(100*len(low)/len(d), 1)
N["date_min"] = str(pd.to_datetime(d["date"]).min().date()); N["date_max"] = str(pd.to_datetime(d["date"]).max().date())
# VADER (non-generative sentiment model already in the file) vs stars
N["low_vader_positive"] = int((low["vader_label"] == "positive").sum())
N["low_vader_positive_pct"] = round(100*N["low_vader_positive"]/len(low), 1)
N["low_mentions_cancel_pct"] = round(100*low["mentions_cancel"].mean(), 1)
N["high_mentions_cancel_pct"] = round(100*d[d["rating"] >= 4]["mentions_cancel"].mean(), 1)
# yearly low share
d["year"] = pd.to_datetime(d["date"]).dt.year
yr = d.groupby("year").agg(n=("rating", "size"), low=("rating", lambda s: (s <= 2).sum()))
yr["low_pct"] = (100*yr["low"]/yr["n"]).round(1)
N["by_year"] = {int(k): {"n": int(r.n), "low_pct": float(r.low_pct)} for k, r in yr.iterrows()}

samp = pd.read_csv("outputs/sample_500.csv")
v3 = pd.DataFrame(json.load(open("ai_files/raw_outputs/main_v3_sample500.json")))
v1 = pd.DataFrame(json.load(open("ai_files/raw_outputs/check100_v1.json")))
m = samp.merge(v3[["review_id", "choice", "confidence"]], on="review_id")
m["choice_raw_v3"] = m["choice"]
# Fix step: reviews where a keyword rule and the AI disagreed were asked again with a yes/no question.
# If the second question says yes (p >= 0.7), the specific label replaces the first label (damaged first).
rc_ = pd.DataFrame(json.load(open("ai_files/raw_outputs/recheck_yesno.json"))["results"])
yes = rc_[rc_["p_yes"] >= 0.7]
N["recheck_asked"] = len(rc_); N["recheck_relabelled"] = 0
for lab in ["missing_or_late", "damaged_or_dead"]:
    ids = set(yes[yes["rule"] == lab]["review_id"])
    sel = m["review_id"].isin(ids) & (m["choice"] != "damaged_or_dead")
    N["recheck_relabelled"] += int((sel & (m["choice"] != lab)).sum())
    m.loc[sel, "choice"] = lab
N["raw_v3_shares"] = {k: round(100*v/len(m), 1) for k, v in m["choice_raw_v3"].value_counts().items()}
N["sample_n"] = len(m)
def wilson(k, n, z=1.96):
    p = k/n; den = 1+z*z/n; c = (p+z*z/(2*n))/den; h = z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/den
    return round(100*(c-h), 1), round(100*(c+h), 1)
cnt = m["choice"].value_counts()
rows = []
for lab, k in cnt.items():
    lo, hi = wilson(k, len(m))
    rows.append({"label": lab, "count": int(k), "pct": round(100*k/len(m), 1), "ci_low": lo, "ci_high": hi,
                 "est_all_low_reviews": int(round(k/len(m)*N["low_reviews"]))})
tab = pd.DataFrame(rows); tab.to_csv("outputs/complaint_shares.csv", index=False)
N["complaint_shares"] = rows
N["conf_below_05"] = int((m["confidence"] < 0.5).sum()); N["conf_median"] = round(float(m["confidence"].median()), 2)
N["conf_below_05_by_label"] = {k: int(v) for k, v in m[m["confidence"] < 0.5]["choice"].value_counts().items()}
# prompt v1 vs v3 on the manual-check 100
c = m[m["in_manual_check"]].merge(v1[["review_id", "choice"]].rename(columns={"choice": "v1"}), on="review_id")
N["v1_v3_agree"] = int((c["choice_raw_v3"] == c["v1"]).sum()); N["v1_v3_n"] = len(c)
N["v1_v3_changes"] = {f"{a} -> {b}": int(n) for (a, b), n in c[c["choice_raw_v3"] != c["v1"]].groupby(["v1", "choice_raw_v3"]).size().sort_values(ascending=False).items()}
# keyword cross-check (simple rules written by hand-readable regex)
rules = {"damaged_or_dead": r"\b(broken|broke|damaged|crushed|smashed|leak\w*|dead|expired|shattered)\b",
         "billing_or_cancellation": r"\b(charged|charge me|refund\w*|auto.?renew\w*|billed|cancel\w*)\b",
         "missing_or_late": r"(never (arrived|received|came|got)|did ?n.?t (receive|get)|missing|not (yet )?(received|delivered))"}
flags = []
for lab, rx in rules.items():
    hit = m[(m["title"] + " " + m["text"]).str.contains(rx.replace("(", "(?:").replace("(?:?:", "(?:"), case=False, regex=True)]
    N[f"kw_{lab}_hits"] = len(hit); N[f"kw_{lab}_ai_agrees"] = int((hit["choice"] == lab).sum()); N[f"kw_{lab}_ai_agrees_before_fix"] = int((hit["choice_raw_v3"] == lab).sum())
    for r in hit[hit["choice"] != lab].itertuples():
        flags.append({"rule": lab, "review_id": r.review_id, "ai_label": r.choice, "conf": round(r.confidence, 2), "snippet": (r.title+" :: "+r.text)[:300]})
pd.DataFrame(flags).to_csv("outputs/keyword_vs_ai_disagreements.csv", index=False)
N["kw_disagreements"] = len(flags)
json.dump(N, open("outputs/key_numbers.json", "w"), indent=1, ensure_ascii=False)

# final AI label of every sampled review, without the review text (used by 04_score_manual_check.py)
m[["review_id", "rating", "in_manual_check", "choice_raw_v3", "choice", "confidence"]].rename(
    columns={"choice_raw_v3": "ai_label_v3_before_fix", "choice": "ai_label_final", "confidence": "ai_confidence"}
).to_csv("outputs/ai_labels_500.csv", index=False)

# charts
t = tab.sort_values("pct")
fig, ax = plt.subplots(figsize=(7, 4))
ax.barh(t["label"], t["pct"], xerr=[t["pct"]-t["ci_low"], t["ci_high"]-t["pct"]], color="#4C72B0", capsize=3)
ax.set_xlabel("Share of sampled 1-2 star reviews (%), 95% CI"); ax.set_title(f"Main complaint reason (AI label after fix, n={len(m)})")
ax.set_xlim(0, t["ci_high"].max()+7)
for i, (p, k, hi) in enumerate(zip(t["pct"], t["count"], t["ci_high"])): ax.text(hi+0.5, i, f"{p}% ({k})", va="center", fontsize=8)
plt.tight_layout(); plt.savefig("outputs/figures/fig1_complaints.png", dpi=200); plt.close()
fig, ax = plt.subplots(figsize=(6, 3))
ax.bar([str(k) for k in rc.index], rc.values, color=["#C44E52", "#DD8452", "#CCB974", "#64B5CD", "#55A868"])
ax.set_xlabel("Star rating"); ax.set_ylabel("Reviews"); ax.set_title(f"Ratings of all {len(d):,} reviews")
ax.margins(y=0.1)
for i, v in enumerate(rc.values): ax.text(i, v, f"{v:,}", ha="center", va="bottom", fontsize=8)
plt.tight_layout(); plt.savefig("outputs/figures/fig2_ratings.png", dpi=200); plt.close()
yy = yr[yr["n"] >= 100]
fig, ax = plt.subplots(figsize=(6, 3))
ax.plot(yy.index.astype(str), yy["low_pct"], marker="o", color="#C44E52")
ax.set_ylabel("1-2 star share (%)"); ax.set_xlabel("Year (years with 100+ reviews)"); ax.set_title("Share of 1-2 star reviews by year"); ax.margins(y=0.15)
for x, y, n in zip(yy.index.astype(str), yy["low_pct"], yy["n"]): ax.annotate(f"{y}%", (x, y), textcoords="offset points", xytext=(0, -13 if y == 20.9 else 5), ha="center", fontsize=8)
plt.tight_layout(); plt.savefig("outputs/figures/fig3_by_year.png", dpi=200); plt.close()
print(json.dumps(N, indent=1, ensure_ascii=False))
