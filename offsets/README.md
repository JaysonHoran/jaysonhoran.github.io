# When the adjustments cancel out

Jayson M.S. Horan · [Study](index.html) · [Source files](../balances/sources.csv)

At a $5 million cutoff, the net test flags 56 pairs of Ontario municipal returns. The individual line test flags all 56 plus Orillia in 2024. Its opening balance was $7,008,235 above the previous close. An adjustment of −$7,008,235 brought it back to that close.

[Review flagged pairs](https://jaysonhoran.github.io/offsets/#review) at any of the five cutoffs. The download lists disagreements first, then cases flagged by both checks. Each group is ordered by the larger of the absolute net difference and the largest absolute component. The CSV reports Canadian dollars. The [JSON summary](results.json) uses cents. A flag is a reason to inspect the statements and notes, not evidence of an error.

## Reconcile Orillia in Excel

The [Orillia workpaper](Orillia.xlsx) compares three possible opening balances with the city’s reported increase. It also ties the restatement to note 24 and rebuilds the year’s change from the underlying activity. The blue figures are inputs. Source links appear beside the reconciliation.

Ontario lists purchases and construction separately. Including the $2 line labelled Other gives the city’s $33,111,721 in capital acquisitions. The amounts reconcile. The line label alone doesn’t tell us what caused the $2 difference.

Run `python -B offsets/workpaper.py` from the repository root to check the saved Excel values against the return data and statement figures. Excel recalculates the formulas when an input changes.

## Repeat the comparison

From the repository root, run `python -B offsets/verify.py` with Python 3.10 or later and SQLite 3.35 or later. The check uses the standard library, runs offline and leaves the files alone.

1. Read [3,009 returns](../balances/returns.csv), convert Canadian dollars to integer cents and check each filing’s opening and closing balances.
2. Run [screen.sql](screen.sql) in memory. Join each municipal ID to the preceding calendar year. This gives 2,565 pairs. A missing year cannot form a pair.
3. Compare the names, tiers and amounts with [pairs.csv](../balances/pairs.csv). Recalculate the two tests for every pair at each cutoff. Check the counts and every disagreement against [results.json](results.json) and the copy in [the page](index.html).

The script also tests fictional amounts exactly at the cutoff and one cent either side. To regenerate only the JSON file, add `--write`. The page contains its own copy so it works offline.

## Read a result

Subtract last year’s net financial assets (Schedule 70, line 9945) from this year’s. Then subtract the change reported on Schedule 53, line 1410. The result, `net`, equals the sum of the five signed amounts in `lines`, in this order.

| Component | Calculation |
| --- | --- |
| Carry | Schedule 53 opening (1420) less last year’s Schedule 53 close (9910) |
| Adjustment | Schedule 53, line 1422 |
| Separate movement | Schedule 53, line 1421, when reported separately |
| Prior gap | Last year’s Schedule 53 close less last year’s Schedule 70 close |
| Current gap | This year’s Schedule 70 close less this year’s Schedule 53 close |

One test uses the absolute value of the sum. The other uses the largest absolute value among the five components. Each requires an amount strictly above the cutoff. All monetary values in the JSON, including cutoffs, are in Canadian cents. The file counts all pairs in four groups and lists every pair where the decisions differ. A pair can appear at several cutoffs.

The cutoffs illustrate how the choice of test changes the review list. Neither test establishes an error or its cause. The [source notes](../balances/Readme.md) describe the December 23, 2026 snapshot, including incomplete coverage of 2025 and the treatment of optional lines.

Contains information licensed under the [Open Government Licence – Ontario](https://www.ontario.ca/page/open-government-licence-ontario). The Province does not endorse this analysis.
