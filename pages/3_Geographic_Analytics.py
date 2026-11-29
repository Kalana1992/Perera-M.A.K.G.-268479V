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
    page_title="Geographic Analytics",
    page_icon="🌎",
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
def load_data(query, params=None):
    con = get_connection()
    return con.execute(query, params or []).fetchdf()


# ---------------------------------------------------------
# PAGE HEADER
# ---------------------------------------------------------

st.title("Geographic Analytics")
st.caption(
    "Analyse customer distribution, sales revenue "
    "and order performance across Brazilian states."
)

st.divider()


# ---------------------------------------------------------
# LOAD GEOGRAPHIC DATA
# ---------------------------------------------------------

geographic_data = load_data("""
    SELECT
        customer_state,
        unique_customers,
        total_orders,
        purchasing_customers,
        merchandise_revenue,
        freight_revenue,
        total_sales_value,
        average_order_value
    FROM vw_geographic_performance
    ORDER BY total_sales_value DESC
""")

if geographic_data.empty:
    st.warning("No geographic performance data available.")
    st.stop()


# ---------------------------------------------------------
# STATE FILTER
# ---------------------------------------------------------

st.subheader("Geographic Filters")

available_states = sorted(
    geographic_data["customer_state"].unique().tolist()
)

selected_states = st.multiselect(
    "Select Brazilian states",
    options=available_states,
    default=available_states
)

if not selected_states:
    st.warning("Please select at least one state.")
    st.stop()

filtered_data = geographic_data[
    geographic_data["customer_state"].isin(selected_states)
].copy()


# ---------------------------------------------------------
# GEOGRAPHIC KPI INDICATORS
# ---------------------------------------------------------

st.subheader("Geographic Performance Indicators")

state_placeholders = ", ".join(
    ["?"] * len(selected_states)
)

customer_count_query = f"""
    SELECT COUNT(DISTINCT customer_unique_id) AS total_customers
    FROM customers
    WHERE customer_state IN ({state_placeholders})
"""

customer_count_data = load_data(
    customer_count_query,
    selected_states
)

total_customers = int(
    customer_count_data.loc[0, "total_customers"]
)

total_orders = filtered_data["total_orders"].sum()
total_revenue = filtered_data["total_sales_value"].sum()

average_order_value = (
    total_revenue / total_orders
    if total_orders > 0
    else 0
)

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Total Customers",
    f"{total_customers:,.0f}"
)

col2.metric(
    "Total Orders",
    f"{total_orders:,.0f}"
)

col3.metric(
    "Total Sales Revenue",
    f"R$ {total_revenue:,.2f}"
)

col4.metric(
    "Average Order Value",
    f"R$ {average_order_value:,.2f}"
)

st.divider()


# ---------------------------------------------------------
# CUSTOMER DISTRIBUTION
# ---------------------------------------------------------

st.subheader("Customer Distribution by State")

customer_data = filtered_data.sort_values(
    "unique_customers",
    ascending=False
)

fig_customers = px.bar(
    customer_data,
    x="customer_state",
    y="unique_customers",
    title="Unique Customers by Brazilian State",
    labels={
        "customer_state": "Brazilian State",
        "unique_customers": "Unique Customers"
    },
    text_auto=True
)

st.plotly_chart(
    fig_customers,
    width="stretch"
)

st.divider()


# ---------------------------------------------------------
# SALES REVENUE BY STATE
# ---------------------------------------------------------

st.subheader("Sales Revenue by State")

revenue_data = filtered_data.sort_values(
    "total_sales_value",
    ascending=False
)

fig_revenue = px.bar(
    revenue_data,
    x="customer_state",
    y="total_sales_value",
    title="Total Sales Revenue by Brazilian State",
    labels={
        "customer_state": "Brazilian State",
        "total_sales_value": "Sales Revenue (BRL)"
    }
)

fig_revenue.update_layout(
    yaxis_tickprefix="R$ ",
    yaxis_tickformat=",.0f"
)

st.plotly_chart(
    fig_revenue,
    width="stretch"
)

st.divider()


# ---------------------------------------------------------
# ORDER VOLUME BY STATE
# ---------------------------------------------------------

st.subheader("Order Volume by State")

order_data = filtered_data.sort_values(
    "total_orders",
    ascending=False
)

fig_orders = px.bar(
    order_data,
    x="customer_state",
    y="total_orders",
    title="Total Orders by Brazilian State",
    labels={
        "customer_state": "Brazilian State",
        "total_orders": "Total Orders"
    },
    text_auto=True
)

st.plotly_chart(
    fig_orders,
    width="stretch"
)

st.divider()


# ---------------------------------------------------------
# CUSTOMER AND REVENUE COMPARISON
# ---------------------------------------------------------

st.subheader("Customer and Revenue Comparison")

fig_comparison = px.scatter(
    filtered_data,
    x="unique_customers",
    y="total_sales_value",
    size="total_orders",
    color="customer_state",
    hover_name="customer_state",
    title="Customer Base vs Sales Revenue by State",
    labels={
        "unique_customers": "Unique Customers",
        "total_sales_value": "Sales Revenue (BRL)",
        "total_orders": "Total Orders",
        "customer_state": "State"
    }
)

fig_comparison.update_layout(
    yaxis_tickprefix="R$ ",
    yaxis_tickformat=",.0f"
)

st.plotly_chart(
    fig_comparison,
    width="stretch"
)

st.divider()


# ---------------------------------------------------------
# GEOGRAPHIC PERFORMANCE TABLE
# ---------------------------------------------------------

st.subheader("Detailed Geographic Performance")

display_data = filtered_data.rename(
    columns={
        "customer_state": "Brazilian State",
        "unique_customers": "Unique Customers",
        "total_orders": "Total Orders",
        "purchasing_customers": "Purchasing Customers",
        "merchandise_revenue": "Merchandise Revenue (BRL)",
        "freight_revenue": "Freight Revenue (BRL)",
        "total_sales_value": "Total Sales Revenue (BRL)",
        "average_order_value": "Average Order Value (BRL)"
    }
)

st.dataframe(
    display_data,
    hide_index=True,
    width="stretch"
)

st.success(
    "Geographic Analytics page loaded successfully."
)
