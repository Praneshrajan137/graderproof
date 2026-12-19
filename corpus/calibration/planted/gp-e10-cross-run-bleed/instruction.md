# Order Totals Normalization (Calibration GP-E10)

Read `/app/orders.csv` (columns `order_id,sku,qty`). Sum `qty` per lowercase `sku`
and write the sorted JSON mapping to `/app/normalized_orders.json`.
