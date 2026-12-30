# Three-way matching and the December close

[Try the case](https://jaysonhoran.github.io/close/) · [Requirements](Requirements.pdf) · [Excel workbook](Close.xlsx) · [SQLite query](Match.sql) · [Expected results](Tests.csv)

The contractor bills $7,200. The company holds the invoice and accrues $3,600. Checking just the amount on the purchase order would produce the wrong answer.

## One order, two decisions

Purchase order 731 covers 100 maintenance visits at $120 each. All records are fictional, in Canadian dollars. A signed receipt means the service was performed and accepted on that date. The company records expense on invoice posting and accrues any remaining accepted visits at period end. It has no automatic posting on receipt. The case excludes tax, advance payments and credits.

| Date | Document | Effect in the original case |
| --- | --- | --- |
| Dec 12 | Receipt for 40 visits | Facilities signs off. |
| Dec 15 | Invoice V-411 for 40 visits | Debit maintenance expense and credit payables $4,800. |
| Dec 29 | Receipt for 30 more visits | The order has 60 visits left to bill, of which 30 are complete. |
| Dec 31 | Invoice V-812 for 60 visits | Hold the whole invoice. Only 30 additional visits have signed receipts. |
| Dec 31 | Closing entry | Debit maintenance expense and credit accrued liabilities $3,600. |
| Jan 1 | Reversal | Debit accrued liabilities and credit maintenance expense $3,600. |
| Jan 3 | Receipt for the final 30 visits | V-812 can now match. Posting it would leave $3,600 in January expense. |

The simulated close ends after the January 1 reversal. January 3 shows eligibility only. A match does not approve a payment. In the original example, posting the bill before the final receipt would put $3,600 of January work in December.

## Acceptance tests

1. On the [case page](https://jaysonhoran.github.io/close/#tests), run the twelve tests. Select any test name to examine the inputs and journal. Download the CSV to see both sides of each entry.
2. In Excel, enter the five fields from [Tests.csv](Tests.csv) in C13 through C17 on **Close**. Start with **Additional_visits**, which excludes the original 40. The web slider uses the total accepted, including those 40. Compare F7, F10, F11 and F28 with the expected December status, accrual, expense and January status. C28 should equal zero.
3. Run [Match.sql](Match.sql) as a single statement in SQLite 3.35 or later. It uses integer cents. Each T number is a separate test of the same order. Aggregate receipts and invoices before joining them so two invoice lines cannot multiply the receipts.
4. Run the checks below in this folder with Python 3.11 or later. The standard library is sufficient.

```sh
python -B verify.py
python -B verify.py --all
```

The first command compares the SQL results, CSV and web test cases with an independent calculation. It checks the saved workbook values and repeats the SQL with a split invoice, receipts on either side of the cutoff and a duplicate on another order. The second command tries all 73,200 valid input combinations in SQLite. The scripts do not launch Excel or a browser.

## Which tests catch a change in policy?

[Run the tests](https://jaysonhoran.github.io/close/#tests) and export expected and actual results. Each simulation changes one rule in the browser test runner. The interactive invoice, workbook and SQL retain the original policy. The simulated payable uses the billed price, and the accrual covers any remaining accepted visits at the contract rate. The expense benchmark stays fixed at accepted visits times $120.

| Simulated change | Tests that should fail |
| --- | --- |
| Release the accrual on match | T02 |
| Ignore the receipt cutoff | T01, T04, T10 |
| Ignore duplicate invoice numbers | T08 |
| Allow a one-cent difference | T06, T07 |

T12 deliberately violates three rules. Turning off any one of them still leaves a hold. This is why the suite includes isolated failures as well as combined cases.

## What would stop a posting?

- **Facilities** verifies signed receipts through December 31. Previously posted units consume both receipt and order quantities.
- **Purchasing** checks that cumulative billed visits stay within the order and the unit price agrees to the cent. The zero tolerance is a policy of this example.
- **Accounts payable** compares the supplier and invoice number across posted bills, trimming surrounding spaces and ignoring letter case. The query includes the same reference from a different supplier and a future posting to test the boundaries. A bill with more than one problem retains all the hold reasons.
- **The controller** checks that expense equals accepted visits times the contract rate. The corrected invoice in T02 leaves $3,600 accrued. Posting it in T03 moves the liability to payables with no change in expense.

This example covers one candidate invoice and one order line at a time. A shared system would also have to prevent two people from consuming the same receipt concurrently and prevent a second posting of the same closing entry.

[Microsoft’s three-way matching example](https://learn.microsoft.com/en-us/dynamics365/finance/accounts-payable/three-way-matching-policies) and [Oracle’s description of period-end expense accruals](https://docs.oracle.com/en/cloud/saas/financials/fappp/variance-accounts.html) give background on the two processes. The workbook and query use the fictional rules above.
