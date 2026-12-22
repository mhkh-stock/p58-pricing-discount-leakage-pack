"""Data-quality rules as code over the SAMPLE raw lines (P58)."""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent


def run():
    d = pd.read_csv(ROOT / "data/raw/order_lines_SAMPLE.csv")
    rules = [
        ("line_id unique", d.line_id.is_unique),
        ("no nulls", not d.isna().any().any()),
        ("qty positive", bool((d.qty > 0).all())),
        ("list price positive", bool((d.list_unit_price_pkr > 0).all())),
        ("cost positive", bool((d.unit_cost_pkr > 0).all())),
        ("promo pct in [0,100)", bool(d.promo_discount_pct.between(0, 99.99).all())),
        ("negotiated pct in [0,100)", bool(d.negotiated_discount_pct.between(0, 99.99).all())),
        ("override pct in [0,100)", bool(d.override_discount_pct.between(0, 99.99).all())),
        ("12 months present", d.month.nunique() == 12),
        ("months in window", bool(d.month.between("2025-07", "2026-06").all())),
        ("6 categories", d.category.nunique() == 6),
        ("4 channels", d.channel.nunique() == 4),
        ("3 segments", d.segment.nunique() == 3),
        ("12 reps", d.rep_id.nunique() == 12),
        ("limits consistent per rep",
         bool((d.groupby("rep_id").negotiated_limit_pct.nunique() == 1).all())),
        ("promo cap consistent per category",
         bool((d.groupby("category").promo_cap_pct.nunique() == 1).all())),
        ("order_date month matches month",
         bool((d.order_date.str[:7] == d.month).all())),
        ("lines in 8000..15000", 8000 <= len(d) <= 15000),
    ]
    out = pd.DataFrame(rules, columns=["rule", "passed"])
    out.to_csv(ROOT / "outputs/data_quality_SAMPLE.csv", index=False)
    return out


if __name__ == "__main__":
    r = run()
    print(f"{int(r.passed.sum())}/{len(r)} rules pass")
