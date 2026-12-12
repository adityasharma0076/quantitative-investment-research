"""Generate fictional prices, independent of any downloaded market data."""
import numpy as np
import pandas as pd
from pathlib import Path
rng=np.random.default_rng(42)
dates=pd.bdate_range('2014-01-01','2025-12-31')
n=len(dates)
factor=rng.normal(0,0.007,(n,1))
noise=rng.normal(0,0.008,(n,8))
r=0.0002+factor*np.array([1,1.2,.9,.8,.7,-.2,.1,.5])+noise
p=pd.DataFrame(100*np.exp(np.cumsum(r,axis=0)),index=dates,columns=['SPY','QQQ','IWM','EFA','EEM','TLT','GLD','VNQ'])
p.index.name='Date'
p.to_csv(Path(__file__).parent/'market_data.csv')
