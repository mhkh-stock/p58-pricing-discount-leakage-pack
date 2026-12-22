"""P58 verification suite (SAMPLE). Independent paths:
1. plain dict-loop recomputation from raw CSV (no pandas grouping);
2. SQL files executed against the SQLite DB;
3. group CSVs reconciled to totals, row by row;
4. hand-computed variant inputs through metrics.leakage_one;
5. workbook formulas, PDF/charts, docs-vs-summary, LICENSE, DQ rules.
Prints ALL CHECKS PASSED: N checks, 0 failures; exits nonzero on fail.
"""
import csv
import hashlib
import json
import re
import sqlite3
import sys
from collections import defaultdict
from pathlib import Path

import pandas as pd
from openpyxl import load_workbook

import metrics

ROOT = Path(__file__).resolve().parent.parent
RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append((name, bool(ok), str(detail)))


def close(a, b, tol=0.51):
    return abs(float(a) - float(b)) <= tol


def dict_loop():
    tot = defaultdict(float)
    by = {k: defaultdict(lambda: defaultdict(float))
          for k in ("month", "category", "channel", "rep_id", "segment")}
    with open(ROOT / "data/raw/order_lines_SAMPLE.csv") as f:
        for r in csv.DictReader(f):
            qty, lp, uc = int(r["qty"]), float(r["list_unit_price_pkr"]), \
                float(r["unit_cost_pkr"])
            promo, neg, ovr = (float(r["promo_discount_pct"]),
                               float(r["negotiated_discount_pct"]),
                               float(r["override_discount_pct"]))
            lv = qty * lp
            after_p = lv * (1 - promo / 100)
            after_n = after_p * (1 - neg / 100)
            realised = after_n * (1 - ovr / 100)
            leak = metrics.leakage_one(
                lv, promo, float(r["promo_cap_pct"]), neg,
                float(r["negotiated_limit_pct"]), ovr,
                float(r["override_max_pct"]))
            breach = int(promo > float(r["promo_cap_pct"]) or
                         neg > float(r["negotiated_limit_pct"]) or
                         ovr > float(r["override_max_pct"]))
            below = int(realised / qty < uc)
            vals = dict(lines=1, list_value=lv, realised_value=realised,
                        leakage=leak, breaches=breach,
                        below_cost_lines=below,
                        promo_amt=lv - after_p,
                        negotiated_amt=after_p - after_n,
                        override_amt=after_n - realised,
                        cost_value=qty * uc)
            for k, v in vals.items():
                tot[k] += v
            for dim in by:
                for k, v in vals.items():
                    by[dim][r[dim]][k] += v
    return tot, by


