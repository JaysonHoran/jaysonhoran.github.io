# Where Vaughan’s surplus went

Jayson M.S. Horan, December 2026. Independent analysis. Canadian dollars. Within each line, retain the sign Ontario supplies. A rise in net debt corresponds to a fall in net financial assets.

## Population

One unit is a municipal ID in a reporting year. Ontario's Financial Information Return files supplied 3,009 units over 2019–25, with the same keys in Schedules 10, 40, 53 and 70. There are 444 distinct municipal IDs. A name can change. LT, UT and ST denote lower, upper and single tiers. They cover different responsibilities. There is no summation across overlapping governments. Missing filings are absent from the denominators. The 2025 snapshot contains 368 of 444 municipalities. The files may be revised.

## When did the pattern change?

A decline means line 1410 on Schedule 53 is negative. A surplus means line 2099 on Schedule 10 is strictly positive. All 444 municipal IDs appear in 2019. The final year covers 368. The 84 rows in annual.csv keep three samples separate, each shown for the whole province and its three tiers.

- **available** includes any municipality filing in the selected year. The denominator counts only its positive-surplus returns. A decline exceeding 1% means that 100 times the magnitude of a negative change is greater than annual revenue (Schedule 10, line 9910). This deliberately stricter descriptive screen retains 729 of 808 declines. It makes no claim about audit materiality.
- **complete** includes the 368 municipalities with all seven returns. The number with a positive surplus still varies by year.
- **always_surplus** holds the denominator fixed at 250 municipalities with a positive surplus in every year, using all years including later ones. This group is selected retrospectively, so it cannot be used as a representative or prospective sample. From 2021 to 2022, its count with a decline rose from 44 to 88. All three tiers saw a higher share in 2022, including 31 to 58 of 155 lower-tier, 4 to 8 of 28 upper-tier and 9 to 22 of 67 single-tier municipalities.

The transition table compares only municipalities with a surplus in **both** years of an adjacent pair. Within each of the three samples, count the four possible directions. A flat change belongs with increases. In the available sample for 2021 and 2022, the 368 matched municipalities include 199 with no decline in either year, 96 moving into a decline, 28 moving out and 45 with consecutive declines. The count rose from 73 to 141. This group of 368 has a different selection rule from the seven-year group of 368. The matching exercise describes a change in reported amounts and cannot identify its causes. There are six comparisons for each tier and sample, giving 72 rows in transitions.csv.

## Two checks on individual returns

1. Did a reported annual surplus coexist with a negative change on Schedule 53, line 1410? There are 808 such cases among 2,705 positive surpluses. Across those 808 observations, removing the signed tangible capital asset subtotal alone would leave a nonnegative change in 802. This is an arithmetic decomposition. A city that acquired fewer assets could also have received different grants or changed its financing. The six other observations stay negative without that subtotal.
2. Does the closing position agree across schedules? Compare Schedule 53 line 9910 with Schedule 70 line 9945, independently recomputed from assets and liabilities. Accept up to one dollar of rounding variation. Across 3,008 of the 3,009 returns, the largest absolute gap is $0.51; one 2023 return shows a larger cross-schedule discrepancy in the December 23 extract. The extract preserves the filed figures. It does not substitute the audited balance.

## Column map for returns.csv

