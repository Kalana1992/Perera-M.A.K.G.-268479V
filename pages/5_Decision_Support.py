from pathlib import Path

import duckdb
import pandas as pd
import plotly.express as px
import streamlit as st


# ---------------------------------------------------------
# PROJECT CONFIGURATION
# ---------------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATABASE_PATH = PROJECT_ROOT / "database" / "ecommerce.duckdb"

st.set_page_config(
    page_title="Decision Support",
    page_icon="🎯",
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
    return get_connection().execute(query).fetchdf()


# ---------------------------------------------------------
# PAGE HEADER
# ---------------------------------------------------------

st.title("Management Decision Support")

st.caption(
    "Monitor operational risks, identify performance priorities "
    "and support evidence-based management decisions."
)

st.info(
    "This dashboard uses historical Olist data. "
    "Recommendations are analytical decision-support suggestions, "
    "not automated operational decisions."
)

st.divider()


# ---------------------------------------------------------
# EXECUTIVE RISK OVERVIEW
# ---------------------------------------------------------

st.subheader("Executive Risk Overview")

executive_data = load_data("""
    SELECT
        total_orders,
        total_sales,
        late_delivery_percentage,
        average_review_score,
        total_sellers,
        unique_customers
    FROM vw_executive_kpis
""")

kpi = executive_data.iloc[0]

col1, col2, col3 = st.columns(3)

col1.metric(
    "Total Orders",
    f"{kpi['total_orders']:,.0f}"
)

col2.metric(
    "Total Sales",
    f"R$ {kpi['total_sales']:,.2f}"
)

col3.metric(
    "Late Delivery Rate",
    f"{kpi['late_delivery_percentage']:.2f}%"
)

col1, col2, col3 = st.columns(3)

col1.metric(
    "Average Review Score",
    f"{kpi['average_review_score']:.2f} / 5"
)

col2.metric(
    "Total Customers",
    f"{kpi['unique_customers']:,.0f}"
)

col3.metric(
    "Total Sellers",
    f"{kpi['total_sellers']:,.0f}"
)

overall_late_rate = float(kpi["late_delivery_percentage"])

st.divider()


# ---------------------------------------------------------
# GEOGRAPHIC DELIVERY RISK PRIORITIES
# ---------------------------------------------------------

st.subheader("Geographic Risk Prioritisation")

st.caption(
    "States are ranked by late-delivery rate. "
    "Only states with at least 100 delivered orders are included."
)

state_data = load_data("""
    SELECT
        customer_state,
        COUNT(DISTINCT order_id) AS total_orders,
        SUM(late_delivery_flag) AS late_orders,
        AVG(late_delivery_flag) * 100 AS late_rate
    FROM vw_delivery_geographic_performance
    GROUP BY customer_state
    HAVING COUNT(DISTINCT order_id) >= 100
    ORDER BY late_rate DESC
""")

state_data["late_rate"] = state_data["late_rate"].round(2)

col1, col2 = st.columns([1.5, 1])

with col1:
    fig_states = px.bar(
        state_data.head(10).sort_values("late_rate"),
        x="late_rate",
        y="customer_state",
        orientation="h",
        text="late_rate",
        title="Top 10 States by Late-Delivery Rate",
        labels={
            "customer_state": "Customer State",
            "late_rate": "Late Delivery Rate (%)"
        }
    )

    fig_states.update_traces(
        texttemplate="%{text:.2f}%",
        textposition="outside"
    )

    fig_states.add_vline(
        x=overall_late_rate,
        line_dash="dash",
        annotation_text="Overall rate"
    )

    fig_states.update_layout(
        height=430,
        xaxis_ticksuffix="%",
        xaxis_range=[0, 28],
        uniformtext_minsize=9,
        uniformtext_mode="show",
        margin=dict(l=40, r=70, t=70, b=50)
    )

    st.plotly_chart(
        fig_states,
        width="stretch"
    )

with col2:
    st.markdown("**Highest geographic priorities**")

    for _, row in state_data.head(5).iterrows():
        st.write(
            f"**{row['customer_state']}** — "
            f"{row['late_rate']:.2f}% "
            f"({int(row['total_orders']):,} orders)"
        )

    st.caption(
        "Prioritise investigation of states with consistently "
        "higher late-delivery rates."
    )

# Keep the geographic table compact for on-screen viewing and PDF export.
# Order volume and late orders are combined to avoid horizontal clipping.
geo_table = state_data.head(10)[[
    "customer_state",
    "total_orders",
    "late_orders",
    "late_rate"
]].copy()

geo_table["Orders (Late)"] = geo_table.apply(
    lambda row: f"{int(row['total_orders']):,} ({int(row['late_orders']):,})",
    axis=1
)
geo_table["Late Rate"] = geo_table["late_rate"].map(
    lambda value: f"{value:.2f}%"
)
geo_table = geo_table[["customer_state", "Orders (Late)", "Late Rate"]].rename(
    columns={"customer_state": "State"}
)

st.table(geo_table)

st.divider()


# ---------------------------------------------------------
# SELLER PERFORMANCE MONITORING
# ---------------------------------------------------------

st.subheader("Seller Performance Monitoring")

st.caption(
    "Seller comparisons include only sellers with at least "
    "20 delivered orders to reduce small-sample effects."
)

seller_data = load_data("""
    SELECT
        seller_id,
        seller_state,
        delivered_orders,
        late_deliveries,
        late_delivery_percentage,
        average_delivery_days
    FROM vw_seller_performance
    WHERE delivered_orders >= 20
    ORDER BY late_delivery_percentage DESC
""")

seller_data["late_delivery_percentage"] = (
    seller_data["late_delivery_percentage"].round(2)
)

seller_data["average_delivery_days"] = (
    seller_data["average_delivery_days"].round(2)
)

seller_data["seller_label"] = seller_data["seller_id"].str[:8] + "..."

col1, col2 = st.columns(2)

with col1:
    fig_sellers = px.bar(
        seller_data.head(10).sort_values(
            "late_delivery_percentage"
        ),
        x="late_delivery_percentage",
        y="seller_label",
        orientation="h",
        title="Top 10 Sellers by Late-Delivery Rate",
        labels={
            "seller_label": "Seller ID (short)",
            "late_delivery_percentage": "Late Delivery Rate (%)"
        },
        hover_data=[
            "seller_id",
            "seller_state",
            "delivered_orders",
            "late_deliveries"
        ]
    )

    fig_sellers.update_layout(
        height=420,
        xaxis_ticksuffix="%",
        margin=dict(l=90, r=35, t=70, b=55)
    )

    st.plotly_chart(
        fig_sellers,
        width="stretch"
    )

with col2:
    fig_seller_volume = px.scatter(
        seller_data,
        x="delivered_orders",
        y="late_delivery_percentage",
        color="seller_state",
        hover_data=["seller_id", "seller_state", "late_deliveries"],
        title="Seller Delivery Volume vs Late-Delivery Rate",
        labels={
            "delivered_orders": "Delivered Orders",
            "late_delivery_percentage": "Late Delivery Rate (%)",
            "seller_state": "Seller State"
        }
    )

    fig_seller_volume.update_layout(
        height=420,
        showlegend=False,
        margin=dict(l=55, r=35, t=70, b=55)
    )

    fig_seller_volume.add_hline(
        y=overall_late_rate,
        line_dash="dash",
        annotation_text="Overall rate"
    )

    st.plotly_chart(
        fig_seller_volume,
        width="stretch"
    )

st.markdown("**Seller performance details**")

# Use concise columns so all seller metrics remain visible in PDF exports.
seller_table = seller_data.head(10)[[
    "seller_id",
    "seller_state",
    "delivered_orders",
    "late_deliveries",
    "late_delivery_percentage",
    "average_delivery_days"
]].copy()

seller_table["Seller Ref."] = seller_table["seller_id"].str[:8] + "..."
seller_table["Orders (Late)"] = seller_table.apply(
    lambda row: f"{int(row['delivered_orders']):,} ({int(row['late_deliveries']):,})",
    axis=1
)
seller_table["Late Rate"] = seller_table["late_delivery_percentage"].map(
    lambda value: f"{value:.2f}%"
)
seller_table["Avg Days"] = seller_table["average_delivery_days"].map(
    lambda value: f"{value:.2f}"
)
seller_table = seller_table[[
    "Seller Ref.", "seller_state", "Orders (Late)", "Late Rate", "Avg Days"
]].rename(columns={"seller_state": "State"})

# Display seller performance details in a static table
st.table(seller_table)

st.caption(
    "Seller late-delivery rates are historical indicators. "
    "They should be reviewed alongside order volumes and "
    "operational circumstances before taking action."
)

st.divider()


# ---------------------------------------------------------
# CUSTOMER SATISFACTION ANALYSIS
# ---------------------------------------------------------

st.subheader("Delivery Performance and Customer Satisfaction")

satisfaction_data = load_data("""
    SELECT
        delivery_status,
        customer_sentiment,
        COUNT(*) AS total_orders,
        AVG(average_review_score) AS average_review_score
    FROM vw_delivery_satisfaction
    GROUP BY delivery_status, customer_sentiment
    ORDER BY delivery_status, customer_sentiment
""")

satisfaction_data["delivery_status"] = (
    satisfaction_data["delivery_status"].replace({
        "ON_TIME_OR_EARLY": "On Time / Early",
        "LATE": "Late"
    })
)

col1, col2 = st.columns(2)

with col1:
    fig_sentiment = px.bar(
        satisfaction_data,
        x="delivery_status",
        y="total_orders",
        color="customer_sentiment",
        barmode="stack",
        title="Customer Sentiment by Delivery Status",
        labels={
            "delivery_status": "Delivery Status",
            "total_orders": "Number of Orders",
            "customer_sentiment": "Customer Sentiment"
        }
    )

    fig_sentiment.update_layout(
        height=420,
        legend_title_text="Customer Sentiment",
        legend=dict(orientation="h", yanchor="bottom", y=1.02,
                    xanchor="left", x=0),
        margin=dict(t=100, b=50)
    )

    st.plotly_chart(
        fig_sentiment,
        width="stretch"
    )

with col2:
    fig_review = px.bar(
        satisfaction_data,
        x="delivery_status",
        y="average_review_score",
        color="customer_sentiment",
        barmode="group",
        title="Average Review Score by Delivery Status",
        labels={
            "delivery_status": "Delivery Status",
            "average_review_score": "Average Review Score",
            "customer_sentiment": "Customer Sentiment"
        }
    )

    fig_review.update_layout(
        height=420,
        yaxis_range=[0, 5],
        legend_title_text="Customer Sentiment",
        legend=dict(orientation="h", yanchor="bottom", y=1.02,
                    xanchor="left", x=0),
        margin=dict(t=100, b=50)
    )

    st.plotly_chart(
        fig_review,
        width="stretch"
    )

# ---------------------------------------------------------
# CUSTOMER SATISFACTION DETAIL TABLE
# ---------------------------------------------------------

satisfaction_table = satisfaction_data[[
    "delivery_status",
    "customer_sentiment",
    "total_orders",
    "average_review_score"
]].copy()

# Format order counts
satisfaction_table["Orders"] = (
    satisfaction_table["total_orders"].map(
        lambda value: f"{int(value):,}"
    )
)

# Format average review scores
satisfaction_table["Avg Score"] = (
    satisfaction_table["average_review_score"].map(
        lambda value: f"{value:.2f} / 5"
    )
)

# Prepare compact display columns
satisfaction_table = satisfaction_table[[
    "delivery_status",
    "customer_sentiment",
    "Orders",
    "Avg Score"
]].rename(columns={
    "delivery_status": "Delivery Status",
    "customer_sentiment": "Customer Sentiment"
})

# Display all records in a static table
st.table(satisfaction_table)

st.divider()


# ---------------------------------------------------------
# MANAGEMENT ACTION RECOMMENDATIONS
# ---------------------------------------------------------

st.subheader("Management Action Recommendations")

top_state = state_data.iloc[0]
top_seller = seller_data.iloc[0]

late_sentiment = satisfaction_data[
    satisfaction_data["delivery_status"] == "Late"
]

negative_late = late_sentiment[
    late_sentiment["customer_sentiment"] == "NEGATIVE"
]

negative_late_count = (
    int(negative_late.iloc[0]["total_orders"])
    if not negative_late.empty else 0
)

recommendations = [
    {
        "Priority": "High",
        "Area": "Geographic Operations",
        "Evidence": (
            f"{top_state['customer_state']} records a "
            f"{top_state['late_rate']:.2f}% late-delivery rate "
            f"across {int(top_state['total_orders']):,} orders."
        ),
        "Recommended Management Action": (
            "Review regional logistics capacity, delivery "
            "routes and destination-level operational constraints."
        )
    },
    {
        "Priority": "High",
        "Area": "Seller Operations",
        "Evidence": (
            f"The highest-ranked seller has a "
            f"{top_seller['late_delivery_percentage']:.2f}% "
            f"late-delivery rate across "
            f"{int(top_seller['delivered_orders'])} delivered orders."
        ),
        "Recommended Management Action": (
            "Review the seller's fulfilment process, dispatch "
            "performance and delivery coordination."
        )
    },
    {
        "Priority": "High",
        "Area": "Customer Experience",
        "Evidence": (
            f"{negative_late_count:,} late-delivery orders have "
            "negative aggregated customer sentiment."
        ),
        "Recommended Management Action": (
            "Review delivery-related complaints, improve "
            "customer communication and investigate recurring issues."
        )
    },
    {
        "Priority": "Medium",
        "Area": "Performance Governance",
        "Evidence": (
            f"The overall late-delivery rate is "
            f"{overall_late_rate:.2f}%."
        ),
        "Recommended Management Action": (
            "Monitor delivery KPIs regularly and compare "
            "regional and seller performance against the "
            "overall business benchmark."
        )
    }
]

# Display recommendations as management action cards

for i in range(0, len(recommendations), 2):
    columns = st.columns(2)

    for column, recommendation in zip(
        columns,
        recommendations[i:i + 2]
    ):
        with column:
            with st.container(border=True):
                st.markdown(f"**{recommendation['Area']}**")

                priority = recommendation["Priority"]
                if priority == "High":
                    st.error(f"Priority: {priority}")
                else:
                    st.warning(f"Priority: {priority}")

                st.markdown("**Supporting Evidence**")
                st.write(recommendation["Evidence"])

                st.markdown("**Recommended Management Action**")
                st.write(
                    recommendation["Recommended Management Action"]
                )

st.caption(
    "Priority levels are management review suggestions based "
    "on the observed historical indicators, not statistically "
    "validated risk categories."
)


# ---------------------------------------------------------
# FOOTER
# ---------------------------------------------------------

st.divider()

st.caption(
    "CS5998 Capstone Project | E-Commerce Business Intelligence "
    "and Decision Support System | Management Decision Support"
)