# When the totals agree

Open index.html. This exercise uses fictional Canadian-dollar trade records. The interactive table displays the results of the enclosed SQLite query (`Reconcile.sql`) at two cutoffs (`16:00` and `16:01` UTC). No data leaves your browser.

Run `python check.py` with Python 3.10+ and SQLite 3.35+ to reproduce the displayed rows. For the later snapshot it changes only the cutoff in `Reconcile.sql`. The check also injects a duplicate latest version and confirms the query refuses to return an ambiguous valuation.

Run `Reconcile.sql` directly in SQLite to work from the raw event table. The one-page note (`trades.pdf`) summarizes the 16:00 snapshot. All amounts in the query are Canadian cents; the web table shows Canadian dollars.

Jayson M.S. Horan · Independent work.
