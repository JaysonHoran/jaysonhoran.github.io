-- This panel retains pre-study NVIDIA records while leaving study.sql unchanged.
CREATE VIEW full_releases AS
SELECT symbol,slot,fiscal,ended,released,actual,prior,low,high,url,pos FROM releases
UNION ALL SELECT symbol,slot,fiscal,ended,released,actual,prior,low,high,url,pos FROM earlier_releases;

CREATE VIEW revenue_windows AS
SELECT *,
 lag(actual) OVER w AS previous_q,
 lag(actual,4) OVER w AS prior_year_q,
 lag(low) OVER w AS guided_low,
 lag(high) OVER w AS guided_high,
 lag(url) OVER w AS guidance_source,
 CASE WHEN count(*) OVER y=4 THEN sum(actual) OVER y END AS last_four
FROM full_releases
WINDOW w AS (PARTITION BY symbol ORDER BY pos),
       y AS (PARTITION BY symbol ORDER BY pos ROWS BETWEEN 3 PRECEDING AND CURRENT ROW);

CREATE VIEW revenue_history AS
SELECT symbol,slot,fiscal,ended,released,actual AS revenue_m,
       100*(actual/previous_q-1) AS qoq_pct,
       100*(actual/prior_year_q-1) AS yoy_pct,
       round(last_four,3) AS four_q_m,
       100*(last_four/(lag(last_four,4) OVER (PARTITION BY symbol ORDER BY pos))-1) AS four_q_growth_pct,
       (guided_low+guided_high)/2 AS original_mid_m,
       100*(2*actual/(guided_low+guided_high)-1) AS surprise_pct,
       low AS next_low_m, high AS next_high_m, url, guidance_source,
       CASE WHEN pos<0 THEN 'Prior NVIDIA series' ELSE 'Common window' END AS sample
FROM revenue_windows;

