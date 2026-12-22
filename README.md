<div align="center">

# E-commerce Business Intelligence & Revenue Analytics

**An end-to-end retail analytics case study built around real transaction data**

[![CI](https://github.com/Himanshusharma000/ecommerce-business-intelligence/actions/workflows/python-quality.yml/badge.svg)](https://github.com/Himanshusharma000/ecommerce-business-intelligence/actions/workflows/python-quality.yml)
![Python](https://img.shields.io/badge/Python-3.11%2B-blue)
![Pandas](https://img.shields.io/badge/Data-Pandas-150458)
![Dashboard](https://img.shields.io/badge/App-Streamlit-FF4B4B)
![License](https://img.shields.io/badge/Data%20license-CC%20BY%204.0-green)

[Explore the code](https://github.com/Himanshusharma000/ecommerce-business-intelligence) · [Open the dataset](https://archive.ics.uci.edu/dataset/502/online+retail+ii) · [View workflow](https://github.com/Himanshusharma000/ecommerce-business-intelligence/actions)

</div>

---

## Premium portfolio workspace

This repository is part of the three-project analytics suite. The [learning guide](docs/LEARNING_GUIDE.md) provides a verified project walkthrough, business use cases, formulas, technology explanations, interview questions and practice tasks. The shared one-command Mac setup and localhost launcher are available in [the portfolio hub](https://github.com/Himanshusharma000/ecommerce-business-intelligence/tree/main/portfolio).

Run `bash portfolio/setup.sh` to update/download dependencies, reuse existing data and start all three applications. Open [the local suite](http://localhost:8500) after setup. The hub and all apps bind to localhost only.

## Project at a glance

This project turns a large, messy retail transaction export into a reproducible analytics workflow. It downloads the UCI Online Retail II workbook, validates and cleans transaction records, derives business KPIs, stores analysis-ready data in SQLite, and presents the results through an interactive Streamlit dashboard.

The aim is to demonstrate the practical workflow expected in a junior **Data Analyst / BI Analyst** project: understand the data, make metric definitions explicit, clean carefully, answer business questions, and make the results easy to inspect.

![E-commerce BI dashboard](docs/screenshots/dashboard.png)

> **Important interpretation:** The source is historical data from a UK-based online retailer, not data from a current employer or live business. Revenue is calculated from quantity × unit price in GBP. The dataset does not include cost of goods sold, so this project does not claim profit or gross margin.

## RetailIQ executive dashboard

The Streamlit interface is an eight-page analytics workspace with a custom light theme, interactive Plotly charts, cached data loading, unified date/country filters and downloadable analytical tables.

| Page | Included analytics |
|---|---|
| Executive overview | Gross sales, orders, customers, units, AOV, distinct SKUs, sales trend, market and product insights |
| Sales performance | Monthly trends, order counts, average order value, weekday/hour heatmap |
| Products | Revenue and unit rankings, product search, sales concentration and CSV export |
| Markets | Market rankings, sales shares, average order value and order activity |
| Customers | Recency/frequency/monetary percentiles, descriptive customer segments and repeat-purchase share |
| Cohort retention | Within-filter first-observed cohorts and monthly retention heatmap |
| Returns | Negative transaction amounts and invoice counts from SQLite with explicit limitations |
| Data explorer | Searchable transaction preview and bounded CSV sample |

Existing local installations can upgrade without redownloading or preprocessing the dataset:

```bash
git pull --ff-only
source .venv/bin/activate
streamlit run app.py
```

The original data pipeline and source files remain unchanged. Run `python test_dashboard.py` to execute offline tests of every dashboard page, country selection and filter reset. The fixture tests are not real-data analytics results.

## Business questions

| Area | Questions explored |
|---|---|
| Sales performance | How do sales value, order activity and average order value change over time? |
| Geography | Which countries contribute the most recorded sales value? |
| Products | Which products account for the largest sales totals and quantities? |
| Customers | Which customers have high recency, frequency or monetary value? |
| Retention | How do repeat-purchase cohorts behave over time? |
| Returns | What transaction value is associated with cancellation/return markers? |

## Workflow and architecture

```mermaid
flowchart TD
    A[UCI Online Retail II workbook] --> B[Download and validate]
    B --> C[Clean and standardise transactions]
    C --> D[Feature engineering and KPI tables]
    D --> E[(SQLite analytics database)]
    D --> F[CSV analysis outputs]
    E --> G[Streamlit dashboard]
    F --> H[Excel / Power BI / SQL exploration]
```

### Main processing stages

1. **Acquire** — download the public Excel workbook locally rather than committing a large raw file.
2. **Validate** — check expected columns, types and usable transaction records.
3. **Clean** — standardise source column names, handle missing values and prepare transaction-level fields.
4. **Analyse** — derive monthly, country, product, customer RFM and cohort outputs.
5. **Persist** — save cleaned data and analytical tables for repeatable querying.
6. **Present** — explore the results in a Streamlit and Plotly dashboard.

## Technology

- **Python / Pandas** — ingestion, cleaning, transformation and analysis.
- **SQLite** — portable local analytics database.
- **SQL** — reusable analytical queries; PostgreSQL examples are included.
- **Streamlit / Plotly** — interactive dashboard and visual exploration.
- **Excel / Power BI** — downstream reporting workflow guidance and starter measures.

## Run locally

```bash
git clone https://github.com/Himanshusharma000/ecommerce-business-intelligence.git
cd ecommerce-business-intelligence

python -m venv .venv
source .venv/bin/activate
# Windows: .venv\Scripts\activate

pip install -r requirements.txt
python download_data.py
python pipeline.py
streamlit run app.py
```

The original workbook is approximately 43.5 MB. It is downloaded into `data/raw/`; generated data and database files are created locally and are not required to be committed.

## Generated outputs

| Output | Purpose |
|---|---|
| `data/processed/retail_clean.csv` | Cleaned transaction-level data |
| `data/processed/retail.db` | Queryable SQLite database |
| `outputs/monthly_kpis.csv` | Monthly performance summary |
| `outputs/country_kpis.csv` | Country-level summary |
| `outputs/product_kpis.csv` | Product-level summary |
| `outputs/customer_rfm.csv` | Customer recency/frequency/monetary features |
| `outputs/cohort_retention.csv` | Cohort-based repeat-purchase analysis |

The repository's `docs/run_summary.json` contains aggregate values generated by the pipeline. Treat them as descriptive historical transaction results, not forecasts or claims of business impact.

## Recorded historical data results

The published [pipeline summary](docs/run_summary.json) records the following values:

| Metric | Recorded value |
|---|---:|
| Source transaction lines | 1,067,371 |
| Positive sales lines | 1,041,670 |
| Orders | 40,077 |
| Customers with an ID | 5,878 |
| Gross positive sales value | £20,972,594.57 |
| Recorded period | Dec 2009 – Dec 2011 |

Gross positive sales value is before deductions for cancellations or returns. It is not net revenue, profit or incremental business impact. Counts describe the historical dataset and its cleaning conventions.

## SQL, Excel and Power BI

- Start with `sql/analysis.sql` for SQLite queries.
- Use `sql/postgresql_analysis.sql` for PostgreSQL-oriented examples.
- See `powerbi/README.md` for a suggested report structure, import guidance, metric definitions and starter DAX measures.
- The generated CSV files can also be opened in Excel for PivotTables, filters and charts.

Power BI Desktop authoring is Windows-oriented; on macOS, use a Windows environment/VM for Desktop authoring or explore the generated CSV/SQL outputs with compatible tools.

## Data source and attribution

Chen, D. (2012). **Online Retail II**. UCI Machine Learning Repository.  
Dataset: https://archive.ics.uci.edu/dataset/502/online+retail+ii  
DOI: https://doi.org/10.24432/C5CG6D  
The dataset is distributed under **CC BY 4.0**. Please retain attribution when redistributing derived material.

## Data handling and limitations

- Invoice identifiers beginning with `C` are treated as cancellation/return markers; this is an analytical convention that should be validated before operational use.
- Customer-level calculations depend on Customer ID; records without an ID cannot contribute to customer-specific metrics.
- The dataset has no cost-of-goods-sold field. Profit, gross margin, customer lifetime value and marketing ROI cannot be inferred from revenue alone.
- Historical UK retailer transactions should not be represented as current market conditions.
- The analysis is descriptive. It does not establish causal explanations for changes in sales.

## Automated quality checks

The GitHub Actions workflow installs dependencies, compiles the Python modules, downloads the public source workbook, executes the pipeline, validates generated outputs and captures a screenshot from the running dashboard. The latest verified run is linked below.

**Latest verified workflow:** [Open successful GitHub Actions run](https://github.com/Himanshusharma000/ecommerce-business-intelligence/actions/runs/50578441291)

---

<div align="center">

**Built as a reproducible portfolio case study — transparent metrics, documented assumptions, and runnable code.**

</div>
