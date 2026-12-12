from pathlib import Path
import pandas as pd
import numpy as np
from scipy.optimize import minimize
ROOT=Path(__file__).parent

def simulate(p,kind,cost=.001,lookback=252,k=3,cap=.35,gamma=3):
    r=p.pct_change().to_numpy(); dates=p.index; n=p.shape[1]; w=np.zeros(n); v=1e6; rows=[]; fees=0
    for i in np.flatnonzero(dates.year>=2015):
        first=not rows
        if not first:
            g=1+w@r[i]; v*=g; w=w*(1+r[i])/g
        if first or dates[i].month!=dates[i-1].month:
            if kind!='SPY' or first:
                h=r[max(1,i-lookback):i]; target=np.zeros(n)
                if kind=='SPY': target[0]=1
                elif kind=='Equal weight': target[:]=1/n
                elif kind=='Momentum': target[np.argsort(np.prod(1+h,axis=0))[-k:]]=1/k
                else:
                    mu=h.mean(axis=0)*252; cov=np.cov(h,rowvar=False)*252
                    opt=minimize(lambda x:gamma/2*x@cov@x-mu@x,np.ones(n)/n,bounds=[(0,cap)]*n,constraints=[{'type':'eq','fun':lambda x:x.sum()-1}],method='SLSQP',options={'ftol':1e-10}); assert opt.success; target=opt.x
                assert abs(target.sum()-1)<1e-7 and target.min()>=-1e-8
                fee=v*cost*np.abs(target-w).sum(); fees+=fee; v-=fee; w=target
        rows.append((dates[i],v))
    return pd.Series(dict(rows)),fees

def stats(a,initial):
    r=a.pct_change().dropna(); return dict(total_return=a.iloc[-1]/initial-1,cagr=(a.iloc[-1]/initial)**(1/((a.index[-1]-a.index[0]).days/365.25))-1,volatility=r.std()*np.sqrt(252),sharpe=r.mean()/r.std()*np.sqrt(252),max_drawdown=(a/a.cummax()-1).min())
if __name__=='__main__':
    p=pd.read_csv(ROOT/'market_data.csv',index_col=0,parse_dates=True); rows=[]; periods=[]
    for kind in ['SPY','Equal weight','Momentum','Mean variance']:
        for bps in [0,5,10,25,50]:
            a,fee=simulate(p,kind,cost=bps/10000); rows.append(dict(strategy=kind,test='cost_bps',value=bps,fees=fee,**stats(a,1e6)))
            if bps==10:
                for start,end in [('2015','2020'),('2021','2025')]:
                    sub=a.loc[start:end]; prior=a.loc[a.index<sub.index[0]]; initial=prior.iloc[-1] if len(prior) else 1e6
                    # Include preceding close for second-period daily metrics.
                    series=pd.concat([prior.tail(1),sub]) if len(prior) else sub
                    periods.append(dict(strategy=kind,period=start+'–'+end,**stats(series,initial)))
        for param,values in ({'lookback':[63,126,189,252],'k':[2,3,4]} if kind=='Momentum' else {'cap':[.25,.35,.5],'gamma':[1,3,5,10]} if kind=='Mean variance' else {}).items():
            for value in values:
                a,fee=simulate(p,kind,**{param:value}); rows.append(dict(strategy=kind,test=param,value=value,fees=fee,**stats(a,1e6)))
    out=pd.DataFrame(rows); out.to_csv(ROOT/'sensitivity_results.csv',index=False); pd.DataFrame(periods).to_csv(ROOT/'subperiod_results.csv',index=False)
    print(out[['strategy','test','value','cagr','sharpe']].to_string(index=False)); print(pd.DataFrame(periods).to_string(index=False))
