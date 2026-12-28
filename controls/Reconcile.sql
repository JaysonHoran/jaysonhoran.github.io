-- Two books, one control total. Jayson M.S. Horan
-- Standalone SQLite 3.35+ demonstration. All records are synthetic.
-- Units and CAD cents per unit are integers. Each trade has one delivery date.
-- The snapshot includes only messages available at 16:00 UTC on the same day.
-- Higher version wins even if an earlier version arrived later.
-- A duplicate latest version blocks comparison. No arbitrary tiebreak.
-- Never send a settlement instruction from this example.
WITH
cutoff(t) AS (VALUES ('16:00')),
events(book,id,ver,received,state,party,delivery,units,cents) AS (
 VALUES
 ('Desk',101,1,'11:13','Live','North','2027-01-04',200,5000),
 ('Desk',102,1,'11:15','Live','North','2027-01-05',220,5000),
 ('Desk',103,1,'11:21','Live','Bay','2027-01-06',150,5000),
 ('Desk',104,1,'11:34','Live','Stone','2027-01-06',100,5000),
 ('Desk',104,2,'13:40','Void','Stone','2027-01-06',100,5000),
 ('Desk',105,1,'12:20','Live','Stone','2027-01-06',100,5000),
 ('Desk',106,2,'14:10','Live','Bay','2027-01-07',170,5000),
 ('Desk',106,1,'14:45','Live','Bay','2027-01-07',160,5000),
 ('Desk',107,1,'14:12','Live','Bay','2027-01-07',160,5000),
 ('Desk',108,1,'15:01','Live','North','2027-01-08',90,5000),
 ('Desk',109,1,'15:11','Live','Stone','2027-01-08',110,5000),
 ('Ledger',101,1,'11:19','Live','North','2027-01-04',220,5000),
 ('Ledger',102,1,'11:23','Live','North','2027-01-05',200,5000),
 ('Ledger',103,1,'11:59','Live','North','2027-01-06',150,5000),
 ('Ledger',104,1,'12:16','Live','Stone','2027-01-06',100,5000),
 ('Ledger',106,1,'12:41','Live','Bay','2027-01-07',160,5000),
 ('Ledger',106,2,'14:25','Live','Bay','2027-01-07',170,5000),
 ('Ledger',107,1,'14:23','Live','Bay','2027-01-07',160,5000),
 ('Ledger',108,1,'15:11','Live','North','2027-01-08',90,5000),
 ('Ledger',109,1,'15:44','Live','Stone','2027-01-09',110,5000),
 ('Ledger',109,2,'16:01','Live','Stone','2027-01-08',110,5000)
),
visible AS (
 SELECT *, MAX(ver) OVER (PARTITION BY book,id) AS latest
 FROM events,cutoff WHERE received<=t
),
heads AS (
 SELECT book,id,ver,COUNT(*) AS copies
 FROM visible WHERE ver=latest GROUP BY book,id,ver
),
snapshot AS (
 -- Keep the version and copy count on a tie, but never combine terms from different rows.
 SELECT h.*,v.state,v.party,v.delivery,v.units,v.cents,
        CASE WHEN v.state='Void' THEN 0
             WHEN v.state='Live' AND typeof(v.units)='integer' AND typeof(v.cents)='integer'
               AND typeof(v.units*v.cents)='integer' THEN v.units*v.cents
        END AS amount
 FROM heads h
 LEFT JOIN visible v ON h.copies=1 AND v.book=h.book AND v.id=h.id AND v.ver=h.ver
),
keys AS (SELECT DISTINCT id FROM snapshot),
pairs AS (
 SELECT k.id,d.copies AS dc,l.copies AS lc,
        CASE WHEN d.copies IS NULL THEN 0 ELSE d.amount END AS desk_cents,
        CASE WHEN l.copies IS NULL THEN 0 ELSE l.amount END AS ledger_cents,
        d.ver AS desk_version,l.ver AS ledger_version,
        d.state AS desk_state,l.state AS ledger_state,
        d.party AS desk_party,l.party AS ledger_party,
        d.delivery AS desk_day,l.delivery AS ledger_day,
        d.units AS desk_units,l.units AS ledger_units,d.cents AS desk_price,l.cents AS ledger_price
 FROM keys k
 LEFT JOIN snapshot d ON d.id=k.id AND d.book='Desk'
 LEFT JOIN snapshot l ON l.id=k.id AND l.book='Ledger'
),
review AS (
 SELECT *,
 CASE
  WHEN dc>1 OR lc>1 THEN 'Ambiguous version'
  WHEN dc IS NULL THEN 'Ledger only'
  WHEN lc IS NULL THEN 'Desk only'
  WHEN desk_state IS NULL OR ledger_state IS NULL OR desk_state NOT IN ('Live','Void')
    OR ledger_state NOT IN ('Live','Void') THEN 'Invalid state'
  WHEN desk_state<>ledger_state THEN 'State'
  WHEN desk_state='Void' THEN 'Both void'
  WHEN NULLIF(TRIM(desk_party),'') IS NULL OR NULLIF(TRIM(ledger_party),'') IS NULL
    OR NULLIF(TRIM(desk_day),'') IS NULL OR NULLIF(TRIM(ledger_day),'') IS NULL
    OR desk_units IS NULL OR ledger_units IS NULL OR desk_price IS NULL OR ledger_price IS NULL THEN 'Incomplete'
  WHEN desk_cents IS NULL OR ledger_cents IS NULL THEN 'Invalid amount'
  ELSE COALESCE(NULLIF(RTRIM(
   CASE WHEN desk_party<>ledger_party THEN 'Party ' ELSE '' END ||
   CASE WHEN desk_day<>ledger_day THEN 'Delivery ' ELSE '' END ||
   CASE WHEN desk_units<>ledger_units THEN 'Units ' ELSE '' END ||
   CASE WHEN desk_price<>ledger_price THEN 'Price ' ELSE '' END),''),
   'Matched')
 END AS result
 FROM pairs
)
SELECT id,result,desk_cents,ledger_cents,
 desk_version,ledger_version,desk_state,ledger_state,desk_party,ledger_party,
 desk_day,ledger_day,desk_units,ledger_units,desk_price,ledger_price,dc AS desk_copies,lc AS ledger_copies
FROM review ORDER BY id;
-- Resolve duplicate latest versions at source. A tie leaves that book's terms and value NULL.
-- Versions belong to their own book. Compare economics and state, not version identifiers.
-- Treat a NULL amount as unresolved. A missing side contributes zero to that book only.
