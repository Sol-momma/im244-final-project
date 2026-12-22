"""Step 4: draw customer-service complaints for a finer AI labelling.
Run: python3 scripts/04_sample_service.py
Population: unique negative tweets whose human label is Customer Service Issue. 40 pilot tweets (to design the
categories), then 300 for United and 300 for the other five airlines, plus 120 of these 600 for a second reading."""
import json, os
from common import *
SEED = 20150225
d = dedupe(load_raw()); x = d[d.negativereason == "Customer Service Issue"].copy()
x["clean"] = x.text.map(clean).map(undo_label_words); x = x[~x.clean.str.lower().duplicated()]
seen = set(pd.read_csv("data/private/dev_labels.csv", dtype=str).tweet_id)
x["group"] = (x.airline == "United").map({True: "United", False: "Other five"})
pool = x[~x.tweet_id.isin(seen)]
pilot = pool.sample(40, random_state=SEED); pool = pool.drop(pilot.index)
s = pd.concat([pool[pool.group == g].sample(300, random_state=SEED) for g in ("United", "Other five")]).sample(frac=1, random_state=SEED)
s["id"] = [f"S{i:03d}" for i in range(1, 601)]; pilot["id"] = [f"P{i:02d}" for i in range(1, 41)]
again = s.sample(120, random_state=SEED + 1)
os.makedirs("data/private/service_input", exist_ok=True)
def save(name, t): json.dump([{"id": r.id, "text": r.clean} for r in t.itertuples()], open(f"data/private/service_input/{name}.json", "w"), ensure_ascii=False, indent=0)
save("pilot", pilot); save("again", again)
for b in range(6): save(f"main_{b+1}", s[b*100:b*100+100])
s[["id", "tweet_id", "airline", "group", "day", "negativereason_confidence", "clean"]].to_csv("data/private/service_sample.csv", index=False)
info = {"seed": SEED, "population": x.groupby("group").size().to_dict(), "sample": s.groupby("group").size().to_dict(), "pilot": 40, "read_twice": 120}
json.dump(info, open("outputs/service_sample.json", "w"), indent=1); print(info)
