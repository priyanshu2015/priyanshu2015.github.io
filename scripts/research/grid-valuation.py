"""Justified P/E for power and grid stocks, fade model.

One growth path per company, built only from sourced numbers:
  1. Visible years: growth implied by the latest broker / consensus / management figures.
  2. After them, growth fades in a straight line to the growth of the company's own niche.
  3. The number of years is the length of the sourced plan or target period for that niche (see RUNWAY).
  4. End P/E: a mature company, from (1 - g / ROE) / (required return - g), applied at the end of those years.
     Not what peers trade at today, which still carries the current growth boom.
Required return: government 10-year yield plus 4.5 points, so 11.5% for Indian and 9.5% for US companies. Each year's payout = EPS x (1 - g / ROE), the cash left after funding growth.
Output is a multiple only, not a price: the P/E the growth supports on the starting EPS, the P/E today on the
same EPS, and how many years of fading growth today's P/E needs.
Run from the repo root: python3 scripts/research/grid-valuation.py
"""
import json, math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HORIZON = 5
REQUIRED = {"US": 0.095, "India": 0.115}   # about 5.1% US and 7% India 10-year yields, plus 4.5 points
MATURE_G = {"US": 0.045, "India": 0.08}    # assumption: growth for ever, at or below nominal economic growth
MATURE_ROE = 0.20                          # assumption
def mature_pe(c): return round((1 - MATURE_G[c] / MATURE_ROE) / (REQUIRED[c] - MATURE_G[c]), 1)
EXIT_PE = {c: mature_pe(c) for c in REQUIRED}

def eps_path(e0, segments, later_g, horizon=HORIZON):
    """Piecewise exponential growth; segments = [(years, annual_growth)], then later_g."""
    out, t, e = [], 0.0, e0
    segs = list(segments) + [(horizon, later_g)]
    idx, left = 0, segs[0][0]
    for year in range(1, horizon + 1):
        remaining = 1.0
        while remaining > 1e-9:
            take = min(remaining, left)
            e *= (1 + segs[idx][1]) ** take
            remaining -= take; left -= take
            if left <= 1e-9 and idx < len(segs) - 1:
                idx += 1; left = segs[idx][0]
        out.append(e)
    return out

def value(e0, segments, later_g, roe, exit_pe, R=0.115):
    path = eps_path(e0, segments, later_g)
    v, prev = 0.0, e0
    for year, e in enumerate(path, 1):
        g = e / prev - 1; prev = e
        v += e * max(0.0, 1 - g / roe) / (1 + R) ** year
    return v + exit_pe * path[-1] / (1 + R) ** HORIZON, path

def needed_later_growth(price, e0, segments, roe, exit_pe):
    lo, hi = -0.2, 1.0
    for _ in range(100):
        mid = (lo + hi) / 2
        if value(e0, segments, mid, roe, exit_pe)[0] < price: lo = mid
        else: hi = mid
    return mid

