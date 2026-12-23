"""Shared by the numbered scripts: loading, removing duplicates, and 95% intervals."""
import html, math, os, re
import pandas as pd
RAW = "data/raw/Tweets.csv"  # the downloaded file; the zip has data/submission/ instead, and it gives the same numbers
if not os.path.exists(RAW): RAW = "data/submission/Tweets_submission.csv"
LABELS = ["Customer Service Issue", "Late Flight", "Can't Tell", "Cancelled Flight", "Lost Luggage", "Bad Flight",
          "Flight Booking Problems", "Flight Attendant Complaints", "longlines", "Damaged Luggage"]
AIRLINES = ["United", "US Airways", "American", "Southwest", "Delta", "Virgin America"]

def load_raw():
    d = pd.read_csv(RAW, dtype=str, keep_default_na=False)  # tweet_id is too long for a float
    for c in ("airline_sentiment_confidence", "negativereason_confidence"): d[c] = pd.to_numeric(d[c])
    d["day"] = d["tweet_created"].str[:10]
    return d

def dedupe(d):
    """One row per tweet_id. Keep the row the paid annotators agreed on most; if tied, the first in the file."""
    s = d.sort_values(["airline_sentiment_confidence", "negativereason_confidence"], ascending=False, kind="stable")
    return s.drop_duplicates("tweet_id").sort_index()

def undo_label_words(t):
    """The public file has 'late' replaced by 'Late Flight' and 'cancel' by 'Cancelled Flight', even inside words
    ('reLate Flightd', 'Cancelled Flightled'). That puts label names into the text, so change them back."""
    return t.replace("Cancelled Flight", "cancel").replace("Late Flight", "late")

def wilson(k, n, z=1.959964):
    p = k / n; c = p + z*z/(2*n); h = z*math.sqrt(p*(1-p)/n + z*z/(4*n*n)); q = 1 + z*z/n
    return round(float(100*(c-h)/q), 1), round(float(100*(c+h)/q), 1)

def share(k, n):
    lo, hi = wilson(k, n)
    return {"count": int(k), "n": int(n), "pct": round(float(100*k/n), 1), "ci_low": lo, "ci_high": hi}

OWN = {"united", "usairways", "americanair", "southwestair", "jetblue", "virginamerica", "delta"}
def clean(t):
    t = re.sub(r"@(\w+)", lambda m: m.group(0) if m.group(1).lower() in OWN else "@user", html.unescape(t))
    return re.sub(r"\s+", " ", t).strip()
