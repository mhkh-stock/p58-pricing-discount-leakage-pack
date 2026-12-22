# Method — P58 Pricing & Discount Leakage (SAMPLE)

## Waterfall (sequential, per line)
list value = qty × list unit price. Promo % applies to list value,
negotiated % to the post-promo price, override % to the
post-negotiated price. Realised value is what remains. Sequential
bases matter: adding the three percentages overstates the discount.

## Leakage (the headline definition)
Leakage is discount given **beyond policy**, per stage:
`excess = max(0, actual_pct − policy_pct)/100 × price_before_stage`,
summed over promo (policy: category cap), negotiated (policy:
rep-role approval limit — Junior 6%, Senior 9%, Manager 13%) and
override (policy: rep-role maximum — Junior 1%, Senior 3%, Manager
5%). Discount within policy is a commercial choice, not leakage;
only the excess counts. A line exactly at policy leaks zero.

## Breaches, below-cost, stacking, creep
- Breach line: any stage % strictly above its policy %.
- Below-cost line: realised unit price < unit cost; loss = cost
  value − realised value on those lines.
- Stacked line: promo % > 0 and negotiated % > 0 on the same line.
- Creep: average negotiated % by month; first-3 vs last-3 compared.

## Price realisation and margin given away
Realisation = realised ÷ list (value-weighted, never an average of
line percentages). Margin given away = list − realised. Gross margin
= realised − cost value.

## Scenarios (stated assumptions, not forecasts)
- Cap-at-policy: every stage capped at policy, volume held constant;
  recoverable = total leakage. An upper bound.
- Halve-breaches: half of leakage recovered — a behavioural haircut
  for discounts genuinely needed to hold orders.
Neither models volume/elasticity response; that needs client data
and judgement the pack quantifies around, not replaces.

## Verification
Headlines computed three ways (pandas, SQL on SQLite, dict-loop in
checks.py), group CSVs reconciled row by row, hand-computed variants
(at-policy = 0, junior override, sequential base), workbook live
formulas, docs numbers machine-checked. See src/checks.py.

## Limitations of the SAMPLE
Single unit cost per line; no rebates, freight, returns, credit-note
or payment-term discounts; policy is flat by category/role (real
policies often vary by segment or deal size); planted patterns are
stated openly and prove detection, not real-world prevalence.
