"""Capacity-and-margin working case; not a calibrated price forecast.

FY28/FY29 sales follow management's disclosed ambitions, not an arbitrary
constant EPS-growth duration. All continuation assumptions are disclosed.
Run from repo root: python3 scripts/research/shilchar-operating-dcf.py
"""
import json
from datetime import date
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
AS_OF=date(2026,12,24)

def calculate(discount=.115,terminal_roic=.25,margin=.235):
    # These are model choices and dated source estimates, not audited FY28/29.
    tax=.25
    # Default margin is the midpoint of tentative 23-24% management commentary.
    nwc_ratio=232/1084           # broker FY28 net working capital / sales
    prior_nwc=218               # broker March 2027 forecast
    shares_cr=1.14              # rounded share count, not a fully reconciled diluted denominator
    rows=[]
    for year,sales in [(2028,1000),(2029,1375)]:
        depreciation=9          # broker FY28; held flat in FY29 as an author continuation
        capex=25                # broker FY28; held flat in FY29, not new company guidance
        ebitda=sales*margin
        ebit=ebitda-depreciation
        nopat=ebit*(1-tax)
        ending_nwc=sales*nwc_ratio
        delta_nwc=ending_nwc-prior_nwc
        fcff=nopat+depreciation-capex-delta_nwc
        t=(date(year,3,31)-AS_OF).days/365.25
        rows.append(dict(year=year,revenue_cr=sales,ebitda_margin=margin,
                         ebitda_cr=ebitda,depreciation_cr=depreciation,
                         ebit_cr=ebit,nopat_cr=nopat,ending_nwc_cr=ending_nwc,
                         change_in_nwc_cr=delta_nwc,capex_cr=capex,fcff_cr=fcff,
                         time_years=t,pv_fcff_cr=fcff/(1+discount)**t))
        prior_nwc=ending_nwc
    g=.06
    next_nopat=rows[-1]['nopat_cr']*(1+g)
    next_fcff=next_nopat*(1-g/terminal_roic)
    terminal_value=next_fcff/(discount-g)
    pv_terminal=terminal_value/(1+discount)**rows[-1]['time_years']
    # Forward balance-sheet bridge: the forecast cash is dated March 2027.
    # FY27 FCFF is excluded; cash forecasts include that partial period.
    cash_date=date(2027,3,31)
    cash_t=(cash_date-AS_OF).days/365.25
    forward_liquid_assets=231   # broker total cash/liquid investments, NOT bank cash alone
    pv_liquid=forward_liquid_assets/(1+discount)**cash_t
    operating_value=sum(x['pv_fcff_cr'] for x in rows)+pv_terminal
    equity=operating_value+pv_liquid
    price=equity/shares_cr
    margin_sensitivity=[]
    # Separate EPS sensitivity on the broker sales base; do not call it guidance.
    for m in [.23,.235,.24]:
        pat=(1084*m-9+32)*(1-tax) # broker D&A and other-income held fixed
        eps=pat/shares_cr
        margin_sensitivity.append(dict(ebitda_margin=m,eps_on_1084cr_sales=eps,
                                       market_pe_on_that_eps=3122.7/eps))
    return dict(model_status='working operating DCF; conditional, not a company target',
                valuation_date=str(AS_OF),revision='2026-12-28',method='FCFF',
                high_growth_phase='announced capacity ramp through FY29; no unannounced second factory cycle',
                discount_rate_preference=discount,tax_assumption=tax,operating_margin_assumption=margin,
                terminal_growth_assumption=g,terminal_after_tax_roic_assumption=terminal_roic,
                rows=rows,next_year_terminal_nopat_cr=next_nopat,
                next_year_terminal_fcff_cr=next_fcff,terminal_value_cr=terminal_value,
                pv_terminal_cr=pv_terminal,operating_value_cr=operating_value,
                forward_liquid_assets_cr=forward_liquid_assets,
                forward_liquid_asset_date=str(cash_date),pv_liquid_assets_cr=pv_liquid,
                equity_value_cr=equity,rounded_shares_cr=shares_cr,
                conditional_equity_value_per_share=price,
                fair_pe_on_separately_sourced_fy27_eps_131=price/131,
                current_price=3122.7,current_pe_same_fy27_eps=3122.7/131,
                terminal_fraction_of_operating_value=pv_terminal/operating_value,
                fy28_margin_only_eps_sensitivity=margin_sensitivity,
                limitations=[
                    'FY28 sales 1000cr and FY29 midpoint 1375cr are ambitions, not binding orders.',
                    '23.5% is midpoint of tentative commentary, not an established through-cycle margin.',
                    'FY29 D&A and capex held at broker FY28 levels are author continuation assumptions.',
                    'Working-capital ratio assumes unchanged definitions and mix; LC financing can affect cash timing.',
                    'Cash bridge uses a March 2027 broker forecast, not observed valuation-date cash.',
                    'Other income excluded from operating NOPAT; liquid investments added separately.',
                    'Operating customer-finance income inside other income has not been separately valued.',
                    'Rounded shares; post-expansion ROIC and capital requirements remain unverified.',
                    'No automatic additional revenue or margin from announced trade agreements.'],
                sources=[
                    'https://shilchar.com/upload/power_investor_relations/sparkie-shilchartech-oct29-2026.pdf',
                    'https://www.sparkcapital.in/uploads/shilchar-technologies-ltd-q2fy27-result-update.pdf'])

if __name__=='__main__':
    output=calculate()
    output['sensitivities']=[calculate(k,r) for k,r in [(.115,.20),(.115,.30),(.13,.25)]]
    output['weaker_margin_stress']=calculate(margin=.208)
    target=ROOT/'public/research/shilchar-operating-dcf-2026-12-28.json'
    target.write_text(json.dumps(output,indent=2)+'\n')
    assert abs(sum(r['pv_fcff_cr'] for r in output['rows'])+output['pv_terminal_cr']+
               output['pv_liquid_assets_cr']-output['equity_value_cr'])<1e-8
    print('Working value',round(output['conditional_equity_value_per_share']),
          'FY27-EPS multiple',round(output['fair_pe_on_separately_sourced_fy27_eps_131'],1))
