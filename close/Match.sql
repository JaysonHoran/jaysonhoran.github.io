-- Jayson M.S. Horan | December close | SQLite 3.35+
-- Each test starts from the same purchase order. Quantities are visits.
-- Values in cents. All source records and policies are fictional.
-- Run the whole statement in a fresh database. No tables are changed.
WITH
purchase_order(po_id, vendor, ordered, rate) AS (
    VALUES (731, 'A', 100, 12000)
),
-- A posting request tests the control. Only an eligible invoice can pass.
-- accepted includes the 40 visits covered by the earlier invoice.
input(test, accepted, billed, price, ref, request_post) AS (
    VALUES
    ('T01', 70, 60, 12000, 'V-812', 1),
    ('T02', 70, 30, 12000, 'V-812', 0),
    ('T03', 70, 30, 12000, 'V-812', 1),
    ('T04', 70, 31, 12000, 'V-812', 1),
    ('T05', 70, 20, 12000, 'V-812', 1),
    ('T06',100, 60, 12001, 'V-812', 1),
    ('T07',100, 60, 11999, 'V-812', 1),
    ('T08',100, 60, 12000, ' v-411 ', 1),
    ('T09',100, 61, 12000, 'V-812', 1),
    ('T10', 40, 60, 12000, 'V-812', 1),
    ('T11',100, 60, 12000, 'V-812', 1),
    ('T12', 70, 60, 12001, 'V-411', 1)
),
receipts(test, po_id, signed_on, units) AS (
    SELECT test, 731, '2026-12-12', 40 FROM input
    UNION ALL SELECT test, 731, '2026-12-29', accepted - 40 FROM input
    UNION ALL SELECT test, 731, '2027-01-03', 100 - accepted FROM input
),
-- Vendor B has used the same reference as the new invoice from A.
-- Neither B's order nor January postings enter the December balance.
posted(po_id, vendor, ref, posted_on, units) AS (
    VALUES (731, 'A', 'V-411', '2026-12-15', 40),
           (932, 'B', 'V-812', '2026-12-18', 12),
           (889, 'A', 'V-812', '2027-01-09',  8)
),
-- Aggregate receipts and posted lines separately before joining the two.
received AS (
    SELECT test, po_id, SUM(units) AS signed
    FROM receipts WHERE signed_on < '2027-01-01' GROUP BY test, po_id
),
invoiced AS (
    SELECT po_id, vendor, SUM(units) AS prior
    FROM posted WHERE posted_on < '2027-01-01' GROUP BY po_id, vendor
),
terms AS (
    SELECT i.*, p.ordered, p.rate, r.signed, COALESCE(a.prior, 0) AS prior,
           EXISTS (
               SELECT 1 FROM posted h
               WHERE h.vendor=p.vendor AND UPPER(TRIM(h.ref))=UPPER(TRIM(i.ref))
                 AND h.posted_on < '2027-01-01'
           ) AS duplicate_ref
    FROM input i
    JOIN received r USING (test)
    JOIN purchase_order p USING (po_id)
    LEFT JOIN invoiced a ON a.vendor=p.vendor AND a.po_id=p.po_id
),
flags AS (
    SELECT *,
           billed > ordered-prior AS over_order,
           billed > signed-prior AS short_receipt,
           price <> rate AS wrong_price
    FROM terms
),
decision AS (
    SELECT *,
        CASE WHEN duplicate_ref OR over_order OR short_receipt OR wrong_price THEN 'Hold'
             WHEN request_post THEN 'Posted' ELSE 'Matched' END AS status
    FROM flags
),
lines AS (
    SELECT *, CASE WHEN status='Posted' THEN billed ELSE 0 END AS new_units
    FROM decision
)
SELECT test, status, duplicate_ref, over_order, short_receipt, wrong_price,
       signed-prior AS available, billed*price AS invoice_cents,
       new_units*rate AS new_ap_cents,
       (signed-prior-new_units)*rate AS accrual_cents,
       signed*rate AS expense_cents,
       CASE WHEN status='Posted' THEN 'Posted in December'
            WHEN wrong_price OR over_order OR duplicate_ref THEN 'Hold'
            ELSE 'Matched' END AS jan_3
FROM lines ORDER BY test;
