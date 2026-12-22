"""Generate SAMPLE order-line data for P58 (seed 58, deterministic).

Fictional business: Sialkot Home & Living Wholesale. 12 months
2025-07..2026-06 of order lines with a three-stage discount waterfall
(promo -> negotiated -> manual override), rep approval limits by role,
category promo caps, unit cost, channel, category, rep, segment.

Planted patterns (stated openly, this is SAMPLE data):
  * Decor & Wall Art leaks: higher negotiated + override discounts.
  * Rep R-07 (Senior) routinely breaches the negotiated approval limit.
  * Promo stacking: promo lines often also get negotiated discount.
  * Some lines sell below cost, concentrated where discounts stack.
  * Discount creep: negotiated discounts drift up month by month.
"""
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
SEED = 58
MONTHS = [f"{y}-{m:02d}" for y, m in
          [(2025, m) for m in range(7, 13)] + [(2026, m) for m in range(1, 7)]]

CATEGORIES = {  # name: (median list price PKR, cost ratio, promo cap %, weight)
    "Kitchenware": (2400, 0.74, 10.0, 0.22),
    "Bedding & Linen": (5200, 0.78, 12.0, 0.20),
    "Furniture": (18500, 0.82, 8.0, 0.14),
    "Lighting": (6800, 0.76, 10.0, 0.15),
    "Decor & Wall Art": (4600, 0.72, 10.0, 0.16),
    "Bath & Storage": (3100, 0.80, 10.0, 0.13),
}
CHANNELS = ["Wholesale Distributor", "Retail Chain",
            "Online Marketplace", "Direct Showroom"]
CHANNEL_W = [0.42, 0.27, 0.18, 0.13]
SEGMENTS = ["A-Key Account", "B-Regular", "C-Small Trader"]
SEGMENT_W = [0.18, 0.47, 0.35]
# rep_id, role, negotiated approval limit %, override policy max %
REPS = ([(f"R-{i:02d}", "Junior", 6.0, 1.0) for i in range(1, 6)] +
        [(f"R-{i:02d}", "Senior", 9.0, 3.0) for i in range(6, 11)] +
        [(f"R-{i:02d}", "Manager", 13.0, 5.0) for i in range(11, 13)])
LEAK_CATEGORY = "Decor & Wall Art"
BREACH_REP = "R-07"


def generate():
    rng = np.random.default_rng(SEED)
    rows = []
    line_id = 0
    for mi, month in enumerate(MONTHS):
        n = int(rng.integers(980, 1180))
        cats = rng.choice(list(CATEGORIES), size=n,
                          p=[v[3] for v in CATEGORIES.values()])
        chans = rng.choice(CHANNELS, size=n, p=CHANNEL_W)
        segs = rng.choice(SEGMENTS, size=n, p=SEGMENT_W)
        rep_idx = rng.integers(0, len(REPS), size=n)
        creep = mi * 0.18  # pp/month negotiated-discount creep
        for i in range(n):
            line_id += 1
            cat = cats[i]
            median_price, cost_ratio, promo_cap, _ = CATEGORIES[cat]
            rep_id, role, neg_limit, ovr_max = REPS[rep_idx[i]]
            list_price = round(float(median_price *
                                     rng.lognormal(0, 0.45)), 2)
            qty = int(max(1, rng.lognormal(2.2, 0.9)))
            unit_cost = round(list_price * cost_ratio *
                              float(rng.normal(1.0, 0.05)), 2)
            # --- promo stage: ~45% of lines, sometimes above cap ---
            if rng.random() < 0.45:
                promo = float(rng.normal(promo_cap * 0.75, 3.0))
                if rng.random() < 0.08:  # campaign overshoot past cap
                    promo = promo_cap + float(rng.uniform(0.5, 5.0))
                promo = float(np.clip(promo, 0.5, 30.0))
            else:
                promo = 0.0
            # --- negotiated stage: creep + segment + stacking + leaks ---
            base = {"A-Key Account": 4.5, "B-Regular": 3.0,
                    "C-Small Trader": 1.8}[segs[i]]
            neg = base + creep + float(rng.normal(0, 1.6))
            if promo > 0 and rng.random() < 0.55:  # promo stacking
                neg += float(rng.uniform(1.0, 3.5))
            if cat == LEAK_CATEGORY:
                neg += float(rng.uniform(3.0, 8.0))
            if rep_id == BREACH_REP:
                neg += float(rng.uniform(3.0, 8.0))
            neg = float(np.clip(neg, 0.0, 28.0))
            if rng.random() < 0.30 and cat != LEAK_CATEGORY \
                    and rep_id != BREACH_REP:
                neg = 0.0  # many lines take no negotiated discount
            # --- manual override stage: rarer, leakier in Decor/R-07 ---
            p_ovr = 0.10
            if cat == LEAK_CATEGORY:
                p_ovr = 0.30
            if rep_id == BREACH_REP:
                p_ovr = max(p_ovr, 0.35)
            if rng.random() < p_ovr:
                ovr = float(np.clip(rng.normal(2.5, 1.8), 0.2, 12.0))
                if cat == LEAK_CATEGORY or rep_id == BREACH_REP:
                    ovr += float(rng.uniform(0.5, 3.5))
            else:
                ovr = 0.0
            rows.append({
                "line_id": f"L{line_id:06d}",
                "order_id": f"ORD-{month.replace('-', '')}-{i // 4 + 1:04d}",
                "month": month,
                "order_date": f"{month}-{int(rng.integers(1, 29)):02d}",
                "category": cat, "channel": chans[i], "segment": segs[i],
                "rep_id": rep_id, "rep_role": role,
                "negotiated_limit_pct": neg_limit,
                "override_max_pct": ovr_max,
                "promo_cap_pct": promo_cap,
                "qty": qty,
                "list_unit_price_pkr": list_price,
                "unit_cost_pkr": unit_cost,
                "promo_discount_pct": round(promo, 2),
                "negotiated_discount_pct": round(neg, 2),
                "override_discount_pct": round(ovr, 2),
            })
    df = pd.DataFrame(rows)
    raw = ROOT / "data" / "raw"
    raw.mkdir(parents=True, exist_ok=True)
    df.to_csv(raw / "order_lines_SAMPLE.csv", index=False)
    policy = pd.DataFrame(
        [{"scope": "category_promo_cap", "key": k,
          "limit_pct": v[2]} for k, v in CATEGORIES.items()] +
        [{"scope": "rep_negotiated_limit", "key": r[1], "limit_pct": r[2]}
         for r in [REPS[0], REPS[5], REPS[10]]] +
        [{"scope": "rep_override_max", "key": r[1], "limit_pct": r[3]}
         for r in [REPS[0], REPS[5], REPS[10]]])
    policy.to_csv(raw / "discount_policy_SAMPLE.csv", index=False)
    return {"lines": len(df), "months": len(MONTHS)}


if __name__ == "__main__":
    print(generate())
