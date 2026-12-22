"""Step 1: download the data file and check that it is the version we used.
Run: python3 scripts/01_get_data.py  (from the repository root)"""
import hashlib, os, urllib.request
URL = "https://huggingface.co/datasets/osanseviero/twitter-airline-sentiment/resolve/main/Tweets.csv"
SHA = "ea94b23f41892b290dec3330bb8cf9cb6b8bc669eaae5f3a84c40f7b0de8f15e"
OUT = "data/raw/Tweets.csv"
if not os.path.exists(OUT): urllib.request.urlretrieve(URL, OUT)
got = hashlib.sha256(open(OUT, "rb").read()).hexdigest()
if got != SHA: raise SystemExit(f"{OUT} is a different version: {got}")
print("OK", OUT)
