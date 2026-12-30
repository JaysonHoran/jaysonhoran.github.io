-- B.C. Capital Ledger | Budget 2016 to Budget 2026 | CAD millions
-- sqlite3 -header -column combined.sqlite < BC-Capital-Reconciliation.sql
-- https://jaysonhoran.github.io/bc-capital-ledger/inventory/combined.sqlite
-- "through" is the spending cutoff, so Budget 2016 starts at December 2015.
-- Use the total estimated cost, not spending to date or the provincial share.

WITH sequence AS (
    SELECT report AS later, LAG(report) OVER w AS earlier,
           total AS closing, LAG(total) OVER w AS opening, through
    FROM reports
    WHERE through BETWEEN '2015-12-31' AND '2025-12-31'
    WINDOW w AS (ORDER BY through)
),
-- Keep both sides of every pair. A missing row means the project was
-- off the list. It does not tell us whether work started or finished.
sides AS (
    SELECT s.later, o.project, o.total AS old_cost, NULL AS new_cost
    FROM sequence s JOIN observations o ON o.report = s.earlier
    UNION ALL
    SELECT s.later, o.project, NULL, o.total
    FROM sequence s JOIN observations o ON o.report = s.later
    WHERE s.earlier IS NOT NULL
),
projects AS (
    SELECT later, project, MAX(old_cost) AS prior, MAX(new_cost) AS current_cost
    FROM sides
    GROUP BY later, project
),
movement AS (
    SELECT later, COUNT(current_cost - prior) AS matches,
           SUM(current_cost - prior) AS revisions,
           SUM(CASE WHEN prior IS NULL THEN current_cost ELSE 0 END) AS added,
           SUM(CASE WHEN current_cost IS NULL THEN -prior ELSE 0 END) AS removed,
           SUM(prior) AS old_sum, SUM(current_cost) AS new_sum
    FROM projects
    GROUP BY later
)
-- A printed total can differ from the sum of the rows. Keep the
-- change in that difference separate from revisions to project estimates.
SELECT earlier, later, opening, matches, revisions, added, removed,
       (closing - new_sum) - (opening - old_sum) AS residual, closing
FROM sequence JOIN movement USING (later)
ORDER BY through;
