-- Leakage and breaches overall and by stage drivers.
SELECT SUM(leakage) AS leakage_pkr, SUM(is_breach) AS breach_lines,
  100.0 * AVG(is_breach) AS breach_rate_pct,
  SUM(is_below_cost) AS below_cost_lines,
  SUM(CASE WHEN is_below_cost = 1 THEN cost_value - realised_value ELSE 0 END)
    AS below_cost_loss_pkr
FROM enriched;
SELECT category, COUNT(*) AS lines, SUM(leakage) AS leakage,
  SUM(is_breach) AS breaches,
  100.0 * SUM(realised_value) / SUM(list_value) AS price_realisation_pct
FROM enriched GROUP BY category ORDER BY leakage DESC;
