"""Check the figures in the worked examples using only the Python standard library."""
import csv
from pathlib import Path
import re
import runpy
import sqlite3

ROOT = Path(__file__).resolve().parent.parent


def records(name):
    with (ROOT / name).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def source(name):
    return (ROOT / name).read_text(encoding="utf-8")


def controls(db):
    query = source("controls/Reconcile.sql")
    assert query.count("VALUES ('16:00')") == 1
    early, late = [{r["id"]: r for r in db.execute(query.replace("VALUES ('16:00')", cutoff))}
                   for cutoff in ("VALUES ('16:00')", "VALUES ('16:01')")]
    for column in ("desk_cents", "ledger_cents"):
        assert sum(r[column] > 0 for r in early.values()) == 8
        assert sum(r[column] for r in early.values()) == 6000000
    differences = [r["desk_cents"] - r["ledger_cents"] for r in early.values()]
    assert sum(x != 0 for x in differences) == 4 and sum(map(abs, differences)) == 1200000
    assert [k for k, r in early.items() if r["result"] != "Matched"] == [101, 102, 103, 104, 105, 109]
    assert [k for k, r in late.items() if r["result"] != "Matched"] == [101, 102, 103, 104, 105]
    assert (early[103]["desk_party"], early[103]["ledger_party"]) == ("Bay", "North")
    assert [early[109]["desk_day"], early[109]["ledger_day"], late[109]["ledger_day"]] == [
        "2027-01-08", "2027-01-09", "2027-01-08"]
    assert early[106]["desk_units"] == early[106]["ledger_units"] == 170
    by_arrival = query.replace("MAX(ver) OVER (PARTITION BY book,id)",
                               "FIRST_VALUE(ver) OVER (PARTITION BY book,id ORDER BY received DESC)")
    error = next(r for r in db.execute(by_arrival) if r["id"] == 106)
    assert error["desk_units"] == 160 and error["ledger_cents"] - error["desk_cents"] == 50000
    tests = {r["test"]: r for r in db.execute(source("close/Match.sql"))}
    assert len(tests) == 12
    for test, state, bill, ap, accrual in (
        ("T01", "Hold", 7200, 0, 3600), ("T02", "Matched", 3600, 0, 3600),
        ("T03", "Posted", 3600, 3600, 0), ("T05", "Posted", 2400, 2400, 1200)):
        r = tests[test]
        assert r["status"] == state and r["available"] == 30
        assert [r[k] for k in ("invoice_cents", "new_ap_cents", "accrual_cents", "expense_cents")] == [
            100 * x for x in (bill, ap, accrual, 8400)]

    runpy.run_path(str(ROOT / "offsets/verify.py"))["load_filings"](db)
    screen = list(db.execute(source("offsets/screen.sql")))
    for threshold, counts, key, name, year, carry, adj in (
        (5, (56, 1, 0), "lineOnly", "Orillia C", 2024, 7008235, -7008235),
        (15, (24, 0, 1), "netOnly", "Muskoka D", 2023, -4186322, -13900964)):
        rows = [r for r in screen if r["threshold"] == threshold * 100000000]
        assert len(rows) == 2565
        assert tuple(sum(r["decision"] == k for r in rows) for k in ("both", "lineOnly", "netOnly")) == counts
        r, = [r for r in rows if r["decision"] == key]
        assert (r["name"], r["year"]) == (name, year)
        assert (r["carry"], r["adjustment"], r["net"]) == (100 * carry, 100 * adj, 100 * (carry + adj))


def planning():
    # Independently compare the two input tables embedded in the M query.
    m = source("toronto/PowerQuery.txt")
    names = dict(re.findall(r'#"([^"]+)" = "([^"]+)"', m))
    left, right = m.split("December = #table")
    def extract(block):
        rows = re.findall(r'\{"([^"]+)", (\d+), (\d+), [12]\}', block)
        assert len(rows) == len({r[0] for r in rows}) == 38
        return {k: (int(budget), int(value)) for k, budget, value in rows}
    september, december = extract(left), extract(right)
    assert len(names) == 3 and len(september.keys() & december.keys()) == 35
    fixed = {names.get(k, k): v for k, v in september.items()}
    assert fixed.keys() == december.keys()
    assert len(fixed.keys() | (december.keys() - {"Toronto Fire Services"}) | {"New name"}) == 39
    diff = {k: december[k][1] - fixed[k][1] for k in fixed}
    assert sum(december[k][1] - september[k][1] for k in september.keys() & december.keys()) == 164445601
    assert sum(diff[k] for k in names.values()) == -6407278
    change = {k: december[k][0] - fixed[k][0] for k in fixed}
    unspent = {k: (december[k][0] - december[k][1]) - (fixed[k][0] - fixed[k][1]) for k in fixed}
    assert all(change[k] - unspent[k] == diff[k] for k in diff)
    assert [sum(x.values()) for x in (change, unspent, diff)] == [266300458, 108262135, 158038323]
    transport = "Transportation Services"
    assert [x[transport] for x in (change, unspent, diff)] == [106739542, -53875476, 160615018]
    assert {r["Program"]: int(r["Actual less forecast"]) for r in records("toronto/comparison.csv")} == diff
    other = {k: v for k, v in diff.items() if k != transport}
    gross = sum(map(abs, other.values()))
    assert (sum(v for v in other.values() if v > 0), sum(other.values()), gross) == (161497424, -2576695, 325571543)
    r, = [x for x in records("variance/results.csv") if x["Scope"] == "Other" and x["Reviews"] == "5"]
    for field, metric, total, pct in (
        ("By gap", other.get, 194625808, 59.8), ("By budget", lambda k: fixed[k][0], 181667296, 55.8),
        ("By unspent", unspent.get, 169718792, 52.1)):
        top = sorted(other, key=lambda k: (-abs(metric(k)), k))[:5]
        assert sum(abs(other[k]) for k in top) == total == int(r[field])
        assert round(100 * total / gross, 1) == pct

    treasury = runpy.run_path(str(ROOT / "treasury/verify.py"))
    plans, late = [treasury["enumerate_plans"](i) for i in (4, 5)]
    n, best, ranked = treasury["score"](plans)
    assert len(plans) == 4096 and n == 534
    assert plans[best][:2] == (2481, 54481) and plans[ranked][:2] == (2058, 55137)
    assert [(k, bool(best & (1 << i))) for i, k in enumerate(treasury["names"]) if (best ^ ranked) & (1 << i)] == [
        ("Cable", True), ("Inspection", False)]
    assert late[best][:2] == (2481, 33555) and late[treasury["score"](late)[1]][:2] == (2310, 53966)


