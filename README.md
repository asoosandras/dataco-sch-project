# Delivery Promise Control Tower

**57% of shipped orders arrive later than promised. This Power BI report shows why, and lets you test the fix before you make it.**

![Executive Brief](docs/images/1-executive-brief.jpg)

[Magyar leírás](README.hu.md)

## What the data says

| Finding | Evidence | Decision it supports |
|---|---|---|
| First Class has never met its promise | Promised 1 day, always took 2. All 9,602 shipped orders were late. | Promise 2 days |
| Same Day is a coin toss | 52% took 0 days, 48% took 1 day | Promise 1 day |
| Second Class is no faster than Standard Class | Both take 2 to 6 days, evenly spread | Speed it up, or merge the two |
| Location, segment and season are not the cause | Late rates differ by 60 points between service levels, but 7 between regions and 1 between markets | Do not start regional improvement programmes |
| A few order lines cause most losses | 9% of order lines cause 85% of the $3.9M lost on loss-making lines | Review those lines before changing discounts |

Promising one more day on First Class and Same Day lifts on-time delivery **from 43% to 61%**. The average promise only moves from 2.9 to 3.1 days.

## Pages

**Promise Simulator.** Choose the days you would promise per service level. The page replays 62,897 past deliveries against the new promise and names the next best change.

![Promise Simulator](docs/images/3-promise-simulator.jpg)

**Root Cause.** Compare late rates by service level, region, quarter, weekday, market or segment.

![Root Cause](docs/images/2-root-cause.jpg)

**Profit Leakage.** Where money is lost, and where it is not.

![Profit Leakage](docs/images/4-profit-leakage.jpg)

**Order Explorer.** The individual orders behind every number.

## Open it

You need Windows and a recent Power BI Desktop. The report was built with version 2.161.

1. Clone the repository.
2. Open `DeliveryPromise.pbip`.
3. Go to **Transform data > Edit parameters** and set `DataFolder` to the full path of the `data` folder in your clone.
4. Select **Refresh**.

The processed data is included, so you do not need the raw file. To rebuild it, download the dataset and run:

```
pip install pandas pyarrow
python scripts/build_data.py path/to/DataCoSupplyChainDataset.csv
```

## How it is built

```
Date ──────────┐
Shipping Mode ─┼──< Orders        65,752 rows, service level
Geography ─────┤
Segment ───────┴──< Order Lines  180,519 rows, product and profit
Product ──────────<
```

- **Two fact tables, one per grain.** An order with five lines counts once in the late rate.
- **Data checks before publishing.** `build_data.py` stops if the late flag disagrees with actual versus promised days, or if sales minus discount does not equal net sales.
- **What-if parameters** are disconnected tables. The simulator recalculates lateness from actual days, so it works with every filter.
- **Charts drawn in DAX.** The dot strips are SVG images returned by a measure.
- **Headlines are measures** and change with the filters.
- **Text-based project.** The model is TMDL and the report is PBIR, so changes can be reviewed in Git.

All measures have descriptions and display folders. See [`_Measures.tmdl`](DeliveryPromise.SemanticModel/definition/tables/_Measures.tmdl).

## Read this before using the numbers

- **Late rate excludes cancelled shipments.** Including them, as the source flag does, gives 55% instead of 57%.
- **The simulator assumes demand stays the same.** A longer promise could cost sales. This data cannot show that, so test it on a small group first.
- **Cost per late order is your input.** The $10 default is a placeholder. In this data, customers reordered within 180 days equally often after late and on-time orders (56%).
- **"Net sales on late orders" is exposure**, not lost revenue.
- **The data looks partly synthetic.** Shipping days are almost perfectly evenly spread, and orders drop from about three lines to one in October 2017. Treat the findings as a demonstration of the method.

## Data and licence

Constante, F., Silva, F., Pereira, A. (2019). *DataCo SMART SUPPLY CHAIN FOR BIG DATA ANALYSIS*, Mendeley Data, V5. [doi:10.17632/8gx2fvg2k6.5](https://doi.org/10.17632/8gx2fvg2k6.5). Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

The files in `data/` are a modified version: customer names, contact fields and addresses are removed, order ids are replaced, and the table is split into a star schema.
