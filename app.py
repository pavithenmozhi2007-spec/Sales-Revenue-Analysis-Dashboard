
import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="Sales Dashboard",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Sales & Revenue Analysis Dashboard")

st.markdown("""
<style>
.main {
    background-color: #f5f7fb;
}

[data-testid="stMetric"] {
    background-color: white;
    padding: 20px;
    border-radius: 12px;
    border: 1px solid #dddddd;
}

h1 {
    color: #1f4e79;
}
</style>
""", unsafe_allow_html=True)


df = pd.read_csv("sales_data.csv")
df["Date"] = pd.to_datetime(df["Date"])
df["Revenue"] = df["Quantity"] * df["Price"]

# SIDEBAR FILTERS
st.sidebar.header("Dashboard Filters")

regions = ["All"] + sorted(df["Region"].unique().tolist())
categories = ["All"] + sorted(df["Category"].unique().tolist())

selected_region = st.sidebar.selectbox(
    "Select Region",
    regions
)

selected_category = st.sidebar.selectbox(
    "Select Category",
    categories
)

# FILTER DATA
filtered_df = df.copy()

if selected_region != "All":
    filtered_df = filtered_df[
        filtered_df["Region"] == selected_region
    ]

if selected_category != "All":
    filtered_df = filtered_df[
        filtered_df["Category"] == selected_category
    ]

# DATE FILTER
st.sidebar.subheader("Date Filter")

start_date = st.sidebar.date_input(
    "Start Date",
    value=df["Date"].min().date()
)

end_date = st.sidebar.date_input(
    "End Date",
    value=df["Date"].max().date()
)

if start_date > end_date:
    st.sidebar.error("Start Date must be before End Date")
    st.stop()

filtered_df = filtered_df[
    (filtered_df["Date"].dt.date >= start_date) &
    (filtered_df["Date"].dt.date <= end_date)
]


# KPI CARDS
st.subheader("Sales Overview")

col1, col2, col3 = st.columns(3)

col1.metric(
    "Total Sales",
    filtered_df["Quantity"].sum()
)

col2.metric(
    "Total Revenue",
    f"₹{filtered_df['Revenue'].sum():,.0f}"
)

col3.metric(
    "Total Orders",
    filtered_df["Order_ID"].nunique()
)

st.divider()

# MONTHLY REVENUE
st.subheader("Monthly Revenue Trend")

monthly = (
    filtered_df.groupby(
        filtered_df["Date"].dt.to_period("M")
    )["Revenue"].sum().reset_index()
)

monthly["Month"] = monthly["Date"].astype(str)

fig1 = px.line(
    monthly,
    x="Month",
    y="Revenue",
    markers=True,
    title="Monthly Revenue"
)

st.plotly_chart(fig1, use_container_width=True)

# CATEGORY CHART
st.subheader("Category-wise Revenue")

category = filtered_df.groupby(
    "Category"
)["Revenue"].sum().reset_index()

fig2 = px.bar(
    category,
    x="Category",
    y="Revenue",
    color="Category",
    title="Revenue by Category"
)

st.plotly_chart(fig2, use_container_width=True)

# TOP PRODUCTS
st.subheader("Top 5 Products")

products = filtered_df.groupby(
    "Product"
)["Revenue"].sum().reset_index()

products = products.sort_values(
    "Revenue", ascending=False
).head(5)

fig3 = px.bar(
    products,
    x="Product",
    y="Revenue",
    title="Top Performing Products"
)

st.plotly_chart(fig3, use_container_width=True)

# DATA TABLE
st.subheader("Filtered Sales Data")

st.dataframe(filtered_df)

# DOWNLOAD FILTERED DATA

st.subheader("Download Sales Report")

csv = filtered_df.to_csv(index=False).encode("utf-8")

st.download_button(
    label="📥 Download Sales Report",
    data=csv,
    file_name="sales_report.csv",
    mime="text/csv"
)


