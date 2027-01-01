# Accounting and information systems

**Jayson M.S. Horan** · [Portfolio](https://jaysonhoran.github.io/) · [One-page overview](https://jaysonhoran.github.io/Jayson-Horan-Selected-Work.pdf) · [About me](https://jaysonhoran.github.io/about/)

I graduated from UBC Sauder in 2026 with a Bachelor of Commerce in Accounting and Business Technology Management. I made the Dean’s List. This repository contains the data, calculations and tests behind my financial reporting, accounting controls and forecasting work.

## Selected work

| Field | Example | One-page PDF |
| --- | --- | --- |
| [Accounting](https://jaysonhoran.github.io/accounting/) | Reconciling a $7 million restatement in Orillia’s financial statements | [Accounting](https://jaysonhoran.github.io/accounting/Jayson-Horan-Accounting.pdf) |
| [Business systems](https://jaysonhoran.github.io/systems/) | [Testing a Power Query comparison of 38 Toronto programs](https://jaysonhoran.github.io/toronto/#checks) | [Systems](https://jaysonhoran.github.io/systems/Jayson-Horan-Business-Systems.pdf) |
| [Financial planning and analysis](https://jaysonhoran.github.io/planning/) | Comparing six forecasting rules on 135 sales forecasts | [FP&A](https://jaysonhoran.github.io/planning/Jayson-Horan-Financial-Planning.pdf) |

[Code and results](https://jaysonhoran.github.io/code/) · [Browse by skill](https://jaysonhoran.github.io/#skills) · [Preview six Excel worksheets](https://jaysonhoran.github.io/#skill=excel)

[Trace a posting decision in SQL](https://jaysonhoran.github.io/code/#invoice-posting), [check a Power Query join](https://jaysonhoran.github.io/code/#toronto-join) or [compare two ways to measure a variance in DAX](https://jaysonhoran.github.io/code/#variance). Run `python -B code/build.py` from this folder to verify all nine examples and compare the excerpts with the source files.

- **[B.C. Capital Ledger](https://jaysonhoran.github.io/bc-capital-ledger/)**. Search 3,760 entries in 85 B.C. financial reports and 76 Major Projects Inventory workbooks. Trace estimates to the original tables and see how I reconciled changes in project costs between Budget 2016 and Budget 2026. [Excel model](https://jaysonhoran.github.io/BC-Capital-Reconciliation.xlsx) · [Research paper](https://jaysonhoran.github.io/bc-capital-ledger/Capital-Ledger.pdf) · [Database and code](https://github.com/JaysonHoran/bc-capital-ledger).
- **[Choosing which flagged payments to review](https://jaysonhoran.github.io/shortlists/)**. Two rules each pick 50 of 500 possible duplicates. A comparison of the 30 cases where they disagree shows how a rule can catch more duplicates worth less money. [Use the offline kit](shortlists/shortlists.zip) or [check the exact bounds](shortlists/Method.md).
- **[A $7,200 invoice is on hold](https://jaysonhoran.github.io/close/)**. A corrected invoice moves $3,600 from accrued liabilities to payables only when it posts. Follow the [requirements](close/Requirements.pdf) through [twelve acceptance tests](close/Tests.csv), the [Excel model](close/Close.xlsx) and the [SQL query](close/Match.sql). [Run the checks](close/README.md).
- **[Orillia’s $7 million adjustment](https://jaysonhoran.github.io/offsets/)**. The [Excel reconciliation](offsets/Orillia.xlsx) shows how a landfill liability explains why the city and the province show different amounts for the same year. The [SQL query](offsets/screen.sql) compares two checks on 2,565 pairs of municipal returns. [Reproduce the results](offsets/README.md) or read the [one-page reconciliation](offsets/Orillia.pdf).
- **[Two ledgers agree on $60,000](https://jaysonhoran.github.io/controls/)**. Follow a late message on trade 106, then compare the [query](controls/Reconcile.sql) with its [test cases](controls/check.py). The [offline comparison tool](https://jaysonhoran.github.io/controls/compare/) includes two editable files of fictional trades.
- **[CN’s freight revenue](https://jaysonhoran.github.io/freight/)**. Average revenue per carload rose while revenue per ton-mile fell. [Run the DAX query](freight/Freight.dax.txt), [see the four contributions](freight/bridge.csv) or [check all 24 calculation orders](freight/README.md).
- **[Toronto’s 2025 capital spending](https://jaysonhoran.github.io/toronto/)**. The [Excel workbook](toronto/Toronto.xlsx) uses [Power Query](toronto/PowerQuery.txt) to reconcile 38 programs across two reports. [Set a coverage target](https://jaysonhoran.github.io/variance/#target) and compare three ranking rules using [DAX](variance/Review.dax.txt). [Read the brief](toronto/Toronto.pdf), [inspect the result](toronto/comparison.csv) or [repeat the comparison](toronto/README.md).
- **[When to trust the midpoint](https://jaysonhoran.github.io/forecast-cost/)**. Change the relative cost of overestimating revenue, compare six rules on 135 past forecasts and test two plans with your own figures. [Download the data and Python analysis](forecast-cost/forecast-cost.zip).
- **[Quarterly revenue forecasts](https://jaysonhoran.github.io/forecasts/)**. Adjusting for the last four quarters beat the company midpoint in 104 of 135 historical comparisons. The [forecast record](https://jaysonhoran.github.io/record/) preserves the next ten predictions and the rules for scoring them.

## Ten forecasts recorded in advance

[Download the original ZIP](forecasts/Forecast-record.zip) or [view the release](https://github.com/JaysonHoran/jaysonhoran.github.io/releases/tag/forecasts-2026-12-24).

[The original predictions](forecasts/q4-forecasts.csv) compare company revenue guidance with an adjustment based on the last four quarters. The [scoring rule](forecasts/score_next.py) gives each of nine companies equal weight. NVIDIA is separate. The result stays open until all nine report.

FreeTSA timestamped the [four-file manifest](forecasts/timestamp/freeze.sha256) on **24 December 2026 at 22:30:35 UTC**. The timestamp applies to the manifest digest. GitHub records publication separately. In the original protocol, “Research” refers to the folder containing `score_next.py`. Here that folder is [forecasts](forecasts/). [Verify the receipt](forecasts/timestamp/verification.txt) using an independently checked FreeTSA certificate.

## Explore the evidence

| Study | Starting point | Reproduce or inspect |
| --- | --- | --- |
| [Corporate cash flow](https://jaysonhoran.github.io/buybacks/) | [Share buybacks and cash shortfalls](buybacks/Buybacks.pdf) | [Annual rankings](buybacks/ranks.csv) · [Six-year comparison](https://jaysonhoran.github.io/buybacks/#six) · [SQL](buybacks/periods.sql) · [Audit](buybacks/audit.py) |
| [Revenue guidance](https://jaysonhoran.github.io/forecasts/) | [Testing company sales forecasts](forecasts/Analysis.pdf) | [Releases](forecasts/releases.csv) · [Calendar tests](forecasts/calendar_check.py) |
| [Hamilton](https://jaysonhoran.github.io/balances/) | [When closing balances give the wrong direction](balances/Balances.pdf) | [Excel](balances/Bridge.xlsx) · [Reconstruction](balances/build.py) |
| [Vaughan](https://jaysonhoran.github.io/ontario/) | [Surplus and net financial assets](ontario/Surplus.pdf) | [3,009 returns](ontario/returns.csv) · [Checks](ontario/verify.py) |
| [Starbucks](https://jaysonhoran.github.io/ninemonths/) | [Cash at nine months](ninemonths/Brief.pdf) | [Cases](ninemonths/cases.csv) · [Replay](ninemonths/validate.py) |
| [Loblaw](https://jaysonhoran.github.io/loblaw/) | [The extra week](loblaw/Loblaw-Q4.pdf) | [Excel sensitivity model](loblaw/Loblaw.xlsx) |
| [Share counts](https://jaysonhoran.github.io/shares/) | [Broadcom and Salesforce](shares/README.md) | [Check 353 reporting dates](shares/verify.py) |
| [Ontario remeasurements](https://jaysonhoran.github.io/remeasurement/) | [Changes in Schedule 53](remeasurement/README.md) | [Check 3,009 returns](remeasurement/verify.py) |
| [Cash management](https://jaysonhoran.github.io/treasury/) | [Fictional payment schedule](treasury/README.md) | [Compare all 4,096 schedules](treasury/verify.py) |

## Check a local copy

Download the repository and open `index.html` in a browser. To check the archive and run the offline tests, use Python 3.11 or later and OpenSSL with timestamp support.

```sh
python -B verify.py
```

The checks compare the original forecast ZIP with the bundled files, recompute the thresholds and test the interactive reports, saved model results and source calculations. They do not fetch fresh filings. Source documents, assumptions and exclusions are linked from the studies. Keep the original line endings when verifying the record.

Run `python -B selections.py` to reproduce the Orillia reconciliation, quantify the effect of joining Toronto programs by name and score six revenue estimates with equal forecast weights and equal dollar weights, leaving each company out in turn.

### B.C. capital reconciliation

In the workbook, choose a report in **Projects → C5**. The default comparison shows Site C rising from $10.7 billion to $16 billion. Each amount on **Estimates** links to its source page.

To reproduce all 40 comparisons, download the [SQLite database](https://jaysonhoran.github.io/bc-capital-ledger/inventory/combined.sqlite) and [SQL query](BC-Capital-Reconciliation.sql) to the same folder. Run `sqlite3 -header -column combined.sqlite ".read BC-Capital-Reconciliation.sql"`. In CAD millions, net revisions total 16,948 and additions less removals total 40,923. The residual measures the change in the gap between each printed total and the sum of its rows.

Independent work by Jayson M.S. Horan. Third-party data and documents retain their original terms.

