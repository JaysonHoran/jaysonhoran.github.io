"""Recompute every list against the two reports and the saved DAX output."""
from pathlib import Path
import csv
import json
import re

BASE = Path(__file__).resolve().parent


def read(path):
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def source():
    raw = read(BASE.parent / "toronto/programs.csv")
    monthly = {}
    for month in ["Sep", "Dec"]:
        lines = [r for r in raw if r["period"] == month and r["level"] == "program"]
        monthly[month] = {r["label"]: [int(r[k]) for k in
                          ("budget_cad", "forecast_or_actual_cad", "pdf_page")] for r in lines}
        assert len(lines) == len(monthly[month]) == 38
    pairs = read(BASE.parent / "toronto/comparison.csv")
    assert {r["Program"] for r in pairs} == set(monthly["Dec"])
    assert {r["September label"] for r in pairs} == set(monthly["Sep"])
    result = []
    for pair in pairs:
        name, prior = pair["Program"], pair["September label"]
        budget, forecast, sep = monthly["Sep"][prior]
        final, actual, dec = monthly["Dec"][name]
        assert actual - forecast == int(pair["Actual less forecast"])
        assert final - budget == int(pair["Budget change"])
        assert final - actual - (budget - forecast) == int(pair["Change in unspent"])
        result.append([name, budget, forecast, final, actual, sep, dec, prior])
    assert len(result) == 38
    return result


def check():
    rows = source()
    page = (BASE / "index.html").read_text("utf-8")
    figures = re.search(r'<script type="application/json" id="inputs">(.+?)</script>', page)
    assert figures and json.loads(figures[1]) == rows
    results = read(BASE / "results.csv")
    assert len(results) == 75
    expected = []
    for scope in ("All", "Other"):
        group = [r for r in rows if scope == "All" or r[0] != "Transportation Services"]
        gap = {k: a - f for k, b, f, c, a, *_ in group}
        above = sum(max(d, 0) for d in gap.values())
        below = sum(max(-d, 0) for d in gap.values())
        gross = above + below
        net = above - below
        assert (net, gross) == ((158038323, 486186561) if scope == "All" else (-2576695, 325571543))
        scores = [
            {k: abs(v) for k, v in gap.items()},
            {r[0]: r[1] for r in group},
            {k: abs((c - a) - (b - f)) for k, b, f, c, a, *_ in group},
        ]
        queues = [sorted(score, key=lambda k: (-score[k], k)) for score in scores]
        for n in range(1, len(group) + 1):
            totals = [sum(abs(gap[k]) for k in q[:n]) for q in queues]
            signed = [sum(gap[k] for k in q[:n]) for q in queues]
            if n == 5 and scope == "Other":
                assert totals == [194625808, 181667296, 169718792]
                assert totals[0] - totals[1] == 12958512
            expected.append([scope, n, above, below, net, gross, *totals, *signed, 0])
    for row, values in zip(results, expected, strict=True):
        assert list(row.values()) == list(map(str, values)), (row, values)
    print("38 programs, 75 DAX rows and 225 review lists agree with the saved source data.")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    check()
