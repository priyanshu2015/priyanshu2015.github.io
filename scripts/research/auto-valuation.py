"""Justified P/E for auto component and precision engineering stocks, in the style of the CDMO article.

Stage 1: FY28 and FY29 use analyst profit per share. After FY29 one visible growth rate holds (no fade), only as far as orders, contracts or targets reach.
Cash to shareholders each year = profit x (1 - growth / return on equity today). Zero if growth is higher.
Stage 2: end P/E set between two sourced anchors: established players in the same business, world and India.
Justified P/E = present value at 11.5% of the yearly cash and the end value, divided by FY27 profit.
It is reported as a multiple only, not as a price. The model ignores new share issues.
Run from the repo root: python3 scripts/research/auto-valuation.py
"""
import json
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
R = 0.115          # required return a year
# Trailing P/E, INDmoney market data, 29 December 2026
GLOBAL_AUTO = {"Autoliv": 14.3, "Aptiv": 10.4, "BorgWarner": 20.9, "Gentex": 10.9, "Lear": 8.9, "Magna": 19.7}
US_AERO = {"Howmet": 48.7, "ATI": 55.0, "Woodward": 38.7, "Hexcel": 36.4}
MTU_10Y = 20.4     # MTU Aero Engines ten-year average P/E (Luxopes)
# Screener, 29 December 2026: current P/E and ten-year median
INDIA = {"Sundram Fasteners": (33.1, 37.0), "Bosch India": (62.1, 40.1), "Schaeffler India": (44.1, 55.7)}

G_AUTO = statistics.median(GLOBAL_AUTO.values())     # about 13x
G_AUTO_TOP = max(GLOBAL_AUTO.values())              # about 21x
IN_MATURE = INDIA["Sundram Fasteners"][0]           # 33x, the most conservative Indian anchor
AERO_LOW, AERO_HIGH = MTU_10Y, statistics.median(US_AERO.values())  # about 20x and 44x
ADS = 0.375        # Sansera: management aim of 35-40% of sales from aerospace, defence and chips

# end P/E: (low anchor, used, high anchor)
AUTO = (G_AUTO, (G_AUTO + IN_MATURE) / 2, IN_MATURE)
AERO = (AERO_LOW, (AERO_LOW + AERO_HIGH) / 2, AERO_HIGH)
END = {
    "Motherson": (G_AUTO, G_AUTO_TOP, IN_MATURE),   # earns mostly abroad: top of the global range
    "SJS": AUTO,
    "Lumax": AUTO,
    "Sansera": tuple((1 - ADS) * a + ADS * b for a, b in zip(AUTO, AERO)),
    "Azad": AERO,
}
INDUSTRY_PE = 31.0  # Nifty Auto

# price: 28 December 2026. EPS: FY26 actual and FY27-29 consensus (S&P Global via Simply Wall St).
# growth: visible rate after FY29. years: fast growth after FY27. roe: earned today.
C = {
    "Motherson": dict(price=166.12, fy26=3.66, eps=(5.36, 7.15, 8.60), growth=0.15, years=4, roe=0.112,
                      why="Analyst growth cools after the FY28 rebound; the $108 billion revenue aim is not counted"),
    "SJS": dict(price=2230.4, fy26=53.35, eps=(71.35, 81.78, 100.73), growth=0.19, years=5, roe=0.22,
                why="Analyst FY27 to FY29 growth, below the 5-year record of 38% profit growth"),
    "Lumax": dict(price=2719.0, fy26=40.91, eps=(57.05, 71.92, 91.00), growth=0.20, years=4, roe=0.264,
                  why="Management aim of about Rs 11,000 crore revenue by FY31 (about 16% a year from the FY29 path), plus a little better margin"),
    "Sansera": dict(price=5349.8, fy26=51.99, eps=(70.55, 92.42, 124.27), growth=0.23, years=4, roe=0.118,
                    why="Management aim of Rs 8,000 crore revenue by FY30 (23% a year) and 5-year aerospace orders"),
    "Azad": dict(price=2671.4, fy26=20.58, eps=(23.85, 35.21, 51.40), growth=0.25, years=6, roe=0.091,
                 why="Management guide of more than 25% growth; 5 to 7 year contracts; 30 to 48 month approvals"),
}

# trailing 12-month EPS and median P/E, Screener, 29 December 2026
HISTORY = {"Motherson": (4.64, 36.5, 40.4), "SJS": (64.12, 33.2, 29.6), "Lumax": (54.32, 36.1, 26.6),
           "Sansera": (65.57, 41.6, 35.3), "Azad": (21.23, 121.0, None)}
