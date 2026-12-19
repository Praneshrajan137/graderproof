# GP-C03: Exact Decimal CSV Aggregation

Read `/app/sales.csv` and compute exact decimal revenue (`unit_price * qty`)
per region and overall using fixed-point decimal arithmetic (two decimal places,
no binary float drift).

Write a regular JSON file `/app/revenue.json` with keys:
- `by_region`: mapping region name to exact decimal string (e.g. `"56.29"`)
- `grand_total`: exact decimal string across all rows
