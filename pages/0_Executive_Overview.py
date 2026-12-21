
from pathlib import Path

import duckdb
import pandas as pd
import plotly.express as px
import streamlit as st

from src.ui.theme import apply_global_styles


# =========================================================
# PROJECT CONFIGURATION
# =========================================================

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATABASE_PATH = PROJECT_ROOT / "database" / "ecommerce.duckdb"

NAVY = "#142B4A"
TEAL = "#167D8D"
AMBER = "#E8A23A"
GREEN = "#27866D"
RED = "#D9534F"
MUTED = "#64748B"

st.set_page_config(
    page_title="E-Commerce BI & Decision Support System",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

apply_global_styles()


# =========================================================
# APPLICATION BRANDING
# =========================================================

LOGO_PATH = PROJECT_ROOT / "assets" / "logo.png"

if LOGO_PATH.exists():

    st.logo(
        str(LOGO_PATH),
        size="large"
    )

    # =====================================================
    # SIDEBAR LOGO DESIGN
    # =====================================================

    st.markdown(
        """
        <style>

        /* Create a larger sidebar header */
        [data-testid="stSidebarHeader"] {
            position: relative !important;
            height: 250px !important;
            min-height: 250px !important;
        }

        /* Centre and enlarge the actual logo image */
        [data-testid="stSidebarHeader"] img {
            position: absolute !important;
            width: 190px !important;
            height: 190px !important;
            max-width: 190px !important;
            object-fit: contain !important;
            left: 50% !important;
            top: 50% !important;
            transform: translate(-50%, -50%) !important;
            margin: 0 !important;
        }

        </style>
        """,
        unsafe_allow_html=True
    )

else:
    st.warning("Application logo not found.")

# =========================================================
# DATABASE CONNECTION
# =========================================================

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


# =========================================================
# PLOTLY THEME
# =========================================================

def apply_chart_theme(fig, height=420):
    fig.update_layout(
        template="plotly_white",
        height=height,
        font=dict(
            family="Arial, sans-serif",
            color=NAVY,
            size=12
        ),
        title=dict(
            font=dict(
                size=18,
                color=NAVY
            ),
            x=0.02,
            xanchor="left"
        ),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(
            l=25,
            r=25,
            t=65,
            b=35
        ),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1
        ),
        hoverlabel=dict(
            bgcolor="white",
            font_color=NAVY
        )
    )

    fig.update_xaxes(
        showgrid=False,
        linecolor="#E2E8F0",
        tickfont=dict(color=MUTED)
    )

    fig.update_yaxes(
        gridcolor="#EDF1F5",
        zeroline=False,
        tickfont=dict(color=MUTED)
    )

    return fig


# =========================================================
# APPLICATION HEADER
# =========================================================

st.markdown(
    """
    <div style="
        background: linear-gradient(115deg, #142B4A, #167D8D);
        padding: 28px 32px;
        border-radius: 14px;
        margin-bottom: 24px;
    ">
        <div style="
            color: #BDE9E8;
            font-size: 12px;
            font-weight: 700;
            letter-spacing: 2px;
            text-transform: uppercase;
            margin-bottom: 8px;
        ">
            BUSINESS INTELLIGENCE & ANALYTICS
        </div>
        <div style="
            color: white;
            font-size: 28px;
            font-weight: 750;
            line-height: 1.3;
        ">
            E-Commerce Business Intelligence & DSS
        </div>
        <div style="
            color: #E1F1F3;
            font-size: 14px;
            margin-top: 9px;
        ">
            Sales Performance &nbsp; | &nbsp;
            Delivery Operations &nbsp; | &nbsp;
            Geographic Insights &nbsp; | &nbsp;
            Predictive Analytics
        </div>
    </div>
    """,
    unsafe_allow_html=True
)


# =========================================================
# EXECUTIVE OVERVIEW
# =========================================================

st.subheader("Executive Overview")

st.caption(
    "A consolidated view of sales performance, "
    "customer activity and delivery operations."
)