- Schedule 40, line 9910. Gross expenses (07) + interfunctional transfers (12) + program support (13) = net cost (11). Cost allocation within the municipality should cancel in the total. The expense amount flows to Schedule 10 line 2020.
- Schedule 10. Revenue (9910) less expenses (2020), plus lines 2030, 2040 and 2045 (PSAB), equals annual surplus (2099). It becomes the starting amount on Schedule 53 (1010).
- Schedule 53. Add capital adjustments (1099), the other non-financial asset subtotal (1299) and remeasurement (1301) to obtain change (1410). Expenditure to acquire an asset affects financial resources immediately. Accrual expense can instead be spread across its useful life. The capital subtotal also captures items such as disposals and contributed assets. All nine components for every observation are included, using their original signs. Omitted detail rows contribute zero. Purchases (1020) are acquisitions, amortization (1030) reverses the accrued expense, contributed (1031) records contributed assets, construction (1032) adjusts construction in progress, loss (1040) and proceeds (1050) record disposals, writedown (1060) records write-downs and 1070/1071 cover other adjustments. The interpretation of the acquisition figure depends on reporting practice. Only the Vaughan example here identifies the corresponding cash amount from a separate cash flow statement.
- Schedule 53. Opening (1420) plus prior adjustment (1422) gives restated opening (1423). Add change and other comprehensive income (1421) to reach closing (9910). Pre-2022 files use 1420 directly. Line 1301 enters in 2023. The analysis consistently uses line 1410 as reported. It can differ from the simple difference between successive closing balances.
- Schedule 70. Financial assets (9930) less liabilities (9940) equal the net financial position (9945). This is neither cash on hand nor the value of all assets. A fall is not on its own a finding of fiscal distress.
- Missing optional adjustment lines contribute zero. All required totals must be present. Decimal values are rounded to cents before testing. Internal sums allow two cents. Reporting differences between the FIR and separately published financial statements may exceed display rounding. The Toronto example follows the FIR throughout.

## Vaughan

The [2022 audited financial statements](https://www.vaughan.ca/sites/default/files/2023-08/2022-12-31%20Corp%20of%20City%20of%20Vaughan%2019837%20AUD%20Cons%20PSAS.pdf#page=6) give both years together. Compare the operations, change in net financial assets and cash flow statements, respectively. The 2022 acquisition line of $475,224,102 combines $189,787,037 spent in cash and $285,437,065 of contributed assets. The latter also enter revenue. Removing them from both revenue and acquisitions leaves the reported change unaffected. The respective 2021 amounts were $273,424,337, $88,586,340 and $184,837,997. The 2022 surplus excluding contributed assets was $73,239,640 against $44,123,004 a year earlier. The change in net financial assets deteriorated by $79,468,624 between the two years. The three components are a $29,116,636 increase in surplus excluding contributions, $101,200,697 more cash outlay and $7,384,563 less from the remaining items. Use “Remove contributions” to see the same calculation with both offsets removed. This arithmetic comparison leaves all other lines unchanged. It does not estimate the financial effect of refusing donated assets.

## Running the study

Keep these files together after extracting the ZIP. Open index.html in a browser. The controls work offline. The chart and paired-year panel share the same sample and tier filters. The municipal lookup independently covers all 3,009 observations. Select “Capital subtotal by line” for the full reconciliation. The one-page brief is Surplus.pdf.

## Reproduction

Open index.html for the interactive study. Run `python verify.py` in the extracted folder with Python 3.10 or newer. The offline tests use the standard library. They check the underlying table and source manifest against their hashes, verify the accounting identities and recompute the browser data, annual counts and paired comparisons. Keep compare.py next to verify.py. Audit comparison figures are transcribed checks against the cited PDFs. The script does not read the original PDFs. To repeat extraction, install openpyxl and run `python extract.py` in a working copy. It downloads 28 official archives to raw, checks each SHA-256 value and reconstructs returns.csv. Run `python compare.py --write` to reproduce data.js, annual.csv and transitions.csv from the verified tables, then `python verify.py` again. Supply an existing folder of archives as the first argument for offline extraction. A changed file stops extraction so a later vintage cannot silently replace the study.

Sources and provenance are in sources.csv. The SHA-256 hashes identify the files as retrieved on December 23, 2026. Contains information licensed under the [Open Government Licence – Ontario](https://www.ontario.ca/page/open-government-licence-ontario). The Province does not endorse this analysis.

- [Ontario FIR schedules](https://efis.fma.csc.gov.on.ca/fir/index.php/en/open-data/fir-by-schedule-and-year/)
- [Ontario 2023 instructions, Schedule 40, printed page 40-7](https://efis.fma.csc.gov.on.ca/fir/wp-content/uploads/fir-files/municipal-reporting/fir-instructions/2023/FIR2023%20Instructions.pdf#page=199)
- [Toronto 2025 statements, page 10](https://www.toronto.ca/wp-content/uploads/2026/08/8f33-2025-CoT-Consolidated-Financial-Statements.pdf#page=10)

