"""Rebuild the five screens in memory. Only --write changes a file (results.json)."""
import argparse
import csv
import json
import sqlite3
from decimal import Decimal
from html.parser import HTMLParser
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "balances"
LIMITS = [n * 100_000_000 for n in (1, 2, 5, 15, 60)]
LINES = ("carry", "adjustment", "oci", "prior_gap", "current_gap")
FIELDS = ("prior", "current", "endpoints", "reported", *LINES, "net", "revenue")
REFERENCE = (
    "prior_70", "closing_70", "endpoints", "annual_1410", "carry_1420_less_prior_53",
    "adjustment_1422", "oci_1421", "prior_53_less_70", "current_70_less_53",
    "difference", "revenue",
)


def require(ok, label):
    if not ok:
        raise ValueError(label)


def cents(value):
    amount = Decimal(value) * 100
    require(amount == int(amount) and abs(amount) < 2**53, ("invalid cents", value))
    return int(amount)


def records(filename):
    with (DATA / filename).open(encoding="utf-8", newline="") as stream:
        yield from csv.DictReader(stream)


def load_filings(db):
    db.execute("""CREATE TABLE filings (
        year INTEGER, id INTEGER, name TEXT, tier TEXT, revenue INTEGER, opening INTEGER,
        adjustment INTEGER, oci INTEGER, closing INTEGER, change INTEGER, net_assets INTEGER,
        PRIMARY KEY (year, id)
    ) WITHOUT ROWID""")
    for r in records("returns.csv"):
        key = int(r["year"]), int(r["id"])
        amounts = [cents(r[k]) for k in
                   ("revenue", "opening", "adjustment", "oci", "closing", "change", "net_assets")]
        _, opening, adjustment, oci, closing, change, net_assets = amounts
        restated = cents(r["restated"])
        movements = ("start_surplus", "capital", "other", "remeasurement")
        require(sum(cents(r[k]) for k in movements) == change, (key, "annual change"))
        require(opening + adjustment == restated and restated + change + oci == closing,
                (key, "Schedule 53"))
        require(cents(r["assets"]) - cents(r["liabilities"]) == net_assets, (key, "Schedule 70"))
        db.execute("INSERT INTO filings VALUES (?,?,?,?,?,?,?,?,?,?,?)", (*key, r["name"], r["tier"], *amounts))
    count, ids = db.execute("SELECT count(*), count(DISTINCT id) FROM filings").fetchone()
    require((count, ids) == (3009, 444), "filing count")
    return count


def read_reference():
    # The saved pairs are a cross-check. They never supply the query with observations.
    reference = {}
    for r in records("pairs.csv"):
        key = int(r["year"]), int(r["mun_id"])
        require(key not in reference, (key, "duplicate reference pair"))
        amounts = [cents(r[k]) for k in REFERENCE]
        endpoints, reported, revenue = amounts[2], amounts[3], amounts[-1]
        opposite = endpoints * reported < 0
        large = opposite and min(abs(endpoints), abs(reported)) * 100 > revenue
        require((int(r["opposite_signs"]), int(r["both_over_1pct"])) == (opposite, large),
                (key, "reference indicators"))
        reference[key] = (r["municipality"], r["tier"], *amounts)
    require(len(reference) == 2565, "reference count")
    return reference


def rebuild(db, sql):
    n = load_filings(db)
    ref = read_reference()
    groups = {t: dict(threshold=t, both=0, neither=0, lineOnly=0, netOnly=0, cases=[]) for t in LIMITS}
    seen = {t: set() for t in LIMITS}
    totals = {}
    for r in db.execute(sql):
        t, key = r["threshold"], (r["year"], r["id"])
        require(t in groups and key not in seen[t], (t, key, "unexpected row"))
        seen[t].add(key)
        actual = tuple(r[k] for k in ("name", "tier", *FIELDS))
        require(actual == ref[key], (key, "disagrees with pairs.csv"))
        lines = [r[field] for field in LINES]
        require(r["current"] - r["prior"] == r["reported"] + sum(lines), (key, "bridge"))
        require(r["net"] == sum(lines) and r["largest_line"] == max(map(abs, lines)), (key, "amount"))
        by_net = abs(sum(lines)) > t
        by_line = any(abs(x) > t for x in lines)
        decision = {(True, True): "both", (False, False): "neither",
                    (True, False): "netOnly", (False, True): "lineOnly"}[by_net, by_line]
        require(decision == r["decision"], (t, key, "classification"))
        group = groups[t]
        group[decision] += 1
        totals[t, decision] = r["decision_count"]
        if by_net != by_line:
            case = {k: r[k] for k in ("id", "year", "name", "prior", "current", "reported")}
            group["cases"].append(dict(case, lines=lines, net=r["net"], decision=decision))
    for t, group in groups.items():
        require(seen[t] == ref.keys(), (t, "pair coverage"))
        for decision in ("both", "neither", "lineOnly", "netOnly"):
            require(group[decision] == totals.get((t, decision), 0), (t, decision, "SQL count"))
    return dict(filings=n, pairs=len(ref), screens=list(groups.values()))


