import yfinance as yf
from pathlib import Path
TICKERS=['SPY','QQQ','IWM','EFA','EEM','TLT','GLD','VNQ']
p=yf.download(TICKERS,start='2014-01-01',end='2026-01-01',auto_adjust=True,progress=False)['Close'].reindex(columns=TICKERS)
assert not p.empty and p.notna().all().all() and p.index.is_unique and (p>0).all().all()
p.to_csv(Path(__file__).parent/'market_data.csv')
