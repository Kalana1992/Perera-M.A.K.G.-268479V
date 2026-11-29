from pathlib import Path
import json

import joblib
import pandas as pd
import streamlit as st


# ---------------------------------------------------------
# PROJECT CONFIGURATION
# ---------------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[1]

MODEL_PATH = (
    PROJECT_ROOT
    / "models"
    / "artifacts"
    / "random_forest_improved.joblib"
)

THRESHOLD_PATH = (
    PROJECT_ROOT
    / "models"
    / "artifacts"
    / "random_forest_optimal_threshold.json"
)

DATA_PATH = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "delivery_ml_dataset.csv"
)

st.set_page_config(
    page_title="Predictive Analytics",
    page_icon="🔮",
    layout="wide"
)


# ---------------------------------------------------------
# LOAD EXISTING MODEL AND REFERENCE DATA
# ---------------------------------------------------------

@st.cache_resource
def load_model():
    return joblib.load(MODEL_PATH)


@st.cache_data
def load_reference_data():
    return pd.read_csv(DATA_PATH)


@st.cache_data
def load_threshold():
    with open(THRESHOLD_PATH, "r") as file:
        return json.load(file)


model = load_model()
reference_data = load_reference_data()
threshold_config = load_threshold()

THRESHOLD = threshold_config["optimal_threshold"]

FEATURES = list(model.feature_names_in_)

CATEGORICAL_FEATURES = [
    "customer_state",
    "dominant_product_category",
    "dominant_seller_state"
]

INTEGER_FEATURES = [
    "approval_year",
    "approval_month",
    "approval_day_of_week",
    "approval_hour",
    "item_count",
    "seller_count",
    "avg_product_photos_qty",
    "product_category_count",
    "seller_state_count"
]


# ---------------------------------------------------------
# PAGE HEADER
# ---------------------------------------------------------

st.title("Predictive Analytics")

st.caption(
    "Assess potential late-delivery risk using the trained "
    "Random Forest classification model."
)

st.info(
    "This tool uses historical Olist delivery data and the "
    "existing trained model. It provides a risk estimate, "
    "not a guaranteed delivery outcome or live carrier status."
)

st.divider()


# ---------------------------------------------------------
# MODEL INFORMATION
# ---------------------------------------------------------

st.subheader("Prediction Model Information")

col1, col2, col3 = st.columns(3)

col1.metric("Model", "Random Forest")
col2.metric("Input Features", len(FEATURES))
col3.metric("Risk Threshold", f"{THRESHOLD:.0%}")

st.caption(
    "The classification threshold was selected using "
    "Maximum Out-of-Fold F1-score with 5-fold cross-validation."
)

st.divider()


# ---------------------------------------------------------
# INPUT FORM
# ---------------------------------------------------------

st.subheader("Delivery Risk Assessment")

st.write(
    "Enter the order, product and geographic details below "
    "to estimate the probability of late delivery."
)

with st.form("delivery_prediction_form"):

    # -----------------------------------------------------
    # ORDER AND APPROVAL DETAILS
    # -----------------------------------------------------

    st.markdown("### 1. Order and Approval Details")

    col1, col2, col3 = st.columns(3)

    approval_year = col1.selectbox(
        "Approval Year",
        options=sorted(
            reference_data["approval_year"].dropna().unique().astype(int)
        ),
        index=1
    )

    approval_month = col2.selectbox(
        "Approval Month",
        options=list(range(1, 13)),
        index=5,
        format_func=lambda x: pd.Timestamp(
            year=2000, month=x, day=1
        ).strftime("%B")
    )

    approval_day_of_week = col3.selectbox(
        "Approval Day of Week",
        options=list(range(7)),
        index=4,
        format_func=lambda x: [
            "Sunday", "Monday", "Tuesday",
            "Wednesday", "Thursday", "Friday", "Saturday"
        ][x]
    )

    st.caption("Weekday encoding: Sunday = 0 and Saturday = 6.")

    col1, col2 = st.columns(2)

    approval_hour = col1.number_input(
        "Approval Hour (0–23)",
        min_value=0,
        max_value=23,
        value=12,
        step=1
    )

    purchase_to_approval_hours = col2.number_input(
        "Purchase to Approval Time (Hours)",
        min_value=0.0,
        max_value=741.0,
        value=1.0,
        step=1.0
    )

    # -----------------------------------------------------
    # DELIVERY AND ORDER DETAILS
    # -----------------------------------------------------

    st.divider()
    st.markdown("### 2. Delivery and Order Details")

    col1, col2, col3 = st.columns(3)

    estimated_delivery_lead_days = col1.number_input(
        "Estimated Delivery Lead Time (Days)",
        min_value=-6.0,
        max_value=154.0,
        value=23.0,
        step=1.0
    )

    item_count = col2.number_input(
        "Number of Items",
        min_value=1,
        max_value=21,
        value=1,
        step=1
    )

    seller_count = col3.number_input(
        "Number of Sellers",
        min_value=1,
        max_value=5,
        value=1,
        step=1
    )

    # -----------------------------------------------------
    # PRODUCT DETAILS
    # -----------------------------------------------------

    st.divider()
    st.markdown("### 3. Product and Commercial Details")

    col1, col2 = st.columns(2)

    total_merchandise_value = col1.number_input(
        "Total Merchandise Value",
        min_value=0.85,
        max_value=13440.0,
        value=137.04,
        step=10.0
    )

    total_freight_value = col2.number_input(
        "Total Freight Value",
        min_value=0.0,
        max_value=1794.96,
        value=22.79,
        step=1.0
    )

    col1, col2, col3 = st.columns(3)

    avg_product_weight_g = col1.number_input(
        "Average Product Weight (g)",
        min_value=0.0,
        max_value=40425.0,
        value=2098.16,
        step=100.0
    )

    avg_product_length_cm = col2.number_input(
        "Average Product Length (cm)",
        min_value=7.0,
        max_value=105.0,
        value=30.08,
        step=1.0
    )

    avg_product_height_cm = col3.number_input(
        "Average Product Height (cm)",
        min_value=2.0,
        max_value=105.0,
        value=16.44,
        step=1.0
    )

    col1, col2 = st.columns(2)

    avg_product_width_cm = col1.number_input(
        "Average Product Width (cm)",
        min_value=6.0,
        max_value=118.0,
        value=23.01,
        step=1.0
    )

    avg_product_photos_qty = col2.number_input(
        "Average Product Photos",
        min_value=1.0,
        max_value=20.0,
        value=2.25,
        step=1.0
    )

    col1, col2 = st.columns(2)

    dominant_product_category = col1.selectbox(
        "Dominant Product Category",
        options=sorted(
            reference_data[
                "dominant_product_category"
            ].dropna().unique().tolist()
        )
    )

    product_category_count = col2.number_input(
        "Number of Product Categories",
        min_value=0,
        max_value=3,
        value=1,
        step=1
    )

    # -----------------------------------------------------
    # GEOGRAPHIC DETAILS
    # -----------------------------------------------------

    st.divider()
    st.markdown("### 4. Geographic Details")

    col1, col2 = st.columns(2)

    customer_state = col1.selectbox(
        "Customer State",
        options=sorted(
            reference_data["customer_state"].dropna().unique().tolist()
        ),
        index=sorted(
            reference_data["customer_state"].dropna().unique().tolist()
        ).index("SP")
    )

    dominant_seller_state = col2.selectbox(
        "Dominant Seller State",
        options=sorted(
            reference_data[
                "dominant_seller_state"
            ].dropna().unique().tolist()
        )
    )

    col1, col2 = st.columns(2)

    seller_state_count = col1.number_input(
        "Number of Seller States",
        min_value=1,
        max_value=3,
        value=1,
        step=1
    )

    st.caption(
        "Monetary values are in Brazilian Real (BRL). "
        "Day of week uses Sunday = 0 and Saturday = 6."
    )

    submitted = st.form_submit_button(
        "Assess Delivery Risk",
        type="primary",
        width="stretch"
    )


