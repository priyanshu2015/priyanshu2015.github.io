"""Justified P/E for Tieramet (copper recycler). Same method as the power and grid model.

One growth path, from sourced numbers only:
  Growth: management's volume growth of about 10% a year, margin held at its 4.5-5% guide.
  Years: 4 (FY27 to FY30), the length of the company's capacity and revenue plan.
  End P/E: what Hindalco, a mature metals company, trades at today.
Required return 11.5% a year. Each year's payout = EPS x (1 - g / ROE).
Output is a multiple only, not a price.
Run from the repo root: python3 scripts/research/copper-valuation.py
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
R, G, YEARS, END_PE = 0.115, 0.10, 4, 8.7
ROE = 48 / (341.3 - 50.64)          # FY26 profit / equity before H1 FY27 profit (estimate)
PRICE, EPS_FY26, PE_TTM = 208.3, 14.99, 10.2

def justified(years, g=G):
    e, v = 1.0, 0.0
    for y in range(1, years + 1):
        e *= 1 + g
        v += e * max(0.0, 1 - g / ROE) / (1 + R) ** y
    return v + END_PE * e / (1 + R) ** years

def years_needed(pe):
    return next((n for n in range(1, 31) if justified(n) >= pe), None)

eps_ttm = PRICE / PE_TTM
out = dict(as_of="2026-12-29 price", method=__doc__.strip(), required_return=R, growth=G, years=YEARS, end_pe=END_PE, roe=round(ROE, 3),
    justified_pe=round(justified(YEARS), 1), pe_today_fy26=round(PRICE / EPS_FY26, 1), pe_today_last_four_quarters=PE_TTM,
    years_needed_on_fy26=years_needed(PRICE / EPS_FY26), years_needed_on_last_four_quarters=years_needed(PE_TTM),
    fy30_volume_tonnes_at_10pct=round(7313 * 4 * 1.1 ** 4))
(ROOT / "public/research/copper-valuation-2026-12-29.json").write_text(json.dumps(out, indent=2) + "\n")
print(json.dumps({k: v for k, v in out.items() if k != "method"}, indent=1), round(eps_ttm, 1))
for n in (4, 6, 10, 20): print(n, round(justified(n), 1))

# Sensitivity shown in the article: longer periods, and the half-year return on equity of 29.7%.
for roe in (ROE, 0.297):
    ROE = roe
    print(round(roe, 3), [round(justified(n), 1) for n in (4, 7, 10)], round(justified(10, 0.15), 1))
