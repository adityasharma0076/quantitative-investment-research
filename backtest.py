import numpy as np
import pandas as pd
from scipy.optimize import minimize
from pathlib import Path

def run(p):
    assert p.index.is_monotonic_increasing and p.index.is_unique and p.notna().all().all() and (p>0).all().all()
    r=p.pct_change().dropna(); dates=p.index[p.index.year>=2015]; n=p.shape[1]
    names=['SPY','Equal weight','Momentum','Mean variance']; w={s:np.zeros(n) for s in names}; v=dict.fromkeys(names,1e6); rows=[]; trades=[]
    for d in dates:
        i=p.index.get_loc(d); prev=p.index[i-1]; first=d==dates[0]; reb=first or d.month!=prev.month
        for s in names:
            if not first:
                growth=1+w[s]@r.loc[d].values; v[s]*=growth; w[s]=w[s]*(1+r.loc[d].values)/growth
            if reb and (s!='SPY' or first):
                # Signal uses prior close; execution at current close.
                h=r.loc[:prev].tail(252); target=np.zeros(n)
                if s=='SPY': target[0]=1
                elif s=='Equal weight': target[:]=1/n
                elif s=='Momentum': target[np.argsort((1+h).prod().values)[-3:]]=1/3
                else:
                    mu=h.mean().values*252; cov=h.cov().values*252
                    opt=minimize(lambda x: 1.5*x@cov@x-mu@x,np.ones(n)/n,bounds=[(0,.35)]*n,constraints=[{'type':'eq','fun':lambda x:x.sum()-1}],method='SLSQP',options={'ftol':1e-10})
                    assert opt.success, opt.message
                    target=opt.x
                assert abs(target.sum()-1)<1e-7 and target.min()>=-1e-8
                turnover=np.abs(target-w[s]).sum(); cost=v[s]*.001*turnover; v[s]-=cost; w[s]=target
                trades.append([d,s,turnover,cost,*target])
        rows.append([d,*[v[s] for s in names]])
    nav=pd.DataFrame(rows,columns=['Date',*names]).set_index('Date'); t=pd.DataFrame(trades,columns=['Date','Strategy','Turnover','Cost',*p.columns]); return nav,t

def metrics(nav,t):
    out=[]
    for s in nav:
        a=nav[s]; daily=a.pct_change().dropna(); years=(a.index[-1]-a.index[0]).days/365.25; dd=a/a.cummax()-1
        out.append([s,a.iloc[-1],a.iloc[-1]/1e6-1,(a.iloc[-1]/1e6)**(1/years)-1,daily.std()*np.sqrt(252),daily.mean()/daily.std()*np.sqrt(252),dd.min(),t.loc[t.Strategy==s,'Cost'].sum()])
    return pd.DataFrame(out,columns=['Strategy','Final value','Total return','CAGR','Volatility','Sharpe (0% RF)','Max drawdown','Costs'])
if __name__=='__main__':
    root=Path(__file__).parent; p=pd.read_csv(root/'market_data.csv',index_col=0,parse_dates=True); nav,t=run(p); m=metrics(nav,t); nav.to_csv(root/'daily_nav.csv'); t.to_csv(root/'rebalance_log.csv',index=False); m.to_csv(root/'strategy_results.csv',index=False); print(p.shape,p.index[[0,-1]]); print(m.to_string(index=False)); print('Benchmark reconciliation',nav.SPY.iloc[-1],999000*p.SPY.iloc[-1]/p.SPY.loc[nav.index[0]])
