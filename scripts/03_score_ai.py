"""Step 3: compare AI labels with the labels made by Crowdflower's paid annotators.
Run: python3 scripts/03_score_ai.py dev_v1 | dev_v2 | test
Reads ai_files/raw_outputs/<run>*.json. Writes outputs/ai_vs_human_<run>.json (counts only).
The human labels are a reference, not the truth: many were agreed by only part of the annotators."""
import glob, json, sys
import numpy as np
from common import *
run = sys.argv[1]; part = run.split("_")[0]
h = pd.read_csv(f"data/private/{part}_labels.csv", dtype={"tweet_id": str}, keep_default_na=False).set_index("id")
ans = [r for f in sorted(glob.glob(f"ai_files/raw_outputs/{run}*.json")) for r in json.load(open(f))]
a = pd.DataFrame(ans).set_index("id")
assert sorted(a.index) == sorted(h.index) and a.index.is_unique, "ids do not match"
assert set(a.label) <= set(LABELS), set(a.label) - set(LABELS)
h["ai"] = a.label; h["ai_conf"] = a.confidence; h["same"] = h.ai == h.negativereason
def kappa(x, y):
    po = (x == y).mean(); pe = sum((x == l).mean() * (y == l).mean() for l in LABELS); return float((po-pe)/(1-pe))
X, Y = h.ai.to_numpy(), h.negativereason.to_numpy(); rng = np.random.default_rng(1); n = len(h)
boot = [kappa(X[i], Y[i]) for i in (rng.integers(0, n, n) for _ in range(2000))]
per = {}
for l in LABELS:
    tp, na, nh = int(((X == l) & (Y == l)).sum()), int((X == l).sum()), int((Y == l).sum())
    per[l] = {"human": nh, "ai": na, "both": tp, "precision": share(tp, na) if na else None, "recall": share(tp, nh) if nh else None,
              "human_share": share(nh, n), "ai_share": share(na, n)}
sub = lambda m: {"agree": share(h[m].same.sum(), m.sum()), "kappa": round(kappa(X[m], Y[m]), 3)}
known = (h.negativereason != "Can't Tell") & (h.ai != "Can't Tell")
res = {"run": run, "n": n, "agree": share(h.same.sum(), n), "kappa": round(kappa(X, Y), 3), "kappa_ci": [round(float(q), 3) for q in np.percentile(boot, [2.5, 97.5])],
  "human_full_agreement": sub(h.negativereason_confidence == 1), "human_partial_agreement": sub(h.negativereason_confidence < 1),
  "both_gave_a_reason": sub(known), "united": sub(h.airline == "United"),
  "ai_confidence_0.8_or_more": sub(h.ai_conf >= .8), "ai_confidence_below_0.8": sub(h.ai_conf < .8),
  "labels": per, "human_order": sorted(LABELS, key=lambda l: -per[l]["human"]), "ai_order": sorted(LABELS, key=lambda l: -per[l]["ai"]),
  "confusion_rows_human_cols_ai": {l: {m: int(((Y == l) & (X == m)).sum()) for m in LABELS} for l in LABELS}}
json.dump(res, open(f"outputs/ai_vs_human_{run}.json", "w"), indent=1)
h[~h.same].to_csv(f"data/private/{run}_disagreements.csv")
for k in ("n", "agree", "kappa", "kappa_ci", "human_full_agreement", "human_partial_agreement", "both_gave_a_reason", "united", "ai_confidence_0.8_or_more", "ai_confidence_below_0.8"): print(k, res[k])
for l in LABELS: p = per[l]; print(f"{l:28} human {p['human']:4} ai {p['ai']:4} both {p['both']:4}  P {p['precision'] and p['precision']['pct']}  R {p['recall'] and p['recall']['pct']}")
