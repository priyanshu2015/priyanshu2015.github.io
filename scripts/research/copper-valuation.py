"""Justified P/E for Tieramet (copper recycler). Same method as the power and grid model.

One growth path, from sourced numbers only:
  Growth: management's volume growth of about 10% a year, margin held at its 4.5-5% guide.
  Years: 4 (FY27 to FY30), the length of the company's capacity and revenue plan.
  End P/E: what a mature business earning Tieramet's own return on equity is worth,
    (1 - 8% / ROE) / (11.5% - 8%), with 8% long-run growth.
Required return 11.5% a year. Each year's payout = EPS x (1 - g / ROE).
FY27 and FY28 profit are the author's estimates, not analyst forecasts.
Output is a multiple only, not a price.
Run from the repo root: python3 scripts/research/copper-valuation.py
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
R, G, YEARS, G_MATURE = 0.115, 0.10, 4, 0.08
ROE = 48 / (341.3 - 50.64)          # FY26 profit / equity before H1 FY27 profit (estimate)
END_PE = (1 - G_MATURE / ROE) / (R - G_MATURE)
PRICE, SHARES_CR, PROFIT_FY26, PE_TTM = 225.4, 3.35, 48, 11.0
MCAP = PRICE * SHARES_CR
PROFIT_FY27, PROFIT_FY28 = (94, 101), 106

def justified(path, roe=ROE, end_pe=END_PE):
    e, v = 1.0, 0.0
    for y, g in enumerate(path, 1):
        e *= 1 + g
        v += e * max(0.0, 1 - g / roe) / (1 + R) ** y
    return v + end_pe * e / (1 + R) ** len(path)

def finer_mix(years, m0=0.049, m1=0.057, ramp=5):
    """10% volume plus margin rising as value-added share goes from 60% to 70%.
    1.4 = how much profit moves for a 1% move in operating margin, after interest."""
    out, prev = [], m0
    for y in range(1, years + 1):
        m = m0 + (m1 - m0) * min(y / ramp, 1)
        out.append((1 + G) * (1 + 1.4 * (m / prev - 1)) - 1)
        prev = m
    return out

def years_needed(pe):
    return next((n for n in range(1, 31) if justified([G] * n) >= pe), None)

cases = {"4 years, 10%": ([G] * 4, ROE), "10 years, 10%": ([G] * 10, ROE),
         "10 years, finer products (ROE 20%)": (finer_mix(10), 0.20)}
grid = {name: {str(m): round(justified(p, roe, m), 1) for m in (12.5, round(END_PE, 1), 17)}
        for name, (p, roe) in cases.items()}

out = dict(as_of="2026-12-30 price", method=__doc__.strip(), required_return=R, growth=G, years=YEARS,
    roe=round(ROE, 3), end_pe=round(END_PE, 1), justified_pe=round(justified([G] * YEARS), 1),
    pe_today_fy26=round(MCAP / PROFIT_FY26, 1), pe_today_last_four_quarters=PE_TTM,
    pe_today_fy27_estimate=[round(MCAP / PROFIT_FY27[1], 1), round(MCAP / PROFIT_FY27[0], 1)],
    pe_today_fy28_estimate=round(MCAP / PROFIT_FY28, 1),
    years_needed_on_fy26=years_needed(MCAP / PROFIT_FY26), years_needed_on_last_four_quarters=years_needed(PE_TTM),
    justified_by_case_and_end_pe=grid, fy30_volume_tonnes_at_10pct=round(7313 * 4 * 1.1 ** 4))
(ROOT / "public/research/copper-valuation-2026-12-29.json").write_text(json.dumps(out, indent=2) + "\n")
print(json.dumps({k: v for k, v in out.items() if k != "method"}, indent=1))
e = 1.0; tot = 0
for y in range(1, 5):
    e *= 1.1; c = e * (1 - G / ROE); tot += c / (1 + R) ** y
    print(y, round(e * 100), round(c * 100), round(c * 100 / (1 + R) ** y))
print(round(tot * 100), round(e * 100 * END_PE), round(e * 100 * END_PE / (1 + R) ** 4))