# name, country, price, starting EPS (label), visible segments [(years, growth, source)], later growth (source), ROE, ROE source, ceiling note
S = [
 ("Vertiv","US",185.55,7.15,"2026 guide midpoint $7.10-7.20",[(1,9.93/7.15-1,"2027 consensus $9.93")],0.13,"management long-term organic revenue CAGR of 12-14% (investor event, reaffirmed; midpoint)",0.20,"assumption",
  "Backlog $15bn at end-2025 (about 1 year of sales), orders more than doubled in Q3, 800 VDC revenue in 2027"),
 ("Eaton","US",335.28,13.75,"2026 guide $13.70-13.80",[(1,16.36/13.75-1,"2027 consensus $16.36")],0.08,"utility capex growth implied by EEI ($238.8bn in 2026, $1.4tn over 2026-30)",0.20,"assumption",
  "Utility capex plans run to 2030"),
 ("Hubbell","US",444.82,20.5,"2026 guide $20.40-20.60",[(1,23.06/20.5-1,"2027 consensus $23.06")],0.08,"utility capex growth implied by EEI",0.20,"assumption",
  "Utility organic growth guided 6-7% for 2026"),
 ("Quanta Services","US",667.85,18.18,"2026 guide $17.90-18.30",[(1,21.73/18.18-1,"2027 consensus $21.73")],0.08,"utility capex growth implied by EEI",0.20,"assumption",
  "Utility capex plans run to 2030"),
 ("GE Vernova","US",813.74,15.53,"2026 adjusted EPS (S&P consensus)",[(1,26.52/15.53-1,"2027 consensus $26.52"),(1,0.26,"management 2028 EBITDA target, 26% a year from 2026")],0.107,"gas capacity growth, 20 GW to 30 GW by 2030 (management)",0.20,"assumption",
  "122 GW contracted, 58 GW of it slot reservations; gas capacity 20 GW to 30 GW by 2030"),
 ("Hitachi Energy India","India",30700,30700/109.9,"trailing EPS (109.9x trailing)",[(2,(597/(30700/109.9))**0.5-1,"Motilal Oswal implied Dec 2028 EPS of about Rs 597")],0.11,"CRISIL FY28 industry revenue growth 10-12%",0.29,"screener ROCE",
  "Backlog Rs 33,335 crore, about 2.8 years of annualised Q2 revenue; Karjan plant done FY28"),
 ("GE Vernova T&D India","India",4048,4048/70,"trailing EPS (about 70x trailing)",[(2,(88/(4048/70))**0.5-1,"Motilal Oswal implied Dec 2028 EPS of about Rs 88")],0.11,"CRISIL FY28 industry revenue growth 10-12%",0.25,"assumption (ROCE not found)",
  "Backlog Rs 21,440 crore; utilisation above 75%; capacity expansion mainly for exports"),
 ("Siemens Energy India","India",3320.2,3320.2/65.5,"trailing EPS (about 65.5x trailing)",[(1.25,(65.7/(3320.2/65.5))**(1/1.25)-1,"PL Capital implied FY28 EPS of about Rs 65.7")],0.11,"CRISIL FY28 industry revenue growth 10-12%",0.30,"screener ROCE 46%, capped at 30%",
  "Backlog in rupees not found; 30,000 MVA expansion operational 2030-32"),
 ("Voltamp","India",9601,9601/30.05,"trailing EPS (about 30x trailing)",[(1.75,(456/(9601/30.05))**(1/1.75)-1,"PL Capital implied Sep 2028 EPS of about Rs 456")],0.11,"CRISIL FY28 industry revenue growth 10-12%",0.24,"screener ROCE",
  "Opening FY27 backlog Rs 1,200 crore, order book about Rs 1,900 crore (PL Capital); Jarod EHV plant running from October 2026"),
 ("Shilchar","India",3122.7,131,"FY27 estimate (Spark Capital)",[(1,151/131-1,"management FY28 revenue about Rs 1,000 crore at the latest actual 20.8% margin (Spark Rs 202 needs about 26%)"),(1,0.25,"management FY29 revenue Rs 1,250-1,500 crore vs Rs 1,000 crore in FY28, low end, margin flat")],0.11,"CRISIL FY28 industry revenue growth 10-12% (installed capacity is full at about Rs 1,500 crore revenue)",0.30,"screener ROCE 51%, capped at 30%",
  "Capacity 7,500 MVA to 14,000 MVA by April 2027; 100% utilisation is about Rs 1,500 crore revenue"),
 ("Quality Power","India",1694.6,27.3,"FY27 estimate (SBI Securities)",[(1,46.3/27.3-1,"SBI Securities FY28 EPS Rs 46.3")],0.11,"CRISIL FY28 industry revenue growth 10-12%",0.30,"screener ROCE 32%, capped at 30%",
  "Order book above Rs 2,000 crore; new coil and power-electronics plants from October 2026; FY26 free cash flow negative"),
 ("Aeroflex","India",531.1,8.8*13.383/13.616,"FY27 estimate (ICICI Direct), adjusted for 2.9% new shares",[(1,11.2/8.8-1,"ICICI FY28 EPS Rs 11.2"),(1,15.3/11.2-1,"ICICI FY29 EPS Rs 15.3"),(1,1500/1228-1,"management FY30 revenue Rs 1,500 crore vs ICICI FY29 Rs 1,228 crore, margin flat")],0.11,"CRISIL FY28 industry growth 10-12% (cooling-specific rate not sourced)",0.19,"screener ROCE",
  "Skids 15,000 to 40,000 a year by March 2028; first-phase capex adds Rs 500-550 crore peak revenue"),
 ("Transrail","India",381.45,31.1,"last 12 months (Angel One, 2 December 2026)",[(3,0.18,"Angel One EPS growth of about 18% a year, FY26-29; management revenue growth of 20% or more for three years")],0.11,"CRISIL FY28 industry revenue growth 10-12%",0.17,"Angel One ROE about 17%",
  "Order book Rs 14,218 crore, about 1.7 years of revenue; tower and conductor capacity expansion completing in FY27"),
]

