"""Reverse valuation for the power / grid article. Arithmetic, not a forecast.

Question: if a buyer wants `r` a year for five years and the P/E ends at X,
how fast must EPS grow after the base-year estimate?
    needed growth = (price * (1 + r)^5 / (base EPS * end P/E))^(1/5) - 1
Prices are 24 December 2026 closes. Base-year EPS are dated broker or consensus
figures, or EPS implied by a broker target price divided by the multiple the
broker used (labelled). Run from repo root:
    python3 scripts/research/grid-reverse-valuation.py
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
R = 0.115
YEARS = 5

# name, country, price, base EPS, base-year label, how the EPS was obtained
ROWS = [
    ("GE Vernova", "US", 813.74, 26.52, "CY2027", "S&P consensus on stockanalysis.com"),
    ("Vertiv", "US", 185.55, 9.93, "CY2027", "S&P consensus on stockanalysis.com"),
    ("Eaton", "US", 335.28, 16.36, "CY2027", "S&P consensus on stockanalysis.com"),
    ("Quanta Services", "US", 667.85, 21.73, "CY2027", "S&P consensus on stockanalysis.com"),
    ("Hubbell", "US", 444.82, 23.06, "CY2027", "S&P consensus on stockanalysis.com"),
    ("Vistra", "US", 148.74, 9.83, "CY2027", "S&P consensus on stockanalysis.com"),
    ("Hitachi Energy India", "India", 30700, 597, "Dec 2028", "Motilal Oswal target 35,800 / 60x (implied)"),
    ("GE Vernova T&D India", "India", 4048, 88, "Dec 2028", "Motilal Oswal target 5,100 mixed DCF and 58x (implied, rough)"),
    ("Siemens Energy India", "India", 3320.2, 65.7, "FY28", "PL Capital target 4,600 / 70x (implied)"),
    ("Voltamp", "India", 9601, 456, "Sep 2028", "PL Capital target 11,858 / 26x (implied)"),
    ("Shilchar", "India", 3122.7, 202, "FY28", "Spark Capital estimate"),
    ("Quality Power", "India", 1694.6, 46.3, "FY28", "SBI Securities estimate"),
    ("Aeroflex", "India", 531.1, 11.2, "FY28", "ICICI Direct estimate (older, pre-financing)"),
]

def needed(price, eps, end_pe, r=R, n=YEARS):
    return (price * (1 + r) ** n / (eps * end_pe)) ** (1 / n) - 1

out = []
for name, country, price, eps, base, src in ROWS:
    out.append(dict(
        name=name, country=country, price=price, base_eps=eps, base_year=base,
        eps_source=src, pe_on_base=round(price / eps, 1),
        needed_growth_pct={f"end_pe_{x}x": round(needed(price, eps, x) * 100, 1) for x in (15, 20, 25)},
        needed_growth_pct_r13_end20=round(needed(price, eps, 20, 0.13) * 100, 1)))

doc = dict(as_of="2026-12-24 closing prices", required_return=R, years=YEARS,
           note="Arithmetic on dated estimates. Indian base years sit later than the US 2027 base, which flatters the Indian P/E on base.",
           rows=out)
(ROOT / "public/research/grid-reverse-valuation-2026-12-28.json").write_text(json.dumps(doc, indent=2) + "\n")
for r in out:
    g = r["needed_growth_pct"]
    print(f'{r["name"]:22}{r["pe_on_base"]:6}x  15x:{g["end_pe_15x"]:5}  20x:{g["end_pe_20x"]:5}  25x:{g["end_pe_25x"]:5}')
