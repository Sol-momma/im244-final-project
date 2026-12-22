"""Compare the course file with the public Amazon Reviews 2023 file (category Subscription_Boxes).
Run: python3 scripts/08_check_source.py PATH/Subscription_Boxes.jsonl.gz
Download the public file first from the URL below. It has review text and user IDs: keep it out of git.
Writes only counts and hashes to outputs/source_check.json."""
import hashlib, json, os, sys
from collections import Counter
import pandas as pd

URL = "https://mcauleylab.ucsd.edu/public_datasets/data/amazon_2023/raw/review_categories/Subscription_Boxes.jsonl.gz"
RAW = os.environ.get("IM244_RAW", "data/raw/IM244 amazon 16205 reviews.xlsx")
if len(sys.argv) != 2: raise SystemExit(__doc__ + "\n" + URL)
PUBLIC = sys.argv[1]
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()

# keep_default_na=False: three reviews say only "None", "n/a" or "NA", which pandas would read as empty
course = pd.read_excel(RAW, sheet_name="Reviews", keep_default_na=False).astype({"title": str, "text": str})
public = pd.read_json(PUBLIC, lines=True, dtype={"title": str, "text": str})
public["date"] = pd.to_datetime(public["timestamp"], unit="ms").dt.strftime("%Y-%m-%d")

KEY = ["user_id", "asin", "rating"]
ALL = KEY + ["parent_asin", "title", "text", "date", "helpful_vote", "verified_purchase"]
rows = lambda d, cols: list(d[cols].itertuples(index=False, name=None))
c, p = Counter(rows(course, ALL)), Counter(rows(public, ALL))
only_public = p - c
text_at = ALL.index("text")
result = {
    "public_url": URL, "public_sha256": sha(PUBLIC), "course_sha256": sha(RAW),
    "fields_compared": ALL,
    "course_rows": len(course), "public_rows": len(public),
    "course_rows_found_in_public": sum((c & p).values()),
    "course_rows_not_in_public": sum((c - p).values()),
    "public_rows_not_in_course": sum(only_public.values()),
    "public_rows_not_in_course_with_blank_text": sum(n for r, n in only_public.items() if not r[text_at].strip()),
    "distinct_user_asin_rating_in_course": len(set(rows(course, KEY))),
    "distinct_user_asin_rating_in_both": len(set(rows(course, KEY)) & set(rows(public, KEY))),
    "course_columns_not_in_public": [x for x in course.columns if x not in public.columns],
}
json.dump(result, open("outputs/source_check.json", "w"), indent=1)
print(json.dumps(result, indent=1))
