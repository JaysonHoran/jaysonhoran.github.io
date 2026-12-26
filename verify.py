"""Offline release checks. Python 3.11+ and OpenSSL with timestamp support."""
from pathlib import Path
from tempfile import TemporaryDirectory
import csv
import hashlib
import math
import shutil
import subprocess
import sys
import zipfile

ROOT = Path(__file__).resolve().parent
ARCHIVE_SHA256 = "7a511b8658795f766e67b562749dd25bad11badfb5c6d4fd82615bdb14a05800"
CHECKS = {
    "forecasts": ["confirm.py", "calendar_check.py", "ceiling.py"],
    "buybacks": ["audit.py", "rank.py", "coverage.py"],
    "balances": ["build.py"],
    "ontario": ["verify.py"],
    "ninemonths": ["review.py", "validate.py"],
    "treasury": ["verify.py"],
    "controls": ["check.py"],
}

def require(condition, label):
    if not condition:
        raise SystemExit(f"Check failed — {label}")

def check_record():
    folder = ROOT / "forecasts"
    archive = folder / "Forecast-record.zip"
    require(hashlib.sha256(archive.read_bytes()).hexdigest() == ARCHIVE_SHA256, "original ZIP")
    with zipfile.ZipFile(archive) as z:
        for name in z.namelist():
            require(z.read(name) == (folder / name).read_bytes(), name)
    with (folder / "q4-forecasts.csv").open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    require(len(rows) == 10, "forecast count")
    above = set()
    record = (ROOT / "record/index.html").read_text(encoding="utf-8")
    require(ARCHIVE_SHA256 in record, "download digest")
    for row in rows:
        mid, adjusted, high = (float(row[k]) for k in ["mid", "rolling", "high"])
        tie = (mid + adjusted) / 2
        require(adjusted > mid and math.isfinite(tie), row["symbol"])
        if tie > high:
            above.add(row["symbol"])
        label = f'data-symbol="{row["symbol"]}"'
        require(record.count(label) == 1, label)
        line = record.split(label)[1].split("</tr>")[0]
        for amount in [high, mid, adjusted, tie]:
            require(f">{amount:,.2f}<" in line, f"{label} {amount}")
    require(above == {"FIVE", "INTC", "NET"}, "thresholds beyond guidance")

def run():
    require(__debug__, "run without -O")
    check_record()
    with TemporaryDirectory() as tmp:
        for folder, scripts in CHECKS.items():
            dest = Path(tmp) / folder
            shutil.copytree(ROOT / folder, dest)
            for script in scripts:
                print(f"\n{folder}/{script}", flush=True)
                subprocess.run([sys.executable, "-B", "-X", "utf8", script], cwd=dest, check=True)
    print("\nArchive, forecast table and 12 offline checks passed.")

if __name__ == "__main__":
    run()
