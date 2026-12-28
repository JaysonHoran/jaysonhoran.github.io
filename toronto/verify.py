"""Reconcile two 2025 reporting periods. Python 3.10+, standard library only."""
import csv
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent
ALIASES = {
    "Office of the CFO and Treasurer": "Office of the Chief Financial Officer and Treasurer",
    "Financial Operations & Control": "Financial Operations and Control",
    "Fire Services": "Toronto Fire Services",
}
WIDENING = "Steeles Widenings (Tapscott Rd - Beare Rd)"
NEW = {"Mount Dennis Mobility Plan", "Resources Rd Land Arrangement", "Six Points Interchange Redevelopment"}


def check(test, msg):
    if not test:
        raise ValueError(msg)


def read(file):
    with (ROOT / file).open(encoding="utf-8") as f:
        yield from list(csv.reader(f))[1:]


def compare_programs():
    m = (ROOT / "PowerQuery.txt").read_text(encoding="utf-8")
    embedded = re.findall(r'\{"([^"]+)", (\d+), (\d+), (\d)\}', m)
    source = {}
    for period, level, label, budget, amount, page in read("programs.csv"):
        check(period in ("Sep", "Dec") and level in ("program", "city"), label)
        name = ALIASES.get(label, label) if period == "Sep" else label
        check((period, name) not in source, f"Duplicate {period} {name}")
        if level == "program":
            check(embedded.pop(0) == (label, budget, amount, page), f"Power Query input {label}")
        else:
            check(name == "GRAND TOTAL", label)
        source[period, name] = (int(budget), int(amount), int(page))
    check(not embedded, "Extra input rows")
    names = {name for period, name in source}
    check(len(names) == 39 and len(source) == 78, "One row per program plus city in each report")
    rows = []
    for name in names:
        b, f, p = source["Sep", name]
        c, a, q = source["Dec", name]
        check(a - f == (c - b) - ((c - a) - (b - f)), name)
        rows.append([name, b, f, c, a, p, q])
    rows.sort(key=lambda r: (r[0] != "GRAND TOTAL", -abs(r[4] - r[2]), r[0]))
    check(rows[0][1:5] == [6429542422, 5445346119, 6695842880, 5603384440], "Grand totals")
    check([rows[0][i] - sum(r[i] for r in rows[1:]) for i in range(1, 5)] == [0, 1, 0, -1],
          "Differences between the printed totals and program sums")
    check(rows[1][:5] == ["Transportation Services", 672639525, 587983298, 779379067, 748598316],
          "Largest absolute difference")
    check((rows[0][4] - rows[0][2]) - (rows[1][4] - rows[1][2]) == -2576697, "Rest of city")
    labels = {new: old for old, new in ALIASES.items()}
    output = list(read("comparison.csv"))
    check(len(output) == 38, "Expected all program rows in the Power Query result")
    for actual, (name, b, f, c, a, p, q) in zip(output, rows[1:]):
        expected = [name, a-f, c-b, (c-a)-(b-f), b, f, b-f, c, a, c-a, labels.get(name, name), p, q]
        check(actual == list(map(str, expected)), f"Power Query result for {name}")
    return rows


def compare_projects(transportation):
    data = {}
    for period, level, category, label, budget, amount, page, note in read("projects.csv"):
        if label == "Steeles Widenings" and period == "Sep":
            label = WIDENING
        key = (level, category, label)
        pair = data.setdefault(key, {})
        check(period in ("Sep", "Dec") and period not in pair, f"Unexpected {period} {label}")
        check(not note or (amount == "0" and note == "blank at 0.0%"), label)
        pair[period] = (int(budget), int(amount))
    check(len(data) == 60 and all("Dec" in v for v in data.values()), "55 lines, 4 categories, 1 total")
    check({k[2] for k, v in data.items() if "Sep" not in v} == NEW, "Year-end only")
    by_name = {}
    residuals = {}
    for (level, cat, name), pair in data.items():
        check(name not in by_name, name)
        by_name[name] = (*pair.get("Sep", (None, None)), *pair["Dec"])
        if level == "project":
            check(("category", cat, cat) in data, cat)
            continue
        check(level in ("category", "transportation"), level)
        group = [v for (k, c, _), v in data.items() if
                 (k == "project" and c == cat) or (k == "category" and level == "transportation")]
        residuals[name] = tuple(pair[p][i] - sum(v[p][i] for v in group if p in v)
                                for p in ("Sep", "Dec") for i in (0, 1))
    # Printed total less detail, in thousands. No plugs are added to individual projects.
    check(residuals == {"Health & Safety": (-1, -1, 0, 0), "State of Good Repair": (1, 0, 2, 1),
                        "Service Improvements": (0, 0, 0, 1), "Growth Related": (0, 1, 1, 1),
                        "Projects Total": (0, -1, 0, -1)}, residuals)
    check(all(abs(d * 1000 - exact) <= 500 for d, exact in
              zip(by_name["Projects Total"], transportation[1:5])), "Annual vs dashboard")
    check(by_name["State of Good Repair"][3] - by_name["State of Good Repair"][1] == 121853, "Repair")
    a, b = (by_name["City Bridge Rehabilitation" + s] for s in ("", " (Critical)"))
    check((a[3]-a[1], b[3]-b[1], a[3]+b[3]) == (52187, -12657, 119102), "Bridge lines")
    check(sum(by_name[n][3] for n in NEW) == 726, "Year-end-only spending")
    return by_name


def main():
    programs = compare_programs()
    projects = compare_projects(programs[1])
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    embedded = html.split('<script type="application/json" id="figures">')[1].split("</script>")[0]
    check(json.loads(embedded) == programs, "Website figures")
    for name, values in projects.items():
        marker = 'data-values="' + ",".join("" if x is None else str(x) for x in values) + '"'
        check(marker in html, name)
    print("38 programs, 4 categories and 55 project lines checked. Actual less forecast: $158,038,321.")


if __name__ == "__main__":
    main()
