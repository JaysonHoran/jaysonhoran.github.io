"""Check the fictional close. Run python -B verify.py, optionally with --all."""
from pathlib import Path
import csv
import itertools
import json
import sqlite3
import sys
import zipfile
from xml.etree.ElementTree import fromstring

ROOT = Path(__file__).resolve().parent


def require(ok, message):
    if not ok:
        raise ValueError(message)


def expected(total, units, price, duplicate, requested):
    """Compute the liability as the residual of expense less posted payables."""
    expense = total * 12000
    price_ok = price == 12000
    within_order = units + 40 <= 100
    received = units + 40 <= total
    valid_later = price_ok and within_order and not duplicate
    status, next_status = "Hold", "Hold"
    posted = 0
    if valid_later:
        next_status = "Matched"
        if received:
            status = "Matched"
            if requested:
                status, next_status = "Posted", "Posted in December"
                posted = units * price
    return (status, duplicate, int(not within_order), int(not received),
            int(not price_ok), total - 40, units * price, posted,
            expense - 480000 - posted, expense, next_status)


def check_book():
    # Check saved values only. Recalculation requires an Excel-compatible application.
    with zipfile.ZipFile(ROOT / "Close.xlsx") as book:
        require(book.testzip() is None, "Workbook archive")
        sheet = fromstring(book.read("xl/worksheets/sheet1.xml"))
    cells = {c.get("r"): c for c in sheet.iterfind(".//{*}c")}
    for address, value in {"F7": "Hold", "F8": 7200, "F9": 0, "F10": 3600,
                           "F11": 8400, "C28": 0, "F28": "Matched"}.items():
        cell = cells[address]
        require(cell.find("{*}f") is not None, address)
        saved = cell.findtext("{*}v")
        require((float(saved) if isinstance(value, int) else saved) == value, address)


def compare(db, sql):
    page = (ROOT / "index.html").read_text("utf8")
    tests = json.JSONDecoder().raw_decode(page.split('id="vectors">', 1)[1])[0]
    with (ROOT / "Tests.csv").open(encoding="utf8", newline="") as stream:
        rows = list(csv.reader(stream))[1:]
    results = list(db.execute(sql))
    require(len(results) == len(tests) == len(rows) == 12, "Number of tests")
    for n, (result, test, row) in enumerate(zip(results, tests, rows), 1):
        key, name, a, b, p, d, q, state, accrual, jan = test
        require(key == f"T{n:02d}", key)
        reference = expected(a, b, p, d, q)
        require((key,) + reference == result, (key, result, reference))
        require((state, accrual * 100, jan) == (result[1], result[9], result[11]), test)
        fields = [key, name, a, a - 40, b, f"{p/100:.2f}", "V-411" if d else "V-812",
                  "Yes" if q else "No", state, accrual, 120 * a, jan]
        require(list(map(str, fields)) == row, (row, fields))
    # A single prior invoice can have several lines. Preserve total consumption.
    split = sql.replace("'2026-12-15', 40)", "'2026-12-15', 22), (731,'A','V-411','2026-12-15',18)")
    require(sql != split and list(db.execute(split)) == results, "Prior invoice split")
    # Signing off the final receipt on Dec 31 clears T01. Jan 1 is too late.
    for date, status in [("2026-12-31", "Posted"), ("2027-01-01", "Hold")]:
        shifted = sql.replace("'2027-01-03'", repr(date))
        require(shifted != sql and db.execute(shifted).fetchone()[1] == status, date)
    # The same supplier's previous invoice can belong to a different order.
    conflict = sql.replace("'2027-01-09'", "'2026-12-31'")
    require(db.execute(conflict).fetchone()[2] == 1, "Supplier-wide duplicate")


def inputs():
    return itertools.product(range(40, 101), range(1, 101), (11999, 12000, 12001), (0, 1), (0, 1))


def exhaustive(db, sql):
    db.execute("CREATE TEMP TABLE cases (id INTEGER PRIMARY KEY, a, b, p, d, q)")
    db.executemany("INSERT INTO cases VALUES (?,?,?,?,?,?)",
                   ((i, *row) for i, row in enumerate(inputs())))
    start = sql.index("    VALUES", sql.index("input(test,"))
    end = sql.index("),\nreceipts", start)
    sql = (sql[:start] + "SELECT id,a,b,p,CASE WHEN d THEN ' v-411 ' ELSE 'V-812' END,q FROM cases\n"
           + sql[end:])
    count = 0
    for args, row in zip(inputs(), db.execute(sql), strict=True):
        require(row == (count, *expected(*args)), (args, row))
        count += 1
    require(count == 73200, count)
    print(f"{count:,} combinations matched the independent calculation.")


if __name__ == "__main__":
    sql = (ROOT / "Match.sql").read_text("utf8")
    connection = sqlite3.connect(":memory:")
    compare(connection, sql)
    check_book()
    print("12 acceptance tests, split postings, date boundaries, supplier checks and saved Excel results passed.")
    if "--all" in sys.argv:
        exhaustive(connection, sql)
