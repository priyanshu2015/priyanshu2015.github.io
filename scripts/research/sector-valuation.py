"""Reproduce the articles' illustrations; no company fair-price forecasts.

Run from the repository root: python3 scripts/research/sector-valuation.py
The required-return inputs are preferences reused from the author's existing
CDMO and banking articles. They are not calibrated market discount rates.
Only the Python standard library is needed.
"""
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def growth_equity_multiple(growth, equity_return, hurdle, terminal_trailing_pe, years):
    """Constant-share illustration with immediate distribution of residual profit.

    Equity return is an ROE-like model input, not unadjusted pre-tax ROCE.
    Payout = 1 - growth/equity_return; no external capital, OCI or dilution.
    Terminal multiple is a disclosed scenario input, not a peer estimate.
    """
    if not (0 <= growth <= equity_return and hurdle > 0 and years > 0):
        raise ValueError("Invalid growth, equity return, hurdle or duration")
    rows = []
    for year in range(1, years + 1):
        eps = (1 + growth) ** year
        cash = eps * (1 - growth / equity_return)
        rows.append(dict(year=year, eps=eps, cash_per_share=cash,
                         pv_cash=cash / (1 + hurdle) ** year))
    terminal = rows[-1]["eps"] * terminal_trailing_pe
    pv_terminal = terminal / (1 + hurdle) ** years
    pv_cash = sum(row["pv_cash"] for row in rows)
    value = pv_cash + pv_terminal
    return dict(years=years, starting_eps=1, growth=growth,
                equity_return_proxy=equity_return, required_equity_return=hurdle,
                terminal_trailing_pe=terminal_trailing_pe, forecast=rows,
                pv_distributions=pv_cash, pv_terminal=pv_terminal,
                justified_starting_pe=value,
                terminal_fraction=pv_terminal / value)


def bank_example(roe, growth=.06, hurdle=.13, years=5):
    if not 0 <= growth < min(roe, hurdle):
        raise ValueError("Require positive distribution and a finite terminal value")
    original_book = book = 100.0
    rows = []
    for year in range(1, years + 1):
        earnings = book * roe
        retained = book * growth
        cash = earnings - retained
        residual = earnings - hurdle * book
        discount = (1 + hurdle) ** year
        rows.append(dict(year=year, opening_book=book, earnings=earnings,
                         retained=retained, cash=cash, pv_cash=cash/discount,
                         pv_residual=residual/discount))
        book += retained
    terminal_pb = (roe - growth) / (hurdle - growth)
    terminal_value = book * terminal_pb
    pv_terminal = terminal_value / (1 + hurdle) ** years
    pv_cash = sum(row["pv_cash"] for row in rows)
    value = pv_cash + pv_terminal
    residual_value = (original_book + sum(row["pv_residual"] for row in rows)
                      + (terminal_value - book)/(1+hurdle)**years)
    if not math.isclose(value, residual_value, rel_tol=1e-10):
        raise AssertionError("Distribution and residual-income models must agree")
    return dict(roe=roe, growth=growth, required_equity_return=hurdle,
                starting_book=original_book, forecast=rows, ending_book=book,
                pv_cash=pv_cash, terminal_value=terminal_value,
                pv_terminal=pv_terminal, equity_value=value,
                residual_income_value=residual_value,
                mature_pb=value/original_book,
                mature_forward_pe=value/rows[0]["earnings"],
                terminal_fraction=pv_terminal/value)


def calculations():
    fy26_revenue, h1_current, h1_prior = 924.8, 249.28, 406.79
    prior_h2 = fy26_revenue - h1_prior
    return {
        "as_of": "2026-12-27",
        "description": "Article illustrations and arithmetic, not company price targets",
        "framework_sources": [
            "https://priyanshu.one/blog/indian-cdmo-valuations/",
            "https://priyanshu.one/blog/how-to-analyse-banking-stocks/"],
        "cdmo_framework_reused": [growth_equity_multiple(.22, .30, .115, 34, n)
                                  for n in (5, 8, 10)],
        "bank_framework_reused": [bank_example(roe) for roe in (.10, .13, .16, .20, .23)],
        "company_arithmetic": {
            "qpower_sbi_target_implied_fy28_pe": 1720/46.3,
            "centum_continuing_ttm_eps": 68.19+23.14-22.25,
            "centum_dec24_pe_on_reconstructed_continuing_eps": 5343.4/(68.19+23.14-22.25),
            "data_patterns_required_h2": [
                dict(full_year_guidance_growth=g,
                     h2_revenue=fy26_revenue*(1+g)-h1_current,
                     prior_h2_revenue=prior_h2,
                     implied_h2_growth=(fy26_revenue*(1+g)-h1_current)/prior_h2-1)
                for g in (.20, .25)],
            "tieramet_q2_volume_growth": 7313/6830-1,
            "tieramet_q2_realisation_growth": 1363/826-1,
            "tieramet_q2_revenue_growth_rounded_deck": 10346/5779-1,
            "tieramet_debt_equity_rounded_deck": 478.4/341.3,
        },
        "company_input_sources": [
            "https://www.sbisecurities.in/fileserver/research/reports/Pick%20of%20the%20Week_Quality%20Power%20Electrical%20Equipments%20Ltd%20-%2029.11.2026.pdf",
            "https://www.centumelectronics.com/wp-content/uploads/2026/11/EPIntimation41126.pdf",
            "https://stockanalysis.com/quote/nse/CENTUM/",
            "https://www.datapatternsindia.com/investors/files/Earnings-Presentation-Q2-2026-27.pdf",
            "https://www.datapatternsindia.com/investors/files/Press-Release-Q2-FY-2026-27.pdf",
            "https://tieramet.com/i/wp-content/uploads/2026/11/Tieramet_Investor-Presentation_20.10.2026.pdf"],
        "limits": [
            "No company-specific discount rates or ten-year forecasts are asserted.",
            "ROCE is not interchangeable with ROE or incremental after-tax ROIC.",
            "Actual financing, capital retention, tax and dilution require reconciliation.",
            "Broker targets do not establish intrinsic value."]}


if __name__ == "__main__":
    result = calculations()
    output = ROOT / "public/research/sector-theses-2026-12-27-calculations.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2) + "\n")
    for row in result["cdmo_framework_reused"]:
        print(f"{row['years']} years: {row['justified_starting_pe']:.2f}x")
    print(f"Saved {output.relative_to(ROOT)}")
