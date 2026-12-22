# Data

Twitter US Airline Sentiment (Crowdflower / Figure Eight): tweets sent to US airlines in February 2015, with sentiment and complaint reason labelled by paid annotators.

- Public page: https://www.kaggle.com/datasets/crowdflower/twitter-airline-sentiment (CC BY-NC-SA 4.0)
- File we used: https://huggingface.co/datasets/osanseviero/twitter-airline-sentiment/resolve/main/Tweets.csv
- SHA-256: `ea94b23f41892b290dec3330bb8cf9cb6b8bc669eaae5f3a84c40f7b0de8f15e`
- Get it with `python3 scripts/01_get_data.py`. It is saved as `data/raw/Tweets.csv`.

The file has tweet text, account names and locations, so it is not in git. `data/private/` holds the samples with text and is not in git either.

Problems we found in the file: 155 repeated tweet IDs, 2,218 of the 2,222 "Delta" tweets name JetBlue, and "late" and "cancel" were replaced by "Late Flight" and "Cancelled Flight" inside the text. `scripts/common.py` handles the first and the last.

Licence: CC BY-NC-SA 4.0. You may share the data for non-commercial use if you credit Figure Eight (Crowdflower), link to the page above, and use the same licence for changed versions.
