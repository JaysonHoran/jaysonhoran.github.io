# Toronto’s 2025 capital spending variances

[Try the report](https://jaysonhoran.github.io/variance/) · [Power Query](../toronto/PowerQuery.txt) · [DAX](Review.dax.txt) · [Results](results.csv)

After setting aside Transportation Services, I’d ask about Toronto Public Library before Corporate Real Estate Management. That one substitution is the difference between the two five-program lists.

| Program | September budget | Actual less forecast |
| --- | ---: | ---: |
| Toronto Public Library | $62,450,171 | +$26,016,599 |
| Corporate Real Estate Management | $260,221,637 | +$13,058,087 |

The library’s budget rose by $27,634,326. Its unspent balance rose by $1,617,727 relative to the September estimate. I’d check the approval dates and the timing of work before drawing a conclusion about the forecast.

## Set a coverage target

[Choose a target](https://jaysonhoran.github.io/variance/#target) to find the first point at which each ranked list covers the requested share of the total absolute difference. Outside Transportation Services, 80% of $325,571,543 comes to $260,457,234.40. I use whole dollars, so the first qualifying total must reach $260,457,235. That takes 10 programs by absolute variance, 14 by September budget or 18 by absolute change in unspent funds.

The [Excel workbook](../toronto/Toronto.xlsx) compares the first two rankings for these 37 programs. Change Review!C5 to see how the lists differ.

## Reproduce the comparison

1. Paste [the M query](../toronto/PowerQuery.txt) into the Advanced Editor of a blank Power Query. Name it `Capital` and load it to the model. The query maps three names and checks keys and totals before joining the two snapshots. Each of the 38 rows represents one program. All amounts are in Canadian dollars.
2. Run [the DAX query](Review.dax.txt) against the model. I tested it in Excel’s Data Model. In Power BI Desktop, use DAX query view. The six measures are defined in the query.
3. Find `Other` with `Reviews` equal to 5 in [the saved results](results.csv). The complete group of 37 has $325,571,543 in absolute differences. The five largest differences cover $194,625,808. The five largest September budgets cover $181,667,296. The extra $12,958,512 measures how much more of the variance gets reviewed.
4. Run `python variance/verify.py` from the repository root with Python 3.10 or later. This checks the browser inputs and all 225 lists against the [extracted figures](../toronto/programs.csv) and [program matches](../toronto/comparison.csv).

Each row is cumulative. Pick one scope and review count. Adding rows double counts programs.

| Output | Meaning |
| --- | --- |
| All / Other | All 38 programs / 37 after excluding Transportation Services |
| Above / Below | Group totals on either side of forecast, both expressed as positive amounts |
| Net / Gross | Above minus Below / Above plus Below |
| By gap / By budget / By unspent | Absolute differences covered by ranking on absolute forecast difference, September budget or absolute change in unspent funds |
| List net | Signed sum of actual spending less forecast for the chosen programs |
| Control | Sum of absolute differences remaining after reconciling each variance to the change in budget less the change in unspent funds |

Source figures come from Appendix 1 of Toronto’s [September report](https://www.toronto.ca/legdocs/mmis/2025/ex/bgrd/backgroundfile-260507.pdf) and [year-end report](https://www.toronto.ca/legdocs/mmis/2026/ex/bgrd/backgroundfile-288992.pdf). The program rows sum to $1 less than the printed forecast and $1 more than the printed actuals. I left the $2 difference unallocated.
