from pathlib import Path

import duckdb
import plotly.express as px
import streamlit as st


# ---------------------------------------------------------
# PROJECT CONFIGURATION
# ---------------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATABASE_PATH = PROJECT_ROOT / "database" / "ecommerce.duckdb"

st.set_page_config(
    page_title="Sales Analytics",
    page_icon="💰",
    layout="wide"
)


# ---------------------------------------------------------
# DATABASE CONNECTION
# ---------------------------------------------------------

@st.cache_resource
def get_connection():
    return duckdb.connect(
        str(DATABASE_PATH),
        read_only=True
    )


@st.cache_data(ttl=300)
def load_data(query):
    con = get_connection()
    return con.execute(query).fetchdf()


# ---------------------------------------------------------
# PAGE HEADER
# ---------------------------------------------------------

st.title("Sales Analytics")
st.caption(
    "Analyse revenue trends, product categories "
    "and geographic sales performance."
)

st.divider()


# ---------------------------------------------------------
# SALES KPIs
# ---------------------------------------------------------

st.subheader("Sales Performance Indicators")

sales_kpis = load_data("""
    SELECT
        SUM(total_sales) AS total_revenue,
        SUM(total_orders) AS total_orders,
        SUM(total_items) AS total_items
    FROM vw_monthly_sales_performance
    WHERE month_coverage_status = 'FULL_MONTH'
""")

kpi = sales_kpis.iloc[0]

col1, col2, col3 = st.columns(3)

col1.metric(
    "Sales Revenue (Complete Months)",
    f"R$ {kpi['total_revenue']:,.2f}"
)

col2.metric(
    "Orders (Complete Months)",
    f"{kpi['total_orders']:,.0f}"
)

col3.metric(
    "Items Sold (Complete Months)",
    f"{kpi['total_items']:,.0f}"
)

st.caption(
    "These indicators exclude partial months to ensure "
    "consistent reporting periods."
)

st.divider()


# ---------------------------------------------------------
# MONTHLY SALES TREND
# ---------------------------------------------------------

st.subheader("Monthly Sales Performance")

monthly_sales = load_data("""
    SELECT
        sales_month,
        total_orders,
        total_sales,
        merchandise_revenue,
        freight_revenue,
        month_coverage_status
    FROM vw_monthly_sales_performance
    WHERE month_coverage_status = 'FULL_MONTH'
    ORDER BY sales_month
""")

fig_monthly = px.line(
    monthly_sales,
    x="sales_month",
    y="total_sales",
    markers=True,
    title="Monthly Sales Revenue",
    labels={
        "sales_month": "Month",
        "total_sales": "Revenue (BRL)"
    }
)

fig_monthly.update_layout(
    hovermode="x unified",
    yaxis_tickprefix="R$ ",
    yaxis_tickformat=",.0f"
)

st.plotly_chart(
    fig_monthly,
    width="stretch"
)

st.divider()


# ---------------------------------------------------------
# PRODUCT CATEGORY PERFORMANCE
# ---------------------------------------------------------

st.subheader("Product Category Performance")

category_data = load_data("""
    SELECT
        product_category_english,
        total_products,
        total_orders,
        total_items,
        merchandise_revenue,
        freight_revenue,
        total_sales_value,
        average_item_price
    FROM vw_category_performance
    ORDER BY total_sales_value DESC
""")

top_categories = category_data.head(10)

fig_category = px.bar(
    top_categories.sort_values("total_sales_value"),
    x="total_sales_value",
    y="product_category_english",
    orientation="h",
    title="Top 10 Product Categories by Sales Revenue",
    labels={
        "total_sales_value": "Sales Revenue (BRL)",
        "product_category_english": "Product Category"
    }
)

fig_category.update_layout(
    xaxis_tickprefix="R$ ",
    xaxis_tickformat=",.0f",
    yaxis_title=""
)

st.plotly_chart(
    fig_category,
    width="stretch"
)

st.divider()


# ---------------------------------------------------------
# GEOGRAPHIC SALES PERFORMANCE
# ---------------------------------------------------------

st.subheader("Geographic Sales Performance")

geographic_data = load_data("""
    SELECT
        customer_state,
        unique_customers,
        total_orders,
        merchandise_revenue,
        freight_revenue,
        total_sales_value,
        average_order_value
    FROM vw_geographic_performance
    ORDER BY total_sales_value DESC
""")

top_states = geographic_data.head(10)

fig_states = px.bar(
    top_states.sort_values("total_sales_value"),
    x="total_sales_value",
    y="customer_state",
    orientation="h",
    title="Top 10 Brazilian States by Sales Revenue",
    labels={
        "total_sales_value": "Sales Revenue (BRL)",
        "customer_state": "Brazilian State"
    }
)

fig_states.update_layout(
    xaxis_tickprefix="R$ ",
    xaxis_tickformat=",.0f",
    yaxis_title=""
)

st.plotly_chart(
    fig_states,
    width="stretch"
)

st.divider()


# ---------------------------------------------------------
# CATEGORY DETAIL TABLE
# ---------------------------------------------------------

st.subheader("Detailed Category Performance")

display_categories = category_data.rename(
    columns={
        "product_category_english": "Product Category",
        "total_products": "Products",
        "total_orders": "Orders",
        "total_items": "Items Sold",
        "merchandise_revenue": "Merchandise Revenue (BRL)",
        "freight_revenue": "Freight Revenue (BRL)",
        "total_sales_value": "Total Sales (BRL)",
        "average_item_price": "Average Item Price (BRL)"
    }
)

st.dataframe(
    display_categories,
    hide_index=True,
    width="stretch"
)

st.success("Sales Analytics page loaded successfully.")
