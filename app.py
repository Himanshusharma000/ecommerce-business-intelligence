from pathlib import Path
import pandas as pd
import streamlit as st
import plotly.express as px

ROOT=Path(__file__).resolve().parent
DATA=ROOT/"data"/"processed"/"retail_clean.csv"
st.set_page_config(page_title="Retail BI",layout="wide")
st.title("E-commerce Business Intelligence")
st.caption("UCI Online Retail II · Historical UK retailer transactions · GBP")
if not DATA.exists():
    st.warning("Data not found. Run: python download_data.py && python pipeline.py")
    st.stop()
df=pd.read_csv(DATA,parse_dates=["InvoiceDate"])
df["line_value"]=df.Quantity*df.UnitPrice
min_d,max_d=df.InvoiceDate.min().date(),df.InvoiceDate.max().date()
start,end=st.sidebar.date_input("Invoice date range",(min_d,max_d),min_value=min_d,max_value=max_d)
countries=st.sidebar.multiselect("Country",sorted(df.Country.dropna().unique()),default=[])
f=df[(df.InvoiceDate.dt.date>=start)&(df.InvoiceDate.dt.date<=end)]
if countries: f=f[f.Country.isin(countries)]
revenue=f.line_value.sum(); orders=f.InvoiceNo.nunique(); customers=f.CustomerID.nunique()
a,b,c=st.columns(3); a.metric("Revenue",f"£{revenue:,.0f}"); b.metric("Orders",f"{orders:,}"); c.metric("Customers",f"{customers:,}")
f=f.copy(); f["Month"]=f.InvoiceDate.dt.to_period("M").astype(str)
monthly=f.groupby("Month",as_index=False).agg(Revenue=("line_value","sum"),Orders=("InvoiceNo","nunique"))
st.subheader("Monthly revenue"); st.plotly_chart(px.line(monthly,x="Month",y="Revenue",markers=True),use_container_width=True)
country=f.groupby("Country",as_index=False).line_value.sum().sort_values("line_value",ascending=False).head(15)
st.subheader("Top countries"); st.plotly_chart(px.bar(country,x="Country",y="line_value"),use_container_width=True)
product=f.groupby("Description",as_index=False).agg(Revenue=("line_value","sum"),Units=("Quantity","sum")).sort_values("Revenue",ascending=False).head(15)
st.subheader("Top products"); st.dataframe(product,use_container_width=True)
st.caption("Revenue is not profit: product costs are not included in this source dataset.")
