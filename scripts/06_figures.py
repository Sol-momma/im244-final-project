"""Step 6: draw the seven figures from the JSON files in outputs/.
Run: python3 scripts/06_figures.py"""
import json
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from common import LABELS, AIRLINES
from names import REASON, KIND, AIRLINE
BLUE, ORANGE, INK, GREY = "#257de0", "#f47230", "#191919", "#666666"
PURPLE, GREEN, OCHRE = "#7a4fd0", "#1a9e6e", "#c98500"  # reasons; blue and orange are used for groups of airlines or methods
TOP = {"loc": "lower center", "bbox_to_anchor": (.42, 1), "ncol": 2, "borderpad": 0}
SEQ = LinearSegmentedColormap.from_list("blue", ["#ffffff", "#cce3fd", "#84b9f3", "#257de0", "#0e3d7e"])
plt.rcParams.update({"font.family": "Arial", "font.size": 9, "text.color": INK, "axes.labelcolor": GREY, "xtick.color": GREY, "ytick.color": INK,
                     "axes.spines.top": False, "axes.spines.right": False, "axes.spines.left": False, "axes.edgecolor": "#cccccc"})
N, A, S = (json.load(open(f"outputs/{f}.json")) for f in ("key_numbers", "ai_vs_human_test", "service_detail"))
def save(f, name): f.savefig(f"outputs/figures/{name}.png", dpi=200, bbox_inches="tight"); plt.close(f)

def pairs(name, rows, one, two, label_one, label_two, xlabel, names={}, colors=(BLUE, ORANGE), legend={"loc": "center right"}):
    """Two bars for each row, with the 95% interval as a thin line."""
    f, ax = plt.subplots(figsize=(5.4, 0.33*len(rows)+0.6))
    for data, color, dy, lab in ((one, colors[0], -.19, label_one), (two, colors[1], .19, label_two)):
        for i, k in enumerate(rows):
            v = data[k]; ax.barh(i+dy, v["pct"], height=.34, color=color, label=lab if i == 0 else None)
            ax.plot([v["ci_low"], v["ci_high"]], [i+dy]*2, color=INK, lw=.9); ax.text(v["ci_high"]+.6, i+dy, f"{v['pct']}%", va="center", fontsize=8)
    ax.set_yticks(range(len(rows)), [names.get(k) or REASON.get(k) or KIND.get(k) for k in rows]); ax.invert_yaxis(); ax.tick_params(length=0)
    ax.set_xlabel(xlabel); ax.grid(axis="x", color="#eeeeee"); ax.set_axisbelow(True); ax.legend(frameon=False, **legend); save(f, name)
six = {k: v for k, v in N["reasons"].items()}
pairs("fig1_reasons", LABELS, N["airlines"]["United"]["reasons"], six, f"United ({N['airlines']['United']['negative']['count']:,} negative tweets)", f"All six airlines ({N['negative']:,})", "Share of negative tweets (%), human labels")
kinds = sorted(KIND, key=lambda k: (k == "unclear", -S["all_six_weighted"][k]["pct"]))
pairs("fig3_service_detail", kinds, S["groups"]["United"], S["groups"]["Other five"], "United (300 tweets)", "Other five airlines (300 tweets)", "Share of customer-service complaints (%), AI labels")

# The lead of customer service at United: all labels against the tweets on which all annotators agreed
UA, UF = N["airlines"]["United"]["reasons"], N["united_only_full_agreement"]; CS, LF = "Customer Service Issue", "Late Flight"
pairs("fig5_lead", ["all", "agreed"], {"all": UA[CS], "agreed": UF[CS]}, {"all": UA[LF], "agreed": UF[LF]}, "Customer service", "Late flight", "Share of United's negative tweets (%), human labels",
      names={"all": f"All labels ({UA[CS]['n']:,})", "agreed": f"All annotators agreed ({UF[CS]['n']:,})"}, colors=(PURPLE, GREEN), legend=TOP)
# Phone problems by airline: LLM labels in the sample against a word search without AI in all service complaints
W, B = S["phone_words_all_service_tweets"], {a: S["by_airline"][a]["phone_unreachable"] for a in AIRLINES}
pairs("fig6_phone", AIRLINES, B, W, "LLM label: cannot get through by phone", "Word search: tweet has a phone word", "Share of customer-service complaints (%)",
      names={a: f"{AIRLINE[a]} ({B[a]['n']}; {W[a]['n']})" for a in AIRLINES}, legend=TOP)
# Complaints per day at all six airlines
days = [d for d in N["days"] if N["days"][d]["tweets"] > 100]; f, ax = plt.subplots(figsize=(5.4, 2.1))
for k, color, dy in ((CS, PURPLE, 0), (LF, GREEN, 18), ("Cancelled Flight", OCHRE, -18)):
    y = [N["days"][d]["reasons"].get(k, 0) for d in days]; ax.plot(range(len(days)), y, color=color, lw=2, marker="o", ms=4)
    ax.text(len(days)-.85, y[-1]+dy, REASON[k], va="center", fontsize=8)
ax.set_xticks(range(len(days)), [str(int(d[-2:])) for d in days]); ax.set_xlabel("Day in February 2015"); ax.set_ylabel("Negative tweets"); ax.set_ylim(0); ax.tick_params(length=0); ax.grid(axis="y", color="#eeeeee"); ax.set_axisbelow(True); save(f, "fig7_days")

def heat(name, M, rows, cols, xlabel, ylabel, fmt, size, vmax):
    f, ax = plt.subplots(figsize=size); ax.imshow(M, cmap=SEQ, vmin=0, vmax=vmax, aspect="auto")
    for i, r in enumerate(M):
        for j, v in enumerate(r):
            if v: ax.text(j, i, fmt(v), ha="center", va="center", fontsize=8, color="white" if v > .5*vmax else INK)
    ax.set_xticks(range(len(cols)), cols); ax.set_yticks(range(len(rows)), rows); ax.xaxis.tick_top(); ax.xaxis.set_label_position("top"); ax.tick_params(length=0)
    ax.set_xticks([x-.5 for x in range(1, len(cols))], minor=True); ax.set_yticks([y-.5 for y in range(1, len(rows))], minor=True)
    ax.grid(which="minor", color="white", lw=2); ax.tick_params(which="minor", length=0); ax.spines[:].set_visible(False); ax.set_xlabel(xlabel); ax.set_ylabel(ylabel); save(f, name)
heat("fig2_airlines", [[N["airlines"][a]["reasons"][l]["pct"] for a in AIRLINES] for l in LABELS], [REASON[l] for l in LABELS], [AIRLINE[a].replace(" ", "\n") for a in AIRLINES],
     "", "", lambda v: f"{v:.1f}", (5.6, 2.9), 40)
C = A["confusion_rows_human_cols_ai"]; short = {"Customer Service Issue": "Service", "Late Flight": "Late", "Can't Tell": "Can't\ntell", "Cancelled Flight": "Cancel-\nled", "Lost Luggage": "Lost\nbag", "Bad Flight": "On\nboard",
     "Flight Booking Problems": "Book-\ning", "Flight Attendant Complaints": "Staff", "longlines": "Lines", "Damaged Luggage": "Dam.\nbag"}
heat("fig4_confusion", [[C[l][m] for m in LABELS] for l in LABELS], [REASON[l] for l in LABELS], [short[l] for l in LABELS], "AI label", "Human label", str, (5.6, 3.0), 100)
print("figures saved")
