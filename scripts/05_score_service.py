"""Step 5: count what is behind 'Customer Service Issue' (AI labels) and check how stable the labels are.
Run: python3 scripts/05_score_service.py
Writes outputs/service_detail.json (counts only). No human labels exist at this level."""
import glob, json, math, re
from common import *
KINDS = ["phone_unreachable", "no_reply_online", "problem_not_solved", "rude_staff", "missing_or_wrong_information",
         "left_without_help_in_disruption", "money_or_rules", "website_or_app", "unclear"]
s = pd.read_csv("data/private/service_sample.csv", dtype={"tweet_id": str}).set_index("id")
load = lambda pat: pd.DataFrame([r for f in sorted(glob.glob(f"ai_files/raw_outputs/{pat}.json")) for r in json.load(open(f))]).set_index("id")
a, b = load("service_main_*"), load("service_again")
assert sorted(a.index) == sorted(s.index) and a.index.is_unique and set(a.label) | set(b.label) <= set(KINDS)
s["kind"] = a.label; pop = json.load(open("outputs/service_sample.json"))["population"]; total = sum(pop.values())
def weighted(k):
    p = {g: (s[s.group == g].kind == k).mean() for g in pop}; n = s.groupby("group").size()
    m = sum(pop[g]/total*p[g] for g in pop); se = math.sqrt(sum((pop[g]/total)**2 * p[g]*(1-p[g])/n[g] for g in pop))
    return {"pct": round(float(100*m), 1), "ci_low": round(float(100*max(0, m-1.96*se)), 1), "ci_high": round(float(100*(m+1.96*se)), 1)}
two = b.join(a.rename(columns=lambda c: c + "_first")); same = two.label == two.label_first
pe = sum((two.label == k).mean()*(two.label_first == k).mean() for k in KINDS)
WORDS = r"\bhold\b|\bphones?\b|\bcall(s|ed|ing)?\b|\bbusy\b|\bhung up\b|\bhang(ing)? up\b|\bhangs up\b|\bdisconnect"
w = s.clean.str.lower().str.contains(WORDS.replace("(", "(?:")); ph = s.kind == "phone_unreachable"
full = dedupe(load_raw()); full = full[full.negativereason == "Customer Service Issue"]
full_w = full.text.map(clean).str.lower().str.contains(WORDS.replace("(", "(?:"))
res = {"population": pop, "sample": s.groupby("group").size().to_dict(),
 "all_six_weighted": {k: weighted(k) for k in KINDS},
 "groups": {g: {k: share((s[s.group == g].kind == k).sum(), (s.group == g).sum()) for k in KINDS} for g in pop},
 "by_airline": {a: {"n": int((s.airline == a).sum()), "phone_unreachable": share(((s.airline == a) & (s.kind == "phone_unreachable")).sum(), (s.airline == a).sum())} for a in AIRLINES},
 "phone_words_all_service_tweets": {a: share(full_w[full.airline == a].sum(), (full.airline == a).sum()) for a in AIRLINES},
 "read_twice": {"n": len(two), "same": share(same.sum(), len(two)), "kappa": round(float((same.mean()-pe)/(1-pe)), 3),
                "phone_same": {"first": int((two.label_first == "phone_unreachable").sum()), "second": int((two.label == "phone_unreachable").sum()), "both": int(((two.label == "phone_unreachable") & (two.label_first == "phone_unreachable")).sum())}},
 "phone_word_check": {"has_phone_word": int(w.sum()), "labelled_phone": int(ph.sum()), "both": int((w & ph).sum()), "labelled_phone_without_word": int((~w & ph).sum()), "without_word_but_agent": int((~w & ph & s.clean.str.contains(r"\bagents?\b", case=False)).sum())}}
json.dump(res, open("outputs/service_detail.json", "w"), indent=1)
s[["group", "kind", "clean"]].to_csv("data/private/service_labelled.csv")
for k in KINDS: print(f"{k:32}", "all", res["all_six_weighted"][k], "| United", res["groups"]["United"][k]["pct"], res["groups"]["United"][k]["ci_low"], res["groups"]["United"][k]["ci_high"], "| other", res["groups"]["Other five"][k]["pct"])
print(res["by_airline"]); print(res["phone_words_all_service_tweets"]); print(res["read_twice"], res["phone_word_check"])
