"""P58 charts (SAMPLE): waterfall, leakage by category, creep, rep breaches."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "outputs"
plt.rcParams.update({"figure.dpi": 150, "font.size": 9})


def _save(fig, name):
    fig.tight_layout()
    fig.savefig(OUT / name)
    plt.close(fig)
    return name


def build():
    s = json.loads((OUT / "pricing_leakage_summary_SAMPLE.json").read_text())
    names = []
    # 1 waterfall
    stages = ["List", "Promo", "Negotiated", "Override", "Realised"]
    vals = [s["list_value_pkr"], -s["promo_amt_pkr"],
            -s["negotiated_amt_pkr"], -s["override_amt_pkr"],
            s["realised_value_pkr"]]
    fig, ax = plt.subplots(figsize=(7, 4))
    cum = vals[0]
    ax.bar(0, vals[0] / 1e6, color="#2e6f4e")
    for i in range(1, 4):
        ax.bar(i, vals[i] / 1e6, bottom=cum / 1e6, color="#c0392b")
        cum += vals[i]
    ax.bar(4, vals[4] / 1e6, color="#24507a")
    ax.set_xticks(range(5)); ax.set_xticklabels(stages)
    ax.set_ylim(0, vals[0] / 1e6 * 1.06)
    ax.set_ylabel("PKR million")
    ax.set_title("Discount waterfall, Jul 2025–Jun 2026 (SAMPLE)")
    names.append(_save(fig, "discount_waterfall_SAMPLE.png"))
    # 2 leakage by category
    cats = pd.read_csv(OUT / "leakage_by_category_SAMPLE.csv")
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.barh(cats.category[::-1], cats.leakage[::-1] / 1e6, color="#c0392b")
    ax.set_xlabel("Leakage beyond policy, PKR million")
    ax.set_title("Leakage by category (SAMPLE)")
    names.append(_save(fig, "leakage_by_category_SAMPLE.png"))
    # 3 monthly creep
    m = pd.read_csv(OUT / "monthly_leakage_SAMPLE.csv")
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.plot(m.month, m.avg_negotiated_pct, marker="o", label="Avg negotiated %")
    ax.plot(m.month, m.avg_total_discount_pct, marker="s",
            label="Avg total discount %")
    ax.set_ylabel("%"); ax.legend(); plt.setp(ax.get_xticklabels(),
                                              rotation=45, ha="right")
    ax.set_title("Discount creep by month (SAMPLE)")
    names.append(_save(fig, "discount_creep_SAMPLE.png"))
    # 4 rep breach rate
    reps = pd.read_csv(OUT / "leakage_by_rep_SAMPLE.csv").sort_values(
        "breach_rate_pct")
    fig, ax = plt.subplots(figsize=(7, 4))
    colors = ["#c0392b" if r == s["worst_rep"] else "#24507a"
              for r in reps.rep_id]
    ax.barh(reps.rep_id, reps.breach_rate_pct, color=colors)
    ax.set_xlabel("Breach lines, % of rep's lines")
    ax.set_title("Approval-limit breach rate by rep (SAMPLE)")
    names.append(_save(fig, "breach_rate_by_rep_SAMPLE.png"))
    return names


if __name__ == "__main__":
    print(build())