def run_checks():
    RESULTS.clear()
    s = json.loads((ROOT / "outputs/pricing_leakage_summary_SAMPLE.json")
                   .read_text())
    tot, by = dict_loop()
    # 1 dict-loop vs summary
    for key, skey in [("lines", "lines"), ("list_value", "list_value_pkr"),
                      ("realised_value", "realised_value_pkr"),
                      ("promo_amt", "promo_amt_pkr"),
                      ("negotiated_amt", "negotiated_amt_pkr"),
                      ("override_amt", "override_amt_pkr"),
                      ("cost_value", "cost_value_pkr"),
                      ("leakage", "leakage_pkr"),
                      ("breaches", "breach_lines"),
                      ("below_cost_lines", "below_cost_lines")]:
        check(f"dict-loop {key}", close(tot[key], s[skey]),
              f"{tot[key]} vs {s[skey]}")
    check("waterfall identity", close(
        s["list_value_pkr"] - s["promo_amt_pkr"] - s["negotiated_amt_pkr"]
        - s["override_amt_pkr"], s["realised_value_pkr"]))
    check("margin identity", close(s["realised_value_pkr"]
          - s["cost_value_pkr"], s["gross_margin_pkr"]))
    check("leakage stages sum", close(
        s["leak_promo_pkr"] + s["leak_negotiated_pkr"]
        + s["leak_override_pkr"], s["leakage_pkr"]))
    check("realisation pct", close(
        100 * s["realised_value_pkr"] / s["list_value_pkr"],
        s["price_realisation_pct"], 0.01))
    check("halve scenario", close(
        s["scenario_halve_breaches_recoverable_pkr"],
        s["leakage_pkr"] / 2))
    check("cap scenario = leakage", close(
        s["scenario_cap_at_policy_recoverable_pkr"], s["leakage_pkr"]))
    check("planted: worst category Decor",
          s["worst_category"] == "Decor & Wall Art", s["worst_category"])
    check("planted: worst rep R-07", s["worst_rep"] == "R-07", s["worst_rep"])
    check("planted: creep up", s["avg_negotiated_pct_last3m"]
          > s["avg_negotiated_pct_first3m"])
    check("below-cost exists", s["below_cost_lines"] > 0)
    check("stacking exists", s["stacked_lines"] > 0)
    # 2 group CSVs vs dict-loop, every row
    files = {"month": "monthly_leakage_SAMPLE.csv",
             "category": "leakage_by_category_SAMPLE.csv",
             "channel": "leakage_by_channel_SAMPLE.csv",
             "rep_id": "leakage_by_rep_SAMPLE.csv",
             "segment": "leakage_by_segment_SAMPLE.csv"}
    for dim, fn in files.items():
        g = pd.read_csv(ROOT / "outputs" / fn)
        check(f"{dim} group count", len(g) == len(by[dim]))
        for r in g.itertuples():
            ref = by[dim][getattr(r, dim)]
            for col in ("lines", "list_value", "realised_value",
                        "leakage", "breaches", "below_cost_lines"):
                check(f"{dim}={getattr(r, dim)} {col}",
                      close(getattr(r, col), ref[col]),
                      f"{getattr(r, col)} vs {ref[col]}")
            check(f"{dim}={getattr(r, dim)} realisation",
                  close(r.price_realisation_pct,
                        100 * ref["realised_value"] / ref["list_value"],
                        0.01))
        check(f"{dim} leakage sums to total",
              close(g.leakage.sum(), s["leakage_pkr"]))
        check(f"{dim} lines sum to total", int(g.lines.sum()) == s["lines"])
    # 3 SQL vs summary
    con = sqlite3.connect(
        ROOT / "data/processed/sialkot_home_living_SAMPLE.db")
    for fn in ("01_waterfall.sql", "02_leakage_breaches.sql",
               "03_by_rep_channel_segment.sql", "04_monthly_creep.sql"):
        sql = (ROOT / "sql" / fn).read_text()
        stmts = [x.strip() for x in sql.split(";")
                 if x.strip() and not all(
                     ln.strip().startswith("--") or not ln.strip()
                     for ln in x.splitlines())]
        for i, st in enumerate(stmts):
            try:
                rows = con.execute(st).fetchall()
                check(f"SQL {fn} stmt{i} runs+rows", len(rows) > 0)
            except Exception as e:  # noqa: BLE001
                check(f"SQL {fn} stmt{i} runs", False, e)
    row = con.execute(
        "SELECT SUM(list_value), SUM(realised_value), SUM(leakage),"
        " SUM(is_breach), SUM(is_below_cost) FROM enriched").fetchone()
    for name, got, want in [("list", row[0], s["list_value_pkr"]),
                            ("realised", row[1], s["realised_value_pkr"]),
                            ("leakage", row[2], s["leakage_pkr"]),
                            ("breaches", row[3], s["breach_lines"]),
                            ("below", row[4], s["below_cost_lines"])]:
        check(f"SQL total {name}", close(got, want), f"{got} vs {want}")
    con.close()
    # 4 hand-computed variants for leakage_one
    # list 10000, promo 15 cap10 -> 500; after 8500 neg 10 limit8 -> 170;
    # after 7650 ovr 5 max2 -> 229.5; total 899.5
    check("variant all stages breach",
          close(metrics.leakage_one(10000, 15, 10, 10, 8, 5, 2), 899.5, 1e-9))
    check("variant at policy = 0",
          metrics.leakage_one(10000, 10, 10, 8, 8, 2, 2) == 0)
    check("variant under policy = 0",
          metrics.leakage_one(10000, 5, 10, 3, 8, 0, 0) == 0)
    check("variant junior any override leaks",
          close(metrics.leakage_one(10000, 0, 10, 0, 5, 3, 0), 300, 1e-9))
    check("variant sequential base (not list base)",
          close(metrics.leakage_one(10000, 50, 10, 20, 8, 0, 2),
                4000 + 0.12 * 5000, 1e-9))
    check("variant zero list", metrics.leakage_one(0, 90, 10, 90, 5, 90, 0)
          == 0)
    # 5 workbook formulas
    wb = load_workbook(ROOT / "outputs/pricing_leakage_workbook_SAMPLE.xlsx")
    ws = wb["Dashboard"]
    for cell in ("B9", "B11", "B12", "B13", "B15", "B17", "B19", "B20",
                 "B21", "B22"):
        v = ws[cell].value
        check(f"workbook formula {cell}",
              isinstance(v, str) and v.startswith("="), v)
    check("workbook sheets", set(wb.sheetnames) >=
          {"Dashboard", "Monthly", "By category", "By rep", "Waterfall",
           "Notes & definitions"}, wb.sheetnames)
    # 6 files, PDF, charts, LICENSE, DQ, docs numbers
    for fn in ("discount_waterfall_SAMPLE.png",
               "leakage_by_category_SAMPLE.png",
               "discount_creep_SAMPLE.png",
               "breach_rate_by_rep_SAMPLE.png",
               "pricing_leakage_report_SAMPLE.pdf",
               "discount_waterfall_SAMPLE.csv", "data_quality_SAMPLE.csv"):
        p = ROOT / "outputs" / fn
        check(f"output {fn}", p.exists() and p.stat().st_size >
              (200 if fn.endswith(".csv") else 1000))
    pdf = (ROOT / "outputs/pricing_leakage_report_SAMPLE.pdf").read_bytes()
    check("PDF header", pdf[:4] == b"%PDF")
    check("PDF pages >=5", len(re.findall(rb"/Type\s*/Page[^s]", pdf)) >= 5)
    lic = (ROOT / "LICENSE").read_bytes()
    check("LICENSE 270 bytes", len(lic) == 270, len(lic))
    check("LICENSE canonical sha256",
          hashlib.sha256(lic).hexdigest() ==
          "a9558a36a46a778cbe40c70efaaddab24a02b3160e84227e4c5f5bdcd4a52893")
    dq = pd.read_csv(ROOT / "outputs/data_quality_SAMPLE.csv")
    check("DQ all pass", bool(dq.passed.all()),
          dq[~dq.passed].rule.tolist())
    readme = (ROOT / "README.md").read_text()
    for label, val in [("lines", f"{s['lines']:,}"),
                       ("leakage", f"{s['leakage_pkr']:,.0f}"),
                       ("realisation", f"{s['price_realisation_pct']:.2f}"),
                       ("breaches", f"{s['breach_lines']:,}")]:
        check(f"README number {label}", val in readme, val)
    check("README SAMPLE honesty", "SAMPLE" in readme
          and "fictional" in readme.lower())
    if "verification_checks" in s:
        check("recorded check count current",
              s["verification_checks"] == len(RESULTS) + 1,
              f"{s['verification_checks']} vs {len(RESULTS) + 1}")
    failures = [f"{n}: {d}" for n, ok, d in RESULTS if not ok]
    return sum(ok for _, ok, _ in RESULTS), len(RESULTS), failures


if __name__ == "__main__":
    passed, total, failures = run_checks()
    for f in failures:
        print("FAIL:", f)
    if failures:
        print(f"{passed}/{total} checks passed, {len(failures)} failures")
        sys.exit(1)
    print(f"ALL CHECKS PASSED: {total} checks, 0 failures")
