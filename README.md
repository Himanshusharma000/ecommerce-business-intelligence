# E-commerce Business Intelligence & Revenue Analytics

**Portfolio case study | Data / BI Analyst**

An end-to-end analysis of the UCI Online Retail II transaction dataset (1,067,371 transaction lines across two years). The workflow downloads the original public data, validates and cleans transactions, loads a queryable SQLite database, produces business KPI tables, and provides an interactive Streamlit dashboard.

![E-commerce BI dashboard](docs/screenshots/dashboard.png)

> **Data integrity:** This is a real historical dataset from a UK online retailer, not data from a current company or the author's employer. Revenue is calculated from quantity × unit price in GBP. This dataset does not contain cost of goods sold, so the project reports revenue—not profit or margin.

## Business questions
- How do net sales, order volume and average order value change over time?
- Which countries, products and customers contribute most to revenue?
- How much value is associated with cancellations/returns?
- How do customer cohorts repeat purchase over time?
- Which customers are at risk of becoming inactive based on recency?

## Stack
Python · Pandas · SQLite · PostgreSQL SQL · Excel · Power BI · Streamlit · Plotly

## Get the data and run
```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
python download_data.py
python pipeline.py
streamlit run app.py
```
The UCI source workbook is about 43.5 MB and is intentionally not committed to Git. The downloader stores it in `data/raw/`; cleaned tables and the SQLite database are generated locally.

## Verified run summary
The CI workflow publishes aggregate results from the actual UCI dataset in [`docs/run_summary.json`](docs/run_summary.json). These figures describe historical transaction revenue only; they do not represent profit, current trading performance or business impact.

## Outputs
- `data/processed/retail_clean.csv`
- `data/processed/retail.db`
- `outputs/monthly_kpis.csv`
- `outputs/country_kpis.csv`
- `outputs/product_kpis.csv`
- `outputs/customer_rfm.csv`
- `outputs/cohort_retention.csv`

## SQL, Power BI and Excel
Run `sql/analysis.sql` against SQLite or import the cleaned CSV into PostgreSQL and use `sql/postgresql_analysis.sql`. The `powerbi/README.md` contains a report-page plan, import instructions, metric definitions and starter DAX measures for Power BI. The same output CSVs can be explored in Excel with PivotTables and slicers. Queries include monthly revenue, country performance, top products, RFM segments and cancellations.

## Data source and citation
Chen, D. (2012). *Online Retail II*. UCI Machine Learning Repository. DOI: https://doi.org/10.24432/C5CG6D. Licensed CC BY 4.0. Dataset page: https://archive.ics.uci.edu/dataset/502/online+retail+ii

## Limitations
- No product cost data: profit and gross margin cannot be calculated honestly.
- Returns/cancellations are inferred from invoice numbers beginning with `C`; validate this treatment before business use.
- Customer IDs can be missing; customer-level metrics exclude rows without an ID.
- Historical UK retailer data should not be presented as a current market benchmark.

## Reproducibility
The GitHub Actions workflow downloads the public dataset, runs the pipeline, validates generated tables and database row counts, and captures a screenshot from the live dashboard. It does not claim business impact or profitability.