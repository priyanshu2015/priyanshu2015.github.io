"""Matched-date price returns and comparable operating arithmetic; no causal model."""
import json
from pathlib import Path

def calculate():
    result={}
    for symbol,start,end,pe_start,pe_end in [
        ('VOLTAMP',7852,9601,24.17,30.05),
        ('SHILCTECH',3827,3122.7,24.66,28.68)]:
        price_factor=end/start;multiple_factor=pe_end/pe_start
        result[symbol]=dict(start_price=start,end_price=end,price_return=price_factor-1,
                            vendor_trailing_pe_start=pe_start,vendor_trailing_pe_end=pe_end,
                            multiple_change=multiple_factor-1,
                            algebraically_implied_eps_change=price_factor/multiple_factor-1)
    # From Voltamp's filed financial statements, amounts converted lakh -> crore.
    current=(10949.56-792.65+43.44+378.28)/100
    previous=(10419.45-1476.27+59.67+353.43)/100
    result['VOLTAMP']['q2']=dict(revenue_cr=684.1919,prior_revenue_cr=482.5625,
        revenue_growth=68419.19/48256.25-1,pat_cr=85.0828,prior_pat_cr=78.8502,
        pat_growth=8508.28/7885.02-1,ebitda_ex_other_income_cr=current,
        prior_ebitda_ex_other_income_cr=previous,ebitda_growth=current/previous-1,
        ebitda_margin=current/684.1919,prior_ebitda_margin=previous/482.5625)
    result['VOLTAMP']['h1']=dict(revenue_growth=122797.68/90613.92-1,
                                pat_growth=17630.56/15839.90-1)
    result['SHILCTECH']['q2']=dict(revenue_cr=192.61,prior_revenue_cr=171.28,
        revenue_growth=192.61/171.28-1,pat_cr=32.98,prior_pat_cr=45.94,
        pat_growth=32.98/45.94-1,ebitda_ex_other_income_cr=40.06,
        prior_ebitda_ex_other_income_cr=53.60,ebitda_growth=40.06/53.60-1,
        ebitda_margin=40.06/192.61,prior_ebitda_margin=53.60/171.28)
    result['SHILCTECH']['h1']=dict(revenue_growth=327.22/330.03-1,
                                  pat_growth=53.84/87.43-1)
    return dict(start_date='2025-12-31',end_date='2026-12-24',exchange='NSE',
                return_basis='price only, excludes dividends',companies=result,
                notes=[
                    'EPS change is algebra implied by dated prices and vendor historical P/Es, not a separately verified reported EPS series.',
                    'Vendor per-share fields and definitions require reconciliation; use approximate decomposition, not spurious exact attribution.',
                    'A December order cannot explain the entire calendar-year return.',
                    'Operating divergence and rerating are evidence, not proof of the cause of every price change.'],
                sources=[
                    'https://www.equitypandit.com/historical-data/voltamp',
                    'https://www.equitypandit.com/historical-data/531201',
                    'https://www.marketscreener.com/quote/stock/VOLTAMP-TRANSFORMERS-LIMI-9059651/quotes/',
                    'https://finance.yahoo.com/quote/VOLTAMP.NS/key-statistics/',
                    'https://finance.yahoo.com/quote/SHILCTECH.NS/key-statistics/',
                    'https://nsearchives.nseindia.com/corporate/VOLTAMP_29102026162453_BM_30092026.pdf',
                    'https://files.tijorifinance.com/insight/india/3582/Investor%20Presentation/IP-Oct26.pdf',
                    'https://economictimes.indiatimes.com/shilchar-technologies-ltd/halfyearly/companyid-7137.cms'])

if __name__=='__main__':
    data=calculate()
    root=Path(__file__).resolve().parents[2]
    (root/'public/research/voltamp-shilchar-2026-12-28.json').write_text(json.dumps(data,indent=2)+'\n')
    for name,c in data['companies'].items():
        assert abs((1+c['algebraically_implied_eps_change'])*(1+c['multiple_change'])-
                   (1+c['price_return']))<1e-10
        print(name,'price return',round(c['price_return']*100,2),
              'Q2 sales/profit',round(c['q2']['revenue_growth']*100,1),round(c['q2']['pat_growth']*100,1))
