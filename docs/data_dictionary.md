# Data dictionary — P58 (SAMPLE)

## order_lines_SAMPLE.csv (one row per order line)
| Column | Meaning |
|---|---|
| line_id | Unique line identifier (L000001…) |
| order_id | Order the line belongs to |
| month | Order month, YYYY-MM (2025-07..2026-06) |
| order_date | Order date within the month |
| category | Kitchenware / Bedding & Linen / Furniture / Lighting / Decor & Wall Art / Bath & Storage |
| channel | Wholesale Distributor / Retail Chain / Online Marketplace / Direct Showroom |
| segment | A-Key Account / B-Regular / C-Small Trader |
| rep_id / rep_role | Sales rep and role (Junior / Senior / Manager) |
| negotiated_limit_pct | Rep-role approval limit for negotiated discount % |
| override_max_pct | Rep-role maximum manual override % |
| promo_cap_pct | Category promo cap % |
| qty | Units on the line |
| list_unit_price_pkr | List price per unit, PKR |
| unit_cost_pkr | Cost per unit, PKR |
| promo_discount_pct | Stage 1 discount %, on list price |
| negotiated_discount_pct | Stage 2 discount %, on post-promo price |
| override_discount_pct | Stage 3 discount %, on post-negotiated price |

## discount_policy_SAMPLE.csv
scope (category_promo_cap / rep_negotiated_limit / rep_override_max),
key (category or role), limit_pct.

## Derived (metrics.enrich / SQL enriched view)
list_value, promo_amt, negotiated_amt, override_amt, realised_value,
cost_value, gross_margin, margin_given_away, leakage (total and by
stage), is_breach, is_below_cost, is_stacked, total_discount_pct.
Definitions: method.md.
