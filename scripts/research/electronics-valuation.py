"""Justified P/E for electronics and defence electronics stocks. Same two-stage method as the auto components article.

Stage 1: average analyst profit per share to FY29 (FY28 for Centum), then one growth rate, usually from management guidance.
Cash to shareholders each year = profit x (1 - growth / return on equity). Zero if growth is higher in the broker's years;
negative (new money needed) in the years after them.
Stage 2: end P/E from mature peers. Factory services (EMS): world peers. Defence: halfway between world defence and HAL.
Justified P/E = present value at 11.5% of the yearly cash and end value, divided by FY27 profit. A multiple, not a price.
Run from the repo root: python3 scripts/research/electronics-valuation.py
"""
import importlib.util
import json
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
_spec = importlib.util.spec_from_file_location("auto", ROOT / "scripts/research/auto-valuation.py")
auto = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(auto)

# trailing P/E, INDmoney, 29 December 2026
WORLD_EMS = {"Flex": 30.6, "Jabil": 24.2, "Sanmina": 25.0, "Plexus": 25.4}
WORLD_DEFENCE = {"L3Harris": 25.5, "Lockheed Martin": 22.0, "General Dynamics": 22.1, "Northrop Grumman": 18.3}
HAL_PE = 38.0  # Screener, 29 December 2026
EMS = statistics.median(WORLD_EMS.values())
DEF = (statistics.median(WORLD_DEFENCE.values()) + HAL_PE) / 2

# price and ROE: Screener, 29 December 2026. eps: FY27 first. years: fast growth counted after FY27.
# eps are analyst averages from globalbankingandfinance.com, read 29 December 2026 (page gives no update date).
# Centum: three analysts there plus ICICI Direct, 6 November (62.6, 87.4). Its FY29 has one analyst, so it is not used.
C = {
    "Dixon": dict(price=12120, eps=(162.69, 265.19, 365.65), growth=0.25, years=5, fund=True, roe=0.252, end=EMS),
    "Kaynes": dict(price=2585, eps=(46.75, 69.24, 103.49), growth=0.30, years=5, fund=True, roe=0.091, end=EMS),
    "Syrma SGS": dict(price=1622, eps=(22.98, 32.68, 45.40), growth=0.30, years=6, fund=True, roe=0.14, end=EMS),
    "BEL": dict(price=400, eps=(9.63, 11.24, 13.10), growth=0.15, years=8, fund=True, roe=0.275, end=DEF),
    "Data Patterns": dict(price=5074, eps=(61.94, 80.51, 103.41), growth=0.225, years=8, fund=True, roe=0.159, end=DEF),
    # Centum's reported return on equity is negative after a one-off loss, so return on capital (25.5%) stands in
    "Centum": dict(price=5145, eps=(70.18, 98.46), growth=0.25, years=6, fund=True, roe=0.255, end=(EMS + DEF) / 2),
}

# Market checks, all 29 December 2026. (price, trailing P/E from Screener, average FY27 EPS, average FY28 EPS)
EMS_PEERS = {
    "Dixon": (12120, 47.8, 162.69, 265.19), "Kaynes": (2585, 65.3, 46.75, 69.24), "Syrma SGS": (1622, 73.7, 22.98, 32.68),
    "Amber": (6320, 132, 89.22, 161.50), "PG Electroplast": (545, 72.1, 11.08, 17.02),
    "Avalon": (2196, 99.0, 26.91, 38.52), "Cyient DLM": (620, 58.6, 10.53, 16.77),
}
DEFENCE_PEERS = {
    "BEL": (400, 45.7, 9.63, 11.24), "Data Patterns": (5074, 116.9, 61.94, 80.51), "Centum": (5145, 74.4, 70.18, 98.46),
    "HAL": (5452, 38.0, 148.54, 171.99), "Bharat Dynamics": (1074, 80.6, 20.91, 28.65),
    "Astra Microwave": (1822, 81.7, 25.41, 33.56), "Zen Technologies": (1827, 77.6, 38.30, 53.55),
}
# trailing P/E of every company with one in Screener's Aerospace & Defense list (29 of 35)
DEFENCE_LIST = [38.0, 45.7, 80.6, 116.9, 30.1, 81.7, 85.3, 77.6, 110.1, 119.6, 117.7, 110.5, 74.4, 1772.2, 48.5, 207.2, 58.6,
                139.0, 187.4, 79.8, 60.0, 42.5, 53.3, 1265.6, 58.9, 36.7, 92.6, 29.2, 38.7]
# median weekly trailing P/E, Screener, last 5 years or since listing; weeks with a loss have no P/E
OWN_MEDIAN = {"Dixon": 112.2, "Kaynes": 110.3, "Syrma SGS": 71.3, "BEL": 43.5, "Data Patterns": 71.9, "Centum": 74.3}
# average analyst target price, INDmoney
TARGET = {"Dixon": 14980, "Kaynes": 3626.5, "Syrma SGS": 1635, "BEL": 507, "Data Patterns": 4580, "Centum": 5950}


