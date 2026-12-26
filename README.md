# Financial and accounting analysis

**Jayson M.S. Horan** · [Read the studies](https://jaysonhoran.github.io/) · [Forecast record](https://jaysonhoran.github.io/record/) · [Download the original ZIP](forecasts/Forecast-record.zip)

Oracle had the largest shortfall in 537 comparable annual filings. Remove every dollar it spent on buybacks and 99.6% of the gap remains. [Change the ranking](https://jaysonhoran.github.io/buybacks/) to see why Oracle falls from first to 100th.

## Ten forecasts recorded in advance

[The original predictions](forecasts/q4-forecasts.csv) compare company revenue guidance with an adjustment based on the last four quarters. The [scoring rule](forecasts/score_next.py) gives each of nine companies equal weight. NVIDIA is separate. The result stays open until all nine report.

FreeTSA timestamped the [four-file manifest](forecasts/timestamp/freeze.sha256) on **24 December 2026 at 22:30:35 UTC**. The timestamp applies to the manifest digest. GitHub records publication separately. In the original protocol, “Research” refers to the folder containing `score_next.py`. Here that folder is [forecasts](forecasts/). [Verify the receipt](forecasts/timestamp/verification.txt) using an independently checked FreeTSA certificate.

## Explore the evidence

| Study | Starting point | Reproduce or inspect |
| --- | --- | --- |
| [Corporate cash flow](https://jaysonhoran.github.io/buybacks/) | [Why Oracle fell from first to 100th](buybacks/Buybacks.pdf) | [Rankings](buybacks/ranks.csv) · [Audit](buybacks/audit.py) |
| [Revenue guidance](https://jaysonhoran.github.io/forecasts/) | [When should a forecast exceed the range?](forecasts/Analysis.pdf) | [Releases](forecasts/releases.csv) · [Calendar tests](forecasts/calendar_check.py) |
| [Hamilton](https://jaysonhoran.github.io/balances/) | [When closing balances give the wrong direction](balances/Balances.pdf) | [Excel](balances/Bridge.xlsx) · [Reconstruction](balances/build.py) |
| [Vaughan](https://jaysonhoran.github.io/ontario/) | [Surplus and net financial assets](ontario/Surplus.pdf) | [3,009 returns](ontario/returns.csv) · [Checks](ontario/verify.py) |
| [Starbucks](https://jaysonhoran.github.io/ninemonths/) | [Cash at nine months](ninemonths/Brief.pdf) | [Cases](ninemonths/cases.csv) · [Replay](ninemonths/validate.py) |
| [Loblaw](https://jaysonhoran.github.io/loblaw/) | [The extra week](loblaw/Loblaw-Q4.pdf) | [Excel sensitivity model](loblaw/Loblaw.xlsx) |

Two **fictional exercises** cover [trade reconciliation](https://jaysonhoran.github.io/controls/) with [SQLite](controls/Reconcile.sql) and [payment timing](https://jaysonhoran.github.io/treasury/) with [an exhaustive check](treasury/verify.py).

## Check a local copy

Download the repository and open `index.html` in a browser. To check the archive and run the offline tests, use Python 3.11 or later and OpenSSL with timestamp support.

```sh
python -B verify.py
```

The checks compare the ZIP with the bundled files, recompute the thresholds and run twelve scripts in temporary copies. They do not fetch fresh filings. Source documents, assumptions and exclusions are linked from the studies. Keep the original line endings when verifying the record.

Independent work by Jayson M.S. Horan. Third-party data and documents retain their original terms.

