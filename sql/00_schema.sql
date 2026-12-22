-- P58 SAMPLE schema (SQLite). One row per order line.
CREATE TABLE order_lines (
  line_id TEXT PRIMARY KEY, order_id TEXT, month TEXT, order_date TEXT,
  category TEXT, channel TEXT, segment TEXT,
  rep_id TEXT, rep_role TEXT,
  negotiated_limit_pct REAL, override_max_pct REAL, promo_cap_pct REAL,
  qty INTEGER, list_unit_price_pkr REAL, unit_cost_pkr REAL,
  promo_discount_pct REAL, negotiated_discount_pct REAL,
  override_discount_pct REAL
);
CREATE TABLE discount_policy (scope TEXT, key TEXT, limit_pct REAL);
-- Enriched view: sequential waterfall + leakage beyond policy.
CREATE VIEW enriched AS
SELECT *,
  qty * list_unit_price_pkr AS list_value,
  qty * list_unit_price_pkr * promo_discount_pct / 100.0 AS promo_amt,
  qty * list_unit_price_pkr * (1 - promo_discount_pct/100.0)
    * negotiated_discount_pct / 100.0 AS negotiated_amt,
  qty * list_unit_price_pkr * (1 - promo_discount_pct/100.0)
    * (1 - negotiated_discount_pct/100.0)
    * override_discount_pct / 100.0 AS override_amt,
  qty * list_unit_price_pkr * (1 - promo_discount_pct/100.0)
    * (1 - negotiated_discount_pct/100.0)
    * (1 - override_discount_pct/100.0) AS realised_value,
  qty * unit_cost_pkr AS cost_value,
  MAX(0.0, promo_discount_pct - promo_cap_pct)/100.0
    * qty * list_unit_price_pkr
  + MAX(0.0, negotiated_discount_pct - negotiated_limit_pct)/100.0
    * qty * list_unit_price_pkr * (1 - promo_discount_pct/100.0)
  + MAX(0.0, override_discount_pct - override_max_pct)/100.0
    * qty * list_unit_price_pkr * (1 - promo_discount_pct/100.0)
    * (1 - negotiated_discount_pct/100.0) AS leakage,
  CASE WHEN promo_discount_pct > promo_cap_pct
         OR negotiated_discount_pct > negotiated_limit_pct
         OR override_discount_pct > override_max_pct
       THEN 1 ELSE 0 END AS is_breach,
  CASE WHEN list_unit_price_pkr * (1 - promo_discount_pct/100.0)
              * (1 - negotiated_discount_pct/100.0)
              * (1 - override_discount_pct/100.0) < unit_cost_pkr
       THEN 1 ELSE 0 END AS is_below_cost
FROM order_lines;