def checks():
    med = lambda d, i: statistics.median(v[0] / v[i] for v in d.values())
    out = {}
    for group, trailing in ((EMS_PEERS, statistics.median(v[1] for v in EMS_PEERS.values())),
                            (DEFENCE_PEERS, statistics.median(DEFENCE_LIST))):
        for n, (price, t, e27, e28) in group.items():
            row = dict(trailing=t, forward_fy27=round(price / e27, 1), forward_fy28=round(price / e28, 1))
            if n in C:
                row.update(own_median=OWN_MEDIAN[n], industry_trailing=round(trailing, 1),
                           industry_forward_fy27=round(med(group, 2), 1), analyst_target_pe_fy28=round(TARGET[n] / e28, 1))
            out[n] = row
    return out


def axiscades(margin28=0.17, margin29=0.18, end=DEF, years=5, growth=0.30, fy29_revenue=1979):
    """AXISCADES, valued separately: our own base case on the business kept after the sale (Rs crore).

    Revenue FY28 1,360 and FY29 1,979: the one analyst estimate on globalbankingandfinance.com. That source's profit
    figures jump and fall with the sale gains, so profit is rebuilt from an operating margin.
    """
    shares, price = 4.3, 1702  # crore shares; 29 December 2026 close
    eps = [(rev * m - 60 - 25) * 0.75 / shares for rev, m in ((1360, margin28), (fy29_revenue, margin29))]
    c = dict(price=price, eps=eps, growth=growth, years=years, fund=True, roe=0.15)
    # sale money still to come after 30 September, discounted, less net debt of 556. The Rs 589 crore earn-out is left out.
    later = ((121 + 32, 0.0), (504, 0.4), (56, 0.8), (682, 2.2))
    cash = (sum(a / (1 + auto.R) ** y for a, y in later) - 556) / shares
    core = auto.schedule(c, end)[3] / (1 + auto.R)  # the path starts in FY28, one year further out
    return dict(eps_fy28=round(eps[0], 1), eps_fy29=round(eps[1], 1), cash_per_share=round(cash),
                pe_fy28=round(price / eps[0], 1), pe_fy29=round(price / eps[1], 1),
                justified_pe_fy28=round((core + cash) / eps[0]))


def main():
    out = []
    for name, c in C.items():
        fy27 = c["eps"][0]
        pe = lambda **k: auto.schedule(c, c["end"], **k)[3] / fy27
        rows = auto.schedule(c, c["end"])[0]
        out.append(dict(
            name=name, price=c["price"], growth_after_estimates=c["growth"], years=c["years"], roe=c["roe"],
            end_pe=round(c["end"], 1), pe_fy27=round(c["price"] / fy27, 1), pe_fy28=round(c["price"] / c["eps"][1], 1),
            pe_fy29=round(c["price"] / c["eps"][2], 1) if len(c["eps"]) > 2 else None,
            justified_pe=round(pe(), 1),
            years_needed=auto.solve(c, c["end"], "years", 0, 0),
            growth_needed=round(auto.solve(c, c["end"], "growth", 0.0, 1.5), 3),
            justified_pe_growth_plus_5=round(pe(growth=c["growth"] + 0.05), 1),
            schedule=[dict(year=r["year"], eps=round(r["eps"], 1), growth=round(r["growth"], 3),
                           cash=round(r["paid"], 2), today=round(r["today"], 2)) for r in rows],
        ))
    doc = dict(as_of="2026-12-29", method=__doc__.strip(), required_return=auto.R, world_ems=WORLD_EMS,
               world_defence=WORLD_DEFENCE, hal_pe=HAL_PE, axiscades=axiscades(), inputs=C, rows=out, checks=checks())
    (ROOT / "public/research/electronics-valuation-2026-12-29.json").write_text(json.dumps(doc, indent=2) + "\n")
    cases = dict(base={}, margin_lower=dict(margin28=0.14, margin29=0.15), margin_higher=dict(margin28=0.20, margin29=0.21),
                 fy29_revenue_25_lower=dict(fy29_revenue=1484), to_fy31=dict(years=3), to_fy35=dict(years=7))
    for k, v in cases.items():
        print(k, axiscades(**v))
    for r in out:
        print(json.dumps({k: v for k, v in r.items() if k != "schedule"}))
    bel = next(r for r in out if r["name"] == "BEL")
    base = C["BEL"]["eps"][0]
    for y in bel["schedule"]:
        print(y["year"], round(100 * y["eps"] / base), y["growth"], round(100 * y["cash"] / base), round(100 * y["today"] / base))


if __name__ == "__main__":
    main()
