# When the totals agree

At 16:00 UTC both books show eight live trades worth $60,000. Four differences in value cancel out. Two more trades differ only in counterparty or delivery date. A minute later, the ledger corrects the delivery date on trade 109. Neither total changes.

Open [the trade table](index.html) or read [the one-page case](trades.pdf). All records are fictional. The table shows Canadian dollars and the query uses cents.

## Reproduce the results

Run `python check.py` from this directory with Python 3.10+ and SQLite 3.35+. It runs [Reconcile.sql](Reconcile.sql) at both cutoffs and compares every field with [answers.json](answers.json) and the rows embedded in the page. It also checks that the four dollar differences add to $12,000 in absolute value and zero on a net basis.

You can run the query on its own in SQLite. Change the cutoff from `16:00` to `16:01` for the second snapshot. The query takes the highest version received by that minute in each book. If several messages share that version, it reports the copy count and leaves that side’s terms and value unresolved.

## Testing the exceptions

One unit at $50 and two at $25 both come to $50. In [one test](check.py), the query flags both differences (`Units Price`) even though the amounts agree. Other cases include a one-cent difference, conflicting copies of a trade and a correction that arrives after the cutoff.

The example assumes valid trade IDs, version numbers and timestamps. Quantities and prices in cents must be integers. If either is missing or invalid, or the product exceeds SQLite’s integer range, the live trade’s value is `NULL`. Check for those rows before adding up each book. SQLite’s `SUM` skips them. A cancellation and the missing side of a one-sided trade each contribute zero.

Jayson M.S. Horan · Independent work.
