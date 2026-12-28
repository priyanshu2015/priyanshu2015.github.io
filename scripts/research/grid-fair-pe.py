"""Two-stage justified P/E (equity cash flow DCF) for the power / grid article.

Value at the base year = sum of payouts for N fast years + end P/E x EPS in year N,
all discounted at r. Payout each year = EPS x (1 - g / ROE): cash left after funding
the growth. Fair price today discounts that value back from the base year.
Growth used = the sourced growth rate, capped at 25% a year, shown for 3, 5 and 7 fast years,
plus the number of fast years today's price needs.
Not a forecast. Inputs are dated broker or consensus numbers; ROE for US names is an
author assumption (terminal value dominates, so it matters little).
Run from repo root: python3 scripts/research/grid-fair-pe.py
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
R, N, END_PE, CAP = 0.115, 5, 20.0, 0.25

# name, country, price, base EPS, base label, years from today to base year, sourced growth, growth source, ROE used, ROE source
S = [
 ("GE Vernova","US",813.74,26.52,"CY2027",1.0,0.26,"Management 2028 targets vs 2026 guide (EBITDA CAGR, arithmetic)",0.20,"author assumption"),
 ("Vertiv","US",185.55,9.93,"CY2027",1.0,0.38,"Consensus 2027 vs 2026 EPS",0.20,"author assumption"),
 ("Eaton","US",335.28,16.36,"CY2027",1.0,0.19,"Consensus 2027 vs 2026 EPS",0.20,"author assumption"),
 ("Quanta Services","US",667.85,21.73,"CY2027",1.0,0.195,"Consensus 2027 vs 2026 EPS",0.20,"author assumption"),
 ("Hubbell","US",444.82,23.06,"CY2027",1.0,0.12,"Consensus 2027 vs 2026 EPS",0.20,"author assumption"),
 ("Hitachi Energy India","India",30700,597,"Dec 2028",2.0,0.46,"Trailing EPS to MOSL-implied Dec 2028 EPS (arithmetic)",0.29,"screener ROCE"),
 ("GE Vernova T&D India","India",4048,88,"Dec 2028",2.0,0.23,"Trailing EPS to MOSL-implied Dec 2028 EPS (arithmetic)",0.25,"author assumption (ROCE not found)"),
 ("Siemens Energy India","India",3320.2,65.7,"FY28",1.25,0.22,"Trailing EPS to PL-implied FY28 EPS (arithmetic)",0.30,"screener ROCE 46%, capped at 30%"),
 ("Voltamp","India",9601,456,"Sep 2028",1.75,0.19,"Trailing EPS to PL-implied Sep 2028 EPS (arithmetic)",0.24,"screener ROCE"),
 ("Shilchar","India",3122.7,202,"FY28",1.25,0.21,"FY26 EPS 138 to Spark FY28 EPS 202 (arithmetic)",0.30,"screener ROCE 51%, capped at 30%"),
 ("Quality Power","India",1694.6,46.3,"FY28",1.25,0.70,"SBICAP FY27 to FY28 EPS; capped",0.30,"screener ROCE 32%, capped at 30%"),
 ("Aeroflex","India",531.1,15.3,"FY29",2.25,0.32,"ICICI Direct FY27 to FY29 EPS CAGR (arithmetic)",0.19,"screener ROCE"),
]

def value_at_base(e0, g, roe, n=N, end_pe=END_PE, r=R):
    payout = max(0.0, 1 - g / roe)
    x = (1 + g) / (1 + r)
    fast = payout * e0 * x * (1 - x ** n) / (1 - x) if abs(1 - x) > 1e-12 else payout * e0 * n
    return fast + end_pe * e0 * x ** n

def fair(price, e0, yrs, g, roe, end_pe=END_PE, r=R):
    v = value_at_base(e0, g, roe, end_pe=end_pe, r=r)
    return v / e0, v / (1 + r) ** yrs

def years_needed(price, e0, yrs, g, roe, end_pe=END_PE, r=R):
    target = price * (1 + r) ** yrs
    lo, hi = 0.0, 40.0
    for _ in range(80):
        mid = (lo + hi) / 2
        if value_at_base(e0, g, roe, n=mid, end_pe=end_pe, r=r) < target: lo = mid
        else: hi = mid
    return mid

out = []
for name, c, price, e0, bl, yrs, gs, gsrc, roe, rsrc in S:
    g = min(gs, CAP)
    cases = {}
    for n_years in (3, 5, 7):
        v = value_at_base(e0, g, roe, n=n_years)
        fp = v / (1 + R) ** yrs
        cases[f"{n_years}_years"] = dict(fair_pe_on_base=round(v / e0, 1), fair_price=round(fp, 1), vs_price_pct=round((fp / price - 1) * 100, 1))
    sens = {}
    for ep in (15, 25):
        fpe, fp = fair(price, e0, yrs, g, roe, end_pe=ep)
        sens[f"end_pe_{ep}"] = dict(fair_price=round(fp, 1), vs_price_pct=round((fp / price - 1) * 100, 1))
    fpe13, fp13 = fair(price, e0, yrs, g, roe, r=0.13)
    out.append(dict(name=name, country=c, price=price, base_eps=e0, base_year=bl, actual_pe_on_base=round(price / e0, 1),
        sourced_growth=gs, growth_source=gsrc, growth_used=round(g, 3), roe_used=roe, roe_source=rsrc,
        years_to_base=yrs, cases=cases, sensitivity_end_pe=sens,
        base_at_13pct_required_return=dict(fair_price=round(fp13, 1), vs_price_pct=round((fp13 / price - 1) * 100, 1)),
        years_of_growth_the_price_needs_at_base_growth=round(years_needed(price, e0, yrs, g, roe), 1)))

doc = dict(as_of="2026-12-24 closing prices", method=__doc__.strip().split("\n")[0], required_return=R, fast_years=N, end_pe=END_PE, growth_cap=CAP, rows=out)
(ROOT / "public/research/grid-fair-pe-2026-12-28.json").write_text(json.dumps(doc, indent=2) + "\n")
for o in out:
    c = o["cases"]
    print(f'{o["name"]:22} P/E {o["actual_pe_on_base"]:5} g={o["growth_used"]:.1%} | fairPE 3/5/7y {c["3_years"]["fair_pe_on_base"]:5}/{c["5_years"]["fair_pe_on_base"]:5}/{c["7_years"]["fair_pe_on_base"]:5} | vs price {c["3_years"]["vs_price_pct"]:+.0f}% / {c["5_years"]["vs_price_pct"]:+.0f}% / {c["7_years"]["vs_price_pct"]:+.0f}% | end15 {o["sensitivity_end_pe"]["end_pe_15"]["vs_price_pct"]:+.0f}% end25 {o["sensitivity_end_pe"]["end_pe_25"]["vs_price_pct"]:+.0f}% r13 {o["base_at_13pct_required_return"]["vs_price_pct"]:+.0f}% | yrs needed {o["years_of_growth_the_price_needs_at_base_growth"]}')
