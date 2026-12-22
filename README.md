# P58 — Pricing & Discount Leakage Pack: waterfall, approval-limit breaches, recoverable margin

**Client (SAMPLE):** Sialkot Home & Living Wholesale — fictional
wholesale/retail home-goods business · **Data:** Jul 2025–Jun 2026,
12,739 order lines, 3,190 orders, 6 categories, 4 channels, 12 reps,
3 customer segments · **Status: SAMPLE delivery on DEMO data**
**Tools:** Python (pandas) · SQLite SQL · Excel live formulas ·
reportlab · matplotlib
**Deliverable:** discount waterfall (list → promo → negotiated →
manual override → realised), leakage beyond policy in PKR, breach
and below-cost analysis by category/channel/rep/segment/month, and
recoverable-margin scenarios — as CSVs + summary JSON +
`outputs/pricing_leakage_workbook_SAMPLE.xlsx` (live-formula
dashboard) + `outputs/pricing_leakage_report_SAMPLE.pdf` + 4 charts
+ rerunnable pipeline with an independent verification suite

> ⚠️ **What this is and is not.** Sialkot Home & Living Wholesale is a
> fictional company and every number comes from synthetic data
> (seed 58) with openly planted patterns: one leaking category, one
> rep breaching approval limits, promo stacking, below-cost lines and
> discount creep. This is never claimed as real client work. A real
> engagement needs the client's actual price list, cost, discount
> policy and approval limits agreed as definitions first.

I built this pack the way I would deliver it to a paying client:
every headline is computed three ways — pandas, the SQL in `sql/`
run against the SQLite database, and a plain dict-loop recomputation
in `src/checks.py` — plus hand-computed variant inputs (at-policy,
under-policy, sequential-base leakage) that catch the classic
discount-analysis mistakes.

## Business question it answers

> "We give discounts to win orders — but how much margin are we
> giving away beyond our own policy, who is giving it, and what
> would we recover if the policy were actually enforced?"

## Findings (computed from the SAMPLE data)

- **Waterfall:** list value PKR 1,170,630,002 → promo
  −PKR 39,056,089 → negotiated −PKR 51,373,779 → manual override
  −PKR 5,165,130 → realised PKR 1,075,035,003. Price realisation
  **91.83%**; margin given away PKR 95,594,999 against gross margin
  PKR 157,843,040.
- **Leakage beyond policy: PKR 11,187,075** (0.96% of list value,
  11.70% of all discount given). By stage: negotiated PKR 6,264,685,
  promo PKR 2,708,452, override PKR 2,213,937 — the negotiated stage
  is where control is weakest.
- **4,518 breach lines (35.47% of lines)** exceeded a category promo
  cap, a rep approval limit or an override maximum. Policy that a
  third of lines break is either not enforced or not realistic —
  either way it is not controlling margin.
- **Decor & Wall Art is the leaking category:** PKR 5,006,409
  leakage, 44.75% of all leakage, from 16% of lines.
- **Rep R-07 (Senior, 9% negotiated limit) is the outlier:**
  PKR 3,003,563 leakage and a 79.73% breach rate. One rep, one
  conversation, a large share of the recoverable margin.
- **Promo stacking:** 4,265 lines carry both promo and negotiated
  discount — 75.63% of promo lines. Campaigns are not replacing
  negotiation; they are being added on top of it.
- **378 lines (2.97%) sold below cost**, losing PKR 1,173,748 —
  small in count, but a pure loss no volume argument fixes.
- **Discount creep:** average negotiated discount rose from 4.09%
  (Jul–Sep 2025) to 5.40% (Apr–Jun 2026) with no policy change —
  drift, not decision.
- **Recoverable margin (stated assumptions, not a forecast):**
  capping every stage at policy recovers PKR 11,187,075
  (+7.09% on gross margin); halving breaches recovers
  PKR 5,593,537. Real recovery depends on how much discount is
  genuinely needed to hold volume — that is a commercial judgement
  the pack quantifies but does not make.

## Definitions that decide the numbers

Leakage = discount given **beyond policy** at each waterfall stage:
promo above the category cap, negotiated above the rep-role approval
limit (Junior 6%, Senior 9%, Manager 13%), override above the
rep-role maximum (Junior 1%, Senior 3%, Manager 5%) — excess % ×
price **before that stage** (sequential, not list-base). Breach line
= any stage strictly above policy. Price realisation = realised ÷
list. Below-cost = realised unit price < unit cost. Full definitions
and edge cases: `docs/method.md`.

## Structure

```
data/raw/       SAMPLE order lines + discount policy CSVs
data/processed/ SQLite DB (rebuildable, not shipped)
sql/            00 schema+enriched view, 01 waterfall, 02 leakage/
                breaches, 03 by rep/channel/segment, 04 monthly creep
src/            generate_data, metrics, data_quality, charts,
                build_workbook, build_report, checks, run_all
outputs/        summary JSON, CSVs, workbook, PDF report, 4 charts
docs/           data_dictionary.md, method.md
```

## How to rebuild

```bash
python src/run_all.py
```

Generates the SAMPLE data (seed 58), builds the SQLite database from
`sql/00_schema.sql`, computes waterfall/leakage/breakdowns, runs
data-quality rules, writes CSVs/JSON/charts/workbook/report, then
runs the verification suite.

## Honesty notes

- SAMPLE synthetic data, fictional company; never real client work.
- Planted patterns are stated openly; finding them proves the method
  detects them, not that any real business has them.
- Scenarios assume volume held constant; enforcing caps could lose
  some orders — recoverable margin is an upper bound, labelled so.
- Cost is a single unit cost per line; no rebates, freight, returns
  or payment-term discounts in this SAMPLE.
