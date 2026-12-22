SELECT rep_id, rep_role, COUNT(*) AS lines, SUM(leakage) AS leakage,
  SUM(is_breach) AS breaches, 100.0 * AVG(is_breach) AS breach_rate_pct
FROM enriched GROUP BY rep_id, rep_role ORDER BY leakage DESC;
SELECT channel, COUNT(*) AS lines, SUM(leakage) AS leakage,
  100.0 * SUM(realised_value) / SUM(list_value) AS price_realisation_pct
FROM enriched GROUP BY channel ORDER BY leakage DESC;
SELECT segment, COUNT(*) AS lines, SUM(leakage) AS leakage,
  100.0 * SUM(realised_value) / SUM(list_value) AS price_realisation_pct
FROM enriched GROUP BY segment ORDER BY leakage DESC;
