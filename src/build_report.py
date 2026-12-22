"""P58 PDF report via reportlab (SAMPLE)."""
import json
from pathlib import Path

import pandas as pd
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (Image, PageBreak, Paragraph, SimpleDocTemplate,
                                Spacer, Table, TableStyle)

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "outputs"


def pkr(v):
    return f"PKR {v:,.0f}"


def build():
    s = json.loads((OUT / "pricing_leakage_summary_SAMPLE.json").read_text())
    ss = getSampleStyleSheet()
    story = []
    story.append(Paragraph("Pricing &amp; Discount Leakage Pack", ss["Title"]))
    story.append(Paragraph(
        "Sialkot Home &amp; Living Wholesale (SAMPLE — fictional business, "
        "synthetic data, seed 58) · Jul 2025–Jun 2026 · "
        f"{s['lines']:,} order lines", ss["Normal"]))
    story.append(Spacer(1, 4 * mm))
    story.append(Paragraph("Headline findings", ss["Heading1"]))
    bullets = [
        f"List value {pkr(s['list_value_pkr'])} realised "
        f"{pkr(s['realised_value_pkr'])} — price realisation "
        f"{s['price_realisation_pct']:.2f}%; margin given away "
        f"{pkr(s['margin_given_away_pkr'])}.",
        f"Leakage beyond policy {pkr(s['leakage_pkr'])} "
        f"({s['leakage_pct_of_list']:.2f}% of list value, "
        f"{s['leakage_pct_of_margin_given_away']:.2f}% of all discount "
        f"given). By stage: promo {pkr(s['leak_promo_pkr'])}, negotiated "
        f"{pkr(s['leak_negotiated_pkr'])}, override "
        f"{pkr(s['leak_override_pkr'])}.",
        f"{s['breach_lines']:,} breach lines ({s['breach_rate_pct']:.2f}% "
        f"of lines) exceeded an approval limit or cap; "
        f"{s['below_cost_lines']:,} lines ({s['below_cost_rate_pct']:.2f}%) "
        f"sold below cost, losing {pkr(s['below_cost_loss_pkr'])}.",
        f"Worst category: {s['worst_category']} — "
        f"{pkr(s['worst_category_leakage_pkr'])} leakage "
        f"({s['worst_category_leakage_share_pct']:.2f}% of all leakage). "
        f"Worst rep: {s['worst_rep']} — "
        f"{pkr(s['worst_rep_leakage_pkr'])}, breach rate "
        f"{s['worst_rep_breach_rate_pct']:.2f}%.",
        f"Promo stacking: {s['stacked_lines']:,} lines carry both promo "
        f"and negotiated discount "
        f"({s['stacked_share_of_promo_lines_pct']:.2f}% of promo lines).",
        f"Discount creep: average negotiated discount rose from "
        f"{s['avg_negotiated_pct_first3m']:.2f}% (first 3 months) to "
        f"{s['avg_negotiated_pct_last3m']:.2f}% (last 3 months).",
        f"Recoverable margin (stated assumptions, not a forecast): "
        f"cap-at-policy {pkr(s['scenario_cap_at_policy_recoverable_pkr'])} "
        f"(+{s['scenario_cap_margin_uplift_pct']:.2f}% on gross margin); "
        f"halve-breaches "
        f"{pkr(s['scenario_halve_breaches_recoverable_pkr'])}.",
    ]
    for b in bullets:
        story.append(Paragraph(b, ss["Bullet"], bulletText="•"))
    story.append(Spacer(1, 3 * mm))
    story.append(Paragraph(
        "Definitions: leakage is discount given beyond policy at each "
        "waterfall stage (promo above category cap, negotiated above the "
        "rep-role approval limit, override above the rep-role maximum), "
        "valued at the price before that stage. Full method in "
        "docs/method.md. This SAMPLE demonstrates method on synthetic "
        "data; it is not real client work and the planted patterns are "
        "stated openly in the repo.", ss["Normal"]))
    for img, cap in [
            ("discount_waterfall_SAMPLE.png", "Discount waterfall"),
            ("leakage_by_category_SAMPLE.png", "Leakage by category"),
            ("discount_creep_SAMPLE.png", "Discount creep"),
            ("breach_rate_by_rep_SAMPLE.png", "Breach rate by rep")]:
        story.append(PageBreak())
        story.append(Paragraph(cap, ss["Heading1"]))
        story.append(Image(str(OUT / img), width=165 * mm, height=94 * mm))
    story.append(PageBreak())
    story.append(Paragraph("Leakage by category (SAMPLE)", ss["Heading1"]))
    cats = pd.read_csv(OUT / "leakage_by_category_SAMPLE.csv")
    data = [["Category", "Lines", "Leakage PKR", "Breaches",
             "Realisation %"]]
    for r in cats.itertuples():
        data.append([r.category, f"{r.lines:,}", f"{r.leakage:,.0f}",
                     f"{int(r.breaches):,}",
                     f"{r.price_realisation_pct:.2f}"])
    t = Table(data, repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#24507A")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
        ("ALIGN", (1, 0), (-1, -1), "RIGHT")]))
    story.append(t)
    story.append(Spacer(1, 4 * mm))
    story.append(Paragraph(
        f"Verification: {s.get('verification_checks', '—')} independent "
        "checks (dict-loop recomputation, SQL vs pandas, workbook "
        "formulas, hand-computed variants) — see src/checks.py.",
        ss["Normal"]))
    path = OUT / "pricing_leakage_report_SAMPLE.pdf"
    SimpleDocTemplate(str(path), pagesize=A4,
                      title="P58 Pricing & Discount Leakage (SAMPLE)"
                      ).build(story)
    return path


if __name__ == "__main__":
    print(build())
