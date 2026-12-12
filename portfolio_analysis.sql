-- SQLite; load daily_nav.csv into daily_nav with original column names.
-- Daily strategy returns, using the previous available trading date.
WITH returns AS (
 SELECT Date, SPY / LAG(SPY) OVER (ORDER BY Date)-1 AS spy_return,
 "Equal weight" / LAG("Equal weight") OVER (ORDER BY Date)-1 AS equal_return,
 Momentum / LAG(Momentum) OVER (ORDER BY Date)-1 AS momentum_return,
 "Mean variance" / LAG("Mean variance") OVER (ORDER BY Date)-1 AS mv_return
 FROM daily_nav
)
SELECT substr(Date,1,4) AS year, count(spy_return) AS observations,
 avg(spy_return) AS avg_spy, avg(equal_return) AS avg_equal,
 avg(momentum_return) AS avg_momentum, avg(mv_return) AS avg_mv
FROM returns GROUP BY year ORDER BY year;
