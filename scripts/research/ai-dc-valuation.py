"""Justified P/E for four Indian AI data-centre suppliers.

One growth path per company:
  1. FY27 profit per share, then analyst estimates (management guidance where no estimate exists).
  2. After them, growth fades in a straight line to the growth of the company's own market.
  3. Years counted: as far as the company's own contracts, capacity plan or programme reach.
  4. End P/E: a mature Indian company, (1 - g / ROE) / (required return - g) = 17x.
Required return 11.5% a year. Each year's payout = EPS x (1 - g / ROE).
Output is a multiple only, not a price. Prices: 29 December 2026 close.
Run from the repo root: python3 scripts/research/ai-dc-valuation.py
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
R, G_MATURE, ROE_MATURE = 0.115, 0.08, 0.20
END_PE = round((1 - G_MATURE / ROE_MATURE) / (R - G_MATURE), 1)
FADE_CAP = 0.25

# EPS per year from FY27. "years" counts from FY27 profit.
C = {
    "STL Tech": dict(price=587.6, roe=0.25, years=4, end_growth=0.075,
        # FY27: April-September profit without the one-off tariff refund, plus two more quarters like July-September.
        # FY29: JM Financial's FY26-29 profit growth of 302% a year. FY28: the midpoint in growth terms.
        eps=[27.0, round((27.0 * 71.0) ** 0.5, 1), 71.0],
        industry_pe=45.4, own_median=36.8, target=1345, analysts=4, pe_trailing=40.3),
    "HFCL": dict(price=175.77, roe=0.22, years=4, end_growth=0.075,
        # FY27: April-September profit plus two more quarters like July-September.
        # FY28: Arihant Capital (22.2x at Rs 226.90). FY29: its FY26-29 profit growth of 113% a year.
        eps=[9.3, 10.2, 20.8],
        industry_pe=13.4, own_median=38.0, target=380, analysts=1, pe_trailing=31.0),
    "Netweb": dict(price=4129.6, roe=0.31, years=5, end_growth=0.15,
        # FY27 and FY28: PESB Research, 26 November 2026. FY29: low-to-middle of management's 30-40% growth.
        eps=[72.6, 102.5, round(102.5 * 1.35, 1)],
        industry_pe=37.5, own_median=121.7, target=5360, analysts=3, pe_trailing=67.1),
    "Aeroflex": dict(price=507.65, roe=0.19, years=5, end_growth=0.11,
        # ICICI Securities, 29 October 2026 (all adjusted for 2.9% new shares); FY30 from management's revenue plan.
        eps=[round(e * 13.383 / 13.616, 2) for e in (8.8, 11.2, 15.3, 15.3 * 1500 / 1228)],
        industry_pe=25.6, own_median=54.0, target=545, analysts=1, pe_trailing=75.1),
}

def path(c, years, later=1.0):
    """EPS from FY27 to FY27+years. `later` scales profit from FY29 (a lower fibre price or margin)."""
    eps = [e * (later if i >= 2 else 1) for i, e in enumerate(c["eps"])][: years + 1]
    n_known = len(eps) - 1
    start = min(c["eps"][-1] / c["eps"][-2] - 1, FADE_CAP)
    for k in range(n_known + 1, years + 1):
        g = start + (c["end_growth"] - start) * (k - n_known) / max(1, years - n_known)
        eps.append(eps[-1] * (1 + g))
    return eps

def justified(c, years=None, end_pe=END_PE, later=1.0):
    eps = path(c, years or c["years"], later)
    value = 0.0
    for t in range(1, len(eps)):
        g = eps[t] / eps[t - 1] - 1
        value += eps[t] * max(0.0, 1 - g / c["roe"]) / (1 + R) ** t
    value += end_pe * eps[-1] / (1 + R) ** (len(eps) - 1)
    return value / eps[0]

def years_needed(c):
    pe = c["price"] / c["eps"][0]
    return next((n for n in range(2, 31) if justified(c, years=n) >= pe), None)

rows = []
for name, c in C.items():
    rows.append(dict(name=name, price=c["price"], eps=[round(e, 1) for e in path(c, c["years"])],
        pe_trailing=c["pe_trailing"], pe_fy27=round(c["price"] / c["eps"][0], 1), pe_fy28=round(c["price"] / c["eps"][1], 1),
        years=c["years"], roe=c["roe"], justified_pe=round(justified(c)),
        justified_end_13=round(justified(c, end_pe=13)), justified_end_22=round(justified(c, end_pe=22)),
        justified_later_profit_40_lower=round(justified(c, later=0.6)),
        # Profit stays at the FY27 level until FY29, then grows with the market.
        justified_no_growth=round(justified(dict(c, eps=[c["eps"][0]] * 3))),
        justified_two_more_years=round(justified(c, years=c["years"] + 2)), years_needed=years_needed(c),
        industry_pe=c["industry_pe"], own_5y_median=c["own_median"], analysts=c["analysts"],
        analyst_target_pe_fy28=round(c["target"] / c["eps"][1], 1)))
doc = dict(as_of="2026-12-29 closing prices", method=__doc__.strip(), required_return=R, end_pe=END_PE, rows=rows)
(ROOT / "public/research/ai-dc-valuation-2026-12-29.json").write_text(json.dumps(doc, indent=2) + "\n")
for r in rows:
    print({k: v for k, v in r.items()})
