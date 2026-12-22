"""Step 4 (after the team fills HUMAN_label): agreement between the human labels and the AI labels.
Run: python3 scripts/04_score_manual_check.py
Reads outputs/manual_check_100.xlsx and outputs/manual_check_part1-4.xlsx, whichever have answers."""
import glob
import pandas as pd

frames = []
for path in sorted(glob.glob("outputs/manual_check_*.xlsx")):
    f = pd.read_excel(path, sheet_name="check", keep_default_na=False)
    f["human"] = f["HUMAN_label"].astype(str).str.split("｜").str[0].str.strip()
    done = f[f["human"] != ""][["review_id", "human"]]
    print(f"{path}: {len(done)} of {len(f)} filled")
    frames.append(done)
h = pd.concat(frames) if frames else pd.DataFrame(columns=["review_id", "human"])
if h.empty: raise SystemExit("No human labels yet. Fill the HUMAN_label column first.")
if h["review_id"].duplicated().any(): raise SystemExit("Some reviews are labelled in two files. Use either the single file or the four parts.")
ai = pd.read_csv("outputs/ai_labels_500.csv")
unknown = set(h["human"]) - set(ai["ai_label_final"])
if unknown: raise SystemExit(f"Unknown labels: {sorted(unknown)}")
m = h.merge(ai, on="review_id", validate="one_to_one")
same = m["human"] == m["ai_label_final"]
print(f"labelled by humans: {len(m)} of 100")
print(f"same label as the AI (after the fix): {same.sum()} of {len(m)} = {100*same.mean():.1f}%")
print("\nrows = human label, columns = AI label")
print(pd.crosstab(m["human"], m["ai_label_final"]).to_string())
