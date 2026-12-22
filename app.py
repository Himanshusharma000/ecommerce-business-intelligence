"""Interactive executive dashboard for the Online Retail II case study."""
from pathlib import Path
import sqlite3
import html
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data" / "processed" / "retail_clean.csv"
DB = ROOT / "data" / "processed" / "retail.db"
INK, MUTED, TEAL, BLUE = "#13243a", "#64748b", "#087f8c", "#4169e1"
COLORS = [TEAL, BLUE, "#f59e0b", "#8b5cf6", "#ef7181", "#49b7a3", "#8293ad"]
st.set_page_config(page_title="Retail Intelligence | Executive Analytics", page_icon="📊", layout="wide")
st.markdown("""
<style>
.stApp {background: #f3f6fb;}
[data-testid="stMainBlockContainer"] {max-width: 1550px; padding: 2rem 2.7rem 3rem;}
[data-testid="stSidebar"] {background: #fff; border-right: 1px solid #e2e8f0;}
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] h2 {font-size: 1.35rem; color:#13243a;}
[data-testid="stSidebar"] [role="radiogroup"] {gap:.35rem;}
[data-testid="stSidebar"] [role="radiogroup"] label {padding:.4rem .2rem;}
[data-testid="stHeader"] {background: rgba(243,246,251,.94);}
h1,h2,h3 {letter-spacing:-.035em; color:#13243a;}
[data-testid="stMetric"] {background:white;border:1px solid #dde5f0;border-radius:14px;padding:18px 16px;
box-shadow:0 2px 7px rgba(22,40,69,.04); min-height:108px;}
[data-testid="stMetricLabel"] {color:#52647c;font-weight:600;}
[data-testid="stMetricValue"] {font-size:clamp(1.35rem,2vw,2rem);font-weight:750;color:#13243a;letter-spacing:-.035em;}
[data-testid="stPlotlyChart"] {background:white;border:1px solid #e2e8f0;border-radius:14px;padding:7px;}
[data-testid="stDataFrame"] {border-radius:12px;overflow:hidden;}
[data-testid="stCaptionContainer"] {color:#64748b;}
.hero {background:linear-gradient(115deg,#142c48 0%,#184b65 64%,#107b80 100%);
border-radius:18px;padding:30px 34px;margin:0 0 22px;color:white;box-shadow:0 8px 20px rgba(21,50,80,.12);}
.hero h1 {color:white;font-size:clamp(1.8rem,3vw,2.55rem);margin:0 0 8px;font-weight:760;}
.hero p {color:#cfecf1;font-size:.98rem;margin:0;line-height:1.6;}
.hero .tag {font-size:.7rem;letter-spacing:.13em;text-transform:uppercase;color:#a9e2e3;font-weight:750;margin-bottom:8px;}
.insight {background:#fff;border:1px solid #e2e8f0;border-left:4px solid #087f8c;border-radius:12px;padding:16px 18px;margin:4px 0 14px;min-height:105px;}
.insight b {display:block;color:#13243a;margin:0 0 6px;font-size:1rem;}
.insight p {margin:0;color:#52647c;font-size:.9rem;line-height:1.55;}
.brand {color:#13243a;font-size:1.35rem;font-weight:800;letter-spacing:-.045em;}
.brand i {font-style:normal;color:#087f8c;}
@media(max-width: 800px){[data-testid="stMainBlockContainer"]{padding:1rem}.hero{padding:20px}.hero h1{font-size:1.7rem}}
</style>
""", unsafe_allow_html=True)


@st.cache_data(show_spinner="Loading transaction history…")
def load_sales(path, modified):
    cols = ["InvoiceNo", "StockCode", "Description", "Quantity", "InvoiceDate", "UnitPrice", "CustomerID", "Country"]
    d = pd.read_csv(path, usecols=cols, dtype={"InvoiceNo":"string", "StockCode":"string", "CustomerID":"string", "Country":"string", "Description":"string"})
    d["InvoiceDate"] = pd.to_datetime(d["InvoiceDate"], errors="coerce")
    d = d.dropna(subset=["InvoiceDate", "InvoiceNo", "Quantity", "UnitPrice"])
    d["line_value"] = d.Quantity * d.UnitPrice
    return d


def money(value):
    return f"£{value:,.0f}"


