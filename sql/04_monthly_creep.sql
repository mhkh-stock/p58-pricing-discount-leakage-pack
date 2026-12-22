-- Monthly discount creep + stacking.
SELECT month, COUNT(*) AS lines,
  AVG(negotiated_discount_pct) AS avg_negotiated_pct,
  100.0 * (SUM(list_value) - SUM(realised_value)) / SUM(list_value)
    AS avg_total_discount_pct,
  SUM(leakage) AS leakage, SUM(is_breach) AS breaches,
  SUM(CASE WHEN promo_discount_pct > 0 AND negotiated_discount_pct > 0
           THEN 1 ELSE 0 END) AS stacked_lines
FROM enriched GROUP BY month ORDER BY month;
