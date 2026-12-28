"""Re-extract Toronto's 2025 capital reports and compare them with the two CSVs.

Python 3.10+ and PyMuPDF. Call with a directory containing the four original
backgroundfile-NNNNNN.pdf files, or omit the directory to fetch them into memory.
Coordinates refer to these particular PDFs. No local files are modified.
"""
import csv
from decimal import Decimal
from hashlib import sha256
import io
from pathlib import Path
import re
import sys
from urllib.request import urlopen

import pymupdf

DIGESTS = {
    260507: "a498f9fc000e1d3d215bec0807b180672aaef708a32d42bfaef08c8d5d3ef10c",
    288992: "998a829c7975e156d881b757a6d5216a152b93a7d8b6f980edee7853100f77d1",
    260510: "2a6445796f061873c27237e740b54b036e79306c36048b5c7bc1ce46ef2ac7a1",
    288996: "7ed26840efffb1db4582fadc8d14f8e93a17fd34e5548ef2dc7b1c8ab385a633",
}
CATEGORIES = ("Health & Safety", "State of Good Repair", "Service Improvements", "Growth Related")
ROOT = Path(__file__).resolve().parent


def source(number, directory):
    year = 2025 if number < 280000 else 2026
    filename = f"backgroundfile-{number}.pdf"
    if directory:
        data = (Path(directory) / filename).read_bytes()
    else:
        url = f"https://www.toronto.ca/legdocs/mmis/{year}/ex/bgrd/{filename}"
        with urlopen(url, timeout=60) as response:
            data = response.read()
    if sha256(data).hexdigest() != DIGESTS[number]:
        raise ValueError(f"Different edition of {filename}. Check the original before proceeding.")
    return pymupdf.open(stream=data, filetype="pdf")


def rows(doc, start, right, pattern):
    # The annual budget anchors each line. Later columns include lifetime figures.
    for page in (start, start + 1):
        words = doc[page-1].get_text("words")
        budgets = [w for w in words if abs(w[2]-right) < 2 and re.fullmatch(pattern, w[4])]
        for anchor in sorted(budgets, key=lambda w: w[1]):
            line = sorted(w for w in words if abs(w[1]-anchor[1]) < 1.7)
            label = " ".join(w[4] for w in line if w[2] < anchor[0])
            yield page, label, line[line.index(anchor):]


def programs(doc, september):
    for page, label, cells in rows(doc, 1, 384 if september else 454, r"[\d,]+"):
        if label.lower().startswith(("total ", "sub-total ")):
            continue
        if not label:
            raise ValueError("Missing program name")
        level = "city" if label == "GRAND TOTAL" else "program"
        budget = int(cells[0][4].replace(",", ""))
        amount = int(cells[4 if september else 1][4].replace(",", ""))
        yield level, label, budget, amount, page


def projects(doc, september):
    pending = []
    categories = []
    first, edge, amount_edge, rate_edge = (30, 274, 388, 429) if september else (31, 270, 309, 343)
    for page, name, cells in rows(doc, first, edge, r"\d+\.\d{3}"):
        def thousands(text):
            return int(Decimal(text) * 1000)

        budget = thousands(cells[0][4])
        amount = [w[4] for w in cells if abs(w[2]-amount_edge) < 2]
        rate = [w[4] for w in cells if abs(w[2]-rate_edge) < 2]
        if len(amount) == 1:
            spent, note = thousands(amount[0]), ""
        elif not amount and rate == ["0.0%"]:
            spent, note = 0, "blank at 0.0%"
        else:
            raise ValueError((name, amount, rate))
        values = (name, budget, spent, page, note)
        if name in CATEGORIES:
            categories.append(name)
            for item in pending:
                yield "project", name, *item
            yield "category", name, *values
            pending.clear()
        elif name == "Projects Total":
            if pending or tuple(categories) != CATEGORIES:
                raise ValueError("Review the category breaks")
            yield "transportation", "", *values
            return  # Do not append the separate selection of major projects.
        else:
            pending.append(values)
    raise ValueError("Missing Projects Total")


def extracts(directory=None):
    for is_program in (True, False):
        out = io.StringIO()
        writer = csv.writer(out, lineterminator="\n")
        if is_program:
            writer.writerow("period,level,label,budget_cad,forecast_or_actual_cad,pdf_page".split(","))
        else:
            writer.writerow("period,level,category,label,budget_cad_000,forecast_or_actual_cad_000,pdf_page,note".split(","))
        for month, number in zip(("Sep", "Dec"), (260507, 288992) if is_program else (260510, 288996)):
            with source(number, directory) as doc:
                for row in (programs if is_program else projects)(doc, month == "Sep"):
                    writer.writerow([month, *row])
        yield "programs.csv" if is_program else "projects.csv", out.getvalue()


if __name__ == "__main__":
    for file, data in extracts(sys.argv[1] if len(sys.argv) == 2 else None):
        if data != (ROOT / file).read_text(encoding="utf8"):
            raise ValueError(f"Extract differs from {file}")
        print(f"{file} agrees with both reports.")
