# Why Oracle fell from first to 100th

Jayson M.S. Horan · December 2026

[Read the one-page study](Buybacks.pdf) or [open the interactive tables](index.html). The HTML works on its own, offline. Only the links to original reports need a connection. The issuer histories, comparisons and CSV exports run locally.

## Did the shortfall persist?

I found 64 companies with six consecutive years of comparable figures and positive buybacks. Of the 35 that fell short at least once, four spent more on assets and buybacks than operations brought in over the full six years. Oracle, eBay, AutoZone and O’Reilly Automotive are also the only four with six-year shortfalls among the 52 that used the primary accounting fields throughout.

[Compare Oracle and Meta](https://jaysonhoran.github.io/buybacks/?company=ORCL&compare=META#company) or [inspect all 64 companies](https://jaysonhoran.github.io/buybacks/#six). The annual rankings count each shortfall separately. Here I subtract each company’s total shortfalls from its total surpluses. The two calculations answer different questions.

| USD millions | Oracle · FY 2021 to 2026 | Meta · FY 2020 to 2025 |
| --- | ---: | ---: |
| Surpluses | 17,775 | 85,241 |
| Shortfalls | 43,177 | 14,333 |
| Six-year net | −25,402 | +70,908 |

Fiscal dates differ. The sums use nominal dollars and omit financing, dividends and acquisitions. A positive total over six years cannot establish that cash was available when a particular payment came due.

From this directory, run `python -B periods.py` to compare the [SQLite query](periods.sql), an independent Python calculation and the [six-year totals](periods.csv). To check a browser download, run `python -B periods.py six-years-64.csv` with all 64 companies selected. Amounts in both CSV files are whole US dollars. The dates mark the first and last days covered. The column `primary_only` identifies companies using the primary fields throughout. A 1 in `concept_changed` flags a change in the operating cash or asset purchase field within the six years.

## Two rankings

Oracle’s cash flow statement shows $95 million in payments for common stock repurchases. The stock repurchase note reports $93 million of shares repurchased under the programme. This ranking uses cash paid. The separate $111 million withheld for employee taxes is excluded.

For each of the 115 shortfalls, compare the final shortfall with the increase after subtracting common share repurchases. Count how many amounts are strictly larger, then add one. Ties share a rank. Compare whole USD before rounding. Oracle FY2026 ranks first by total shortfall and 100th by the increase. Its FY2022 report is a separate observation. See ranks.csv and run python rank.py for an independent rebuild using cash, purchases and buybacks.

## What the ranking hides

Oracle’s 2026 asset purchases exceeded operating cash by $23.686 billion. Buybacks added $95 million. In contrast, Meta’s 2022 asset purchases left $19.044 billion in operating cash and the $27.956 billion buyback more than exhausted that amount. When comparing shortfalls, the question is how far each company had already gone through operating cash.

The 537 eligible filings include 115 shortfalls. In 20 of those filings the asset purchases alone exceeded operating cash. These initial gaps account for $72.073 billion of $243.183 billion in combined shortfalls, or 29.6%. We sum positive shortfall amounts in nominal US dollars across distinct fiscal periods. A larger transaction carries more weight in the dollar comparison. A report counts once in the frequency comparison.

In the interactive tables, switch **Order** from largest final shortfall to largest increase in shortfall. Switch **Cash after purchases** to positive only to remove filings that were already below zero. Select a ticker to inspect the issuer's whole series.

## How stable is the result?

| Filter | Shortfalls | Rate | Share of gap already present after asset purchases |
|---|---:|---:|---:|
| Full sample | 115 / 537 | 21.4% | 29.6% |
| Primary concepts only | 93 / 431 | 21.6% | 22.1% |
| Cash positive after purchases | 95 / 517 | 18.4% | 0.0% by construction |
| Six eligible reports per issuer | 68 / 384 | 17.7% | 20.9% |
| Excluding T-Mobile’s 2020 report | 114 / 536 | 21.3% | 31.5% |
| Latest report per issuer | 17 / 93 | 18.3% | 68.3% |

The last column is particularly sensitive to large transactions. Oracle’s 2026 initial gap alone accounts for $23.686 billion of the $24.517 billion in initial gaps in the latest-report comparison. A shortfall can coexist with a substantial cash reserve. The order of subtraction defines the calculation, independent of transaction sequence, source of funds or investment merit. The test excludes dividends, financing flows, proceeds on asset sales, acquisitions and noncash investment.

## Annual data and selection

The panel is a deliberately selected group of 116 issuers assigned to 11 broad groups. Each contributes up to six original 10-Ks. Eligible fiscal ends range from November 2020 to November 2026 across the panel. Annual reports can cover overlapping market conditions and a company can recur. These descriptive results do not estimate a market-wide frequency.

- Start with the issuer's [SEC Company Facts](https://www.sec.gov/search-filings/edgar-application-programming-interfaces) response. Retain US GAAP dollar facts marked FY in original 10-Ks filed through 19 December 2026. Require a period of 351 to 376 days and a filing 1 to 123 days after its end. Keep up to six most recent periods. Exclude amendments and comparative years in later filings.
- Match on accession, period and filing date. For operating cash use `NetCashProvidedByUsedInOperatingActivities`, falling back to the continuing operations concept. For purchases prefer `PaymentsToAcquirePropertyPlantAndEquipment` and then `PaymentsToAcquireProductiveAssets`. These alternatives differ in scope. The primary-only test removes the fallbacks.
- Measure buybacks with `PaymentsForRepurchaseOfCommonStock`. A missing match can occur even when the issuer disclosed a figure under a different concept. Of 688 filings, 111 lack a required input. Of the remainder, 40 show zero payments. There are 537 eligible observations for 107 companies.
- Report dates, original SEC links, exact operating and purchase tags and SHA-256 hashes of the full responses accompany the amounts in **annual.csv**. Dollar values are whole USD. Supplemental sales, profit and share compensation do not enter the main calculation. The web edition excludes share counts from the annual table. For example, Boeing’s share tag repeats the issued count in all six years. The source excerpts retain original tags. See **replay.py** for the concept priority lists.

| Annual column | Calculation |
|---|---|
| `remainder` | Operating cash less gross asset purchases |
| `after` | Remainder less common stock repurchases |
| `gap_before` | Larger of zero and minus the remainder |
| `gap_after` | Larger of zero and minus the balance after both payments |
| `gap_added` | Final gap less initial gap |
| `latest` | 1 for the last available filing per issuer, regardless of eligibility |

The three gap columns are blank for ineligible filings. A zero final balance counts as covered. The regular and six-report filters count each eligible filing once. For the latest comparison, first choose the latest report and then test eligibility.

## Reproduce the study

Run `python audit.py` from the extracted folder with Python 3.10 or newer. No third-party packages or downloads are needed. This checks the data hashes and embedded HTML rows, calls **replay.py**, and recomputes all amounts and filters in SQLite.

**observations.json.gz** contains a compact excerpt from each of the 116 historical responses, with candidate annual periods and selected source facts for each retained filing. The offline replay independently selects concepts from those excerpts. The excerpts omit unrelated data. To audit the original extraction with an exact copy of the full responses, run `python replay.py path/to/companyfacts.zip` with one lowercase ticker JSON per issuer, for example `aapl.json`. The full responses were checked during preparation and are omitted from this small package. A fresh SEC response can differ from the frozen version. The source pattern is `https://data.sec.gov/api/xbrl/companyfacts/CIK0000320193.json` with the ten-digit padded CIK. See [SEC access guidance](https://www.sec.gov/about/developer-resources) before requesting data.

For a manual check, compare the cash flow statements of [Oracle](https://www.sec.gov/Archives/edgar/data/1341439/000119312526277521/orcl-20260531.htm) and [Meta](https://www.sec.gov/Archives/edgar/data/1326801/000132680123000013/meta-20221231.htm), then inspect the paired issuance and repurchase in [T-Mobile's 2020 filing](https://www.sec.gov/Archives/edgar/data/1283699/000128369921000039/tmus-20201231.htm).



## A third definition of purchases

As a sensitivity test I filled blanks only, using PaymentsToAcquireOtherProductiveAssets from the same accession and period. This adds six Verizon and four Workday observations. Only two have the matching positive repurchase field. Both are Workday and neither has a shortfall. The count becomes 115 of 539 (21.34%), compared with 115 of 537 (21.42%) under the original rule. Different tags can cover different spending. The published tables keep the original definition.

See other-purchases.csv for the ten amounts and links. Run python coverage.py for both counts. With the original companyfacts.zip as an optional argument the script checks the additional observations against the preserved responses. The ZIP of raw SEC responses is not included.
