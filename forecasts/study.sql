-- Calendar slots are only a common indexing convention. All history is issuer specific.
CREATE VIEW origins AS
SELECT a.symbol, a.slot AS origin_slot, a.fiscal AS origin_fiscal,
       a.released AS issued, a.actual AS flat, a.low, a.high, (a.low+a.high)/2.0 AS mid,
       a.url AS guidance_source, b.slot, b.fiscal, b.ended, b.released, b.actual, b.url AS result_source,
       b.actual / ((a.low+a.high)/2.0) AS ratio, a.pos
FROM releases a LEFT JOIN releases b ON a.symbol=b.symbol AND a.pos=b.pos-1;

-- The issue release contains both the newest actual and next quarter's outlook.
-- Do not include the outcome at the origin under evaluation.
CREATE VIEW history AS
SELECT o.symbol, o.pos, h.ratio, h.pos AS lag_pos,
       ROW_NUMBER() OVER (PARTITION BY o.symbol,o.pos ORDER BY h.ratio,h.pos) AS rn
FROM origins o JOIN origins h
 ON o.symbol=h.symbol AND h.pos BETWEEN o.pos-4 AND o.pos-1
 AND h.released<=o.issued;

CREATE VIEW projections AS
WITH adjustments AS (
 SELECT symbol,pos,AVG(CASE WHEN rn IN (2,3) THEN ratio END) AS factor,
        MAX(CASE WHEN lag_pos=pos-1 THEN ratio END) AS last_ratio
 FROM history GROUP BY symbol,pos HAVING COUNT(*)=4
)
SELECT o.*, mid*a.factor AS rolling, mid*a.last_ratio AS latest, mid*1.02 AS bump,
       CASE WHEN actual IS NULL THEN 'Pending' WHEN high=low THEN 'Point'
            WHEN actual>high THEN 'Above' WHEN actual<low THEN 'Below' ELSE 'Inside' END AS location
FROM origins o LEFT JOIN adjustments a USING (symbol,pos);

CREATE VIEW score_rows AS
WITH methods(method) AS (VALUES ('flat'),('mid'),('high'),('rolling'),('latest'),('bump')),
pairs AS (SELECT p.symbol,p.slot,p.actual,p.mid,m.method,
 CASE m.method WHEN 'flat' THEN flat WHEN 'mid' THEN mid WHEN 'high' THEN high
 WHEN 'rolling' THEN rolling WHEN 'latest' THEN latest ELSE bump END AS projected
 FROM projections p CROSS JOIN methods m
 WHERE p.actual IS NOT NULL AND p.rolling IS NOT NULL)
SELECT *,abs(projected-actual) AS abs_error,100*abs(projected-actual)/actual AS ape,
       100*(projected-actual)/actual AS bias,
       abs(projected-actual)<abs(mid-actual) AS win_vs_mid FROM pairs;

CREATE VIEW scorecard AS
SELECT symbol,method,count(*) AS n,avg(ape) AS mape,avg(abs_error) AS mae,
       100*sum(abs_error)/sum(actual) AS wape,avg(bias) AS mpe,sum(win_vs_mid) AS wins
FROM score_rows GROUP BY symbol,method;

CREATE VIEW peer_tests AS
SELECT method,count(*) AS n,avg(ape) AS mape,100*sum(abs_error)/sum(actual) AS wape,
       avg(bias) AS mpe,sum(win_vs_mid) AS wins
FROM score_rows WHERE symbol!='NVDA' GROUP BY method;

CREATE VIEW next_test AS SELECT symbol,issued,origin_fiscal,mid,high,rolling,
       (mid+rolling)/2 AS crossover, guidance_source FROM projections WHERE actual IS NULL;

