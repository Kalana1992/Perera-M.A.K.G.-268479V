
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
    page_title="Delivery Analytics",
    page_icon="🚚",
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

st.title("Delivery & Operational Analytics")

st.caption(
    "Monitor delivery efficiency, late deliveries "
    "and geographic operational performance."
)

st.divider()


# ---------------------------------------------------------
# DELIVERY KPI INDICATORS
# ---------------------------------------------------------

st.subheader("Delivery Performance Indicators")

delivery_kpis = load_data("""
    SELECT
        COUNT(DISTINCT order_id) AS total_delivered_orders,
        AVG(delivery_duration_days) AS avg_delivery_days,
        AVG(late_delivery_flag) * 100 AS late_delivery_rate
    FROM vw_delivery_performance
""")

kpi = delivery_kpis.iloc[0]

col1, col2, col3 = st.columns(3)

col1.metric(
    "Total Delivered Orders",
    f"{kpi['total_delivered_orders']:,.0f}"
)

col2.metric(
    "Average Delivery Duration",
    f"{kpi['avg_delivery_days']:.2f} days"
)

col3.metric(
    "Late Delivery Rate",
    f"{kpi['late_delivery_rate']:.2f}%"
)

st.divider()


# ---------------------------------------------------------
# DELIVERY STATUS DISTRIBUTION
# ---------------------------------------------------------

st.subheader("Delivery Status Distribution")

delivery_status = load_data("""
    SELECT
        delivery_status,
        COUNT(*) AS total_orders
    FROM vw_delivery_performance
    GROUP BY delivery_status
    ORDER BY total_orders DESC
""")

delivery_status["delivery_status"] = (
    delivery_status["delivery_status"].replace({
        "ON_TIME_OR_EARLY": "On Time / Early",
        "LATE": "Late"
    })
)

fig_status = px.pie(
    delivery_status,
    names="delivery_status",
    values="total_orders",
    hole=0.55,
    title="Delivery Status Distribution"
)

fig_status.update_traces(
    textposition="inside",
    textinfo="percent+label"
)

st.plotly_chart(
    fig_status,
    width="stretch"
)

st.divider()


# ---------------------------------------------------------
# AVERAGE DELIVERY DURATION BY STATUS
# ---------------------------------------------------------

st.subheader("Delivery Duration Analysis")

duration_data = load_data("""
    SELECT
        delivery_status,
        AVG(delivery_duration_days) AS average_delivery_days
    FROM vw_delivery_performance
    GROUP BY delivery_status
    ORDER BY average_delivery_days
""")

duration_data["delivery_status"] = (
    duration_data["delivery_status"].replace({
        "ON_TIME_OR_EARLY": "On Time / Early",
        "LATE": "Late"
    })
)

fig_duration = px.bar(
    duration_data,
    x="delivery_status",
    y="average_delivery_days",
    text_auto=".2f",
    title="Average Delivery Duration by Status",
    labels={
        "delivery_status": "Delivery Status",
        "average_delivery_days": "Average Delivery Duration (Days)"
    }
)

st.plotly_chart(
    fig_duration,
    width="stretch"
)

st.divider()


# ---------------------------------------------------------
# MONTHLY LATE DELIVERY TREND
# ---------------------------------------------------------

st.subheader("Monthly Late Delivery Trend")

monthly_delivery = load_data("""
    SELECT
        DATE_TRUNC(
            'month',
            order_purchase_timestamp
        ) AS purchase_month,
        COUNT(*) AS total_orders,
        AVG(late_delivery_flag) * 100 AS late_delivery_rate
    FROM vw_delivery_performance
    GROUP BY purchase_month
    HAVING COUNT(*) >= 100
    ORDER BY purchase_month
""")

fig_monthly_late = px.line(
    monthly_delivery,
    x="purchase_month",
    y="late_delivery_rate",
    markers=True,
    title="Monthly Late Delivery Rate",
    labels={
        "purchase_month": "Purchase Month",
        "late_delivery_rate": "Late Delivery Rate (%)"
    }
)

fig_monthly_late.update_layout(
    yaxis_ticksuffix="%"
)

st.plotly_chart(
    fig_monthly_late,
    width="stretch"
)

st.caption(
    "Months with fewer than 100 orders are excluded "
    "to reduce the effect of very small samples."
)

st.divider()


# ---------------------------------------------------------
# STATE-LEVEL LATE DELIVERY PERFORMANCE
# ---------------------------------------------------------

st.subheader("Geographic Delivery Performance")

state_delivery = load_data("""
    SELECT
        customer_state,
        COUNT(DISTINCT order_id) AS total_orders,
        SUM(late_delivery_flag) AS late_orders,
        AVG(late_delivery_flag) * 100 AS late_delivery_rate
    FROM vw_delivery_geographic_performance
    GROUP BY customer_state
    HAVING COUNT(DISTINCT order_id) >= 100
    ORDER BY late_delivery_rate DESC
    LIMIT 10
""")

fig_states = px.bar(
    state_delivery.sort_values("late_delivery_rate"),
    x="late_delivery_rate",
    y="customer_state",
    orientation="h",
    text_auto=".2f",
    title="Top 10 Brazilian States by Late Delivery Rate",
    labels={
        "customer_state": "Brazilian State",
        "late_delivery_rate": "Late Delivery Rate (%)"
    },
    hover_data=[
        "total_orders",
        "late_orders"
    ]
)

fig_states.update_layout(
    xaxis_ticksuffix="%",
    yaxis_title=""
)

st.plotly_chart(
    fig_states,
    width="stretch"
)

st.caption(
    "Only states with at least 100 delivered orders "
    "are included in this comparison."
)

st.divider()


# ---------------------------------------------------------
# STATE-LEVEL DELIVERY DETAIL TABLE
# ---------------------------------------------------------

st.subheader("State-Level Delivery Performance Details")

display_states = state_delivery[[
    "customer_state",
    "total_orders",
    "late_orders",
    "late_delivery_rate"
]].copy()

# Combine total orders and late orders
display_states["Orders (Late)"] = display_states.apply(
    lambda row: (
        f"{int(row['total_orders']):,} "
        f"({int(row['late_orders']):,})"
    ),
    axis=1
)

# Format late-delivery percentage
display_states["Late Rate"] = (
    display_states["late_delivery_rate"].map(
        lambda value: f"{value:.2f}%"
    )
)

# Prepare compact display columns
display_states = display_states[[
    "customer_state",
    "Orders (Late)",
    "Late Rate"
]].rename(columns={
    "customer_state": "Brazilian State"
})

# Display the complete state-level table
st.table(display_states)


# ---------------------------------------------------------
# SUCCESS MESSAGE
# ---------------------------------------------------------

st.success(
    "Delivery Analytics page loaded successfully."
)
