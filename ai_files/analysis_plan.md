# Plan fixed before the AI labelled the 500 test tweets

Written on 2026-12-22 and committed before the test run.

- Data: one row per tweet_id (14,485 tweets). For a repeated ID, keep the row with the highest annotator agreement.
- Samples: random negative tweets, seed 20150224. 100 for tuning (D001-D100), 500 for the test (T001-T500), no overlap.
- Tuning: prompt v1 agreed with the human label on 68 of 100, v2 on 75 of 100. v2 was written after reading v1's errors on the same 100 tweets, so 75% is not an independent result. Between v1 and v2 the words that the public file had replaced by label names were also changed back.
- Test: prompt v2, one run, five agents with 100 tweets each. The answers are saved and hashed before they are compared with the human labels.
- Measures: agreement, Cohen's kappa, precision and recall for each reason, confusion matrix, 95% intervals (Wilson; bootstrap for kappa).
- Question for the decision: is the most common reason the same with AI labels as with human labels?
- No change to the prompt, the labels or the answers after seeing the test result.
- "Human" means Crowdflower's paid annotators, not our team.

# Second plan: what is behind "Customer Service Issue"?

Written and committed on 2026-12-22 before the AI labelled these tweets.

- Tweets: unique negative tweets whose human label is Customer Service Issue (681 for United, 2,201 for the other five airlines).
- Claude read 40 pilot tweets and wrote nine categories. The pilot tweets are not counted.
- Random samples: 300 for United and 300 for the other five airlines, seed 20150225. The figure for all six airlines weights the two groups by their real size.
- Labelled once with prompt `service_detail_v1.md` by six agents with 100 tweets each, same rules as before (id and text only).
- Checks: (a) a seventh agent labels 120 of the 600 again without seeing the first answers, which measures consistency, not truth; (b) a word search for phone complaints is compared with phone_unreachable. There are no human labels at this level, and no person has checked these labels.
