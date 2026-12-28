"""Dated valuation scenarios and operating sensitivities for the sector articles.

All extrapolated growth, capital returns and terminal assumptions are explicit
author scenarios. They are not company guidance or calibrated price targets.
Run: python3 scripts/research/company-valuation-cases.py
"""
import json
import math
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
AS_OF = date(2026, 12, 24)


def equity_case(first_eps, known_eps, growth, high_roe, mature_roe, mature_g,
                required_return, years, month, day, cash_overrides=None,
                extra_equity_value=0):
    """Discount annual distributions, explicitly showing capital requirements.

    Cash retention funds the following year's earnings under the stated ROE
    proxy. Negative cash is an owner funding requirement, not free financing.
    Indian FY27's remaining partial period receives zero cash by convention;
    known broker cash overrides apply to later complete periods where supplied.
    No opening net-cash addition is made unless separately specified.
    """
    if not (0 <= mature_g < required_return and mature_g < mature_roe):
        raise ValueError('Invalid terminal assumptions')
    cash_overrides = cash_overrides or {}
    eps = []
    for i in range(years):
        eps.append(known_eps[i] if i < len(known_eps) else eps[-1]*(1+growth))
    rows=[]
    for i,e in enumerate(eps):
        payment_date=date(2027+i,month,day)
        time=(payment_date-AS_OF).days/365.25
        next_growth=eps[i+1]/e-1 if i+1<len(eps) else mature_g
        capital_return=high_roe if i+1<len(eps) else mature_roe
        cash=e*(1-next_growth/capital_return)
        basis='earnings less scenario reinvestment'
        if i in cash_overrides:
            cash=cash_overrides[i]
            basis='explicit cash override; see assumptions'
        if month==3 and i==0:
            cash=0
            basis='remaining FY27 cash excluded; no full-year cash counted twice'
        rows.append(dict(year=2027+i,eps=e,time_years=time,distribution=cash,
                         next_growth=next_growth,basis=basis,
                         pv_distribution=cash/(1+required_return)**time))
    terminal_forward_pe=(1-mature_g/mature_roe)/(required_return-mature_g)
    terminal=eps[-1]*(1+mature_g)*terminal_forward_pe
    terminal += extra_equity_value
    pv_terminal=terminal/(1+required_return)**rows[-1]['time_years']
    pv_cash=sum(row['pv_distribution'] for row in rows)
    value=pv_cash+pv_terminal
    return dict(first_forward_eps=first_eps,required_return=required_return,
                high_phase_growth_assumption=growth,high_phase_return_assumption=high_roe,
                mature_roe=mature_roe,mature_growth=mature_g,
                years_of_financial_forecasts=years,rows=rows,
                terminal_trailing_pe=terminal_forward_pe*(1+mature_g),
                terminal_equity_price=terminal,
                pv_cash=pv_cash,pv_terminal=pv_terminal,
                added_equity_value=extra_equity_value,equity_value_per_share=value,
                fair_pe_on_first_forward_eps=value/first_eps,
                terminal_fraction=pv_terminal/value)


def owner_irr(value, purchase_price):
    """Hypothetical full cash distributions/capital calls plus terminal sale."""
    def npv(rate):
        return (sum(x['distribution']/(1+rate)**x['time_years'] for x in value['rows'])
                +value['terminal_equity_price']/(1+rate)**value['rows'][-1]['time_years']
                -purchase_price)
    lo,hi=-.90,3.0
    if npv(lo)*npv(hi)>0:return None
    for _ in range(120):
        mid=(lo+hi)/2
        if npv(mid)>0:lo=mid
        else:hi=mid
    return (lo+hi)/2


def bank_case(book, price, roe, book_growth, terminal_roe, years=5,
              required_return=.13, mature_growth=.06):
    """Clean-surplus illustration; annual dates start one year after cutoff.

    Not a regulatory capital forecast. Subsidiaries remain in the book base;
    there is no separate subsidiary addition or double counting of book value.
    """
    rows=[]
    opening=book
    for year in range(1,years+1):
        earnings=opening*roe
        retained=opening*book_growth
        cash=earnings-retained
        ending=opening+retained
        rows.append(dict(year=year,opening_book=opening,earnings=earnings,
                         retained=retained,ending_book=ending,distribution=cash,
                         time_years=year,pv_distribution=cash/(1+required_return)**year))
        opening=ending
    pb=(terminal_roe-mature_growth)/(required_return-mature_growth)
    terminal=opening*pb
    value=sum(x['pv_distribution'] for x in rows)+terminal/(1+required_return)**years
    case=dict(rows=rows,terminal_equity_price=terminal,equity_value_per_share=value,
              opening_book=book,roe=roe,book_growth=book_growth,
              terminal_roe=terminal_roe,mature_growth=mature_growth,
              required_return=required_return,mature_pb=pb,fair_pb=value/book)
    case['owner_irr_full_distribution_assumption']=owner_irr(case,price)
    return case


