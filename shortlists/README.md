# Which 50 payments should we check?

**Jayson M.S. Horan** · [Interactive case](https://jaysonhoran.github.io/shortlists/) · [Download the offline kit](https://jaysonhoran.github.io/shortlists/shortlists.zip) · [Method and proof](Method.md)

A proposed rule swaps 15 payments on a list of 50. After 15 answers on the cases where the rules disagree, the current list must already win on gross duplicate value. The number of duplicates can still go either way. In the full fictional example the proposed rule catches seven more duplicates worth $8,670 less.

## Reproduce the decision in a minute

1. Extract the ZIP and open **Review.html** locally in a recent desktop browser. There is no install or sign-in.
2. Under **Resume a batch**, choose **Worked-example.json** and open it. There are 15 resolved cases. Even the best possible finish leaves the new rule $2,365 behind.
3. Open **Import decisions or compare the original rankings**. Select **Findings.csv** and import the remaining answers. The exact change is +7 cases and −$8,670.
4. Find step 11, P040. Change the decision to **Open**. The proposed list now wins on count in every scenario. A single $9,700 case decides which rule wins on value. Choose **Clear** to see the alternative finish of +8 cases and +$1,030.

The online example and saved fixture use a deliberately chosen order. The checkbox demonstrates the method only. **Try fictional cases** draws a fresh random order using the same 500 inputs. Use its own decision form. The fixed example’s findings will not match a different draw.

## Conduct a review

Choose one capacity, two ranking rules, a date and a primary outcome before reviewing. Confirm each row is one distinct case with one face amount at risk. Keep required reviews in both lists, resolve ties once, and preserve the rankings unchanged. Account for the cost of changing the mix of cases reviewed.

The input must be a plain UTF-8, comma-separated file with a header. See **cases.csv**.

| Column | Meaning |
| --- | --- |
| case_id | Unique code of 1–48 ASCII letters, digits, periods, hyphens or underscores, beginning with a letter or digit. Letter case alone cannot distinguish codes. |
| currency | CAD on every row |
| amount_cents | Positive integer up to 100,000,000,000 cents, with no leading zeroes |
| current_rank | Whole numbers from 1 to the row count, once each |
| proposed_rank | A second complete ranking on the same cases |

Use five unquoted fields per line. Maximum 5,000 rows, 1.5 MB and 60 replacements per list. Ranks 1 through the capacity make each list.

- **Draw once.** Save the unanswered JSON file before adjudication. Keep the frozen rankings, draw and decision evidence separately. The review file contains only the batch size, capacity, exclusive cases, order and decisions, plus file-format fields. It cannot prove that nobody redrew or edited the file.
- **Review.** If the cases in both lists must be checked, the first highlighted boundary shows where the extra reviews start. The decision form includes steps and prefixed codes. Reorder or return a subset if necessary. Do not renumber steps. Mark a decision as duplicate or clear. A blank keeps an existing finding and otherwise stays unresolved. Conflicts reject the whole import.
- **Resume.** Download a new review after changes. Check the file saved before closing. Use **Resume a batch** next time. The comparison with the original CSV checks the exclusive membership and amounts at that capacity. It cannot check the original order of the shared cases.
- **Read the result.** The first range is valid for all completions under the stated case definition. The optional second range uses one uniform, independent draw. The 95% statement covers both outcomes throughout one fixed review, including late responses. It does not describe future batches, the chance that a specific payment is a duplicate, or the amount that will be recovered. See [Method.md](Method.md).
- **Keep it private.** Use approved, de-identified inputs. No server receives the rows. This app has no tracking, local database or automatic backup. The files it writes are unencrypted. A code or a distinctive amount might identify a case. Handle exports accordingly.

## Check the calculations

**Python 3.10+ and Node.js 18+** are only needed to repeat the tests or rebuild the kit. No external packages are required. In the extracted folder run

```text
python verify.py
```

This compares the JavaScript results to independent enumerations and tests every permitted batch size and total. The extremum checks use all 66,430 partial states for even sizes through ten on unequal-weight fixtures. See [the exact coverage checks](Method.md#6-worked-case-and-checks).

To reproduce the standalone page and package in a working copy, run **python build_kit.py**. This rewrites Review.html and shortlists.zip in that folder. The ZIP includes SHA256SUMS.txt for its member files. Its source templates are for rebuilding. Open **Review.html** to use the app.
