# CN freight revenue, 2021–2025

[Explore the comparisons](https://jaysonhoran.github.io/freight/) · [Read the brief](CN.pdf) · [View the DAX query](Freight.dax.txt) · [Check the output](bridge.csv)

Canadian National Railway handled 46,000 fewer carloads in 2024. Freight revenue rose $159 million. I used each commodity’s ton-miles per carload to separate the effect of carrying more weight or travelling farther from the effect of changing revenue per ton-mile.

## Run the analysis

- **DAX.** In Power BI Desktop, open [DAX query view](https://learn.microsoft.com/en-us/power-bi/transform-model/dax-query-view) in a file with a model and paste the full [query](Freight.dax.txt). It defines the 35 source rows locally and does not read or change the model’s tables. I ran this query against Excel’s Data Model. The [saved result](bridge.csv) has seven groups and one total for each of four annual comparisons. Filter to the detail rows or to “All freight” before summing.
- **Python.** Run `python -B verify.py` from this directory with Python 3.10 or newer. It uses exact fractions to recompute each contribution and checks the saved DAX results, inputs, annual totals and figures embedded on the page. It also tries all 24 orders of the four steps for each year.
- **Source check.** With PyMuPDF installed, `python -B check_source.py` downloads the [2026 Investor Fact Book](https://cnr-p-001.sitecorecontenthub.cloud/api/public/content/058dc2733a884037a225b2ed7cc6614d?v=4277c3fa#page=11) and checks 130 input figures against printed page 9. To work offline, append the path to the original PDF. The check requires the same edition.

## Calculation

Each row in [freight.csv](freight.csv) represents one commodity in one year. Revenue is in millions of Canadian dollars, carloads in thousands and revenue ton-miles in millions. The [network figures](totals.csv) provide independent control totals. The network carload count repeats in the DAX input for each group and must be used once per year.

Let R, C and M be group revenue, carloads and revenue ton-miles. N is the network carload count. Subscripts 0 and 1 indicate consecutive years. Each line below is a new revenue level. Subtract the previous level to get that step’s effect.

| Level | Calculation | What changes |
| --- | --- | --- |
| Opening | R₀ | Prior year’s freight revenue |
| Carloads | R₀ × N₁ / N₀ | Network volume at the old mix |
| Commodity mix | R₀ × C₁ / C₀ | Each group’s share of the new volume |
| Ton-miles per carload | R₀ × M₁ / M₀ | Traffic per load at the prior revenue per ton-mile |
| Revenue per ton-mile | R₁ | This year’s realized revenue per ton-mile |

I sum the seven contributions at each step. Applying the calculation to the network averages alone would combine the commodity mix with other changes. The source figures are rounded. The six decimal places in the exported contributions let you compare calculations to the nearest dollar.

## Planning test

In the [scenario](https://jaysonhoran.github.io/freight/#plan) I keep 2024 carloads, commodity shares and revenue per ton-mile fixed. For each group I move its traffic per carload partway back to the 2023 value. A full reversal removes $337.1 million at 2024 revenue per ton-mile. The historical bridge values the same traffic change at 2023 revenue per ton-mile, giving $351.4 million.

The split is sensitive to the order of the steps. The total always reconciles. Neither the weight of a shipment nor the distance it travelled can be isolated from ton-miles alone. Revenue per ton-mile also reflects surcharges, services and mix within each group. CN discusses intermodal traffic on printed pages 26–27 of its [2024 annual report](https://cnr-p-001.sitecorecontenthub.cloud/api/public/content/c5f012382fc34fc58efbcfb0daf37560?v=7e4e99eb#page=56).

CN’s [2025 results](https://www.cn.ca/en/newsroom/news/2026/01/cn-announces-solid-fourth-quarter-and-year-end-results) identify the operating figures as unaudited estimates. The reports are also available from [CN’s investor archive](https://www.cn.ca/en/investors/reports-and-archives).

Independent analysis by Jayson M.S. Horan.
