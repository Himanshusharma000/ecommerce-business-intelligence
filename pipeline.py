from pathlib import Path
import json
import sqlite3
import pandas as pd

ROOT = Path(__file__).resolve().parent
RAW, OUT = ROOT / "data" / "raw", ROOT / "outputs"
PROCESSED = ROOT / "data" / "processed"

def load_source():
    files = list(RAW.glob("*.xlsx"))
    if not files:
        raise FileNotFoundError("Run python download_data.py first.")
    frames = []
    for path in files:
        # Online Retail II is published as two Excel worksheets (one per year).
        sheets = pd.read_excel(path, sheet_name=None)
        frames.extend(sheets.values())
    return pd.concat(frames, ignore_index=True)

def main():
    for p in (OUT, PROCESSED): p.mkdir(parents=True, exist_ok=True)
    df = load_source()
    df.columns = [str(c).strip().replace(" ", "") for c in df.columns]
    # UCI publishes these fields as Invoice and Price; normalize to the pipeline schema.
    df = df.rename(columns={"Invoice": "InvoiceNo", "Price": "UnitPrice"})
    required = {"InvoiceNo","StockCode","Description","Quantity","InvoiceDate","UnitPrice","CustomerID","Country"}
    missing = required - set(df.columns)
    if missing: raise ValueError(f"Missing expected columns: {sorted(missing)}")
    df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"], errors="coerce")
    for c in ["Quantity","UnitPrice"]: df[c] = pd.to_numeric(df[c], errors="coerce")
    df["CustomerID"] = df["CustomerID"].astype("string")
    df["InvoiceNo"] = df["InvoiceNo"].astype("string")
    df["is_cancellation"] = df["InvoiceNo"].str.upper().str.startswith("C", na=False)
    df["line_value"] = df["Quantity"] * df["UnitPrice"]
    df["month"] = df["InvoiceDate"].dt.to_period("M").astype("string")
    df = df.dropna(subset=["InvoiceNo","StockCode","InvoiceDate","Quantity","UnitPrice"])
    # Keep cancellation lines separately; exclude non-positive quantities/prices from gross sales.
    sales = df.loc[(~df.is_cancellation) & (df.Quantity > 0) & (df.UnitPrice > 0)].copy()
    sales.to_csv(PROCESSED / "retail_clean.csv", index=False)
    cancellations = df.loc[df.is_cancellation | (df.Quantity < 0)].copy()
    with sqlite3.connect(PROCESSED / "retail.db") as con:
        sales.to_sql("sales", con, if_exists="replace", index=False)
        cancellations.to_sql("cancellations", con, if_exists="replace", index=False)
    monthly = sales.groupby("month", as_index=False).agg(revenue_gbp=("line_value","sum"), orders=("InvoiceNo","nunique"), units=("Quantity","sum"))
    monthly["average_order_value_gbp"] = monthly.revenue_gbp / monthly.orders
    monthly.to_csv(OUT / "monthly_kpis.csv", index=False)
    sales.groupby("Country", as_index=False).agg(revenue_gbp=("line_value","sum"),orders=("InvoiceNo","nunique")).sort_values("revenue_gbp",ascending=False).to_csv(OUT/"country_kpis.csv",index=False)
    sales.groupby(["StockCode","Description"],as_index=False).agg(revenue_gbp=("line_value","sum"),units=("Quantity","sum")).sort_values("revenue_gbp",ascending=False).to_csv(OUT/"product_kpis.csv",index=False)
    customer = sales.dropna(subset=["CustomerID"]).groupby("CustomerID").agg(last_purchase=("InvoiceDate","max"),orders=("InvoiceNo","nunique"),revenue_gbp=("line_value","sum"),quantity=("Quantity","sum")).reset_index()
    snapshot = sales.InvoiceDate.max() + pd.Timedelta(days=1)
    customer["recency_days"] = (snapshot - customer.last_purchase).dt.days
    customer["R"] = pd.qcut(customer.recency_days.rank(method="first"),5,labels=[5,4,3,2,1]).astype(int)
    customer["F"] = pd.qcut(customer.orders.rank(method="first"),5,labels=[1,2,3,4,5]).astype(int)
    customer["M"] = pd.qcut(customer.revenue_gbp.rank(method="first"),5,labels=[1,2,3,4,5]).astype(int)
    customer.to_csv(OUT/"customer_rfm.csv",index=False)
    first = sales.dropna(subset=["CustomerID"]).groupby("CustomerID").InvoiceDate.min().rename("cohort_date")
    s = sales.dropna(subset=["CustomerID"]).join(first,on="CustomerID")
    s["cohort_month"] = s.cohort_date.dt.to_period("M").astype(str)
    s["order_month"] = s.InvoiceDate.dt.to_period("M")
    s["cohort_index"] = ((s.order_month.dt.year-s.cohort_date.dt.year)*12 + s.order_month.dt.month-s.cohort_date.dt.month + 1)
    cohort = s.groupby(["cohort_month","cohort_index"]).CustomerID.nunique().rename("customers").reset_index()
    cohort.to_csv(OUT/"cohort_retention.csv",index=False)
    summary = {
        "source_dataset": "UCI Online Retail II",
        "source_rows": int(len(df)),
        "positive_sales_lines": int(len(sales)),
        "orders": int(sales.InvoiceNo.nunique()),
        "customers_with_id": int(sales.CustomerID.nunique()),
        "revenue_gbp": round(float(sales.line_value.sum()), 2),
        "period_start": str(sales.InvoiceDate.min().date()),
        "period_end": str(sales.InvoiceDate.max().date()),
        "currency": "GBP",
        "interpretation": "Sum of positive sales lines before deducting cancellations/returns; not profit, margin or net revenue after returns."
    }
    (OUT / "run_summary.json").write_text(json.dumps(summary, indent=2))
    print(f"Processed {len(df):,} rows; retained {len(sales):,} positive sales lines.")
    print(f"Positive-sales transaction revenue (GBP): £{sales.line_value.sum():,.2f}")
if __name__ == "__main__": main()
