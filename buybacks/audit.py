"""Verify the annual buybacks dataset and the HTML reader, then recompute all comparisons."""
import csv
import datetime
import hashlib
import json
import re
import runpy
import sqlite3
from collections import Counter
from pathlib import Path

BASE = Path(__file__).resolve().parent
HASHES = {
    "annual.csv": "d82adf944624e1928a3f617b47039067ca2ed389cbfdb13fb7a043733712b419",
    "observations.json.gz": "c27d266076a93cbd1f246359ed84b586c0184b763e1158ee58ed32c157ab2130"
}


def check(ok, problem):
    if not ok:
        raise ValueError(problem)


def read(name, embedded):
    with (BASE / name).open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    check(len(rows) == len(embedded), name + " length")
    for i, (row, shown) in enumerate(zip(rows, embedded)):
        normalized = {k: "" if v is None else str(v) for k, v in shown.items()}
        check(row == normalized, f"{name} row {i+2} differs from offline reader")
    return rows


def integer(s):
    return int(s) if s else None


for file, expected in HASHES.items():
    check(hashlib.sha256((BASE / file).read_bytes()).hexdigest() == expected, file + " hash")
raw = (BASE / "index.html").read_text(encoding="utf-8")
embedded, _ = json.JSONDecoder().raw_decode(raw.split("const annual=", 1)[1])
annual = read("annual.csv", embedded)
runpy.run_path(str(BASE / "replay.py"))["replay"]()

db = sqlite3.connect(":memory:")
db.execute("""CREATE TABLE fiscal (
  accession TEXT PRIMARY KEY, symbol TEXT, closing TEXT, operating INTEGER,
  purchases INTEGER, paid INTEGER, capex_tag TEXT, cash_tag TEXT, latest INTEGER,
  UNIQUE(symbol, closing))""")
status = Counter()
for r in annual:
    acc = r["accession"]
    check(re.fullmatch(r"\d{10}-\d{2}-\d{6}", acc), "accession")
    path = f"https://www.sec.gov/Archives/edgar/data/{int(r['cik'])}/{acc.replace('-', '')}/{acc}-index.html"
    check(path == r["filing"], acc + " URL")
    start, end, filed = [datetime.date.fromisoformat(r[k]) for k in ("start", "end", "filed")]
    check(350 <= (end-start).days <= 375 and 1 <= (filed-end).days <= 123, acc + " period")
    cash, capex, paid = map(integer, (r["cash"], r["capex"], r["paid"]))
    check(cash is not None and (paid or 0) >= 0 and (capex or 0) >= 0, acc + " cash inputs")
    left = cash-capex if capex is not None else None
    net = left-paid if left is not None and paid is not None else None
    expected = "Missing" if net is None else "Zero paid" if paid == 0 else "Exceeded" if net < 0 else "Within"
    check(r["status"] == expected, acc + " classification")
    status[expected] += 1
    before = added = after = None
    if net is not None and paid > 0:
        before, after = max(0, -left), max(0, -net)
        added = max(0, paid-max(0, left))
        check(before+added == after and 0 <= added <= paid, acc + " gap identity")
    amounts = tuple(integer(r[k]) for k in ("remainder", "after", "gap_before", "gap_added", "gap_after"))
    check(amounts == (left, net, before, added, after), acc + " calculated columns")
    db.execute("INSERT INTO fiscal VALUES (?,?,?,?,?,?,?,?,?)",
               (acc, r["symbol"], r["end"], cash, capex, paid, r["capex_tag"], r["cash_tag"], int(r["latest"])))

check(status == {"Within": 422, "Exceeded": 115, "Missing": 111, "Zero paid": 40}, "denominators")
check(db.execute("SELECT COUNT(DISTINCT symbol), SUM(latest) FROM fiscal").fetchone() == (116,116), "panel")
db.executescript("""
CREATE VIEW eligible AS
SELECT *, operating-purchases AS balance, operating-purchases-paid AS net
FROM fiscal WHERE purchases IS NOT NULL AND paid>0;
CREATE VIEW frequency AS
SELECT symbol, COUNT(*) AS periods, SUM(net<0) AS hits FROM eligible GROUP BY symbol;
""")
query = """SELECT COUNT(*),SUM(net<0),SUM(balance<0),COUNT(DISTINCT symbol),
           SUM(MAX(0,-balance)),SUM(MAX(0,-net)) FROM eligible WHERE """
for label, clause, targets in [
        ("Full", "1", (537, 115, 20, 107, 72073118000, 243183123000)),
        ("Primary tags", "capex_tag='PaymentsToAcquirePropertyPlantAndEquipment' AND "
         "cash_tag='NetCashProvidedByUsedInOperatingActivities'", (431, 93, 13, 86, 39550118000, 178824641000)),
        ("Positive balance", "balance>0", (517, 95, 0)),
        ("Six eligible reports", "symbol IN (SELECT symbol FROM frequency WHERE periods=6)", (384,68)),
        ("Without T-Mobile 2020", "NOT(symbol='TMUS' AND closing='2020-12-31')", (536,114)),
        ("Latest filing", "latest=1", (93,17,2,93,24517000000,35873007000))]:
    result = db.execute(query+clause).fetchone()
    check(result[:len(targets)] == targets, label)
    n, cases, negative, issuers, existing, gap = result
    print(f"{label}: {cases}/{n} ({cases/n:.1%}), {issuers} issuers. "
          f"Before buybacks USD {existing:,} + added {gap-existing:,} = {gap:,} ({existing/gap:.1%} before).")
check(db.execute("SELECT COUNT(*), SUM(hits>=2) FROM frequency WHERE periods>=2").fetchone() == (103,30), "repeat")
check(db.execute("SELECT symbol,closing FROM eligible ORDER BY net LIMIT 1").fetchone() == ("ORCL","2026-05-31"), "rank")
for sym, closing, expected in [("ORCL","2026-05-31",(31977,55663,95,-23781)),
                               ("META","2022-12-31",(50475,31431,27956,-8912)),
                               ("TMUS","2020-12-31",(8640,11034,19536,-21930))]:
    row = db.execute("SELECT operating,purchases,paid,net FROM eligible WHERE symbol=? AND closing=?", (sym, closing)).fetchone()
    check(row == tuple(x*1000000 for x in expected), sym)

print("All offline buyback checks passed.")

