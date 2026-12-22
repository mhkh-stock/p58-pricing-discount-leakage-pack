"""P58 metrics: discount waterfall, leakage, breaches, scenarios (SAMPLE).

Definitions (docs/method.md):
  Waterfall per line, sequential on the running price:
    list value -> promo -> negotiated -> override -> realised value.
  Leakage (PKR) = discount given BEYOND policy at each stage:
    excess_stage = max(0, actual_pct - policy_pct)/100 * price_before_stage
    summed over the three stages. Policy: category promo cap, rep-role
    negotiated approval limit, rep-role override maximum.
  Breach line = any stage pct strictly above its policy pct.
  Price realisation % = realised value / list value.
  Margin given away = list value - realised value.
  Below-cost line = realised unit price < unit cost.
Scenarios (stated assumptions, not forecasts):
  S1 cap-at-policy: every stage capped at policy; recoverable = leakage.
  S2 halve-breaches: half of leakage recovered (behavioural haircut).
"""
import json
import sqlite3
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent


def enrich(df):
    d = df.copy()
    d["list_value"] = d.qty * d.list_unit_price_pkr
    d["promo_amt"] = d.list_value * d.promo_discount_pct / 100
    after_promo = d.list_value - d.promo_amt
    d["negotiated_amt"] = after_promo * d.negotiated_discount_pct / 100
    after_neg = after_promo - d.negotiated_amt
    d["override_amt"] = after_neg * d.override_discount_pct / 100
    d["realised_value"] = after_neg - d.override_amt
    d["cost_value"] = d.qty * d.unit_cost_pkr
    d["gross_margin"] = d.realised_value - d.cost_value
    d["margin_given_away"] = d.list_value - d.realised_value
    d["realised_unit_price"] = d.realised_value / d.qty
    d["leak_promo"] = (d.promo_discount_pct - d.promo_cap_pct).clip(lower=0) \
        / 100 * d.list_value
    d["leak_negotiated"] = (d.negotiated_discount_pct
                            - d.negotiated_limit_pct).clip(lower=0) \
        / 100 * after_promo
    d["leak_override"] = (d.override_discount_pct
                          - d.override_max_pct).clip(lower=0) \
        / 100 * after_neg
    d["leakage"] = d.leak_promo + d.leak_negotiated + d.leak_override
    d["is_breach"] = ((d.promo_discount_pct > d.promo_cap_pct) |
                      (d.negotiated_discount_pct > d.negotiated_limit_pct) |
                      (d.override_discount_pct > d.override_max_pct))
    d["is_below_cost"] = d.realised_unit_price < d.unit_cost_pkr
    d["is_stacked"] = (d.promo_discount_pct > 0) & \
                      (d.negotiated_discount_pct > 0)
    d["total_discount_pct"] = 100 * d.margin_given_away / d.list_value
    return d


def leakage_one(list_value, promo, promo_cap, neg, neg_limit, ovr, ovr_max):
    """Hand-checkable single-line leakage (used by variant tests)."""
    after_promo = list_value * (1 - promo / 100)
    after_neg = after_promo * (1 - neg / 100)
    return (max(0.0, promo - promo_cap) / 100 * list_value
            + max(0.0, neg - neg_limit) / 100 * after_promo
            + max(0.0, ovr - ovr_max) / 100 * after_neg)


def _group(d, col):
    g = d.groupby(col).agg(
        lines=("line_id", "count"), list_value=("list_value", "sum"),
        realised_value=("realised_value", "sum"),
        margin_given_away=("margin_given_away", "sum"),
        leakage=("leakage", "sum"), breaches=("is_breach", "sum"),
        below_cost_lines=("is_below_cost", "sum"),
        gross_margin=("gross_margin", "sum")).reset_index()
    g["price_realisation_pct"] = 100 * g.realised_value / g.list_value
    g["leakage_pct_of_list"] = 100 * g.leakage / g.list_value
    g["breach_rate_pct"] = 100 * g.breaches / g.lines
    return g.sort_values("leakage", ascending=False)


