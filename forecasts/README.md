# Revenue guidance across ten companies

19 December 2026 · Jayson M.S. Horan · Independent, AI-assisted work sample

Open index.html with this directory intact. Nothing loads from the internet until a source link is followed. All amounts are USD millions. Try changing the error measure before looking at individual issuers.

## Question and design

Does the four-quarter adjustment explored on NVIDIA travel to other issuers? Use AMD, Amazon, Cloudflare, Five Below, Intel, lululemon, Marvell, Meta and TSMC as a separate retrospective comparison. NVIDIA remains visible as a diagnostic. Every issuer has 20 consecutive releases from the 2021 Q4 slot through the 2026 Q3 slot. The issuer's own fiscal labels are preserved. Do not merge these observations by slot as if all issuers had identical quarter ends.

Match each original next-quarter revenue range with the next reported revenue. Use only outcomes announced by the guide date to form trailing ratios. Four prior ratios are required for the shared scoring window. This gives 15 comparable outcomes per company, 135 outside NVIDIA. The last outlook per company is preserved as an unscored forecast. No revised intra-quarter guides, analyst estimates or stock returns enter the comparison.

- Core comparisons use the midpoint, upper endpoint, previous quarter’s revenue and midpoint times the trailing four-quarter median actual/midpoint ratio.
- Two exploratory alternatives multiply the midpoint by the last ratio or by 1.02. Do not treat their ranking as a prospective validation.
- The error in score_rows is absolute forecast minus reported revenue in magnitude. Percentage errors divide by the reported amount. Bias is signed forecast minus actual divided by actual. Each is expressed as a percentage where applicable. A win requires strictly smaller absolute error than the midpoint.
- MAPE averages the individual absolute percentage errors. WAPE divides the total absolute dollar errors by total reported revenue. Median APE takes the median of the individual errors. MAE is in USD millions.

## What survives a change to the sample?

The four-quarter method lowers MAPE for all nine new companies. Against the six candidates, the latest surprise wins on MAPE in 7 of 9 leave-one-company-out comparisons and 12 of 15 leave-one-quarter-out comparisons. The upper endpoint wins on WAPE in 8 of 9 and 15 of 15. A flat 2% addition wins on median APE in just 3 of 9 leave-one-company-out comparisons. The rankings are sensitive to the loss function and sample. These are overlapping checks, not independent replications or statistical confidence bounds.

## Full corporate history

The extended database includes 216 distinct releases and 206 pairs. In addition to releases.csv, earlier.csv contains the 16 NVIDIA releases preceding the common window. The other 20 releases from the original 36-release study were checked field by field against the common panel and counted once. Rebuilding with history.sql creates the full_releases, revenue_windows and revenue_history views. The last view is also in revenue-history.csv. It compares original midpoints with actual revenue across the full archive, including warm-up quarters.

In the history view, quarter-over-quarter and year-over-year growth divide the latest amount by the value one or four quarters back and subtract one. The rolling total sums four reported quarters. Its growth rate compares it with the preceding four. Blank fields are missing history, including when the release itself mentions an earlier period outside the dataset. This extension does not change the matched-window scoring tables. The optional source verification covers the 200 common-window records.

## Rebuild and inspect

Run `python build.py` in this directory using Python 3.10+ with SQLite window functions enabled. No network or packages are required. The build checks the dates, ranges, 144 comparable prior-year amounts, independent formula calculations and database integrity. It replaces the derived files in place. Run in a copy to preserve the supplied snapshot. The common input file is releases.csv, with one direct primary-source URL per row. Take care when spreadsheet software auto-converts dates.

- study.sql defines the views on top of releases. The database includes those definitions and raw inputs.
- pairs.csv includes the four unscored warm-up pairs per issuer. The high and low match on Intel’s two point estimates. Flat is the previous quarter's actual revenue. Pos is a zero-based origin index by company.
- pending.csv contains a decision boundary halfway between midpoint and four-quarter estimate. The browser also shows exploratory next-quarter estimates from panel.js.
- scorecard.csv contains the 60 company-method comparisons. sensitivity.csv contains 29 sample definitions for six methods each, including 24 deletion checks. panel.js contains all 200 origins for offline browsing.
- To reproduce the online extraction separately, install lxml and pymupdf in an isolated environment and run `python verify.py --symbol AMD` or omit the symbol to check all original releases slowly. The optional source.py parsers are specific to these release layouts. Sites may move, rate-limit requests or change formatting. Verification reports differences without changing the data.

