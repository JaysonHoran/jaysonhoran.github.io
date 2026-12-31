# Toronto’s 2025 capital spending

[Compare the programs](https://jaysonhoran.github.io/toronto/) · [Read the one-page brief](Toronto.pdf) · [Download the comparison](comparison.csv)

Toronto spent $158,038,321 more than forecast. Its budget rose by $266,300,458, leaving $108,262,137 more unspent than expected. The two snapshots reconcile the change in dollars. They don’t establish what the city would have spent under the earlier budget.

## Review in Excel

The [workbook](Toronto.xlsx) opens with five reviews. Change the number in Review!C5 to compare the two lists for any count from 1 to 37. I set Transportation Services aside because its variance alone exceeds the citywide net difference. With five reviews, choosing the largest absolute variances in place of the largest September budgets brings another $12,958,512 into review.

The workbook stores the source rows inside Power Query and includes the calculated results. Refreshing the query reruns the comparison on the same two snapshots. The [online report](https://jaysonhoran.github.io/variance/#target) also includes the option to rank all 38 programs or compare a third rule based on changes in unspent funds.

## Reproduce the program comparison

1. In Excel or Power BI, create a blank query. Open the Advanced Editor and replace its contents with [PowerQuery.txt](PowerQuery.txt). Both inputs are embedded. No external connection is required.
2. Compare the result with [comparison.csv](comparison.csv), exported from the Excel query. Each row is a single program. The first three measures show actual less forecast, the budget change and the change in the unspent balance. All dollar amounts are CAD.
3. Run `python -B verify.py` in this directory with Python 3.10 or newer. It checks the two embedded inputs against [programs.csv](programs.csv), independently recomputes the 38 rows and checks the project totals and website figures. It reads the saved query output. It does not execute M.

For each program, **actual less forecast = budget change − change in unspent**. The program forecasts sum to $1 below the printed total. The program actuals sum to $1 above. I left the $2 difference unallocated and used the printed totals for the citywide calculation.

I used the individual rows in Appendix 1 because the city regrouped several programs. I matched Fire Services, Financial Operations & Control and Office of the CFO and Treasurer to their new labels. The Toronto Transit Commission line excludes the two subway extensions and Transit Studies, which the reports list separately.

## Test the controls

[Try the six cases in the browser](https://jaysonhoran.github.io/toronto/#checks). Moving $1 million from Transportation Services to Toronto Water in a test copy leaves the total unchanged. A comparison with the source rows catches both differences. The browser simulates the checks on the published data. The Excel steps below run the actual query.

In a copy of the query, change one entry in the December source table at a time. Undo each change before the next test.

| Change | Expected result |
| --- | --- |
| Rename Toronto Fire Services to Toronto Water | Duplicate program |
| Rename Toronto Fire Services to Fire Dept | Unmatched program |
| Replace 748598316 with null | Missing amount |
| Replace 748598316 with 748598317 | Program total differs from the control total |

I ran the query and these four tests in Excel. The checks can catch a changed total. Offsetting changes to two inputs can preserve that total, so the Python check compares every field separately.

## Trace the source figures

[programs.csv](programs.csv) contains dollars. [projects.csv](projects.csv) contains thousands of dollars. In both files the September amount is the full-year forecast and the December amount is the full-year actual. Filter by `level` before summing. The city, category and Transportation Services totals are separate control rows.

| City of Toronto capital variance reports | September 30, 2025 | December 31, 2025 |
| --- | --- | --- |
| Council item | [EX28.12](https://secure.toronto.ca/council/agenda-item.do?item=2025.EX28.12) | [EX33.6](https://secure.toronto.ca/council/agenda-item.do?item=2026.EX33.6) |
| Appendix 1, pages 1–2 | [Program forecasts](https://www.toronto.ca/legdocs/mmis/2025/ex/bgrd/backgroundfile-260507.pdf) | [Program actuals](https://www.toronto.ca/legdocs/mmis/2026/ex/bgrd/backgroundfile-288992.pdf) |
| Transportation Services, All Projects | [Pages 30–31](https://www.toronto.ca/legdocs/mmis/2025/ex/bgrd/backgroundfile-260510.pdf#page=30) | [Pages 31–32](https://www.toronto.ca/legdocs/mmis/2026/ex/bgrd/backgroundfile-288996.pdf#page=31) |

To compare the extracts with the original reports, install PyMuPDF and run `python -B extract.py`. It retrieves the four PDFs, checks their SHA-256 digests and compares the extracted figures and labels with the two CSVs. To work offline, pass a directory containing those four PDFs with their original filenames. The extraction is specific to these editions.

I used annual project amounts and excluded the separate list of major projects to avoid counting them twice. Where a blank appears alongside 0.0%, I recorded zero and kept the note. I treated Steeles Widenings as the line that specifies Tapscott and Beare roads at year end. The Mount Dennis, Resources Road and Six Points lines have no September match. Together they account for $726,000 of actual spending. Their earlier forecasts remain unknown.

The city prints project figures to the nearest $1,000. The checks retain the small differences between rounded lines and reported subtotals. The city’s [bridge figure](https://www.toronto.ca/legdocs/mmis/2026/ex/bgrd/backgroundfile-288991.pdf#page=5) agrees with the two bridge lines at the precision shown in the staff report. The [proposed change in funding](https://www.toronto.ca/legdocs/mmis/2026/ex/bgrd/backgroundfile-288993.pdf#page=8) is a separate example of two offsetting entries.

Independent analysis by Jayson M.S. Horan. Source data from the City of Toronto.
