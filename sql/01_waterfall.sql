-- Discount waterfall totals (PKR).
SELECT COUNT(*) AS lines, SUM(list_value) AS list_value,
  SUM(promo_amt) AS promo_amt, SUM(negotiated_amt) AS negotiated_amt,
  SUM(override_amt) AS override_amt, SUM(realised_value) AS realised_value,
  SUM(cost_value) AS cost_value,
  SUM(realised_value - cost_value) AS gross_margin,
  100.0 * SUM(realised_value) / SUM(list_value) AS price_realisation_pct
FROM enriched;
