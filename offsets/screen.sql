-- Ontario Financial Information Returns, 2019–2025. All money is in CAD cents.
-- verify.py loads one filing per (year, id). A missing year cannot form a pair.
WITH
thresholds(threshold) AS (
    VALUES (100000000), (200000000), (500000000), (1500000000), (6000000000)
),
pairs AS (
    SELECT c.year, c.id, c.name, c.tier,
           p.net_assets AS prior, c.net_assets AS current,
           c.net_assets - p.net_assets AS endpoints,
           c.change AS reported,
           c.opening - p.closing AS carry,
           c.adjustment, c.oci,
           p.closing - p.net_assets AS prior_gap,
           c.net_assets - c.closing AS current_gap,
           c.revenue
    FROM filings AS c
    JOIN filings AS p ON p.id = c.id AND p.year = c.year - 1
),
bridge AS (
    SELECT *,
           endpoints - reported AS net,
           max(abs(carry), abs(adjustment), abs(oci), abs(prior_gap), abs(current_gap)) AS largest_line
    FROM pairs
),
screen AS (
    SELECT threshold, bridge.*,
           CASE
               WHEN abs(net) > threshold AND largest_line > threshold THEN 'both'
               WHEN abs(net) > threshold THEN 'netOnly'
               WHEN largest_line > threshold THEN 'lineOnly'
               ELSE 'neither'
           END AS decision
    FROM bridge CROSS JOIN thresholds
)
SELECT *, count(*) OVER (PARTITION BY threshold, decision) AS decision_count
FROM screen
ORDER BY threshold, max(abs(net), largest_line) DESC, year, id;
