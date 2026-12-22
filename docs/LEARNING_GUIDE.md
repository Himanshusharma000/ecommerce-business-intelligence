# RetailIQ — E-commerce business intelligence
## Business problem
A retailer needs to understand revenue, order volume, customer behavior, geographic concentration and repeat purchase. The UCI Online Retail II workbook contains historical UK retailer transactions from Dec 2009 to Dec 2011. It is not live company data.
## Verified evidence
The published run summary records 1,067,371 source lines, 1,041,670 positive sales lines, 40,077 orders, 5,878 identified customers and £20,972,594.57 positive-sales value. This is gross positive sales before negative transactions, not profit.
## Architecture
UCI Excel workbook → Pandas validation and cleaning → CSV and SQLite → aggregate KPI tables → Streamlit / Plotly dashboards.
## Technology and why
- Python: repeatable ingestion and transformation.
- Pandas: grouping, joins, cleaning, date operations and aggregation.
- SQLite/SQL: portable local analytical database and reproducible queries.
- Plotly: interactive comparisons, trends, heatmaps and drill-downs.
- Streamlit: filters, navigation, data exports without building a separate backend.
- GitHub Actions: repeatable quality checks and screenshots.
## Dashboard interpretation
Overview: total positive sales = quantity × price; orders = distinct invoice; identified customers exclude missing IDs; AOV = positive sales / orders. Sales page: compare monthly order and value changes; partial months can mislead. Products: rank stock codes rather than descriptions; high concentration warrants review. Markets: compare market contribution, not profitability. Customers: RFM uses within-filter percentiles, not causal labels. Cohorts: first observed purchase defines the month-zero cohort; later fractions track recorded repeat purchases. Returns: negative quantity lines are not automatically refunds. Explorer: search bounded rows, export filtered data.
## Reproduce
Run download_data.py, pipeline.py, then streamlit run app.py. Test with test_dashboard.py. See SQL examples under sql/ and Power BI starter guidance under powerbi/.
## Interview checklist
1. Why remove cancellation markers and nonpositive quantity or price from gross sales?
2. Why does customer count change if IDs are missing?
3. How does a cohort heatmap differ from RFM?
4. Why cannot sales establish profit or the impact of a marketing campaign?
5. How would you improve this pipeline for daily incremental loading and data quality?
## Best career alignment
Data Analyst, BI Analyst, Business Analyst, Revenue Analyst, Retail Analytics Analyst. This is the strongest primary project for a BI portfolio.
## Practice
Rebuild monthly KPIs in SQL; compare order counts; reproduce 3 charts; explain one finding and its limitation; document a data validation error and correction.