def build():
    df = pd.read_csv(ROOT / "data/raw/order_lines_SAMPLE.csv")
    d = enrich(df)
    out = ROOT / "outputs"
    out.mkdir(parents=True, exist_ok=True)
    # SQLite DB from sql/00_schema.sql (rebuildable, not shipped)
    proc = ROOT / "data" / "processed"
    proc.mkdir(parents=True, exist_ok=True)
    db = proc / "sialkot_home_living_SAMPLE.db"
    if db.exists():
        db.unlink()
    con = sqlite3.connect(db)
    con.executescript((ROOT / "sql/00_schema.sql").read_text())
    df.to_sql("order_lines", con, if_exists="append", index=False)
    pd.read_csv(ROOT / "data/raw/discount_policy_SAMPLE.csv").to_sql(
        "discount_policy", con, if_exists="append", index=False)
    con.commit(); con.close()

    monthly = _group(d, "month").sort_values("month")
    monthly["avg_negotiated_pct"] = d.groupby("month")[
        "negotiated_discount_pct"].mean().values
    monthly["avg_total_discount_pct"] = 100 * monthly.margin_given_away \
        / monthly.list_value
    monthly.to_csv(out / "monthly_leakage_SAMPLE.csv", index=False)
    cats = _group(d, "category"); cats.to_csv(
        out / "leakage_by_category_SAMPLE.csv", index=False)
    chans = _group(d, "channel"); chans.to_csv(
        out / "leakage_by_channel_SAMPLE.csv", index=False)
    reps = _group(d, "rep_id")
    reps = reps.merge(d.groupby("rep_id")[["rep_role",
                      "negotiated_limit_pct"]].first().reset_index(),
                      on="rep_id")
    reps.to_csv(out / "leakage_by_rep_SAMPLE.csv", index=False)
    segs = _group(d, "segment"); segs.to_csv(
        out / "leakage_by_segment_SAMPLE.csv", index=False)

    wf = pd.DataFrame([
        ("List value", d.list_value.sum()),
        ("Less: promo discount", -d.promo_amt.sum()),
        ("Less: negotiated discount", -d.negotiated_amt.sum()),
        ("Less: manual override", -d.override_amt.sum()),
        ("Realised value", d.realised_value.sum()),
        ("Less: cost of goods", -d.cost_value.sum()),
        ("Gross margin", d.gross_margin.sum()),
    ], columns=["stage", "pkr"])
    wf.to_csv(out / "discount_waterfall_SAMPLE.csv", index=False)

    stacked = d[d.is_stacked]
    first3 = monthly.head(3); last3 = monthly.tail(3)
    summary = {
        "business": "Sialkot Home & Living Wholesale (SAMPLE, fictional)",
        "period": "2025-07..2026-06",
        "lines": int(len(d)), "orders": int(d.order_id.nunique()),
        "list_value_pkr": round(float(d.list_value.sum()), 2),
        "promo_amt_pkr": round(float(d.promo_amt.sum()), 2),
        "negotiated_amt_pkr": round(float(d.negotiated_amt.sum()), 2),
        "override_amt_pkr": round(float(d.override_amt.sum()), 2),
        "realised_value_pkr": round(float(d.realised_value.sum()), 2),
        "cost_value_pkr": round(float(d.cost_value.sum()), 2),
        "gross_margin_pkr": round(float(d.gross_margin.sum()), 2),
        "margin_given_away_pkr": round(float(d.margin_given_away.sum()), 2),
        "price_realisation_pct": round(
            100 * float(d.realised_value.sum() / d.list_value.sum()), 2),
        "leakage_pkr": round(float(d.leakage.sum()), 2),
        "leak_promo_pkr": round(float(d.leak_promo.sum()), 2),
        "leak_negotiated_pkr": round(float(d.leak_negotiated.sum()), 2),
        "leak_override_pkr": round(float(d.leak_override.sum()), 2),
        "leakage_pct_of_list": round(
            100 * float(d.leakage.sum() / d.list_value.sum()), 2),
        "leakage_pct_of_margin_given_away": round(
            100 * float(d.leakage.sum() / d.margin_given_away.sum()), 2),
        "breach_lines": int(d.is_breach.sum()),
        "breach_rate_pct": round(100 * float(d.is_breach.mean()), 2),
        "below_cost_lines": int(d.is_below_cost.sum()),
        "below_cost_rate_pct": round(100 * float(d.is_below_cost.mean()), 2),
        "below_cost_loss_pkr": round(
            float(-d.loc[d.is_below_cost, "gross_margin"].sum()), 2),
        "stacked_lines": int(d.is_stacked.sum()),
        "stacked_share_of_promo_lines_pct": round(
            100 * float(len(stacked) / max(1, (d.promo_discount_pct > 0)
                                          .sum())), 2),
        "worst_category": str(cats.iloc[0].category),
        "worst_category_leakage_pkr": round(float(cats.iloc[0].leakage), 2),
        "worst_category_leakage_share_pct": round(
            100 * float(cats.iloc[0].leakage / d.leakage.sum()), 2),
        "worst_rep": str(reps.iloc[0].rep_id),
        "worst_rep_leakage_pkr": round(float(reps.iloc[0].leakage), 2),
        "worst_rep_breach_rate_pct": round(
            float(reps.iloc[0].breach_rate_pct), 2),
        "avg_negotiated_pct_first3m": round(
            float(first3.avg_negotiated_pct.mean()), 2),
        "avg_negotiated_pct_last3m": round(
            float(last3.avg_negotiated_pct.mean()), 2),
        "scenario_cap_at_policy_recoverable_pkr": round(
            float(d.leakage.sum()), 2),
        "scenario_halve_breaches_recoverable_pkr": round(
            float(d.leakage.sum()) / 2, 2),
        "scenario_cap_margin_uplift_pct": round(
            100 * float(d.leakage.sum() / d.gross_margin.sum()), 2),
    }
    (out / "pricing_leakage_summary_SAMPLE.json").write_text(
        json.dumps(summary, indent=2) + "\n")
    return summary


if __name__ == "__main__":
    print(json.dumps(build(), indent=2))