# ---------------------------------------------------------
# PREDICTION AND RESULTS
# ---------------------------------------------------------

if submitted:

    input_values = {
        "approval_year": approval_year,
        "approval_month": approval_month,
        "approval_day_of_week": approval_day_of_week,
        "approval_hour": approval_hour,
        "purchase_to_approval_hours": purchase_to_approval_hours,
        "estimated_delivery_lead_days": estimated_delivery_lead_days,
        "customer_state": customer_state,
        "item_count": item_count,
        "seller_count": seller_count,
        "total_merchandise_value": total_merchandise_value,
        "total_freight_value": total_freight_value,
        "avg_product_weight_g": avg_product_weight_g,
        "avg_product_length_cm": avg_product_length_cm,
        "avg_product_height_cm": avg_product_height_cm,
        "avg_product_width_cm": avg_product_width_cm,
        "avg_product_photos_qty": avg_product_photos_qty,
        "dominant_product_category": dominant_product_category,
        "product_category_count": product_category_count,
        "dominant_seller_state": dominant_seller_state,
        "seller_state_count": seller_state_count
    }

    input_data = pd.DataFrame(
        [input_values],
        columns=FEATURES
    )

    probabilities = model.predict_proba(input_data)[0]

    late_index = list(model.classes_).index(1)

    late_probability = probabilities[late_index]
    risk_percentage = late_probability * 100

    is_high_risk = late_probability >= THRESHOLD

    st.divider()
    st.subheader("Prediction Results")

    col1, col2 = st.columns(2)

    col1.metric(
        "Predicted Late-Delivery Probability",
        f"{risk_percentage:.2f}%"
    )

    col2.metric(
        "Classification Threshold",
        f"{THRESHOLD:.0%}"
    )

    st.progress(float(late_probability))

    if is_high_risk:
        st.error(
            "Higher Late-Delivery Risk",
            icon="⚠️"
        )

        st.write(
            "The predicted probability is at or above the "
            "classification threshold. Consider reviewing "
            "the order and its operational arrangements."
        )

        st.markdown("**Suggested operational actions:**")
        st.markdown(
            "- Review the estimated delivery lead time."
        )
        st.markdown(
            "- Check order approval and processing delays."
        )
        st.markdown(
            "- Review seller and destination coordination."
        )
        st.markdown(
            "- Prioritise monitoring of this order."
        )

    else:
        st.success(
            "Lower Late-Delivery Risk",
            icon="✅"
        )

        st.write(
            "The predicted probability is below the "
            "classification threshold. Continue normal "
            "delivery monitoring."
        )

    with st.expander("View submitted prediction inputs"):
        st.dataframe(
            input_data.T.rename(columns={0: "Input Value"}),
            width="stretch"
        )

    st.caption(
        "Risk classification is based on the model's "
        "0.33 threshold. Model probabilities are estimates "
        "based on historical training data and do not "
        "guarantee actual delivery outcomes."
    )


# ---------------------------------------------------------
# FOOTER
# ---------------------------------------------------------

st.divider()

st.caption(
    "CS5998 Capstone Project | E-Commerce Business Intelligence "
    "and Decision Support System | Random Forest Model"
)