def pct(value):
    return f"{value:.1f}%"


def style(fig, height=345, currency=False):
    fig.update_layout(height=height, margin=dict(l=24,r=24,t=48,b=24), paper_bgcolor="#ffffff", plot_bgcolor="#ffffff",
        font=dict(family="Arial, sans-serif",color=INK,size=12), title_font=dict(size=18,color=INK),
        hoverlabel=dict(bgcolor=INK,font_color="white"), legend=dict(orientation="h", y=-.17),
        colorway=COLORS)
    fig.update_xaxes(showgrid=False, zeroline=False, linecolor="#e2e8f0", tickfont=dict(color=MUTED))
    fig.update_yaxes(gridcolor="#edf1f7", zeroline=False, tickfont=dict(color=MUTED))
    if currency:
        fig.update_yaxes(tickprefix="£", separatethousands=True)
    return fig


def chart(fig):
    st.plotly_chart(fig, width="stretch", theme=None, config={"displaylogo":False,"responsive":True})


def insight(title, description):
    st.markdown(f'<div class="insight"><b>{html.escape(str(title))}</b><p>{html.escape(str(description))}</p></div>', unsafe_allow_html=True)


def table(d, formats=None):
    config = {}
    for name, fmt in (formats or {}).items():
        config[name] = st.column_config.NumberColumn(name, format=fmt)
    st.dataframe(d, width="stretch", hide_index=True, column_config=config)


def download(d, filename):
    st.download_button("Download CSV", d.to_csv(index=False).encode("utf-8"), filename, "text/csv", key=filename)


def totals(d):
    orders = d.InvoiceNo.nunique()
    return {"sales":float(d.line_value.sum()), "orders":int(orders), "customers":int(d.CustomerID.nunique()),
            "units":int(d.Quantity.sum()), "aov":float(d.line_value.sum()/orders) if orders else 0,
            "skus":int(d.StockCode.nunique())}


def month_summary(d):
    return (d.assign(Month=d.InvoiceDate.dt.to_period("M").dt.to_timestamp())
            .groupby("Month", as_index=False).agg(Sales=("line_value","sum"), Orders=("InvoiceNo","nunique"),
            Units=("Quantity","sum"), Customers=("CustomerID","nunique")))


def country_summary(d):
    return d.groupby("Country",as_index=False).agg(Sales=("line_value","sum"), Orders=("InvoiceNo","nunique"),
        Customers=("CustomerID","nunique"),Units=("Quantity","sum")).sort_values("Sales",ascending=False)


def products_summary(d):
    # One row per stock code; use the most common available description for display.
    p = d.groupby("StockCode",as_index=False).agg(Product=("Description","first"),Sales=("line_value","sum"),
        Units=("Quantity","sum"),Orders=("InvoiceNo","nunique")).sort_values("Sales",ascending=False)
    p["Product"] = p.Product.fillna(p.StockCode)
    return p


def ranked_bar(d, x, y, title, currency=False):
    v = d.sort_values(x,ascending=True)
    fig = px.bar(v,x=x,y=y,orientation="h",title=title,color_discrete_sequence=[TEAL])
    fig.update_traces(marker_line_width=0, hovertemplate="%{y}<br>%{x:,.0f}<extra></extra>")
    fig.update_layout(showlegend=False)
    fig.update_xaxes(title=None,tickprefix="£" if currency else "")
    fig.update_yaxes(title=None)
    return style(fig, height=max(330, 55+32*len(v)))


def filtered(d, start, end, countries):
    f=d[(d.InvoiceDate>=pd.Timestamp(start)) & (d.InvoiceDate<pd.Timestamp(end)+pd.Timedelta(days=1))]
    return f[f.Country.isin(countries)] if countries else f


