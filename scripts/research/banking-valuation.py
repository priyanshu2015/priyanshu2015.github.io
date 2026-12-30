"""Justified P/E and P/B for four large Indian banks. Same two-stage method as the auto components article.

Stage 1: broker profit per share to FY29, then one growth rate to FY32.
Cash to shareholders each year = profit x (1 - growth / return on equity): profit not needed to grow the capital.
Stage 2: end P/E. Private banks: halfway between large US banks and Indian private banks' long-run average.
SBI: the large US bank level, as no public sector long-run average P/E was found.
Justified P/E = present value at 11.5% of the yearly cash and end value, divided by FY27 profit.
Justified P/B = justified P/E x FY27 profit / book value per share today. Multiples, not prices.
Run from the repo root: python3 scripts/research/banking-valuation.py
"""
import importlib.util
import json
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
_spec = importlib.util.spec_from_file_location("auto", ROOT / "scripts/research/auto-valuation.py")
auto = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(auto)

US_BANKS = {"JPMorgan": 13.0, "Bank of America": 11.1, "Wells Fargo": 11.1, "Citigroup": 10.7}  # INDmoney, 29 Dec 2026
PRIVATE_AVG = 20.5  # long-run average 12-month forward P/E of Indian private banks, Motilal Oswal chart book, 2 Dec 2026
US = statistics.median(US_BANKS.values())
END = (US + PRIVATE_AVG) / 2

# price and book: Screener, 29 December 2026. eps: FY27, FY28, FY29. years: counted after FY27.
C = {
    "HDFC Bank": dict(price=851, book=391, eps=(53.0, 61.1, 69.6), growth=0.14, years=5, roe=0.145, end=END),
    "ICICI Bank": dict(price=1642, book=540, eps=(82.7, 99.9, 118.1), growth=0.15, years=5, roe=0.165, end=END),
    "Axis Bank": dict(price=1395, book=738, eps=(97.7, 119.8, 139.8), growth=0.15, years=5, roe=0.148, end=END),
    "SBI": dict(price=1085, book=728, eps=(92.8, 101.0, 116.3), growth=0.12, years=5, roe=0.15, end=US),
}


def main():
    out = []
    for name, c in C.items():
        fy27 = c["eps"][0]
        pe = lambda **k: auto.schedule(c, c["end"], **k)[3] / fy27
        rows = auto.schedule(c, c["end"])[0]
        out.append(dict(
            name=name, price=c["price"], growth_after_fy29=c["growth"], years=c["years"], roe=c["roe"], end_pe=round(c["end"], 1),
            pe_fy27=round(c["price"] / fy27, 1), pe_fy28=round(c["price"] / c["eps"][1], 1), pe_fy29=round(c["price"] / c["eps"][2], 1),
            justified_pe=round(pe(), 1), pb_today=round(c["price"] / c["book"], 2), justified_pb=round(pe() * fy27 / c["book"], 2),
            years_needed=auto.solve(c, c["end"], "years", 0, 0),
            growth_needed=round(auto.solve(c, c["end"], "growth", 0.0, 1.0), 3),
            justified_pe_growth_plus_3=round(pe(growth=c["growth"] + 0.03), 1),
            schedule=[dict(year=r["year"], eps=round(r["eps"], 1), growth=round(r["growth"], 3),
                           cash=round(r["paid"], 2), today=round(r["today"], 2)) for r in rows],
        ))
    doc = dict(as_of="2026-12-29", method=__doc__.strip(), required_return=auto.R, us_banks=US_BANKS,
               private_long_run_pe=PRIVATE_AVG, inputs=C, rows=out)
    (ROOT / "public/research/banking-valuation-2026-12-29.json").write_text(json.dumps(doc, indent=2) + "\n")
    for r in out:
        print(json.dumps({k: v for k, v in r.items() if k != "schedule"}))
    ic = next(r for r in out if r["name"] == "ICICI Bank")
    base = C["ICICI Bank"]["eps"][0]
    for y in ic["schedule"]:
        print(y["year"], round(100 * y["eps"] / base), y["growth"], round(100 * y["cash"] / base), round(100 * y["today"] / base))


if __name__ == "__main__":
    main()
