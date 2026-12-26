# What buybacks changed

Open **index.html** offline. The two sets of company accounts, the two measurement checks and all 24 pairs of different share counts are available there. Follow the SEC links to inspect the original reports.

Run `python verify.py` in this folder with Python 3.10 or later. It uses the standard library. It recomputes the overlap, checks the share balances, reconciles the cash column to the extracted values, and matches the data in the page. This cannot verify what a company meant by a tag. The equity statements linked in the page supply the separate issuance, repurchase, acquisition and withholding lines used in bridges.json. Those lines were transcribed at the printed precision. The counters on the page are mechanical subtractions, with other entries held fixed.

## From a filing to a row

**filings.json** contains 688 records from a selected 116-issuer archive of SEC Company Facts responses. The evidence covers the December 2026 snapshot. Each row gives issuer, CIK, accession, dates, SEC filing link, SHA-256 of the original response and selected facts. For the facts use the [SEC APIs](https://www.sec.gov/search-filings/edgar-application-programming-interfaces) and the company's ten-digit, zero-padded CIK. A new response can include later filings. An updated file will usually have a different hash.

Within the us-gaap taxonomy, match original 10-K, fiscal period FY, accession and filing date. For instant observations match the fiscal end or, for prev_ fields, the calendar day immediately before the start. For duration observations match both start and end. Keep a value only when the matching values for the unit agree. Null includes missing or ambiguous. Never fill with zero.

| Key | Company Facts concept | Unit |
| --- | --- | --- |
| out | CommonStockSharesOutstanding | shares |
| issued | CommonStockSharesIssued | shares |
| ts | TreasuryStockShares | shares |
| tcs | TreasuryStockCommonShares | shares |
| trust | CommonStockSharesHeldInEmployeeTrustShares | shares |
| paid | PaymentsForRepurchaseOfCommonStock | USD |
| avg | WeightedAverageNumberOfSharesOutstandingBasic | shares as tagged |
| bought | StockRepurchasedDuringPeriodShares | shares |

These are extracted tags, including suspect values. The page uses out and prev_out only for the repeat comparison and identifies Salesforce's correction separately. It does not use average shares for period-end counts. The Boeing schedule supplies the gross and treasury amounts. Lam's balance sheet reports an outstanding figure directly. For Broadcom, the FY2026 equity statement supplies all three years on one share basis. The acquisition line refers only to shares identified separately for VMware. Tax withholding has its own line. For Salesforce, zero in those two bridge columns means no separate movement used in the reconciliation. Other activity can be inside the issuer's lines.

Pair the exact fiscal end with the next report's opening comparison for the same symbol, requiring positive values on both sides. Compare raw units before any split adjustment or rounding. A repeated tag can give the same wrong answer twice. The 24 differences include changes of presentation. They are a list for review and cannot measure the prevalence of reporting errors.

These cases were chosen after inspecting the data. They establish no population frequency, buyback valuation, effect on earnings per share, or prediction of returns. No share count in the earlier cash study is required to compute its cash shortfalls. AI tools assisted with extraction, analysis, software and verification.