def calculate():
    diluted_aero_shares_cr=(132_330_000+1_500_000+2_327_000)/10_000_000
    aero_eps=[pat/diluted_aero_shares_cr for pat in [113.2,145.4,197.5]]
    cases={
        'GEV':dict(first_eps=26.52,known_eps=[26.52],growth=.20,high_roe=.30,
                   mature_g=.03,years=5,month=12,day=31),
        'VRT':dict(first_eps=9.93,known_eps=[9.93],growth=.25,high_roe=.40,
                   mature_g=.03,years=5,month=12,day=31),
        'VST':dict(first_eps=9.83,known_eps=[9.83],growth=.12,high_roe=.20,
                   mature_g=.03,years=4,month=12,day=31),
        'SHILCTECH':dict(first_eps=131,known_eps=[131,202],growth=.20,high_roe=.30,
                   mature_g=.06,years=6,month=3,day=31,
                   cash_overrides={1:201/1.14}),
        'QPOWER':dict(first_eps=27.3,known_eps=[27.3,46.3],growth=.25,high_roe=.30,
                   mature_g=.06,years=6,month=3,day=31),
        'AEROFLEX':dict(first_eps=aero_eps[0],known_eps=aero_eps,growth=.20,high_roe=.30,
                   mature_g=.06,years=6,month=3,day=31,
                   cash_overrides={1:-57.5/diluted_aero_shares_cr,
                                   2:73.2/diluted_aero_shares_cr},
                   extra_equity_value=200.53/diluted_aero_shares_cr),
    }
    prices=dict(GEV=813.74,VRT=185.55,VST=148.74,SHILCTECH=3122.7,QPOWER=1694.6,AEROFLEX=531.1)
    result={}
    for symbol,p in cases.items():
        variants=[]
        for r in [.115,.13]:
            for roe in [.20,.30]:
                v=equity_case(**p,mature_roe=roe,required_return=r)
                v['current_pe_same_forward_eps']=prices[symbol]/p['first_eps']
                variants.append(v)
        extensions=[]
        for remaining_full_years in [3,5,7,10]:
            n=remaining_full_years+(1 if p['month']==3 else 0)
            if n<len(p['known_eps']):continue
            q={**p,'years':n}
            v=equity_case(**q,mature_roe=.25,required_return=.115)
            extensions.append(dict(forecast_years=n,full_future_years=remaining_full_years,
                                   remaining_years=v['rows'][-1]['time_years'],
                                   pe=v['fair_pe_on_first_forward_eps']))
        result[symbol]=dict(price=prices[symbol],inputs=p,variants=variants,
                            duration_sensitivities=extensions)
        scenario_cases={}
        for scenario in ['downside','base','upside']:
            q={**p}
            if scenario=='downside':
                haircut=.25
                q['first_eps']=p['first_eps']*(1-haircut)
                q['known_eps']=[e*(1-haircut) for e in p['known_eps']]
                q['growth']=p['growth']*.5
                q['years']=max(len(p['known_eps']),p['years']-2)
                q['cash_overrides']={i:v*(.75 if v>=0 else 1.25)
                                     for i,v in p.get('cash_overrides',{}).items()}
                terminal_roe,r=.20,.13
            elif scenario=='upside':
                q['years']=p['years']+2
                terminal_roe,r=.30,.115
            else:
                terminal_roe,r=.25,.115
            v=equity_case(**q,mature_roe=terminal_roe,required_return=r)
            horizon=v['rows'][-1]['time_years']
            v['annualised_terminal_price_return_excluding_distributions']=(v['terminal_equity_price']/prices[symbol])**(1/horizon)-1
            v['owner_irr_full_distribution_assumption']=owner_irr(v,prices[symbol])
            v['present_value_gap']=v['equity_value_per_share']/prices[symbol]-1
            scenario_cases[scenario]=v
        result[symbol]['scenarios']=scenario_cases
        result[symbol]['base_hurdle_sensitivities']=[
            equity_case(**p,mature_roe=.25,required_return=k)
            for k in [.115,.13]]
        base=scenario_cases['base']
        # Ex-distribution continuation value; this is a model path, not a quote forecast.
        path=[dict(time_years=0,model_price=base['equity_value_per_share'],
                   eps=p['first_eps'],pe=base['fair_pe_on_first_forward_eps'])]
        for row in base['rows']:
            t=row['time_years']; k=base['required_return']
            future_cash=sum(x['distribution']/(1+k)**(x['time_years']-t)
                            for x in base['rows'] if x['time_years']>t)
            value_at_t=future_cash+base['terminal_equity_price']/(1+k)**(base['rows'][-1]['time_years']-t)
            path.append(dict(time_years=t,year=row['year'],eps=row['eps'],
                             distribution=row['distribution'],model_price=value_at_t,
                             pe=value_at_t/row['eps']))
        result[symbol]['base_case_continuation_path']=path
        # Solve the minimum integer horizon needed to justify the observed price.
        implied=None
        for n in range(max(2,len(p['known_eps'])),61):
            candidate=equity_case(**{**p,'years':n},mature_roe=.25,required_return=.115)
            if candidate['equity_value_per_share']>=prices[symbol]:
                implied=dict(forecast_years=n,remaining_years=candidate['rows'][-1]['time_years'],
                             equity_value_per_share=candidate['equity_value_per_share'])
                break
        result[symbol]['market_implied_duration_integer_test']=implied
    banks={}
    for name,p,pb,pe in [('HDFC',859.8,2.18,16.57),('ICICI',1630,3.00,20.02),
                         ('Axis',1393.3,1.88,14.55),('SBI',1092,1.50,11.15)]:
        banks[name]=dict(price=p,vendor_pb=pb,vendor_pe=pe,
                         implied_book_per_share=p/pb,
                         steady_roe_required_at_13pct_return_6pct_growth=.06+pb*(.13-.06))
    icici=dict(eps=[82.7,99.9,118.1],bvps=[541.2,639.9,756.9],price=1630)
    icici['pe_by_year']=[1630/e for e in icici['eps']]
    icici['pb_by_year']=[1630/b for b in icici['bvps']]
    icici['eps_cagr_fy27_fy29']=(118.1/82.7)**.5-1
    # Annualised balance-sheet sensitivities, holding other variables unchanged.
    icici['cd_ratio_q2']=18316/20498.74
    icici['earning_asset_proxy_cr']=4*25339/.0418
    icici['nim_10bp_annual_nii_cr']=icici['earning_asset_proxy_cr']*.001
    icici['extra_25bp_credit_cost_on_period_end_loans_cr']=1831600*.0025
    icici['combined_pat_stress_cr']=(icici['nim_10bp_annual_nii_cr']+
                 icici['extra_25bp_credit_cost_on_period_end_loans_cr'])*.75
    bank_scenarios={name:bank_case(544,1630,roe,g,terminal_roe)
                    for name,roe,g,terminal_roe in [
                        ('downside',.14,.08,.14),('base',.17,.12,.16),
                        ('upside',.20,.14,.20)]}
    # Separate sector illustrations; the EPS baseline is explicitly identified.
    electronics={}
    for name,eps,growth,r_high,r_terminal,k,n in [
        ('downside',[62.6*.75,87.4*.75],.10,.20,.16,.13,4),
        ('base',[62.6,87.4],.20,.25,.20,.13,6),
        ('longer_growth',[62.6,87.4],.25,.30,.25,.115,8)]:
        v=equity_case(eps[0],eps,growth,r_high,r_terminal,.06,k,n,3,31)
        v['owner_irr_full_distribution_assumption']=owner_irr(v,5343.4)
        electronics[name]=v
    processor={}
    for name,eps,g,r_high,r_terminal in [
        ('downside',14.99*.75,.05,.15,.12),
        ('base',14.99,.10,.20,.16),
        ('upside',14.99*1.25,.15,.25,.20)]:
        # Dec year-end is an annual timing convention, not a fiscal-year claim.
        v=equity_case(eps,[eps],g,r_high,r_terminal,.05,.13,5,12,24)
        v['owner_irr_full_distribution_assumption']=owner_irr(v,193.25)
        processor[name]=v
    metrics=dict(
        shilchar_fy28_eps_growth=202/131-1,
        shilchar_fy28_margin_1pp_ebitda_cr=1084*.01,
        shilchar_fy28_fcf_to_pat=201/231,
        qpower_fy28_eps_growth=46.3/27.3-1,
        qpower_share_dilution=81351531/77444100-1,
        shilchar_capacity_equivalent_years_at_20pct_volume_growth=math.log(14000/7500)/math.log(1.2),
        shilchar_fy32_sales_if_eps_growth_is_all_volume_and_margin_constant_cr=1084*1.2**4,
        aero_skid_capacity_equivalent_years_at_20pct_volume_growth=math.log(40000/15000)/math.log(1.2),
        aeroflex_h1_pat_before_and_after_depreciation_change_cr=[55.35,55.35-8.2348],
        aeroflex_diluted_shares_cr=diluted_aero_shares_cr,
        aeroflex_fy29_eps_old_and_diluted=[15.3,aero_eps[2]],
        aeroflex_fy28_cfo_less_capex_cr=92.5-150,
        aero_skid_planned_revenue_per_unit_lakh=900*100/40000,
        aero_revenue_if_old_realisation_used_cr=40000*3.39/100,
        vistra_2027_2030_fcf_per_share_growth_cagr=1.7**(1/3)-1,
        tieramet_q2_volume_growth=7313/6830-1,
        tieramet_q2_realisation_growth=1363/826-1,
        tieramet_q2_ebitda_per_kg_bridge_cr=7313*1000*72/10_000_000,
        tieramet_receivables_10day_release_proxy_cr=1738.1434*2/365*10,
        tieramet_borrowings_1pp_interest_cr=478.4*.01,
        kaynes_wc_46day_release_proxy_cr=1898.727*2/365*46,
        bel_h1_pat_margin=2589/12824,
        bel_prior_h1_pat_margin=2255/10180,
        tieramet_price_to_restated_fy26_eps=193.25/14.99,
        price_growth_20pct_eps_three_years_30to20pe=1.2**3*20/30-1,
        tieramet_15pct_revenue_stress_cr=1034.6301*.85,
        tieramet_15pct_price_stress_ebitda_cr=[1034.6301*.85*m for m in [.045,.05]],
    )
    return dict(as_of=str(AS_OF),model_status='Power/grid EPS cases superseded as company valuation conclusions; retained as illustrative audit trail',
                model_revision='2026-12-28; longer provisional growth base; forecast coverage is not maturity',
                valuation_method='two-stage equity DCF: discounted distributable cash plus discounted justified mature equity value',
                horizon_policy='Earlier fixed-horizon power/grid screens are superseded. Use the article evidence judgement and Shilchar operating DCF; do not infer a validated group fair P/E from these illustrations.',
                scenario_inputs_are_not_guidance=True,company_cases=result,
                bank_price_requirements=banks,icici_forecast_and_sensitivities=icici,
                icici_clean_surplus_scenarios=bank_scenarios,
                centum_conditional_scenarios=electronics,
                tieramet_normalised_earnings_screens=processor,
                operating_calculations=metrics,
                cautions=[
                    'EPS forecasts and extrapolated EPS are distinguished in article tables.',
                    'Capital-return assumptions are equity-model proxies, not pre-tax ROCE.',
                    'No general opening net-cash addition; EPS includes financing costs.',
                    'Aeroflex assumes proposed financing completes, gross proceeds retained initially, no issue costs.',
                    'Aeroflex cash overrides are broker OCF less capex, with classification/interest limitations.',
                    'Vistra uses earnings scenarios; FCFbG growth containing buybacks is not also distributed.',
                    'India first partial-year distributions excluded; future cash dated to fiscal year end.',
                    'No FX, tax or transaction-cost prediction; returns are local-currency preferences.'])


if __name__=='__main__':
    data=calculate()
    target=ROOT/'public/research/company-valuation-cases-2026-12-27.json'
    target.write_text(json.dumps(data,indent=2)+'\n')
    for symbol,c in data['company_cases'].items():
        base=c['variants'][:2]
        print(symbol,'same-EPS current PE',round(base[0]['current_pe_same_forward_eps'],2),
              '11.5% scenario PE',[round(x['fair_pe_on_first_forward_eps'],2) for x in base],
              'values',[round(x['equity_value_per_share'],2) for x in base])
    print(json.dumps(data['operating_calculations'],indent=2))