try:

    kpis = load_data(
        "SELECT * FROM vw_executive_kpis"
    )

    if kpis.empty:
        st.warning("No executive KPI data available.")
        st.stop()

    kpi = kpis.iloc[0]

    # -----------------------------------------------------
    # PRIMARY KPI CARDS
    # -----------------------------------------------------

    st.markdown("#### Business Performance")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total Orders",
        f"{kpi['total_orders']:,.0f}",
        help="Total orders recorded in the analytical database."
    )

    col2.metric(
        "Total Sales",
        f"R$ {kpi['total_sales']:,.2f}",
        help="Total sales value in Brazilian Real."
    )

    col3.metric(
        "Average Order Value",
        f"R$ {kpi['average_order_value']:,.2f}",
        help="Average sales value per order."
    )

    col4.metric(
        "Late Delivery Rate",
        f"{kpi['late_delivery_percentage']:.2f}%",
        help="Percentage of delivered orders classified as late."
    )

    st.markdown("#### Customer & Business Overview")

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

    # =====================================================
    # SALES PERFORMANCE
    # =====================================================

    st.subheader("Sales Performance")

    st.caption(
        "Historical monthly revenue performance using complete "
        "calendar months."
    )

    monthly_sales = load_data("""
        SELECT
            sales_month,
            total_orders,
            total_sales,
            month_coverage_status
        FROM vw_monthly_sales_performance
        ORDER BY sales_month
    """)

    if not monthly_sales.empty:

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

            fig_sales.update_traces(
                line=dict(
                    color=TEAL,
                    width=3
                ),
                marker=dict(
                    color=AMBER,
                    size=8,
                    line=dict(
                        color="white",
                        width=1.5
                    )
                ),
                hovertemplate=(
                    "<b>%{x|%b %Y}</b><br>"
                    "Revenue: R$ %{y:,.2f}"
                    "<extra></extra>"
                )
            )

            apply_chart_theme(fig_sales, height=430)

            fig_sales.update_layout(
                hovermode="x unified",
                yaxis_tickprefix="R$ ",
                yaxis_tickformat=",.0f"
            )

            st.plotly_chart(
                fig_sales,
                width="stretch"
            )

            st.caption(
                "Partial months are excluded from this trend "
                "to ensure fair period comparisons."
            )

        else:
            st.info(
                "No complete monthly sales records are available."
            )

    else:
        st.info("No monthly sales data available.")

    st.divider()

    # =====================================================
    # DELIVERY PERFORMANCE
    # =====================================================

    st.subheader("Delivery Performance")

    st.caption(
        "Distribution of delivered orders according to "
        "their historical delivery status."
    )

    delivery_data = load_data("""
        SELECT
            delivery_status,
            COUNT(*) AS total_orders
        FROM vw_delivery_performance
        GROUP BY delivery_status
        ORDER BY total_orders DESC
    """)

    if not delivery_data.empty:

        delivery_data["delivery_status"] = (
            delivery_data["delivery_status"]
            .replace({
                "ON_TIME_OR_EARLY": "On Time / Early",
                "LATE": "Late"
            })
        )

        color_map = {
            "On Time / Early": GREEN,
            "Late": RED
        }

        fig_delivery = px.pie(
            delivery_data,
            names="delivery_status",
            values="total_orders",
            hole=0.62,
            title="Delivery Status Distribution",
            color="delivery_status",
            color_discrete_map=color_map
        )

        fig_delivery.update_traces(
            textposition="inside",
            textinfo="percent+label",
            marker=dict(
                line=dict(
                    color="white",
                    width=3
                )
            ),
            hovertemplate=(
                "<b>%{label}</b><br>"
                "Orders: %{value:,.0f}<br>"
                "Share: %{percent}"
                "<extra></extra>"
            )
        )

        apply_chart_theme(fig_delivery, height=430)

        fig_delivery.update_layout(
            showlegend=True,
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=1.02,
                xanchor="center",
                x=0.5
            )
        )

        st.plotly_chart(
            fig_delivery,
            width="stretch"
        )

        st.caption(
            "Delivery performance is calculated from the "
            "existing analytical delivery view. "
            "This represents historical delivery outcomes, "
            "not live carrier tracking."
        )

    else:
        st.info("No delivery status records available.")

    st.divider()

    # =====================================================
    # APPLICATION STATUS
    # =====================================================

    st.markdown(
        """
        <div style="
            background: #EAF5F1;
            border: 1px solid #C9E5D9;
            border-radius: 9px;
            padding: 13px 18px;
            color: #22634F;
            font-size: 13px;
        ">
            <b>System status:</b>
            Executive Overview data loaded successfully from DuckDB.
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown(
        """
        <div style="
            text-align: center;
            color: #64748B;
            font-size: 11px;
            padding: 25px 0 5px 0;
        ">
            CS5998 Capstone Project
            &nbsp; | &nbsp;
            E-Commerce Business Intelligence & Decision Support System
        </div>
        """,
        unsafe_allow_html=True
    )

except Exception as error:

    st.error(
        f"Unable to load the Executive Overview: {error}"
    )

    st.exception(error)
