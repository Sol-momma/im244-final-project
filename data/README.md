# Data

- File: `IM244 amazon 16205 reviews.xlsx` (sheet `Reviews`, 16,205 rows, 13 columns).
- Where it came from: the attachment of IM244 Assignment 1 (Conversational Analytics) on the YZU course Portal, `IM244 assignment.zip`.
- Original source: Amazon Reviews 2023, category Subscription_Boxes (McAuley Lab, https://amazon-reviews-2023.github.io/). Cite Hou et al. (2024), arXiv:2403.03952.
- How we know: `scripts/08_check_source.py` compared the two files on 2026-12-22. All 16,205 rows are in the public file (16,216 rows) with the same user, product, stars, title, text, date, helpful votes and purchase flag. The other 11 public reviews have no text. The course file adds `review_id`, `vader_compound`, `vader_label` and `mentions_cancel`. Result: `outputs/source_check.json`.
- Public file: https://mcauleylab.ucsd.edu/public_datasets/data/amazon_2023/raw/review_categories/Subscription_Boxes.jsonl.gz
- Licence: none. The maintainers write that they "are not in a position to assign a license to this dataset" and shared it "primarily for research purposes" (https://huggingface.co/datasets/McAuley-Lab/Amazon-Reviews-2023/discussions/1).
- SHA-256: `64b1ebda49f03f518bf9158e803afc3b2f2a06bbb4f59ce2f930349fe30cda10`

It contains user IDs and review text, and it has no formal licence, so it is not in git. Put it in `data/raw/` with the same file name, or set `IM244_RAW` to its path (`07_make_zip.py` needs the copy in `data/raw/`).