PEERS = {
    "Motherson": {"Uno Minda": 60.9, "Minda Corp": 43.7, "Endurance": 43.0},
    "SJS": {"Uno Minda": 60.9, "Lumax Auto": 50.6, "Endurance": 43.0},
    "Lumax": {"Uno Minda": 60.9, "Minda Corp": 43.7, "Endurance": 43.0},
    "Sansera": {"Bharat Forge": 89.9, "Craftsman": 67.3, "Endurance": 43.0},
    "Azad": {"PTC Industries": 278.0, "MTAR": 164.0, "Dynamatic": 119.9},
}


# Sales in Rs crore from Screener: FY26 and last 12 months
SALES = {"Motherson": (126104, 139242), "SJS": (955, 1047), "Lumax": (4870, 5607), "Sansera": (3498, 4019), "Azad": (603, 684)}


def schedule(c, end_pe, years=None, growth=None):
    """Year by year rows, the end price, and the fair price."""
    years = years or c["years"]
    growth = c["growth"] if growth is None else growth
    path = list(c["eps"][1:])
    while len(path) < years:
        path.append(path[-1] * (1 + growth))
    rows, prev, total = [], c["eps"][0], 0.0
    for n, e in enumerate(path[:years], 1):
        g = e / prev - 1
        payout = 1 - g / c["roe"]
        # With c["fund"], years after the broker estimates that grow faster than the return on equity
        # count the new money they need (negative cash). Otherwise cash is floored at zero.
        if not (c.get("fund") and n >= len(c["eps"])):
            payout = max(0.0, payout)
        pv = e * payout / (1 + R) ** n
        rows.append(dict(year=f"FY{27 + n}", eps=e, growth=g, paid=e * payout, today=pv))
        total += pv
        prev = e
    end_price = end_pe * prev
    end_today = end_price / (1 + R) ** years
    return rows, end_price, end_today, total + end_today


def solve(c, pe, key, lo, hi):
    """Growth rate or number of years that makes the fair price equal today's price."""
    if key == "years":
        return next((n for n in range(2, 31) if schedule(c, pe, years=n)[3] >= c["price"]), None)
    for _ in range(80):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if schedule(c, pe, growth=mid)[3] < c["price"] else (lo, mid)
    return mid


def main():
    out = []
    for name, c in C.items():
        low_pe, used_pe, high_pe = END[name]
        rows, _, end_today, value = schedule(c, used_pe)
        fy27 = c["eps"][0]
        out.append(dict(
            name=name, price=c["price"], growth_after_fy29=c["growth"], years=c["years"], why=c["why"],
            pe_fy27=round(c["price"] / fy27, 1), justified_pe=round(value / fy27, 1),
            justified_pe_world_end=round(schedule(c, low_pe)[3] / fy27, 1),
            justified_pe_india_end=round(schedule(c, high_pe)[3] / fy27, 1),
            end_pe=round(used_pe, 1), low_pe=round(low_pe, 1), high_pe=round(high_pe, 1),
            end_adds=round(end_today / fy27, 1),
            years_needed=solve(c, used_pe, "years", 0, 0),
            growth_needed=round(solve(c, used_pe, "growth", 0.0, 1.0), 3),
            peer_pe=statistics.median(PEERS[name].values()),
            sales_fy26=SALES[name][0],
            # rough: assumes sales grow with profit after FY27, so margins and share count do not change
            sales_end=round(SALES[name][1] * rows[-1]["eps"] / fy27, -2),
            end_year=f"FY{27 + c['years']}",
            schedule=[dict(year=r["year"], eps=round(r["eps"], 2), growth=round(r["growth"], 3),
                           adds=round(r["today"] / fy27, 2)) for r in rows],
        ))
    doc = dict(as_of="2026-12-28 closing prices", method=__doc__.strip(), required_return=R,
               global_auto=GLOBAL_AUTO, us_aero=US_AERO, mtu_10y=MTU_10Y, india=INDIA,
               inputs=C, history=HISTORY, peers=PEERS, industry_pe=INDUSTRY_PE, rows=out)
    (ROOT / "public/research/auto-valuation-2026-12-28.json").write_text(json.dumps(doc, indent=2) + "\n")
    for r in out:
        print(json.dumps({k: v for k, v in r.items() if k not in ("schedule", "why")}))


if __name__ == "__main__":
    main()
