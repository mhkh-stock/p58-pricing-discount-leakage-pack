# P58 Documentation (SAMPLE)

## What this pack is
A pricing & discount-leakage analysis for a fictional wholesale/
retail business (Sialkot Home & Living Wholesale), Jul 2025–Jun 2026,
12,739 synthetic order lines (seed 58). It demonstrates the method a
client would receive on their own order-line extract.

## Pipeline
`python src/run_all.py` runs, in order: generate_data (seeded SAMPLE
CSV) → metrics (SQLite DB from sql/00_schema.sql, waterfall, leakage,
breakdowns, scenarios, summary JSON + CSVs) → data_quality (18 rules
as code) → charts (4 PNG) → build_workbook (live-formula xlsx) →
build_report (PDF) → checks (independent verification; count recorded
in the summary, workbook/report rebuilt, checks re-run).

## Key outputs
- outputs/pricing_leakage_summary_SAMPLE.json — headline numbers
- outputs/discount_waterfall_SAMPLE.csv, monthly_leakage_SAMPLE.csv,
  leakage_by_{category,channel,rep,segment}_SAMPLE.csv,
  data_quality_SAMPLE.csv
- outputs/pricing_leakage_workbook_SAMPLE.xlsx — Dashboard (live
  formulas), Monthly, By category/rep/channel/segment, Waterfall,
  Notes & definitions
- outputs/pricing_leakage_report_SAMPLE.pdf + 4 chart PNGs

## Definitions
See docs/method.md (leakage, breach, realisation, scenarios) and
docs/data_dictionary.md (every raw column). Package tiers:
PACKAGE-NOTE.md. Data provenance: data/README.md.

## Honesty
SAMPLE synthetic data, fictional company, planted patterns stated in
README.md. Never real client work. Scenarios are stated assumptions
with volume held constant, not forecasts.