LOW={'Vertiv': (166.24, '20 Nov'), 'Eaton': (306.34, '15 Dec'), 'Hubbell': (403.66, '20 Nov'), 'Quanta Services': (540.9, '6 Nov'), 'GE Vernova': (684.93, '11 Dec'), 'Hitachi Energy India': (26300, 'week of 19 Oct'), 'GE Vernova T&D India': (3700, 'week of 19 Oct'), 'Siemens Energy India': (2653.3, 'week of 19 Oct'), 'Voltamp': (9615, 'week of 19 Oct'), 'Shilchar': (3126.4, 'week of 23 Nov'), 'Quality Power': (1305.4, 'week of 19 Oct'), 'Aeroflex': (451.3, 'week of 19 Oct'), 'Transrail': (380.0, '22 Dec')}

import math
RUNWAY = {  # years from the starting EPS, with the sourced reason
 "Vertiv": (4, "Dell'Oro: about $120bn data-centre power and cooling market by 2030 vs about $14.6bn 2026 sales; management 12-14% long-term organic growth"),
 "Eaton": (4, "management 2030 targets (6-9% organic growth, EPS growth of 12% or more, Electrical Americas margin 32%); EEI utility capex plans run to 2030"),
 "Hubbell": (3, "utility capex plans run to 2030, but no long-term company target, so one year less than peers with one"),
 "Quanta Services": (4, "Investor Day (31 March 2026): 7-10% revenue and 15-20% EPS CAGR to 2030; backlog $63.7bn"),
 "GE Vernova": (4, "2028 targets: revenue about $52bn (12-13% CAGR), 20% EBITDA margin, backlog about $200bn; gas capacity 20 GW to 30 GW by 2030"),
 "Hitachi Energy India": (6, "National Electricity Plan to 2032: Rs 9.15 lakh crore transmission, 1,270 GVA transformation, 33 GW HVDC (about 14.5 GW awarded); order book about Rs 29,400 crore"),
 "GE Vernova T&D India": (6, "National Electricity Plan to 2032; HVDC billing from large wins starts FY28-29; Q4 FY26 inflow Rs 8,610 crore"),
 "Siemens Energy India": (6, "National Electricity Plan to 2032; competes in voltage-source HVDC only; 30,000 MVA expansion operational 2030-32"),
 "Voltamp": (5, "order book about 15 months; new EHV plant from October 2026; no dated company target beyond it"),
 "Shilchar": (4, "14,000 MVA by April 2027, full at about Rs 1,500 crore revenue (FY29 plan); no further plant announced"),
 "Quality Power": (5, "order book above Rs 2,000 crore and new plants from October 2026; no dated multi-year company target"),
 "Aeroflex": (5, "India data-centre cooling forecasts conflict (IT load 3-7 GW by 2030); skids 15,000 to 40,000 a year by March 2028"),
 "Transrail": (4, "management 20% or more revenue growth for three years; order book about 1.7 years of revenue; no dated plan beyond"),
}

# After the visible years, growth cannot start above the best sourced growth rate for the niche.
# India: CRISIL transformer-maker revenue growth of 23-25% for FY27 (upper end). US: Quanta's 15-20% EPS CAGR target to 2030 (upper end).
# Vertiv: management's 12-14% long-term organic growth, used flat (midpoint) as in the earlier version.
FADE_START_CAP = {"India": 0.25, "US": 0.20}
FADE_START_OVERRIDE = {"Vertiv": 0.13, "Shilchar": 0.11}  # Shilchar: capacity is full at about Rs 1,500 crore revenue, so growth after FY29 needs new capex and is held at the industry rate