Example SQLite queries

```sql
SELECT method, n, round(mape,3), round(wape,3), wins
FROM peer_tests ORDER BY mape;

SELECT symbol, fiscal, issued, mid, rolling, actual, guidance_source, result_source
FROM projections
WHERE rolling IS NOT NULL AND actual IS NOT NULL
  AND abs(rolling-actual)>abs(mid-actual)
ORDER BY (abs(rolling-actual)-abs(mid-actual))/actual DESC LIMIT 10;
```

## Limitations

The selection favours regular issuers with retrievable releases, and includes companies with related demand cycles. It is retrospective. First-reported revenue may include scope changes, such as Xilinx in AMD's first matched outcome. There is no adjustment for acquisitions, foreign exchange, 53-week years or new information after the release. TSMC uses the issuer's own USD figures. Some releases report thousands and others millions or billions. Marvell's prior-year figure for the first slot rounds from 1342.978 to 1343.0 in the later release. Missing prior-year figures are left blank. Re-extraction checks consistency of parsing, not independent audit assurance.


## Forward comparison set on 21 December 2026

For each company, use its first published quarterly consolidated revenue (net sales as applicable) in USD millions for the fiscal quarter immediately after the last outlook. Preserve the original release precision. For TSMC use the issuer's US dollar figure. Exclude later revisions. Do not substitute full-year totals, analyst estimates or currency-neutral figures. The prior study explains each calculation. The next quarter is fiscal 2027 Q4 for NVIDIA and Marvell and 2026 Q4 for the rest.

The primary measure is four-quarter MAPE less midpoint MAPE in percentage points across the nine companies excluding NVIDIA. Negative favours the adjustment. Every issuer receives equal weight. Keep the primary result open until all nine report. If a required outcome never becomes available, the test stays incomplete. NVIDIA, WAPE, strict wins and the four additional rules are secondary. One release cycle gives limited evidence.

- q4-forecasts.csv records all unrounded estimates. The scoring script checks its SHA-256 after normalizing line endings. The file was frozen privately with an integrity check. It was not publicly registered or independently timestamped when it was created.
- Keep the blank q4-results.csv as a template. Copy it, preserve all rows and fill the four remaining fields for each reporting company together. Use ISO dates, positive USD millions without separators and an HTTPS link on the issuer's original press-release host. An issuer that changes domains, fiscal calendar or scale may need manual review. The input checks cannot authenticate a source or determine whether the right line was transcribed.
- Run `python score_next.py my-results.csv` inside Research. Without an argument the script reads the blank template. It writes only to the console. The scenario box is independent and never updates the results. If revisiting the data, retain this entire dated folder separately.

## Calendar comparisons added on 24 December 2026

A retrospective test asks whether the rule with the smallest earlier error also minimizes the later error. Use the same nine peers and six methods. Before each cut, include only forecasts whose results had been reported strictly before that date. After it, include forecasts whose release dates fall on or after that date. Nine outstanding forecasts span each boundary, one per company, and are omitted. The dates are the five quarter starts from October 2024 to October 2025. Each comparison weights the issuer quarters equally for MAPE or weights them by revenue for WAPE.

At the central date of April 1, 2025, the earlier group has eight outcomes per issuer and the later group six. Adding 2% to the midpoint had the lowest earlier MAPE (1.349%) against 1.692% for the four-quarter estimate. In the later group their errors were 2.222% and 1.658%, respectively. Using all five cutoffs, the earlier MAPE winner changed in every later window. The windows overlap and the rules were already explored on these data. The comparisons diagnose instability. They do not simulate an independently registered test.

Run `python calendar_check.py`. This independently recomputes all six forecasts at each scored origin and the ten pending forecasts from releases.csv, checks them against the saved pairs and locked forecasts, and verifies the 60 rows in calendar.csv. Add `--write` to regenerate the latter file. Nothing changes in the prospective comparison.
