"""Rebuild CN's four freight bridges and compare the DAX output, CSVs and page.

Python 3.10+, standard library. All arithmetic before display uses fractions.
"""
import csv
from fractions import Fraction
from itertools import permutations
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent
YEARS = range(2021, 2026)
GROUPS = ("Petroleum and chemicals", "Metals and minerals", "Forest products",
          "Coal", "Grain and fertilizers", "Intermodal", "Automotive")
ALL = "All freight"
ORDERS = list(permutations(range(4)))


def require(ok, field):
    if not ok:
        raise ValueError(field)


def inputs():
    def read(path):
        with (ROOT / path).open(encoding="utf8", newline="") as f:
            return list(csv.reader(f))[1:]

    totals, freight = {}, {}
    for year, *values in read("totals.csv"):
        y = int(year)
        require(y not in totals and len(values) == 5, year)
        totals[y] = list(map(int, values))
    require(sorted(totals) == list(YEARS), "Missing annual total")
    for year, group, revenue, loads, miles in read("freight.csv"):
        key = int(year), group
        values = [int(revenue), int(loads), int(miles)]
        require(key not in freight and min(values) > 0, key)
        freight[key] = values
    require(set(freight) == {(y, g) for y in YEARS for g in GROUPS}, "Missing or extra group")
    for y, (r, other, total, c, m) in totals.items():
        require(r + other == total, f"{y} consolidated revenue")
        require([sum(freight[y, g][i] for g in GROUPS) for i in range(3)] == [r, c, m], y)
    return freight, totals


def drivers(levels, network):
    revenue, loads, miles = levels
    # Thousands of carloads, share of carloads, million RTMs per thousand
    # carloads, and CAD millions per million RTMs. Their product is CAD millions.
    return network, Fraction(loads, network), Fraction(miles, loads), Fraction(revenue, miles)


def split(before, after, order):
    """Change one factor at a time and assign the full dollar difference to it."""
    factors = list(before)
    old = product(factors)
    result = [0] * 4
    for i in order:
        factors[i] = after[i]
        new = product(factors)
        result[i] = new - old
        old = new
    return result


def product(factors):
    count, share, traffic, yield_per_mile = factors
    return count * share * traffic * yield_per_mile


def bridge(data, totals, y, order):
    output = {}
    for group in GROUPS:
        r0, r1 = data[y-1, group][0], data[y, group][0]
        factors = [drivers(data[t, group], totals[t][3]) for t in (y-1, y)]
        effects = split(*factors, order)
        require(sum(effects) == r1 - r0, (y, group, order))
        output[group] = [r0, *effects, r1, r1-r0]
    output[ALL] = [sum(col) for col in zip(*output.values())]
    require(output[ALL][-1] == totals[y][0] - totals[y-1][0], (y, order))
    return output


def verify():
    data, totals = inputs()
    query = (ROOT / "Freight.dax.txt").read_text("utf8")
    embedded = re.findall(r'\{ (\d+), "([^"]+)", (\d+), (\d+), (\d+), (\d+) \}', query)
    require(len(embedded) == len(data), "DAX input count")
    require({(int(y), g): list(map(int, v)) for y, g, *v in embedded}
            == {(y, g): [*v, totals[y][3]] for (y, g), v in data.items()}, "DAX inputs")

    with (ROOT / "bridge.csv").open(encoding="utf8", newline="") as f:
        rows = list(csv.reader(f))[1:]
    saved = {(int(y), g): list(map(Fraction, vals)) for y, g, *vals in rows}
    require(len(saved) == len(rows) == 32, "DAX output keys")
    for y in range(2022, 2026):
        variants = [bridge(data, totals, y, order) for order in ORDERS]
        for group, values in variants[0].items():
            actual = saved[y, group]
            require(len(actual) == 7 and all(abs(a-b) <= Fraction(1, 2_000_000)
                    for a, b in zip(actual, values)), f"{group} {y} differs by over CAD 0.50")
        if y == 2024:
            for v in variants:
                _, count, mix, traffic, unit, _, change = v[ALL]
                require(count < 0 < mix and traffic > 0 > unit and change == 159, "2024 signs")
            net = variants[0][ALL]
            require([round(v * 10) for v in net[1:5]] == [-1374, 461, 3514, -1011], "Headline")
            im = variants[0]["Intermodal"]
            require(im[-1] == -66 and round(im[4]) == -250, "Intermodal")
            require(totals[y][2] - totals[y-1][2] == 218, "Company total")
    page = (ROOT / "index.html").read_text("utf8")
    payload = json.loads(page.split('id="rail-data">')[1].split("</script>")[0])
    expected = {str(y): [totals[y], *[data[y, g] for g in GROUPS]] for y in YEARS}
    require(payload == expected, "Embedded figures")
    print("35 source rows, 32 DAX rows and 96 calculation orders reconcile.")


if __name__ == "__main__":
    verify()