def fade_path(e0, segments, later_g, runway, cap=None):
    """Visible segments first (whole years), then growth fades linearly from min(last visible rate, cap) to later_g at year `runway`."""
    vis_years = math.ceil(sum(y for y, _ in segments))
    g_vis = segments[-1][1]
    g_last = min(g_vis, cap) if cap is not None else g_vis
    path = eps_path(e0, segments, g_vis, horizon=vis_years)
    e = path[-1]
    for k in range(vis_years + 1, runway + 1):
        g = g_last + (later_g - g_last) * (k - vis_years) / max(1, runway - vis_years)
        e *= 1 + g
        path.append(e)
    return path[:runway]

def fade_value(e0, segments, later_g, roe, exit_pe, runway, cap=None, R=0.115):
    path = fade_path(e0, segments, later_g, runway, cap)
    v, prev = 0.0, e0
    for year, e in enumerate(path, 1):
        g = e / prev - 1; prev = e
        v += e * max(0.0, 1 - g / roe) / (1 + R) ** year
    return v + exit_pe * path[-1] / (1 + R) ** len(path), path

def breakeven(price, e0, segments, later_g, roe, exit_pe, cap=None, R=0.115):
    vis = math.ceil(sum(y for y, _ in segments))
    for n in range(max(2, vis), 31):
        if fade_value(e0, segments, later_g, roe, exit_pe, n, cap, R)[0] >= price:
            return n
    return None

LOW={'Vertiv': (166.24, '20 Nov'), 'Eaton': (306.34, '15 Dec'), 'Hubbell': (403.66, '20 Nov'), 'Quanta Services': (540.9, '6 Nov'), 'GE Vernova': (684.93, '11 Dec'), 'Hitachi Energy India': (26300, 'week of 19 Oct'), 'GE Vernova T&D India': (3700, 'week of 19 Oct'), 'Siemens Energy India': (2653.3, 'week of 19 Oct'), 'Voltamp': (9615, 'week of 19 Oct'), 'Shilchar': (3126.4, 'week of 23 Nov'), 'Quality Power': (1305.4, 'week of 19 Oct'), 'Aeroflex': (451.3, 'week of 19 Oct'), 'Transrail': (380.0, '22 Dec')}
rows = []
for name, c, price, e0, e0lab, vis, later, later_src, roe, roe_src, ceil in S:
    segs = [(y, g) for y, g, _ in vis]
    rwy, rwy_src = RUNWAY[name]
    cap = FADE_START_OVERRIDE.get(name, FADE_START_CAP[c])
    v, path = fade_value(e0, segs, later, roe, EXIT_PE[c], rwy, cap, REQUIRED[c])
    rows.append(dict(name=name, country=c, price=price, start_eps=round(e0, 2), start_eps_basis=e0lab,
        pe_today=round(price / e0, 1), justified_pe=round(v / e0, 1), pe_at_sell_off_low=round(LOW[name][0] / e0, 1), sell_off_low=LOW[name][1],
        visible_growth=[dict(years=y, growth=round(g, 3), source=s) for y, g, s in vis],
        fade_start_rate_cap=cap, niche_growth_at_end=later, niche_growth_source=later_src, end_pe=EXIT_PE[c], roe=roe, roe_source=roe_src,
        years_counted=rwy, years_basis=rwy_src, years_needed=breakeven(price, e0, segs, later, roe, EXIT_PE[c], cap, REQUIRED[c]),
        eps_growth_a_year=round((path[-1] / e0) ** (1 / len(path)) - 1, 3), capacity_or_visibility_note=ceil))
doc = dict(as_of="2026-12-24 closing prices", method=__doc__.strip(), required_return=REQUIRED, mature_growth=MATURE_G, mature_roe=MATURE_ROE, end_pe=EXIT_PE, rows=rows)
(ROOT / "public/research/grid-valuation-2026-12-28.json").write_text(json.dumps(doc, indent=2) + "\n")
for r in rows:
    print(f'{r["name"]:22} today {r["pe_today"]:6} justified {r["justified_pe"]:5} low {r["pe_at_sell_off_low"]:6} years {r["years_counted"]} needs {r["years_needed"]} growth {r["eps_growth_a_year"]:.1%}')
