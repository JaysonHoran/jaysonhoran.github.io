"""Compare the two input CSVs with CN's 2026 Investor Fact Book.

Requires PyMuPDF. Run with the original PDF as an argument to work offline.
"""
from hashlib import sha256
from pathlib import Path
import re
import sys
from urllib.request import urlopen

import pymupdf
from verify import GROUPS, YEARS, inputs, require

SOURCE = "https://cnr-p-001.sitecorecontenthub.cloud/api/public/content/058dc2733a884037a225b2ed7cc6614d?v=4277c3fa"
DIGEST = "d06731325246fbb4b35d39225fddcd5f465fa4c76d13043a76e75af843e4b019"


def table(text, label, length):
    values = text.split(label + "\n", 1)[1].split()[:length]
    return [int(n.replace(",", "")) if re.fullmatch(r"[\d,]+", n) else None for n in values]


def check(pdf):
    require(sha256(pdf).hexdigest() == DIGEST, "Check the edition before using a different PDF")
    with pymupdf.open(stream=pdf, filetype="pdf") as doc:
        page = doc[10].get_text()
    require("Performance Summary" in page, "Unexpected page")
    first, second = page.split("REVENUE TON MILES (RTMs)", 1)
    data, totals = inputs()
    for group in GROUPS:
        revenue_and_loads = table(first, group, 11)
        miles = table(second, group, 5)
        for i, year in enumerate(YEARS):
            expected = [revenue_and_loads[i], revenue_and_loads[6+i], miles[i]]
            require(data[year, group] == expected, (year, group))
    rail = table(first, "Total rail freight", 11)
    other = table(first, "Other", 5)
    total = table(first, "Total", 5)
    miles = table(second, "Total", 5)
    for i, year in enumerate(YEARS):
        expected = [rail[i], other[i], total[i], rail[i+6], miles[i]]
        require(totals[year] == expected, year)
    print("105 commodity figures and 25 company figures match CN's printed page 9.")


if __name__ == "__main__":
    if len(sys.argv) == 2:
        check(Path(sys.argv[1]).read_bytes())
    else:
        with urlopen(SOURCE, timeout=60) as response:
            check(response.read())
