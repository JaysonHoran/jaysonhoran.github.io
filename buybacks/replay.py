"""Trace the 688 annual rows back to selected SEC Company Facts observations.

By default, read the compact excerpts. Supply the exact companyfacts.zip
(lowercase ticker.json files) to repeat the extraction from full responses.
A changed response is deliberately not accepted as the historical source.
"""
import csv
import datetime as dt
import gzip
import hashlib
import json
import sys
import zipfile
from collections import defaultdict
from pathlib import Path

BASE = Path(__file__).resolve().parent
TAGS = {
    "cash": ["NetCashProvidedByUsedInOperatingActivities",
             "NetCashProvidedByUsedInOperatingActivitiesContinuingOperations"],
    "capex": ["PaymentsToAcquirePropertyPlantAndEquipment", "PaymentsToAcquireProductiveAssets"],
    "paid": ["PaymentsForRepurchaseOfCommonStock"],
    "sales": ["RevenueFromContractWithCustomerExcludingAssessedTax", "Revenues",
              "SalesRevenueNet", "RevenueFromContractWithCustomerIncludingAssessedTax"],
    "profit": ["NetIncomeLoss", "ProfitLoss"],
    "stock": ["ShareBasedCompensation", "AllocatedShareBasedCompensationExpense"],
    "shares": ["CommonStockSharesOutstanding"],
}
wanted = {tag for tags in TAGS.values() for tag in tags}
date = dt.date.fromisoformat


def require(ok, problem):
    if not ok:
        raise ValueError(problem)


def context(fact):
    return (fact["end"], fact.get("start"), fact["filed"], fact["accn"], fact["fy"])


def filter_facts(payload):
    """Keep eligible periods and the specific source records needed to audit each concept."""
    obj = json.loads(payload)
    contexts, selected = set(), defaultdict(list)
    for tag, facts in obj["facts"]["us-gaap"].items():
        for fact in facts["units"].get("USD", []):
            if (fact["form"] != "10-K" or fact.get("fp") != "FY" or not fact.get("start")
                    or not fact.get("fy") or fact["filed"] > "2026-12-19"):
                continue
            end, start, filed = map(date, context(fact)[:3])
            if 351 <= (end - start).days + 1 <= 376 and 1 <= (filed - end).days <= 123:
                contexts.add(context(fact))
                if tag in wanted:
                    selected[tag].append(fact)
    periods = sorted(contexts, reverse=True)
    current = {p[3] for p in periods[:6]}
    for tag in list(selected):
        selected[tag] = [f for f in selected[tag] if f["accn"] in current]
    share_tag = TAGS["shares"][0]
    selected[share_tag] = [
        f for f in obj["facts"]["us-gaap"].get(share_tag, {}).get("units", {}).get("shares", [])
        if f.get("accn") in current and f.get("form") == "10-K" and f.get("fp") == "FY"
        and not f.get("start")
    ]
    return dict(cik=obj["cik"], name=obj["entityName"], periods=periods,
                source_hash=hashlib.sha256(payload).hexdigest(), records=selected)


def match(row, observation, rank, period):
    end, start, filed, accession, _ = period
    where = row["symbol"] + " " + end
    require([row[k] for k in ("end", "start", "filed", "accession")] == list(period[:4]), where)
    require(int(row["latest"]) == int(rank == 0), where + " latest")
    for field in ("cik", "name", "source_hash"):
        require(row[field] == str(observation[field]), where + " " + field)
    records = observation["records"]
    for column, candidates in TAGS.items():
        if column == "shares":
            continue
        value, concept = "", ""
        for tag in candidates:
            values = {f["val"] for f in records.get(tag, []) if context(f) == tuple(period)}
            require(len(values) <= 1, where + " ambiguous " + tag)
            if values:
                amount, = values
                require(int(amount) == amount, where + " noninteger amount")
                value, concept = str(int(amount)), tag
                break
        require(value == row[column], where + " " + column)
        if column + "_tag" in row:
            require(row[column + "_tag"] == concept, where + " concept " + column)


def replay(archive=None):
    with (BASE / "annual.csv").open(encoding="utf-8", newline="") as fp:
        by_ticker = defaultdict(list)
        for row in csv.DictReader(fp):
            by_ticker[row["symbol"]].append(row)
    excerpts = json.loads(gzip.decompress((BASE / "observations.json.gz").read_bytes()))
    require(set(excerpts) == set(by_ticker) and len(excerpts) == 116, "issuer list")
    count = 0
    if archive:
        with zipfile.ZipFile(archive) as z:
            for ticker in sorted(excerpts):
                obj = filter_facts(z.read(ticker.lower() + ".json"))
                require(json.loads(json.dumps(obj)) == excerpts[ticker],
                        ticker + " source content or response hash changed")
        print("Re-extracted and matched all 116 full Company Facts responses.")
    for ticker, rows in by_ticker.items():
        obj = excerpts[ticker]
        available = sorted(obj["periods"], reverse=True)[:6]
        require(len(available) == len(rows), ticker + " report count")
        for rank, info in enumerate(available):
            match(rows[rank], obj, rank, info)
            count += 1
    require(count == 688, "annual rows")
    print("Selected SEC observations match 688 fiscal periods, including missing values and tag choices.")


if __name__ == "__main__":
    replay(*sys.argv[1:])

