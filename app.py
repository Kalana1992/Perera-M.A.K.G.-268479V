from pathlib import Path

import duckdb
import pandas as pd
import plotly.express as px
import streamlit as st


# ---------------------------------------------------------
# PROJECT CONFIGURATION
# ---------------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent
DATABASE_PATH = PROJECT_ROOT / "database" / "ecommerce.duckdb"

st.set_page_config(
    page_title="E-Commerce BI & Decision Support System",
    page_icon="📊",
    layout="wide"
)


# ---------------------------------------------------------
# DATABASE CONNECTION
# ---------------------------------------------------------

@st.cache_resource
def get_connection():
    if not DATABASE_PATH.exists():
        raise FileNotFoundError(
            f"DuckDB database not found: {DATABASE_PATH}"
        )

    return duckdb.connect(
        str(DATABASE_PATH),
        read_only=True
    )


@st.cache_data(ttl=300)
def load_data(query):
    con = get_connection()
    return con.execute(query).fetchdf()


# ---------------------------------------------------------
# APPLICATION HEADER
# ---------------------------------------------------------

st.title("E-Commerce Business Intelligence & DSS")
st.caption(
    "Sales Performance | Delivery Operations | "
    "Geographic Insights | Predictive Analytics"
)

st.divider()


# ---------------------------------------------------------
# EXECUTIVE KPI SECTION
# ---------------------------------------------------------

st.subheader("Executive Overview")

try:
    kpis = load_data(
        "SELECT * FROM vw_executive_kpis"
    )

    if kpis.empty:
        st.warning("No executive KPI data available.")
        st.stop()

    kpi = kpis.iloc[0]

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total Orders",
        f"{kpi['total_orders']:,.0f}"
    )

    col2.metric(
        "Total Sales",
        f"R$ {kpi['total_sales']:,.2f}"
    )

    col3.metric(
        "Average Order Value",
        f"R$ {kpi['average_order_value']:,.2f}"
    )

    col4.metric(
        "Late Delivery Rate",
        f"{kpi['late_delivery_percentage']:.2f}%"
    )

    col5, col6, col7, col8 = st.columns(4)

    col5.metric(
        "Unique Customers",
        f"{kpi['unique_customers']:,.0f}"
    )

    col6.metric(
        "Total Sellers",
        f"{kpi['total_sellers']:,.0f}"
    )

    col7.metric(
        "Total Products",
        f"{kpi['total_products']:,.0f}"
    )

    col8.metric(
        "Average Review Score",
        f"{kpi['average_review_score']:.2f} / 5"
    )

    st.divider()


    # -----------------------------------------------------
    # SALES PERFORMANCE
    # -----------------------------------------------------

    st.subheader("Sales Performance")

    monthly_sales = load_data("""
        SELECT
            sales_month,
            total_orders,
            total_sales,
            month_coverage_status
        FROM vw_monthly_sales_performance
        ORDER BY sales_month
    """)

    # Exclude partial months from the trend to avoid
    # comparing incomplete periods with full months.

    complete_months = monthly_sales[
        monthly_sales["month_coverage_status"] == "FULL_MONTH"
    ].copy()

    if not complete_months.empty:

        fig_sales = px.line(
            complete_months,
            x="sales_month",
            y="total_sales",
            markers=True,
            title="Monthly Sales Revenue Trend",
            labels={
                "sales_month": "Month",
                "total_sales": "Sales Revenue (BRL)"
            }
        )

        fig_sales.update_layout(
            hovermode="x unified",
            yaxis_tickprefix="R$ ",
            yaxis_tickformat=",.0f"
        )

        st.plotly_chart(
            fig_sales,
            use_container_width=True
        )

    else:
        st.info("No complete monthly sales records available.")

    st.caption(
        "Partial months are excluded from the monthly revenue "
        "trend to maintain fair period comparisons."
    )

    st.divider()


    # -----------------------------------------------------
    # DELIVERY PERFORMANCE
    # -----------------------------------------------------

    st.subheader("Delivery Performance")

    delivery_data = load_data("""
        SELECT
            delivery_status,
            COUNT(*) AS total_orders
        FROM vw_delivery_performance
        GROUP BY delivery_status
        ORDER BY total_orders DESC
    """)

    delivery_data["delivery_status"] = (
        delivery_data["delivery_status"]
        .replace({
            "ON_TIME_OR_EARLY": "On Time / Early",
            "LATE": "Late"
        })
    )

    fig_delivery = px.pie(
        delivery_data,
        names="delivery_status",
        values="total_orders",
        hole=0.55,
        title="Delivery Status Distribution"
    )

    fig_delivery.update_traces(
        textposition="inside",
        textinfo="percent+label"
    )

    st.plotly_chart(
        fig_delivery,
        use_container_width=True
    )

    st.caption(
        "Delivery performance is calculated from the "
        "existing analytical delivery view."
    )

    st.divider()

    st.success(
        "Executive Overview loaded successfully from DuckDB."
    )

except Exception as error:
    st.error(f"Application error: {error}")
    st.exception(error)
