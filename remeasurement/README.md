# When the column moved

Jayson M.S. Horan · [Read the study](https://jaysonhoran.github.io/remeasurement/) · [Opening balances](../balances/Readme.md)

From the repository root, run `python -B remeasurement/verify.py` with Python 3.11 or later. No installation or network access is needed. Keep this folder beside `balances`. Both studies use its December 23, 2026 extract and [source manifest](../balances/sources.csv). The final year contains 368 returns.

For each of 3,009 municipality-years the script verifies two Schedule 53 identities in Canadian cents.

- Annual change (1410) equals 1010 + 1099 + 1299 + 1301.
- Closing balance (9910) equals restated opening (1423) + annual change (1410) + separate movement (1421).

A missing movement contributes zero. Before 2022 an absent 1423 takes the value on line 1420. Through 2022 line 1301 is absent. From 2023 the remeasurement is already included in 1410.

[Later entries](later.csv) shows every nonzero 1301. Adding it again or omitting it are hypothetical spreadsheet tests. A reversal requires strictly opposite signs. A zero is not a reversal. Seven filings change direction when the line is counted twice, five when it is removed. The two mistakes need not affect the same returns.

[Earlier entries](earlier.csv) includes every nonzero 1421. Exclude the single one-dollar entry, group by municipality and sum absolute amounts. The four municipalities at or above $1 million account for 13 of the other 26 entries. Their municipal statement figures are manual transcriptions, converted to dollars where the source is in thousands. A blank match field means the row is outside this selection. The program checks the values, selection and displayed data. Read the linked statements to evaluate the interpretations.

## Compare the workbooks

Put the seven original VIEWFIR files ending in -53.zip from the manifest in one directory. Run `python -B remeasurement/check_originals.py DIRECTORY`. The script checks the archive hashes, ten return fields and 27 worksheet positions. A revised archive will stop this check. Use the frozen extract to reproduce the published calculations.

Contains information licensed under the [Open Government Licence – Ontario](https://www.ontario.ca/page/open-government-licence-ontario). The Province does not endorse this analysis.
