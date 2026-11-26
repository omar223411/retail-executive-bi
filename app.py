from pathlib import Path
import urllib.request
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data"
DATA_FILE = DATA_DIR / "Sample_Superstore.csv"
DATA_URL = "https://raw.githubusercontent.com/mikemooreviz/superstore/master/superstore.csv"

st.set_page_config(page_title="Retail Performance | Executive BI", page_icon="📊", layout="wide")

st.markdown("""
<style>
    .block-container {padding-top: 1.8rem; padding-bottom: 2rem; max-width: 1450px;}
    [data-testid="stMetric"] {background:#ffffff; border:1px solid #e6eaf0; padding:16px 18px; border-radius:12px;}
    [data-testid="stMetricLabel"] p {font-size: .86rem; color:#64748b;}
    [data-testid="stMetricValue"] {font-size:1.7rem; color:#14213d;}
    .insight {background:#eef4ff; border-left:4px solid #356ae6; padding:14px 18px; border-radius:8px; color:#183153;}
    .small-note {color:#64748b; font-size:.85rem;}
    h1, h2, h3 {color:#14213d;}
</style>
""", unsafe_allow_html=True)

@st.cache_data(show_spinner="Loading retail dataset...")
def load_data(path: str) -> pd.DataFrame:
    df = pd.read_csv(path, encoding="latin-1")
    df.columns = [c.strip() for c in df.columns]
    df["Order Date"] = pd.to_datetime(df["Order Date"], errors="coerce")
    df["Ship Date"] = pd.to_datetime(df["Ship Date"], errors="coerce")
    for col in ["Sales", "Profit", "Discount", "Quantity"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    df = df.dropna(subset=["Order Date", "Sales", "Profit", "Region", "Category"])
    df = df.drop_duplicates()
    df["Year"] = df["Order Date"].dt.year.astype(int)
    df["Month"] = df["Order Date"].dt.to_period("M").dt.to_timestamp()
    df["Profit Margin"] = df["Profit"] / df["Sales"].replace(0, pd.NA)
    return df


def ensure_dataset():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    if not DATA_FILE.exists():
        try:
            urllib.request.urlretrieve(DATA_URL, DATA_FILE)
        except Exception as exc:
            st.error("The dataset could not be downloaded. Check your internet connection, then refresh the app.")
            st.caption(f"Download detail: {exc}")
            st.stop()

ensure_dataset()
df = load_data(str(DATA_FILE))

st.title("Retail Performance Dashboard")
st.caption("Executive overview of sales, profitability and customer activity | Sample Superstore dataset, 2014–2018")

# Sidebar filters
st.sidebar.title("Dashboard filters")
st.sidebar.caption("Choose the data you want to explore.")
years = sorted(df["Year"].dropna().unique().tolist())
regions = sorted(df["Region"].dropna().unique().tolist())
categories = sorted(df["Category"].dropna().unique().tolist())
segments = sorted(df["Segment"].dropna().unique().tolist())
selected_years = st.sidebar.multiselect("Order year", years, default=years)
selected_regions = st.sidebar.multiselect("Region", regions, default=regions)
selected_categories = st.sidebar.multiselect("Product category", categories, default=categories)
selected_segments = st.sidebar.multiselect("Customer segment", segments, default=segments)

filtered = df[
    df["Year"].isin(selected_years)
    & df["Region"].isin(selected_regions)
    & df["Category"].isin(selected_categories)
    & df["Segment"].isin(selected_segments)
].copy()

if not selected_years or not selected_regions or not selected_categories or not selected_segments or filtered.empty:
    st.info("No records match the current selection. Select at least one value in each filter to display the dashboard.")
    st.stop()

# KPI calculations
sales = filtered["Sales"].sum()
profit = filtered["Profit"].sum()
margin = (profit / sales * 100) if sales else 0
orders = filtered["Order ID"].nunique()
customers = filtered["Customer ID"].nunique()
previous = df[
    df["Year"].isin([y for y in selected_years if y < min(selected_years)])
    & df["Region"].isin(selected_regions)
    & df["Category"].isin(selected_categories)
    & df["Segment"].isin(selected_segments)
]

st.subheader("Business snapshot")
k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Total sales", f"${sales:,.0f}", help="Sum of sales in the selected records")
k2.metric("Total profit", f"${profit:,.0f}", help="Sum of profit in the selected records")
k3.metric("Profit margin", f"{margin:.1f}%", f"{'Above' if margin >= 12 else 'Below'} 12% reference", delta_color="normal" if margin >= 12 else "inverse")
k4.metric("Orders", f"{orders:,}")
k5.metric("Unique customers", f"{customers:,}")
st.caption("Reference point: 12% profit margin. All figures respond to the sidebar filters.")

# Automated insight
region_profit = filtered.groupby("Region", as_index=False)["Profit"].sum().sort_values("Profit")
category_sales = filtered.groupby("Category")["Sales"].sum().sort_values(ascending=False)
loss_products = filtered.groupby("Sub-Category")["Profit"].sum().sort_values()
insight_parts = []
if not region_profit.empty:
    best_region = region_profit.iloc[-1]
    insight_parts.append(f"{best_region['Region']} is the most profitable region in this selection (${best_region['Profit']:,.0f} profit)")
if not category_sales.empty:
    insight_parts.append(f"{category_sales.index[0]} leads sales (${category_sales.iloc[0]:,.0f})")
if not loss_products.empty and loss_products.iloc[0] < 0:
    insight_parts.append(f"{loss_products.index[0]} is the largest loss-making sub-category (${loss_products.iloc[0]:,.0f})")
if margin < 12:
    insight_parts.append(f"overall margin is {margin:.1f}%, below the 12% reference")
else:
    insight_parts.append(f"overall margin is {margin:.1f}%, meeting the 12% reference")
st.markdown(f"<div class='insight'><b>Automated insight</b><br>{' • '.join(insight_parts)}.</div>", unsafe_allow_html=True)

st.divider()
st.subheader("Sales and profit trends")
monthly = filtered.groupby("Month", as_index=False).agg(Sales=("Sales", "sum"), Profit=("Profit", "sum"))
trend = go.Figure()
trend.add_trace(go.Scatter(x=monthly["Month"], y=monthly["Sales"], mode="lines+markers", name="Sales", line=dict(width=3, color="#356AE6")))
trend.add_trace(go.Scatter(x=monthly["Month"], y=monthly["Profit"], mode="lines+markers", name="Profit", line=dict(width=3, color="#16A085"), yaxis="y2"))
trend.update_layout(template="plotly_white", height=360, margin=dict(l=10,r=10,t=25,b=10), legend=dict(orientation="h", y=1.12),
                    yaxis=dict(title="Sales ($)", gridcolor="#edf0f5"), yaxis2=dict(title="Profit ($)", overlaying="y", side="right", showgrid=False), hovermode="x unified")
st.plotly_chart(trend, use_container_width=True)

left, right = st.columns(2)
with left:
    st.subheader("Regional performance")
    by_region = filtered.groupby("Region", as_index=False).agg(Sales=("Sales", "sum"), Profit=("Profit", "sum"))
    fig_region = px.bar(by_region, x="Region", y=["Sales", "Profit"], barmode="group", template="plotly_white", color_discrete_sequence=["#356AE6", "#16A085"], labels={"value":"Amount ($)", "variable":"Metric"})
    fig_region.update_layout(height=350, margin=dict(l=5,r=5,t=20,b=5), legend_title_text="")
    st.plotly_chart(fig_region, use_container_width=True)
with right:
    st.subheader("Category contribution")
    by_category = filtered.groupby("Category", as_index=False)["Sales"].sum().sort_values("Sales", ascending=True)
    fig_category = px.bar(by_category, x="Sales", y="Category", orientation="h", text_auto=".2s", template="plotly_white", color="Sales", color_continuous_scale=["#b9cdfa", "#244fae"])
    fig_category.update_layout(height=350, margin=dict(l=5,r=5,t=20,b=5), coloraxis_showscale=False, xaxis_title="Sales ($)", yaxis_title="")
    st.plotly_chart(fig_category, use_container_width=True)

st.subheader("Discount and profitability relationship")
scatter_data = filtered.sample(min(len(filtered), 2500), random_state=7) if len(filtered) > 2500 else filtered
fig_scatter = px.scatter(scatter_data, x="Discount", y="Profit", size="Sales", color="Category", hover_data=["Sub-Category", "Region", "Sales"], opacity=.65, template="plotly_white", color_discrete_sequence=["#356AE6", "#16A085", "#F39C42"])
fig_scatter.add_hline(y=0, line_dash="dash", line_color="#9aa4b2")
fig_scatter.update_layout(height=390, margin=dict(l=5,r=5,t=15,b=5), xaxis_title="Discount rate", yaxis_title="Profit ($)")
st.plotly_chart(fig_scatter, use_container_width=True)

st.subheader("Sub-category drilldown")
subcat = filtered.groupby("Sub-Category", as_index=False).agg(Sales=("Sales", "sum"), Profit=("Profit", "sum"), Units=("Quantity", "sum")).sort_values("Profit")
fig_sub = px.bar(subcat, x="Profit", y="Sub-Category", orientation="h", color="Profit", color_continuous_scale=["#d95d5d", "#f2c879", "#16a085"], hover_data=["Sales", "Units"], template="plotly_white")
fig_sub.add_vline(x=0, line_color="#475569")
fig_sub.update_layout(height=480, margin=dict(l=5,r=5,t=15,b=5), coloraxis_showscale=False, xaxis_title="Profit ($)", yaxis_title="")
st.plotly_chart(fig_sub, use_container_width=True)

with st.expander("View filtered records"):
    st.write(f"Showing {len(filtered):,} order lines")
    st.dataframe(filtered, use_container_width=True, hide_index=True)

csv = filtered.to_csv(index=False).encode("utf-8-sig")
st.download_button("Download filtered data (CSV)", data=csv, file_name="filtered_retail_data.csv", mime="text/csv", type="primary")
st.markdown("<p class='small-note'>Data source: Sample Superstore retail dataset. Figures are descriptive and based on the selected records.</p>", unsafe_allow_html=True)
