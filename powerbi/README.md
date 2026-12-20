# Power BI and Excel presentation guide

The pipeline writes clean, reusable CSV tables under `outputs/` and `data/processed/`. These are the source tables for a Power BI report or an Excel workbook. Do not build charts from invented or hand-entered KPI values.

## Power BI report pages

1. **Executive overview:** Revenue, orders, average order value, units sold, monthly revenue trend.
2. **Product performance:** Top products by revenue and units; slicers for country and month.
3. **Customer intelligence:** RFM segments, customer recency and frequency, cohort retention matrix.
4. **Geography:** Country revenue, order volume and average order value.
5. **Returns and data quality:** Cancellation invoice count/value and documented cleaning exclusions.

## Import
In Power BI Desktop choose **Get data → Text/CSV** and load:
- `outputs/monthly_kpis.csv`
- `outputs/country_kpis.csv`
- `outputs/product_kpis.csv`
- `outputs/customer_rfm.csv`
- `outputs/cohort_retention.csv`

For invoice-level drill-through, load `data/processed/retail_clean.csv`. Keep the raw source workbook out of GitHub.

## Suggested DAX measures

```dax
Total Revenue GBP = SUM(retail_clean[line_value])

Orders = DISTINCTCOUNT(retail_clean[InvoiceNo])

Units Sold = SUM(retail_clean[Quantity])

Average Order Value GBP = DIVIDE([Total Revenue GBP], [Orders])

Active Customers = DISTINCTCOUNT(retail_clean[CustomerID])
```

Create a proper Date table and relate it to `retail_clean[InvoiceDate]` before adding time-intelligence measures. Use the same currency formatting (GBP) across all report pages.

## Excel workbook
Open each CSV in Excel or use **Data → Get Data → From Text/CSV**. Recommended sheets: Executive KPIs, Monthly Trend, Country Analysis, Product Analysis, Customer RFM and Cohort Retention. Use PivotTables and slicers for exploration; keep a separate Data Dictionary sheet describing each metric.

## Metric definitions
- Revenue = positive quantity × positive unit price for non-cancellation invoices.
- Orders = distinct non-cancellation invoice numbers.
- Average order value = revenue / distinct orders.
- This source has no product costs; do not label revenue as profit or margin.
- Cancellation value is reported separately; do not assume it equals net refunds without validating the source's transaction semantics.

## macOS note

Power BI Desktop is a Windows application, not a native macOS app. On a Mac, you can use Power BI Service in a browser for supported web authoring, but some advanced modelling and report features remain Desktop-only. If full Desktop functionality is required, use a Windows machine or a supported Windows virtual environment. See Microsoft's guidance: https://learn.microsoft.com/en-us/power-bi/guidance/powerbi-implementation-planning-user-tools-devices and https://learn.microsoft.com/en-us/power-bi/fundamentals/desktop-getting-started.