def cohort_rates(d):
    """Cohort membership is defined within the filtered observation window."""
    x=d.dropna(subset=["CustomerID"])[["CustomerID","InvoiceDate"]].copy()
    if x.empty:
        return pd.DataFrame(), pd.Series(dtype=int)
    x["month"]=x.InvoiceDate.dt.to_period("M")
    x=x[["CustomerID","month"]].drop_duplicates()
    x["cohort"]=x.groupby("CustomerID").month.transform("min")
    x["age"]=(x.month.dt.year-x.cohort.dt.year)*12+x.month.dt.month-x.cohort.dt.month
    counts=x.groupby(["cohort","age"]).CustomerID.nunique().unstack()
    sizes=counts[0].astype(int)
    last=d.InvoiceDate.max().to_period("M")
    full=counts.reindex(columns=range(min(12,int((last.year-counts.index.min().year)*12+last.month-counts.index.min().month)+1)))
    for c in full.index:
        elapsed=(last.year-c.year)*12+last.month-c.month
        for age in full.columns:
            if age<=elapsed and pd.isna(full.loc[c,age]):
                full.loc[c,age]=0
    rates=full.div(sizes,axis=0)*100
    rates.index=rates.index.astype(str)
    return rates,sizes


@st.cache_data(show_spinner=False)
def load_returns(path, modified):
    with sqlite3.connect(path) as con:
        d=pd.read_sql_query("SELECT InvoiceNo, InvoiceDate, Country, Quantity, UnitPrice FROM cancellations",con)
    d["InvoiceDate"]=pd.to_datetime(d.InvoiceDate,errors="coerce")
    # Only negative quantities reduce recorded positive sales; cancellation markers alone do not establish refunds.
    d=d[(d.Quantity<0)&(d.UnitPrice>0)].copy()
    d["ReturnValue"]=-d.Quantity*d.UnitPrice
    return d


if not DATA.exists():
    st.error("Data not found. Run python download_data.py and python pipeline.py first.")
    st.stop()

d=load_sales(str(DATA), DATA.stat().st_mtime)
lo,hi=d.InvoiceDate.min().date(),d.InvoiceDate.max().date()
st.sidebar.markdown('<div class="brand">retail<i>IQ</i> <span style="font-size:.7em;color:#64748b;">/ BI</span></div>',unsafe_allow_html=True)
st.sidebar.caption("Historical retail analytics")
page=st.sidebar.radio("Workspace",["Executive overview","Sales performance","Products","Markets","Customers","Cohort retention","Returns","Data explorer","Learning & downloads"], label_visibility="collapsed")
st.sidebar.divider()
st.sidebar.subheader("Filters")
def reset_filters():
    st.session_state["retail_dates"]=(lo,hi)
    st.session_state["retail_countries"]=[]
st.sidebar.button("Reset filters", on_click=reset_filters, width="stretch")
dates=st.sidebar.date_input("Invoice date range",(lo,hi),min_value=lo,max_value=hi,key="retail_dates")
if not isinstance(dates,(tuple,list)) or len(dates)!=2:
    st.info("Select both a start and end date to continue.")
    st.stop()
start,end=dates
countries=st.sidebar.multiselect("Country", sorted(d.Country.dropna().unique()), default=[], placeholder="All markets",key="retail_countries")
st.sidebar.caption("No country selected means all markets.")
st.sidebar.divider()
st.sidebar.caption("Source: UCI Online Retail II · GBP · 2009–2011")
st.sidebar.caption("Gross positive sales before returns; no product cost or live data.")

f=filtered(d,start,end,countries)
market_label=f"{len(countries)} selected markets" if countries else "All markets"
st.markdown(f'<div class="hero"><div class="tag">Retail intelligence / {html.escape(page)}</div><h1>E-commerce Business Intelligence</h1><p>{html.escape(market_label)} · {start:%d %b %Y} – {end:%d %b %Y} · Historical GBP sales</p></div>',unsafe_allow_html=True)
if f.empty:
    st.info("No positive sales match this selection. Adjust the date or market filters.")
    st.stop()
t=totals(f)