def boundaries(db, sql):
    # Separate fictional filings test equality and one cent either side of the limits.
    db.execute("DELETE FROM filings")
    t = LIMITS[0]
    expected = {}
    for mid, (carry, adjustment, decision) in enumerate([
        (t - 1, 0, "neither"), (t, 0, "neither"), (-t, 0, "neither"),
        (t + 1, -1, "lineOnly"), (-t - 1, 1, "lineOnly"),
        (t, 1, "netOnly"), (-t, -1, "netOnly"), (t + 1, 0, "both"),
    ], 1):
        expected[mid] = decision
        total = carry + adjustment
        db.execute("INSERT INTO filings VALUES (2023,?, 'Test','ST',1,0,0,0,0,0,0)", (mid,))
        db.execute("INSERT INTO filings VALUES (2024,?, 'Test','ST',1,?,?,0,?,0,?)",
                   (mid, carry, adjustment, total, total))
    db.execute("INSERT INTO filings VALUES (2021,1,'Test','ST',1,0,0,0,0,0,0)")
    rows = [r for r in db.execute(sql) if r["threshold"] == t]
    require(len(rows) == len(expected) and {r["id"]: r["decision"] for r in rows} == expected,
            "strict thresholds and missing year")


class ScreenData(HTMLParser):
    def __init__(self):
        super().__init__()
        self.blocks = []
        self.active = False

    def handle_starttag(self, tag, attrs):
        self.active = tag == "script" and dict(attrs).get("id") == "screen-data"
        if self.active:
            require(dict(attrs).get("type") == "application/json", "script type")
            self.blocks.append("")

    def handle_data(self, text):
        if self.active:
            self.blocks[-1] += text

    def handle_endtag(self, tag):
        if tag == "script":
            self.active = False


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="rebuild results.json only")
    args = parser.parse_args()
    query = (HERE / "screen.sql").read_text(encoding="utf-8")
    db = sqlite3.connect(":memory:")
    db.row_factory = sqlite3.Row
    result = rebuild(db, query)
    # The smallest cutoff contains the union of all five review lists.
    data = (HERE / "index.html").read_text(encoding="utf-8")
    rows = json.JSONDecoder().raw_decode(data.split('id="review-data">', 1)[1])[0]
    for g in result["screens"]:
        t = g["threshold"]
        expected = [dict(id=r["id"], name=r["name"], year=r["year"], prior=r["prior"],
                         current=r["current"], reported=r["reported"], net=r["net"],
                         lines=[r[k] for k in LINES]) for r in db.execute(query)
                    if r["threshold"] == t and r["decision"] != "neither"]
        actual = [r for r in rows if max(map(abs, [r["net"], *r["lines"]])) > t]
        require(actual == expected, ("review list", t))
    boundaries(db, query)
    db.close()
    out = HERE / "results.json"
    if args.write:
        out.write_bytes((json.dumps(result, indent=2, ensure_ascii=False) + "\n").encode("utf-8"))
        print("Wrote results.json. Run without --write to check the page.")
    else:
        require(json.loads(out.read_text(encoding="utf-8")) == result, "results.json differs")
        page = ScreenData()
        page.feed((HERE / "index.html").read_text(encoding="utf-8"))
        page.close()
        require(len(page.blocks) == 1 and json.loads(page.blocks[0]) == result, "page data differs")
        print("Verified 3,009 filings, 2,565 pairs, five screens, boundary cases and both JSON copies.")
    print("CAD limit | both | neither | line only | net only")
    for g in result["screens"]:
        print(g["threshold"] // 100, g["both"], g["neither"], g["lineOnly"], g["netOnly"], sep=" | ")


if __name__ == "__main__":
    main()