def companies(db):
    annual = records("buybacks/annual.csv")
    cols = list(annual[0])
    assert all(re.fullmatch("[a-z_]+", k) for k in cols)
    db.execute("CREATE TABLE annual (" + ",".join('"' + k + '" TEXT' for k in cols) + ")")
    db.executemany("INSERT INTO annual VALUES (" + ",".join("?" for _ in cols) + ")",
                   [tuple(r[k] for k in cols) for r in annual])
    panel = {r["symbol"]: r for r in db.execute(source("buybacks/periods.sql"))}
    assert len(panel) == 64 and sum(r["net"] > 0 and r["shortfall_years"] > 0 for r in panel.values()) == 31
    for symbol, n, short, surplus, net in (("ORCL", 4, 43177, 17775, -25402), ("META", 2, 14333, 85241, 70908)):
        row = panel[symbol]
        assert row["shortfall_years"] == n
        assert [row[k] for k in ("shortfalls", "surpluses", "net")] == [v * 1000000 for v in (short, surplus, net)]
    # Load the frozen release rows read-only. Create the views in memory.
    path = (ROOT / "forecasts/guidance.sqlite").as_uri() + "?mode=ro"
    db.execute("ATTACH DATABASE ? AS original", (path,))
    db.execute("CREATE TABLE releases AS SELECT * FROM original.releases")
    db.commit()
    db.execute("DETACH DATABASE original")
    db.executescript(source("forecasts/study.sql"))
    stats = {r["method"]: (r["n"], round(r["mape"], 2), r["wins"]) for r in db.execute("SELECT * FROM peer_tests")}
    assert [stats[k] for k in ("mid", "high", "rolling")] == [(135, 2.81, 0), (135, 2.19, 98), (135, 1.68, 104)]
    p, = db.execute("SELECT * FROM projections WHERE symbol='META' AND issued='2026-07-29'")
    assert (p["mid"], round(p["rolling"]), p["actual"]) == (62500, 64545, 64601)
    ratios = db.execute("SELECT released, ratio FROM origins WHERE symbol='META' AND pos BETWEEN ? AND ? ORDER BY pos",
                        (p["pos"] - 4, p["pos"] - 1))
    assert [(d, round((r - 1) * 100, 2)) for d, r in ratios] == [
        ("2025-10-29", 4.58), ("2026-01-28", 4.16), ("2026-04-29", 2.38), ("2026-07-29", 2.19)]

    # Independently rebuild the four DAX effects from the source freight data.
    data = {(r["commodity"], int(r["year"])): tuple(int(r[k]) for k in ("revenue_cad_m", "carloads_k", "rtm_m"))
            for r in records("freight/freight.csv")}
    effects = []
    for key, year in data:
        if year != 2024:
            continue
        r0, q0, m0 = data[key, 2023]
        r1, q1, m1 = data[key, 2024]
        levels = [r0, r0 * 5390 / 5436, r0 * q1 / q0, r0 * m1 / m0, r1]
        effects.append([b - a for a, b in zip(levels, levels[1:])])
        if key == "Intermodal":
            assert (r0, m0, round(levels[3]), r1, m1) == (3823, 47886, 4007, 3757, 50190)
    assert len(effects) == 7
    assert [round(sum(col), 1) for col in zip(*effects)] == [-137.4, 46.1, 351.4, -101.1]
    assert [sum(v[0] for (_, year), v in data.items() if year == y) for y in (2023, 2024)] == [16236, 16395]


def check():
    if not __debug__:
        raise RuntimeError("Run without -O")
    db = sqlite3.connect(":memory:", uri=True)
    db.row_factory = sqlite3.Row
    try:
        controls(db)
        planning()
        companies(db)
    finally:
        db.close()


if __name__ == "__main__":
    check()
    print("Verified the nine worked examples.")
