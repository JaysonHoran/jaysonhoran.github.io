"""Reproduce the three examples on the selected-work pages with Python 3.11+."""
import csv
import json
import re
from math import isclose
from pathlib import Path
from statistics import mean, median

ROOT = Path(__file__).resolve().parent


def rows(name):
    with (ROOT / name).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def accounting():
    # The as-published 2023 amount appears as the opening figure in 2024.
    city = {r["year"]: r for r in rows("balances/returns.csv") if r["id"] == "43052"}
    entry = int(city["2024"]["adjustment"])
    start, end = (int(city[y]["closing"]) for y in ("2023", "2024"))
    assert start == int(city["2024"]["restated"]) == 143327348
    assert int(city["2024"]["opening"]) + entry == start
    assert end - start == int(city["2024"]["change"]) == 13235346
    return [[start + n * entry, end, end - start - n * entry] for n in (0, -1, 1)]


def systems():
    # Compare an inner join on the original names with the three reviewed matches.
    source = rows("toronto/programs.csv")
    by_period = {}
    for period in ("Sep", "Dec"):
        lines = [r for r in source if r["period"] == period and r["level"] == "program"]
        by_period[period] = {r["label"]: int(r["forecast_or_actual_cad"]) for r in lines}
        assert len(lines) == len(by_period[period]) == 38
    sep, dec = by_period.values()
    pairs = {r["September label"]: r["Program"] for r in rows("toronto/comparison.csv")}
    assert pairs.keys() == sep.keys() and set(pairs.values()) == dec.keys()
    exact = {k: k for k in sep.keys() & dec.keys()}
    assert len(exact) == 35 and pairs.items() >= exact.items()

    def totals(mapping):
        forecast = sum(sep[k] for k in mapping)
        actual = sum(dec[v] for v in mapping.values())
        return [len(mapping), forecast, actual, actual - forecast]

    matched, limited = totals(pairs), totals(exact)
    omitted = totals({k: v for k, v in pairs.items() if k not in exact})
    assert omitted[-1] == -6407278
    assert [x + y for x, y in zip(limited, omitted)] == matched
    printed = {r["period"]: int(r["forecast_or_actual_cad"]) for r in source if r["level"] == "city"}
    assert printed["Sep"] - matched[1] == matched[2] - printed["Dec"] == 1
    return [matched, limited, omitted]


def planning():
    # Use the shared 15-quarter scoring window. NVIDIA motivated the test.
    companies = {}
    for row in rows("forecasts/pairs.csv"):
        if row["symbol"] != "NVDA" and row["actual"]:
            companies.setdefault(row["symbol"], []).append(row)
    assert len(companies) == 9
    sample = {"All": []}
    for symbol, history in sorted(companies.items()):
        ratios = []
        cases = sample[symbol] = []
        for row in sorted(history, key=lambda r: r["issued"]):
            mid, actual = float(row["mid"]), float(row["actual"])
            if len(ratios) >= 4:
                assert ratios[-1][0] <= row["issued"]
                projections = [
                    mid, mid * median(r for _, r in ratios[-4:]), mid * 1.02,
                    mid * ratios[-1][1], float(row["high"]), float(row["flat"]),
                ]
                for key, amount in zip(("mid", "rolling", "bump", "latest", "high", "flat"), projections):
                    assert isclose(amount, float(row[key]), rel_tol=1e-12)
                cases.append((actual, [abs(p - actual) for p in projections]))
            ratios.append((row["released"], actual / mid))
        assert len(cases) == 15
        sample["All"].extend(cases)
    assert sum(e[1] < e[0] for _, e in sample["All"]) == 104
    # Hold the rules fixed and remove one company's entire history at a time.
    for omitted in sorted(companies):
        remaining = sample["ex-" + omitted] = []
        for symbol in sorted(companies):
            if symbol != omitted:
                remaining.extend(sample[symbol])
        assert len(remaining) == 120

    scores = {}
    totals = {}
    for key, observations in sample.items():
        total = sum(a for a, _ in observations)
        mape = [mean(e[j] / a for a, e in observations) for j in range(6)]
        errors = totals[key] = [sum(e[j] for _, e in observations) for j in range(6)]
        wape = [error / total for error in errors]
        scores[key] = [[round(100 * n, 6) for n in line] for line in (mape, wape)]

    # Check the comparison in US$ millions before rounding any percentages.
    for key, high, bump in (("All", 40401.338, 43507.610), ("META", 7177, 11551),
                            ("ex-META", 33224.338, 31956.610)):
        assert isclose(totals[key][4], high, abs_tol=1e-6)
        assert isclose(totals[key][2], bump, abs_tol=1e-6)
    assert sum(totals[s][2] < totals[s][4] for s in companies) == 7
    for key in ["All", *("ex-" + s for s in companies)]:
        winner = 2 if key == "ex-META" else 4
        assert totals[key].index(min(totals[key])) == winner
    return scores


def verify():
    for calculate in (accounting, systems, planning):
        slug = calculate.__name__
        result = calculate()
        html = (ROOT / slug / "index.html").read_text("utf-8")
        data = re.search(r'<script type="application/json" id="figures">(.+?)</script>', html)
        if not data or result != json.loads(data[1]):
            raise ValueError(f"Review the figures on /{slug}/")
        print(slug, result["All"] if slug == "planning" else result)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    verify()