if page=="Executive overview":
    st.subheader("Executive performance")
    for c,(label,value) in zip(st.columns(3),[("Gross sales",money(t["sales"])),("Orders",f'{t["orders"]:,}'),("Known customers",f'{t["customers"]:,}')]):
        c.metric(label,value)
    for c,(label,value) in zip(st.columns(3),[("Average order value",money(t["aov"])),("Units sold",f'{t["units"]:,}'),("Distinct stock codes",f'{t["skus"]:,}')]):
        c.metric(label,value)
    m=month_summary(f)
    g=country_summary(f)
    p=products_summary(f)
    st.subheader("Sales at a glance")
    left,right=st.columns([1.65,1])
    with left:
        fig=px.area(m,x="Month",y="Sales",title="Monthly sales",markers=True,color_discrete_sequence=[TEAL])
        fig.update_traces(line_width=3,fillcolor="rgba(8,127,140,.12)")
        chart(style(fig,360,currency=True))
    with right:
        chart(ranked_bar(g.head(7),"Sales","Country","Leading markets",True))
    st.subheader("What the data tells us")
    a,b,c=st.columns(3)
    peak=m.loc[m.Sales.idxmax()]
    with a:
        insight("Peak observed month",f'{peak.Month:%B %Y}: {money(peak.Sales)} in positive sales. Selection boundaries may represent partial months.')
    with b:
        if not g.empty:
            top=g.iloc[0]
            insight("Market concentration",f'{top.Country} contributes {pct(100*top.Sales/t["sales"])} of selected positive sales. Monitor dependence on leading markets.')
        else:
            insight("Market coverage","Country information is unavailable for this selection.")
    with c:
        top=p.iloc[0]
        insight("Leading product",f'{top.Product} generated {money(top.Sales)}. Review demand and product availability.')
    st.subheader("Product leaders")
    table(p.head(10),{"Sales":"£%.2f"})
    download(p,"product_performance.csv")

