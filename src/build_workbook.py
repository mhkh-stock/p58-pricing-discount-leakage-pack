"""P58 live-formula workbook (SAMPLE). Derived cells are Excel formulas
(SUM/IF/ROUND only — no post-2007 functions), inputs are values."""
import json
from pathlib import Path

import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "outputs"
HDR = PatternFill("solid", fgColor="24507A")
HFONT = Font(bold=True, color="FFFFFF")
BOLD = Font(bold=True)
PKR = '#,##0'
PCT = '0.00'


def _sheet(wb, title, df, widths=None, money_cols=(), pct_cols=()):
    ws = wb.create_sheet(title) if wb.sheetnames != ["Sheet"] or \
        wb["Sheet"].max_row > 1 else wb.active
    ws.title = title
    for j, col in enumerate(df.columns, 1):
        c = ws.cell(row=1, column=j, value=col)
        c.fill, c.font = HDR, HFONT
        ws.column_dimensions[get_column_letter(j)].width = \
            (widths or {}).get(col, 18)
    for i, row in enumerate(df.itertuples(index=False), 2):
        for j, v in enumerate(row, 1):
            c = ws.cell(row=i, column=j, value=v)
            if df.columns[j - 1] in money_cols:
                c.number_format = PKR
            if df.columns[j - 1] in pct_cols:
                c.number_format = PCT
    ws.freeze_panes = "A2"
    return ws


def build():
    s = json.loads((OUT / "pricing_leakage_summary_SAMPLE.json").read_text())
    wb = Workbook()
    # Dashboard with live formulas referencing input cells
    ws = wb.active
    ws.title = "Dashboard"
    ws.column_dimensions["A"].width = 46
    ws.column_dimensions["B"].width = 24
    ws["A1"] = "P58 Pricing & Discount Leakage — SAMPLE"
    ws["A1"].font = Font(bold=True, size=14)
    ws["A2"] = "Sialkot Home & Living Wholesale (fictional), Jul 2025–Jun 2026"
    rows = [
        ("Order lines", s["lines"], '#,##0'),
        ("List value (PKR)", s["list_value_pkr"], PKR),
        ("Promo discount (PKR)", s["promo_amt_pkr"], PKR),
        ("Negotiated discount (PKR)", s["negotiated_amt_pkr"], PKR),
        ("Manual override (PKR)", s["override_amt_pkr"], PKR),
        ("Realised value (PKR)", "=B5-B6-B7-B8", PKR),
        ("Cost of goods (PKR)", s["cost_value_pkr"], PKR),
        ("Gross margin (PKR)", "=B9-B10", PKR),
        ("Margin given away (PKR)", "=B5-B9", PKR),
        ("Price realisation %", "=100*B9/B5", PCT),
        ("Leakage beyond policy (PKR)", s["leakage_pkr"], PKR),
        ("Leakage % of list value", "=100*B14/B5", PCT),
        ("Breach lines", s["breach_lines"], '#,##0'),
        ("Breach rate %", "=100*B16/B4", PCT),
        ("Below-cost lines", s["below_cost_lines"], '#,##0'),
        ("Scenario: cap at policy, recoverable (PKR)", "=B14", PKR),
        ("Scenario: halve breaches, recoverable (PKR)", "=B14/2", PKR),
        ("Cap scenario margin uplift %", "=100*B19/B11", PCT),
        ("Waterfall zero-check (must be 0)",
         "=B5-B6-B7-B8-B9", PKR),
        ("Verification checks passed", s.get("verification_checks", ""),
         '#,##0'),
    ]
    # rows start at row 4: B4=lines ... map formulas accordingly above
    for i, (label, val, fmt) in enumerate(rows, 4):
        ws.cell(row=i, column=1, value=label).font = BOLD
        c = ws.cell(row=i, column=2, value=val)
        c.number_format = fmt
        c.alignment = Alignment(horizontal="right")
    money = ("list_value", "realised_value", "margin_given_away",
             "leakage", "gross_margin")
    pct = ("price_realisation_pct", "leakage_pct_of_list",
           "breach_rate_pct", "avg_negotiated_pct",
           "avg_total_discount_pct")
    _sheet(wb, "Monthly", pd.read_csv(OUT / "monthly_leakage_SAMPLE.csv"),
           money_cols=money, pct_cols=pct)
    _sheet(wb, "By category",
           pd.read_csv(OUT / "leakage_by_category_SAMPLE.csv"),
           money_cols=money, pct_cols=pct)
    _sheet(wb, "By rep", pd.read_csv(OUT / "leakage_by_rep_SAMPLE.csv"),
           money_cols=money, pct_cols=pct)
    _sheet(wb, "By channel",
           pd.read_csv(OUT / "leakage_by_channel_SAMPLE.csv"),
           money_cols=money, pct_cols=pct)
    _sheet(wb, "By segment",
           pd.read_csv(OUT / "leakage_by_segment_SAMPLE.csv"),
           money_cols=money, pct_cols=pct)
    ws2 = _sheet(wb, "Waterfall",
                 pd.read_csv(OUT / "discount_waterfall_SAMPLE.csv"),
                 widths={"stage": 30, "pkr": 22}, money_cols=("pkr",))
    n = ws2.max_row
    ws2.cell(row=n + 2, column=1,
             value="Check: list+discounts-realised (0)").font = BOLD
    c = ws2.cell(row=n + 2, column=2, value="=SUM(B2:B6)")
    c.number_format = PKR
    notes = wb.create_sheet("Notes & definitions")
    notes.column_dimensions["A"].width = 110
    for i, t in enumerate([
        "SAMPLE data: Sialkot Home & Living Wholesale is fictional; "
        "seed 58 synthetic order lines. Never real client work.",
        "Leakage = discount beyond policy per stage: promo above category "
        "cap, negotiated above rep-role approval limit, override above "
        "rep-role maximum; excess % x price before that stage.",
        "Breach line = any stage above its policy %. Price realisation "
        "= realised / list. Below-cost = realised unit price < unit cost.",
        "Scenarios are stated assumptions, not forecasts: cap-at-policy "
        "recovers all leakage; halve-breaches recovers half.",
        "Dashboard blue inputs are values; derived cells are live Excel "
        "formulas. Full method: docs/method.md in the repo.",
    ], 1):
        notes.cell(row=i, column=1, value=t).alignment = \
            Alignment(wrap_text=True, vertical="top")
        notes.row_dimensions[i].height = 30
    path = OUT / "pricing_leakage_workbook_SAMPLE.xlsx"
    wb.save(path)
    return path


if __name__ == "__main__":
    print(build())
