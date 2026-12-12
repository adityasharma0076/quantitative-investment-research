import unittest
import numpy as np
import pandas as pd
from pathlib import Path
from backtest import run, metrics
from risk_metrics import calculate
ROOT=Path(__file__).parent
class Validation(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.p=pd.read_csv(ROOT/'market_data.csv',index_col=0,parse_dates=True)
  cls.nav,cls.trades=run(cls.p)
 def test_benchmark(self):
  self.assertAlmostEqual(self.nav.SPY.iloc[-1],999000*self.p.SPY.iloc[-1]/self.p.SPY.loc[self.nav.index[0]],places=6)
 def test_allocations(self):
  w=self.trades[self.p.columns]; np.testing.assert_allclose(w.sum(axis=1),1,atol=1e-7); self.assertGreaterEqual(w.min().min(),-1e-8)
  self.assertLessEqual(w.loc[self.trades.Strategy=='Mean variance'].max().max(),.35000001)
 def test_saved_results(self):
  nav,trades=run(self.p); np.testing.assert_allclose(metrics(self.nav,self.trades).iloc[:,1:],metrics(nav,trades).iloc[:,1:],rtol=1e-8)
 def test_risk(self):
  r=calculate(self.nav); self.assertAlmostEqual(r.Beta.iloc[0],1); self.assertTrue((r.CVaR95_loss>=r.VaR95_loss).all())
 def test_future_prices(self):
  p=self.p.copy(); cutoff=pd.Timestamp('2017-01-01'); p.loc[p.index>=cutoff]*=1.5
  nav,_=run(p); np.testing.assert_allclose(nav.loc[nav.index<cutoff],self.nav.loc[self.nav.index<cutoff])
if __name__=='__main__': unittest.main()
