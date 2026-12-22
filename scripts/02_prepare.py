"""Step 2: remove duplicates, count the human labels, and draw the samples for the AI.
Run: python3 scripts/02_prepare.py
Writes outputs/key_numbers.json (counts only) and data/private/ (tweet text; not in git)."""
import html, json, os, re
from common import *
SEED, N_DEV, N_TEST = 20150224, 100, 500
os.makedirs("data/private", exist_ok=True)
raw = load_raw(); d = dedupe(raw); neg = d[d.airline_sentiment == "negative"]
dup = raw[raw.tweet_id.duplicated(keep=False)].groupby("tweet_id")
order = lambda s: s.value_counts().index.tolist()
shares = lambda x: {l: share((x.negativereason == l).sum(), len(x)) for l in LABELS}
N = {
 "raw_rows": len(raw), "identical_rows": int(raw.duplicated().sum()), "repeated_tweet_ids": int(raw.tweet_id.duplicated().sum()),
 "repeated_ids_with_different_sentiment": int((dup.airline_sentiment.nunique() > 1).sum()),
 "repeated_ids_with_different_reason": int((dup.negativereason.nunique() > 1).sum()),
 "tweets": len(d), "first_time": d.tweet_created.min(), "last_time": d.tweet_created.max(),
 "same_text_other_id": int(d.text.duplicated().sum()),
 "sentiment": {k: share(v, len(d)) for k, v in d.airline_sentiment.value_counts().items()},
 "negative": len(neg), "negative_raw": int((raw.airline_sentiment == "negative").sum()),
 "reasons_raw_counts": raw[raw.negativereason != ""].negativereason.value_counts().to_dict(),
 "reasons": shares(neg),
 "airlines": {a: {"tweets": int((d.airline == a).sum()), "negative": share(((d.airline == a) & (d.airline_sentiment == "negative")).sum(), (d.airline == a).sum()),
                  "reasons": shares(neg[neg.airline == a]), "order": order(neg[neg.airline == a].negativereason)} for a in AIRLINES},
 "delta_rows_naming_jetblue": share(d[d.airline == "Delta"].text.str.contains("jetblue", case=False).sum(), (d.airline == "Delta").sum()),
 "repeated_ids_by_airline": raw[raw.tweet_id.duplicated()].airline.value_counts().to_dict(),
 "reason_confidence": {"median": round(float(neg.negativereason_confidence.median()), 3), "full_agreement": share((neg.negativereason_confidence == 1).sum(), len(neg)),
                       "below_0.5": share((neg.negativereason_confidence < .5).sum(), len(neg))},
 "reasons_only_full_agreement": shares(neg[neg.negativereason_confidence == 1]),
 "days": {day: {"tweets": int((d.day == day).sum()), "negative": len(x), "reasons": x.negativereason.value_counts().to_dict()} for day, x in neg.groupby("day")},
 "days_united": {day: {"negative": len(x), "reasons": x.negativereason.value_counts().to_dict()} for day, x in neg[neg.airline == "United"].groupby("day")},
}
# samples: random negative tweets; a text appears only once, so nothing is in both sets
OWN = {"united", "usairways", "americanair", "southwestair", "jetblue", "virginamerica", "delta"}
def clean(t):
    t = re.sub(r"@(\w+)", lambda m: m.group(0) if m.group(1).lower() in OWN else "@user", html.unescape(t))
    return re.sub(r"\s+", " ", t).strip()
pool = neg.assign(clean=neg.text.map(clean)); pool = pool[~pool.clean.str.lower().duplicated()]
s = pool.sample(N_DEV + N_TEST, random_state=SEED)
s["clean"] = s.clean.map(undo_label_words)
has = neg.text.str.contains("Cancelled Flight|Late Flight")
N["label_words_in_text"] = {"negative_tweets": share(has.sum(), len(neg)), "in_test_sample_before_repair": int(s[N_DEV:].text.str.contains("Cancelled Flight|Late Flight").sum())}
N["sampling"] = {"seed": SEED, "pool": len(pool), "dev": N_DEV, "test": N_TEST}
for name, part, pre in (("dev", s[:N_DEV], "D"), ("test", s[N_DEV:], "T")):
    part = part.assign(id=[f"{pre}{i:03d}" for i in range(1, len(part)+1)])
    recs = [{"id": r.id, "text": r.clean} for r in part.itertuples()]
    for b in range(0, len(recs), 100):  # what the AI sees: id and text, nothing else
        os.makedirs(f"data/private/{name}_input", exist_ok=True)
        json.dump(recs[b:b+100], open(f"data/private/{name}_input/{name}_{b//100+1}.json", "w"), ensure_ascii=False, indent=0)
    part[["id", "tweet_id", "airline", "day", "negativereason", "negativereason_confidence", "clean"]].to_csv(f"data/private/{name}_labels.csv", index=False)
json.dump(N, open("outputs/key_numbers.json", "w"), indent=1)
show = {k: v for k, v in N.items() if k not in ("airlines", "days", "days_united", "reasons_only_full_agreement", "reasons_raw_counts")}
print(json.dumps(show))
for a in AIRLINES: print(a, N["airlines"][a]["negative"], [(l, N["airlines"][a]["reasons"][l]["pct"]) for l in N["airlines"][a]["order"][:4]])
for k, v in N["days"].items(): print(k, v["tweets"], v["negative"], dict(list(v["reasons"].items())[:4]))
print("full agreement only", [(l, v["pct"]) for l, v in N["reasons_only_full_agreement"].items()])
