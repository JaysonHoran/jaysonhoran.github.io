"""Prospective check of the ten original outlooks. Python 3.10+, standard library."""
import argparse
import csv
import datetime as dt
import hashlib
import math
import statistics
from pathlib import Path
from urllib.parse import urlsplit

HERE = Path(__file__).resolve().parent
LOCK = "9d3f3a482327a72adbf1aee796b793abae083a5d4e7eab12a6cc0a8229891276"
METHODS = ("mid", "rolling", "high", "latest", "bump", "flat")
KEYS = ("symbol", "target_fiscal")
FIELDS = ("ended", "released", "revenue_usd_m", "release_url")


def demand(condition, msg):
    if not condition:
        raise ValueError(msg)


def forecasts():
    file = HERE / "q4-forecasts.csv"
    body = file.read_bytes().replace(b"\r\n", b"\n")
    demand(hashlib.sha256(body).hexdigest() == LOCK, "Forecasts differ from the frozen inputs")
    with file.open(encoding="utf8", newline="") as fp:
        return {x["symbol"]: x for x in csv.DictReader(fp)}


def read(path, planned, today):
    seen, sources, actuals = set(), set(), {}
    with path.open(encoding="utf-8-sig", newline="") as fp:
        table = csv.DictReader(fp)
        demand(table.fieldnames == list(KEYS + FIELDS), "Wrong results columns")
        for record in table:
            s = record["symbol"]
            demand(s in planned and s not in seen, f"Unexpected or duplicate {s}")
            row = planned[s]
            demand(None not in record and None not in record.values(), f"{s} incomplete columns")
            demand(record["target_fiscal"] == row["target_fiscal"], f"{s} wrong quarter")
            seen.add(s)
            if not any(record[k] for k in FIELDS):
                continue
            demand(all(record[k].strip() for k in FIELDS), f"{s} incomplete result")
            end, issued = (dt.date.fromisoformat(record[k]) for k in FIELDS[:2])
            # Non-calendar fiscal years can wrap into the following calendar year.
            if s in {"NVDA", "FIVE", "LULU", "MRVL"}:
                lo,hi = dt.date(2027,1,20),dt.date(2027,2,7)
            elif s in {"AMD", "INTC"}:
                lo,hi = dt.date(2026,12,23),dt.date(2027,1,7)
            else:
                lo = hi = dt.date(2026,12,31)
            demand(lo <= end <= hi, f"{s} check period end")
            demand(dt.date.fromisoformat(row["issued"]) < end <= issued <= today, f"{s} inconsistent dates")
            actual = float(record["revenue_usd_m"])
            demand(math.isfinite(actual) and actual > 0, f"{s} revenue must be positive and finite")
            demand(0.1 <= actual / float(row["mid"]) <= 10, f"{s} check USD millions and quarter")
            url = record["release_url"]
            link = urlsplit(url)
            domain = urlsplit(row["guidance_source"]).hostname
            demand(link.scheme == "https" and link.netloc == domain and link.path not in ("", "/")
                   and url.split("#")[0] != row["guidance_source"].split("#")[0]
                   and url not in sources and not any(c.isspace() for c in url), f"{s} check original release URL")
            sources.add(url)
            actuals[s] = actual
    demand(seen == set(planned), "Keep all ten rows. Leave unreported outcomes blank.")
    return actuals


def summarize(rows, results):
    errors = {k: [abs(float(rows[s][k]) - v) for s, v in results.items()] for k in METHODS}
    scores = {}
    for method, diffs in errors.items():
        mape = statistics.mean(100*d/v for d,v in zip(diffs, results.values()))
        wape = 100*sum(diffs)/sum(results.values())
        wins = sum(d < base for d,base in zip(diffs, errors["mid"]))
        scores[method] = (mape, wape, wins)
    return scores


def report(planned, actuals):
    peers = {k:v for k,v in sorted(actuals.items()) if k != "NVDA"}
    print(f"Peer results {len(peers)}/9. Unreported:", ", ".join(sorted(set(planned)-set(actuals))) or "none")
    if "NVDA" in actuals:
        nv = summarize(planned, {"NVDA":actuals["NVDA"]})
        print(f"NVDA only | midpoint APE {nv['mid'][0]:.5f}% | four-quarter APE {nv['rolling'][0]:.5f}%")
    if len(peers) != 9:
        print("Peer test open. Aggregate rankings withheld.")
        return
    stats = summarize(planned, peers)
    delta = stats["rolling"][0] - stats["mid"][0]
    print(f"Primary difference in MAPE (four-quarter less midpoint) {delta:+.6f} percentage points")
    print("Smaller error:", "four-quarter" if delta<0 else "midpoint" if delta>0 else "tie")
    print("Method        MAPE       WAPE     Wins vs mid")
    for method,(m,w,n) in stats.items():
        print(f"{method:8} {m:9.5f}% {w:9.5f}%       {n if method != 'mid' else '-'}")
    print("Company   Midpoint APE   Four-quarter APE")
    for s,value in peers.items():
        stats = summarize(planned,{s:value})
        print(f"{s:6}    {stats['mid'][0]:10.5f}%   {stats['rolling'][0]:10.5f}%")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("input", nargs="?", type=Path, default=HERE/"q4-results.csv")
    args = cli.parse_args()
    try:
        fixed = forecasts()
        report(fixed, read(args.input, fixed, dt.date.today()))
    except (OSError, ValueError, csv.Error) as exc:
        cli.error(str(exc))
