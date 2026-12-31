"""Reconcile six-year figures in Python and SQLite using annual.csv.

Run python periods.py to verify the calculations. Add --write to create
periods.csv, or pass the path to a downloaded CSV to check it row by row.
"""
import argparse
import csv
import sqlite3
from collections import defaultdict
from datetime import date, timedelta
from pathlib import Path

BASE = Path(__file__).resolve().parent
FIELDS = ("symbol name first_start last_end cash capex paid shortfall_years "
          "shortfalls surpluses net primary_only concept_changed").split()
PRIMARY = ("NetCashProvidedByUsedInOperatingActivities", "PaymentsToAcquirePropertyPlantAndEquipment")
NEGATIVE = {"ORCL": -25402000000, "EBAY": -11082000000, "AZO": -5053481000, "ORLY": -1802577000}


def check(ok, message):
    if not ok:
        raise ValueError(message)


def independent(rows):
    # Use the original study's classifications and gap amounts. The SQL instead
    # derives eligibility and annual gaps from the three cash inputs.
    groups = defaultdict(list)
    for r in rows:
        if r["status"] in ("Within", "Exceeded"):
            groups[r["symbol"]].append(r)
    results = []
    for symbol, group in groups.items():
        if len(group) != 6:
            continue
        group.sort(key=lambda r: r["start"])
        check(len({r["accession"] for r in group}) == 6, symbol + " duplicate filing")
        check(len({(r["name"], r["cik"]) for r in group}) == 1, symbol + " issuer")
        for prev, curr in zip(group, group[1:]):
            check(date.fromisoformat(prev["end"]) + timedelta(days=1) == date.fromisoformat(curr["start"]),
                  symbol + " gap or overlap")
        cash, capex, paid = (sum(int(r[k]) for r in group) for k in ("cash", "capex", "paid"))
        count = sum(r["status"] == "Exceeded" for r in group)
        losses = sum(int(r["gap_after"]) for r in group)
        gains = sum(int(r["after"]) for r in group if r["status"] == "Within")
        net = cash - capex - paid
        check(net == gains - losses, symbol + " cash reconciliation")
        tags = {(r["cash_tag"], r["capex_tag"]) for r in group}
        results.append((symbol, group[0]["name"], group[0]["start"], group[-1]["end"],
                        cash, capex, paid, count, losses, gains, net,
                        int(tags == {PRIMARY}), int(len(tags) > 1)))
    return sorted(results, key=lambda r: (r[10], r[0]))


def verify():
    with (BASE / "annual.csv").open(encoding="utf8", newline="") as f:
        rows = list(csv.DictReader(f))
    check(len(rows) == 688, "Annual filing count")
    expected = independent(rows)
    db = sqlite3.connect(":memory:")
    db.execute("""CREATE TABLE annual(symbol, name, cik, accession, start, "end",
                                     cash_tag, capex_tag, cash, capex, paid)""")
    db.executemany("""INSERT INTO annual VALUES (:symbol, :name, :cik, :accession, :start,
                     :end, :cash_tag, :capex_tag, :cash, :capex, :paid)""", rows)
    cur = db.execute((BASE / "periods.sql").read_text(encoding="utf8"))
    check([c[0] for c in cur.description] == FIELDS, "SQL columns")
    check(cur.fetchall() == expected, "SQL and Python disagree")
    db.close()
    by_symbol = {r[0]: dict(zip(FIELDS, r)) for r in expected}
    all_firms = list(by_symbol.values())
    primary = [r for r in all_firms if r["primary_only"]]
    for firms, total, hits in ((all_firms, 64, 35), (primary, 52, 29)):
        check(len(firms) == total and sum(r["shortfall_years"] > 0 for r in firms) == hits,
              "Issuer counts")
        check({r["symbol"]: r["net"] for r in firms if r["net"] <= 0} == NEGATIVE, "Six-year gaps")
    check(sum(r["shortfall_years"] for r in all_firms) == 68, "Annual shortfalls")
    check({r["symbol"] for r in all_firms if r["concept_changed"]} == {"CL", "DLTR", "RTX", "T"},
          "Concept changes")
    for symbol, figures in (("ORCL", (4, 43177000000, -25402000000)),
                            ("META", (2, 14333000000, 70908000000))):
        check(tuple(by_symbol[symbol][k] for k in ("shortfall_years", "shortfalls", "net")) == figures, symbol)
    return expected


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    choice = parser.add_mutually_exclusive_group()
    choice.add_argument("--write", action="store_true")
    choice.add_argument("download", type=Path, nargs="?")
    args = parser.parse_args()
    results = verify()
    print("64 companies, 35 with an annual shortfall, 4 with a six-year shortfall. SQL and Python agree.")
    target = args.download or BASE / "periods.csv"
    if args.write:
        with target.open("w", encoding="utf8", newline="") as f:
            writer = csv.writer(f, lineterminator="\n")
            writer.writerow(FIELDS)
            writer.writerows(results)
    if args.download or target.exists():
        with target.open(encoding="utf-8-sig", newline="") as f:
            reader = csv.DictReader(f)
            check(reader.fieldnames == FIELDS, "CSV header")
            records = list(reader)
        check(len(records) == len(results), "CSV length")
        check({r["symbol"]: r for r in records} ==
              {r[0]: dict(zip(FIELDS, map(str, r))) for r in results}, "CSV data")
        print("All 64 CSV rows match.")
