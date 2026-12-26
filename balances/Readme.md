# Did Hamilton’s balance rise or fall?

Jayson M.S. Horan · December 2026 · Independent analysis

Open index.html for the offline explorer or Balances.pdf for the two-page brief. The CSV button exports the rows selected in the explorer. The first screen shows pairs with opposite signs. Search all pairs to see other years or municipalities. All figures are in nominal Canadian dollars unless marked.

## Three starting points

The old balance tells you how far apart two published year-end amounts are. For the change within a reporting year, use that year’s own return. The two numbers can even point in different directions.

In start-test.csv the current Schedule 70 closing balance (9945) stays fixed. Subtract each of these three starting balances and compare each result with Schedule 53, line 1410. All comparisons are in integer cents. None of the changes tested is zero.

| Starting balance | Opposite sign | Absolute difference over $1 |
|---|---:|---:|
| Prior Schedule 70 close | 75 | 471 |
| Prior Schedule 70 close plus the signed 1422 adjustment | 14 | 139 |
| Current Schedule 53 restated opening, 1423 or pre-2022 line 1420 | 0 | 18 |

The middle calculation deliberately tests a shortcut. It assumes the previous close and the current opening before adjustments are identical. The shortcut resolves 62 sign differences, leaves 13 and introduces one in Owen Sound in 2022. Its return carries a $3,079,002 opening reduction and a positive $3,078,999 adjustment. Their net effect on the starting balance is a $3 reduction. Taking only the adjustment turns a $2,640,020 reported increase into a $438,982 apparent decline.

The last calculation uses the current return’s own starting figure. Its remaining differences equal separately reported comprehensive income plus the current Schedule 70 close less the Schedule 53 close. Matching the direction in this sample is an accounting cross-check. The annual figure and restated opening come from the same schedule. A match does not independently validate either figure.

## Excel workbook

Open Bridge.xlsx and select a municipality and reporting year in B5. The first section compares the two annual changes. The five adjustments below it reconcile the difference. The FIR tab has one row per adjacent pair. Columns R to T link to the original 21 provincial files. Each row includes both years’ closing balances and repeats the prior year as needed. Adding raw amounts across all pairs would double count overlapping returns.

The workbook is a standalone snapshot. The CSV rebuild below checks the study independently. It does not regenerate the workbook. Each of the 2,565 comparisons, the two reversal flags and the source amounts in this copy were checked against the saved tables. The small residual test checks the arithmetic to the cent. A zero residual can coexist with inconsistent schedules.

## Data and reproduction

The 23 December 2026 Ontario Financial Information Return snapshot has 3,009 filings from 444 municipal IDs. Pair each ID with the preceding calendar year when both exist. A comparison may reuse a year from another pair. They are not independent trials. The 2025 snapshot is incomplete. Missing years never count as zero. Names and tiers in pairs.csv are from the later filing. The denominator is pairs, never dollars or residents.

Run `python build.py` in the extracted folder with Python 3.10 or later. This only reads files. It checks the source table hashes and identities, reconstructs every pair with integer cents and compares pairs.csv, years.csv, start-test.csv and the complete interactive HTML byte for byte. Add `--write` in a working copy to regenerate those files. The first two sections of the HTML print on US Letter paper with backgrounds enabled. The PDF reflects an Edge print. Its bytes can vary with browser versions and dates.

For an independent input check, place the 21 original ZIPs for schedules 10, 53 and 70, years 2019 through 2025, at the root of an outer ZIP. The archive names, download URLs and hashes are in sources.csv. The table also lists Schedule 40, used in a separate study. Install openpyxl and run `python check_sources.py "Ontario source files.zip"`. The script streams the archived workbooks and compares every amount used from returns.csv, including missing adjustments treated as zero. It stops on a changed vintage. Source returns may be revised after retrieval.

The four city reports are linked by page. For optional checks, download the four PDFs at the URLs in cities.csv to one directory using the listed filenames. Install PyMuPDF and run `python check_sources.py --cities DIRECTORY`. This checks their exact hashes and whether cited figures occur on the stated PDF pages. It cannot verify the choice of line, accounting interpretation or causal explanation.

## Reconciliation in pairs.csv

- endpoints equals current Schedule 70 line 9945 less last year’s line 9945. Each 9945 also equals financial assets (9930) less liabilities (9940).
- annual_1410 is the current Schedule 53 movement. Opposite signs require a strictly negative product. Neither measure is zero in this sample. Both magnitudes must strictly exceed 1% of the later year’s Schedule 10 revenue (9910) for the additional screen.
- difference equals endpoints less annual_1410. It is the exact sum of the next five items in the bridge, entered with their published signs. (i) Schedule 53 opening 1420 less the preceding 53 close 9910. (ii) Prior adjustment 1422. (iii) Separately reported comprehensive income 1421. (iv) Last year’s Schedule 53 close less its Schedule 70 close. (v) This year’s Schedule 70 close less its Schedule 53 close. When an optional adjustment is absent it contributes zero. Before 2022 use the reported opening in place of 1423. The difference between an opening and a prior close need not reflect an error.
- 2023 alone contributes 47 of the 75 sign reversals. There are 63 reversals with an absolute 1422 adjustment above $1 over all years. Requiring all seven reports gives 368 municipalities, 2,208 pairs and 66 reversals. The two examples were selected for size and for the different locations of the adjustment.

## Checking the two cities

Hamilton’s 2023 note 2 explicitly restates 2022 under PS 3280. In thousands, 299,455 less 257,833 equals 41,622. Add 51,706 to get 93,328. Schedule 53 shows an increase of 51,703,637 dollars. The remaining difference from the published city movement is larger than can be explained by rounding that single line to the nearest thousand. No cause is imputed.

Kitchener’s 2022 financial position and 2023 comparative column differ. The restated receivables are $193,562 lower, payables $464,413 lower and deferred revenue (other) $1,016,851 higher. In net financial assets these changes total −$746,000. Prepaid expenses, a non-financial asset, rose by that amount. Note 22 mentions reclassification without attributing each dollar. Note 2 identifies the new $102,915,713 liability. Together these changes lower the opening by $103,661,713. The $155,664 adoption gain in note 2 appears separately from the annual movement in the audited change statement. The FIR includes it in Schedule 53 line 1070. These are reconciliations of published numbers, not reconstructed journal entries.

[Schedule 53 instructions](https://efis.fma.csc.gov.on.ca/fir/wp-content/uploads/fir-files/municipal-reporting/fir-instructions/2023/FIR2023%20S53.pdf#page=2) · [Ontario archive](https://efis.fma.csc.gov.on.ca/fir/index.php/en/open-data/fir-by-schedule-and-year/)

Contains information licensed under the [Open Government Licence – Ontario](https://www.ontario.ca/page/open-government-licence-ontario). The Province does not endorse this analysis.