elif page=="Sales performance":
    st.subheader("Sales trends")
    m=month_summary(f)
    m["Average order value"]=m.Sales/m.Orders
    left,right=st.columns(2)
    with left:
        chart(style(px.line(m,x="Month",y="Sales",markers=True,title="Gross sales trend",color_discrete_sequence=[TEAL]),currency=True))
    with right:
        chart(style(px.bar(m,x="Month",y="Orders",title="Order activity",color_discrete_sequence=[BLUE])))
    left,right=st.columns(2)
    with left:
        chart(style(px.line(m,x="Month",y="Average order value",markers=True,title="Average order value",color_discrete_sequence=[TEAL]),currency=True))
    with right:
        days=["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]
        x=f.assign(Day=f.InvoiceDate.dt.day_name(),Hour=f.InvoiceDate.dt.hour).pivot_table(index="Day",columns="Hour",values="line_value",aggfunc="sum",fill_value=0).reindex(days).fillna(0)
        fig=px.imshow(x,aspect="auto",title="Sales activity by weekday and hour",color_continuous_scale=["#e7f2f4",TEAL,"#142c48"],labels={"color":"GBP"})
        chart(style(fig))
    table(m,{"Sales":"£%.2f","Average order value":"£%.2f"})
    download(m,"monthly_sales.csv")

elif page=="Products":
    st.subheader("Product intelligence")
    p=products_summary(f)
    p["Share (%)"]=100*p.Sales/t["sales"]
    p["Cumulative share (%)"]=p["Share (%)"].cumsum()
    a,b,c=st.columns(3)
    a.metric("Stock codes",f'{len(p):,}')
    b.metric("Top 10 share",pct(p["Share (%)"].head(10).sum()))
    c.metric("Leading product sales",money(p.Sales.iloc[0]))
    left,right=st.columns(2)
    with left: chart(ranked_bar(p.head(10).assign(Label=lambda x:x.Product.str.slice(0,35)+" · "+x.StockCode),"Sales","Label","Top products by sales",True))
    with right: chart(ranked_bar(p.nlargest(10,"Units").assign(Label=lambda x:x.Product.str.slice(0,35)+" · "+x.StockCode),"Units","Label","Top products by volume"))
    limit=min(100,len(p))
    q=p.head(limit).reset_index(drop=True)
    fig=go.Figure(go.Scatter(x=q.index+1,y=q["Cumulative share (%)"],mode="lines",fill="tozeroy",line=dict(color=TEAL,width=3)))
    fig.update_layout(title=f"Sales concentration · top {limit} products",xaxis_title="Product rank",yaxis_title="Cumulative share of all sales (%)")
    fig.update_yaxes(range=[0,100])
    chart(style(fig))
    term=st.text_input("Find a product",placeholder="Search stock code or description")
    result=p[p.Product.str.contains(term,case=False,regex=False,na=False)|p.StockCode.str.contains(term,case=False,regex=False,na=False)] if term else p
    table(result.head(250),{"Sales":"£%.2f","Share (%)":"%.2f","Cumulative share (%)":"%.2f"})
    download(result,"products.csv")

elif page=="Markets":
    st.subheader("Market intelligence")
    g=country_summary(f)
    if g.empty: st.info("No country information available."); st.stop()
    g["Sales share (%)"]=100*g.Sales/t["sales"]
    g["Average order value"]=g.Sales/g.Orders
    a,b,c=st.columns(3)
    a.metric("Markets",len(g)); b.metric("Largest market",str(g.Country.iloc[0])); c.metric("Largest market share",pct(g["Sales share (%)"].iloc[0]))
    left,right=st.columns([1.1,1])
    with left: chart(ranked_bar(g.head(12),"Sales","Country","Top markets",True))
    with right:
        top=g.head(6)[["Country","Sales"]].copy()
        if len(g)>6: top=pd.concat([top,pd.DataFrame({"Country":["Other"],"Sales":[g.Sales.iloc[6:].sum()]})])
        fig=px.pie(top,names="Country",values="Sales",hole=.62,title="Sales share by market",color_discrete_sequence=COLORS)
        fig.update_traces(textposition="inside",textinfo="percent")
        chart(style(fig,430))
    chart(style(px.scatter(g,x="Orders",y="Average order value",size="Sales",hover_name="Country",title="Market order activity vs. average order value",color_discrete_sequence=[TEAL]),height=410,currency=True))
    table(g,{"Sales":"£%.2f","Average order value":"£%.2f","Sales share (%)":"%.2f"})
    download(g,"market_performance.csv")

elif page=="Customers":
    st.subheader("Customer analytics")
    x=f.dropna(subset=["CustomerID"])
    if x.empty: st.info("No identified customers in the selected data."); st.stop()
    r=x.groupby("CustomerID",as_index=False).agg(LastPurchase=("InvoiceDate","max"),Orders=("InvoiceNo","nunique"),Sales=("line_value","sum"))
    r["Recency days"]=(pd.Timestamp(end)+pd.Timedelta(days=1)-r.LastPurchase.dt.normalize()).dt.days
    r["Frequency percentile"]=r.Orders.rank(pct=True,method="average")
    r["Monetary percentile"]=r.Sales.rank(pct=True,method="average")
    r["Recency percentile"]=(-r["Recency days"]).rank(pct=True,method="average")
    def segment(row):
        if row["Recency percentile"]>=.6 and row["Frequency percentile"]>=.6 and row["Monetary percentile"]>=.6: return "Champions"
        if row["Recency percentile"]<.35 and row["Frequency percentile"]>=.6: return "Previously frequent"
        if row.Orders==1: return "Single-order"
        if row["Frequency percentile"]>=.6: return "Frequent"
        return "Other repeat"
    r["Segment"]=r.apply(segment,axis=1)
    a,b,c=st.columns(3)
    a.metric("Identified customers",f"{len(r):,}"); b.metric("Repeat purchaser share",pct(100*r.Orders.gt(1).mean())); c.metric("Identified-customer sales",money(r.Sales.sum()))
    s=r.groupby("Segment",as_index=False).agg(Customers=("CustomerID","count"),Sales=("Sales","sum"))
    left,right=st.columns(2)
    with left: chart(style(px.pie(s,names="Segment",values="Customers",hole=.55,title="Customer segments",color_discrete_sequence=COLORS)))
    with right: chart(ranked_bar(s,"Sales","Segment","Sales by customer segment",True))
    st.caption("Rule-based segmentation uses percentiles within the selected date and country scope. These are descriptive groups, not predicted churn.")
    chart(style(px.scatter(r,x="Recency days",y="Sales",color="Segment",hover_data=["Orders"],log_y=True,title="Customer recency vs. sales",color_discrete_sequence=COLORS),height=420,currency=True))
    table(s,{"Sales":"£%.2f"})
    download(s,"customer_segments.csv")

elif page=="Cohort retention":
    st.subheader("Repeat-purchase cohorts")
    rates,sizes=cohort_rates(f)
    if rates.empty: st.info("No identified customer history for cohort analysis."); st.stop()
    st.caption("Cohorts use first observed purchase within the selected filters. Cells show the share purchasing in each subsequent month; blanks are beyond observed history. The final month may be incomplete.")
    fig=px.imshow(rates,aspect="auto",zmin=0,zmax=100,text_auto=".0f",color_continuous_scale=["#eef6f7","#73c5c9","#075b68"],title="Monthly cohort retention (%)",labels={"x":"Months since first purchase","y":"First observed month","color":"Retention %"})
    chart(style(fig,height=max(430,min(900,130+28*len(rates)))))
    cohort=rates.copy(); cohort.columns=[f"Month {i}" for i in cohort.columns]; cohort.insert(0,"Cohort size",sizes.to_numpy()); cohort=cohort.rename_axis("Cohort").reset_index()
    table(cohort)
    download(cohort,"cohort_retention_percent.csv")

elif page=="Returns":
    st.subheader("Returns & cancellation activity")
    if not DB.exists(): st.warning("Run python pipeline.py to generate the SQLite cancellations table."); st.stop()
    try:
        returns=load_returns(str(DB),DB.stat().st_mtime)
    except (sqlite3.Error,pd.errors.DatabaseError):
        st.warning("The cancellations table is unavailable. Rerun the original pipeline."); st.stop()
    r=filtered(returns,start,end,countries)
    value=r.ReturnValue.sum()
    a,b,c=st.columns(3)
    a.metric("Negative-line value",money(value)); b.metric("Return-marked invoices",f'{r.InvoiceNo.nunique():,}'); c.metric("Negative value / gross sales",pct(100*value/t["sales"]))
    st.caption("Negative quantity × positive unit price, divided by positive gross sales in the same filters. This is not a confirmed cash refund rate or product-level return rate.")
    if r.empty: st.info("No negative sales lines in this selection.")
    else:
        m=r.assign(Month=r.InvoiceDate.dt.to_period("M").dt.to_timestamp()).groupby("Month",as_index=False).ReturnValue.sum()
        chart(style(px.bar(m,x="Month",y="ReturnValue",title="Monthly negative transaction value",color_discrete_sequence=["#ef7181"]),currency=True))
        g=r.groupby("Country",as_index=False).ReturnValue.sum().sort_values("ReturnValue",ascending=False)
        chart(ranked_bar(g.head(10),"ReturnValue","Country","Markets with negative transaction value",True))
        table(g,{"ReturnValue":"£%.2f"}); download(g,"returns_by_market.csv")

elif page=="Learning & downloads":
    st.subheader("Understand the retail analytics workflow")
    st.write("From Excel transactions to actionable BI: acquire, clean, aggregate, persist, visualize and interpret.")
    st.markdown("**Python / Pandas:** clean and group transactions. **SQLite / SQL:** query analytical tables. **Plotly / Streamlit:** build interactive charts and filters. **GitHub Actions:** automate reproducibility checks.")
    guide=ROOT/"docs"/"LEARNING_GUIDE.md"
    if guide.exists():
        st.markdown(guide.read_text())
        st.download_button("Download learning guide",guide.read_text(),"RetailIQ-learning-guide.md","text/markdown")
    st.markdown("[Dataset](https://archive.ics.uci.edu/dataset/502/online+retail+ii) · [Repository](https://github.com/Himanshusharma000/ecommerce-business-intelligence)")
else:
    st.subheader("Transaction explorer")
    st.caption(f'{len(f):,} positive transaction lines in this selection. Search and download up to 10,000 rows; this does not modify the dataset.')
    query=st.text_input("Search invoices, products or stock codes",placeholder="Enter an invoice number, description or stock code")
    selected=f
    if query:
        mask=selected.InvoiceNo.str.contains(query,case=False,regex=False,na=False)|selected.StockCode.str.contains(query,case=False,regex=False,na=False)|selected.Description.str.contains(query,case=False,regex=False,na=False)
        selected=selected[mask]
    n=st.selectbox("Rows to preview",[100,500,1000,5000,10000],index=1)
    view=selected[["InvoiceDate","InvoiceNo","StockCode","Description","Country","Quantity","UnitPrice","line_value"]].head(n).rename(columns={"line_value":"Gross sales"})
    st.caption(f"{len(selected):,} matching lines; showing {len(view):,}.")
    table(view,{"UnitPrice":"£%.2f","Gross sales":"£%.2f"})
    download(view,"transaction_sample.csv")

st.divider()
st.caption("UCI Online Retail II (Chen, D., 2012) · Historical descriptive analytics · No cost-of-goods, profit, causal or current-market claims.")
