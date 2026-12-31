-- SQLite. Load annual.csv as annual, with its header row as column names.
-- Compare six consecutive fiscal years per issuer. Amounts are whole USD.
WITH inputs AS (
    SELECT symbol, name, cik, accession, start, "end", cash_tag, capex_tag,
           CAST(NULLIF(cash, '') AS INTEGER) AS operating,
           CAST(NULLIF(capex, '') AS INTEGER) AS purchases,
           CAST(NULLIF(paid, '') AS INTEGER) AS buybacks
    FROM annual
),
years AS (
    SELECT *, operating - purchases - buybacks AS balance,
           LAG("end") OVER (PARTITION BY symbol ORDER BY start) AS prior_end
    FROM inputs
    WHERE operating IS NOT NULL AND purchases IS NOT NULL AND buybacks > 0
)
SELECT symbol, MIN(name) AS name, MIN(start) AS first_start, MAX("end") AS last_end,
       SUM(operating) AS cash, SUM(purchases) AS capex, SUM(buybacks) AS paid,
       SUM(balance < 0) AS shortfall_years,
       SUM(MAX(-balance, 0)) AS shortfalls,
       SUM(MAX(balance, 0)) AS surpluses,
       SUM(balance) AS net,
       MIN(cash_tag = 'NetCashProvidedByUsedInOperatingActivities' AND
           capex_tag = 'PaymentsToAcquirePropertyPlantAndEquipment') AS primary_only,
       (COUNT(DISTINCT cash_tag) > 1 OR COUNT(DISTINCT capex_tag) > 1) AS concept_changed
FROM years
GROUP BY symbol
HAVING COUNT(*) = 6 AND COUNT(DISTINCT accession) = 6
   AND COUNT(DISTINCT cik) = 1 AND COUNT(DISTINCT name) = 1
   AND SUM(start = DATE(prior_end, '+1 day')) = 5
ORDER BY net, symbol;
