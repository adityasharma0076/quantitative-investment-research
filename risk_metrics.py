import pandas as pd
import numpy as np
from pathlib import Path
ROOT=Path(__file__).resolve().parent

def calculate(nav):
    r=nav.pct_change().dropna(); b=r['SPY']; rows=[]
    for name,s in r.items():
        beta=s.cov(b)/b.var(); active=s-b; te=active.std()*np.sqrt(252)
        q=s.quantile(.05); dd=(nav[name]/nav[name].cummax()-1).min()
        cagr=(nav[name].iloc[-1]/1e6)**(252/len(s))-1
        rows.append(dict(Strategy=name,Beta=beta,Alpha_annual=252*(s.mean()-beta*b.mean()),Sortino=s.mean()*np.sqrt(252)/np.sqrt(np.mean(np.minimum(s,0)**2)),VaR95_loss=-q,CVaR95_loss=-s[s<=q].mean(),Tracking_error=te,Information_ratio=active.mean()*252/te if te>0 else np.nan,Calmar=cagr/abs(dd)))
    return pd.DataFrame(rows)

def stress(nav):
    rows=[]
    for label,start,end in [('COVID selloff','2020-02-19','2020-03-23'),('2022 calendar year','2021-12-31','2022-12-30')]:
        x=nav.loc[start:end]
        for name in x:
            rows.append(dict(Period=label,Strategy=name,Return=x[name].iloc[-1]/x[name].iloc[0]-1,Max_drawdown=(x[name]/x[name].cummax()-1).min()))
    return pd.DataFrame(rows)
if __name__=='__main__':
    nav=pd.read_csv(ROOT/'daily_nav.csv',index_col='Date',parse_dates=True)
    assert nav.index.is_unique and nav.index.is_monotonic_increasing and (nav>0).all().all() and not nav.isna().any().any()
    a=calculate(nav); b=stress(nav)
    assert np.all(a.CVaR95_loss>=a.VaR95_loss)
    assert abs(a.iloc[0].Beta-1)<1e-10 and a.iloc[0].Tracking_error==0
    a.to_csv(ROOT/'advanced_risk_metrics.csv',index=False); b.to_csv(ROOT/'stress_test_results.csv',index=False)
    print(a.to_string(index=False)); print(b.to_string(index=False))
