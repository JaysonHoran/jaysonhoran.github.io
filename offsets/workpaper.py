"""Compare the saved Orillia worksheet with the city's statements and Ontario returns.

Run from the repository with Python 3.11+. This checks saved amounts without
opening Excel or downloading source files. It does not recalculate Excel formulas.
"""
import csv
from pathlib import Path
from xml.etree.ElementTree import fromstring
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent


def check(folder=HERE, data=HERE.parent / "balances"):
    with (data / "returns.csv").open(encoding="utf-8", newline="") as stream:
        rows = [r for r in csv.DictReader(stream)
                if r["id"] == "43052" and r["year"] in {"2023", "2024"}]
    prior, current = sorted(rows, key=lambda r: r["year"])
    if (prior["year"], current["year"]) != ("2023", "2024"):
        raise ValueError("Expected consecutive Orillia returns")

    with ZipFile(folder / "Orillia.xlsx") as book:
        sheet = fromstring(book.read("xl/worksheets/sheet1.xml"))
    cells = {c.attrib["r"]: c for c in sheet.findall(".//{*}c")}

    def compare(ref, expected, calculated=False):
        cell = cells[ref]
        value = cell.findtext("{*}v")
        if isinstance(expected, int):
            value = int(value)
        if value != expected or (cell.find("{*}f") is not None) != calculated:
            raise ValueError(f"Check {ref} and its formula. Expected {expected}, found {value}")

    # City of Orillia, 2024 audited statements, note 24. Compare the original
    # and revised 2023 accounts separately from the two adjustment inputs.
    original = (446230954, 3105608, 150335583, 21305747, 42572429, 598392422)
    restated = (452791887, 10113843, 143327348, 21753049, 42125127, 597945120)
    for row, (before, after) in enumerate(zip(original, restated), 15):
        compare(f"C{row}", before)
        compare(f"D{row}", after - before, row >= 17)
        compare(f"E{row}", after, True)
        compare(f"F{row}", after)
        compare(f"H{row}", 0, True)
    if restated[0] - original[0] - (restated[1] - original[1]) != restated[5] - original[5]:
        raise ValueError("Unreconciled accumulated surplus")

    # Schedule 70 closing balances, Schedule 53 opening and change.
    close_2023 = int(prior["net_assets"])
    close_2024 = int(current["net_assets"])
    change = int(current["change"])
    openings = (original[2], close_2023, close_2023 + int(current["adjustment"]))
    for row, start in enumerate(openings, 8):
        amount = close_2024 - start
        gap = amount - change
        status = "Agrees" if gap == 0 else "Overstated" if gap > 0 else "Understated"
        for col, value in zip("CDEFH", (start, close_2024, amount, gap, status)):
            compare(f"{col}{row}", value, True)
    for row, field in enumerate(("opening", "adjustment", "restated", "change", "net_assets"), 25):
        compare(f"F{row}", int(current[field]))
    compare("F24", close_2023)
    compare("F30", int(current["opening"]) - close_2023, True)
    for ref in ("F31", "F32", "F33"):
        compare(ref, 0, True)

    # City statement of changes, p. 8. The provincial schedule separates
    # purchases and construction. Include the signed $2 in Other (1070).
    capital = tuple(int(current[k]) for k in ("purchases", "construction", "other1070"))
    parts = (23601663, -33111721, 18562587, 1236322, -1114574, 4051437, 9632)
    if sum(capital) != parts[1] or sum(parts) != change or close_2023 + change != close_2024:
        raise ValueError("Orillia's 2024 increase or acquisitions differ between sources")
    for row, amount in enumerate(parts, 24):
        compare(f"C{row}", amount)
    for row, amount in enumerate(capital, 37):
        compare(f"C{row}", amount)
    compare("C31", sum(parts), True)
    compare("C32", change)
    compare("C33", 0, True)
    compare("C40", parts[1], True)
    compare("C41", 0, True)
    print(f"Orillia reconciles. Three opening balances, six restated accounts and a ${change:,} increase.")


if __name__ == "__main__":
    check()
