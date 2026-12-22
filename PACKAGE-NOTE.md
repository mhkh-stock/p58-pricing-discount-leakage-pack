# P58 — Package Note (Fiverr-ready)

**Gig title:** I will build your pricing & discount leakage pack — discount waterfall, approval-limit breaches, below-cost lines and recoverable margin, verified three ways

**What the client gets:** from their order-line extract (list price,
promo/negotiated/override discounts, cost, rep, category, channel,
segment) plus their discount policy: a sequential discount waterfall,
leakage beyond policy in PKR by stage, breach lines and rates,
below-cost lines, price realisation, breakdowns by category /
channel / rep / segment / month, promo-stacking and discount-creep
checks, and recoverable-margin scenarios — as a live-formula Excel
workbook, a PDF report with charts, tidy CSVs, SQL that recomputes
every headline, and a rerunnable pipeline with a verification suite.

**Honest note (in the repo, stated plainly):** this is a sample
delivery on synthetic data — Sialkot Home & Living Wholesale, a
fictional business, 12,739 order lines (seed 58), planted patterns
stated openly. The skill and method are real, the business is not.
The sample proves the method works: leakage PKR 11,187,075 found and
attributed by stage/category/rep, 4,518 breach lines, Decor & Wall
Art carrying 44.75% of leakage, rep R-07 at a 79.73% breach rate,
378 below-cost lines, creep from 4.09% to 5.40% average negotiated
discount, and recoverable-margin scenarios with assumptions stated.

## Tiers (Hashir's band)

| Tier | Price | Delivery | Includes |
|---|---|---|---|
| Basic | $20 | 2 days | Discount waterfall + leakage beyond policy + breach/below-cost counts from the client's extract: tidy CSVs, definitions sheet, reconciliation check |
| Standard | $65 | 4 days | Everything in Basic + breakdowns by category/channel/rep/segment/month, stacking & creep checks, live-formula Excel workbook, PDF report + charts, SQL recomputation of headlines |
| Premium | $140 | 6 days | Everything in Standard + recoverable-margin scenarios, data-quality rules as code, rerunnable pipeline + verification suite for monthly refresh, and 1 revision round |

**What's NOT included:** access to production ERP/POS systems or
credentials handling — work runs on an extract the client exports;
setting their pricing policy for them (caps and approval limits are
agreed as definitions first); forecasting volume response to tighter
discounts; fixing upstream billing data beyond the extract shape.

**Delivery time note:** counts from the day the client shares the
order-line extract and confirms the policy definitions that decide
the numbers — promo caps, approval limits by role, what counts as
leakage — not from order placement.

**Proof this service works:** this repo's SAMPLE — waterfall identity
exact, leakage recomputed independently by dict-loop, SQL and pandas,
group breakdowns reconciled row by row, hand-computed variant inputs
(at-policy, sequential-base) checked, workbook formulas live,
headline numbers in the docs machine-checked against the computed
summary, data-quality rules as code over every raw row.
