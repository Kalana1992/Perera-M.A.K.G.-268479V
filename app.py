from pathlib import Path
import streamlit as st

from src.ui.theme import apply_global_styles


# =========================================================
# APPLICATION CONFIGURATION
# =========================================================

PROJECT_ROOT = Path(__file__).resolve().parent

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
# APPLICATION NAVIGATION
# =========================================================

pages = {
    "Overview": [
        st.Page(
            "pages/0_Executive_Overview.py",
            title="Executive Overview",
            icon="🏠",
            default=True
        )
    ],

    "Analytics": [
        st.Page(
            "pages/1_Sales_Analytics.py",
            title="Sales Analytics",
            icon="💰"
        ),
        st.Page(
            "pages/2_Delivery_Analytics.py",
            title="Delivery Analytics",
            icon="🚚"
        ),
        st.Page(
            "pages/3_Geographic_Analytics.py",
            title="Geographic Analytics",
            icon="🌍"
        ),
        st.Page(
            "pages/4_Predictive_Analytics.py",
            title="Predictive Analytics",
            icon="📈"
        )
    ],

    "Decision Support": [
        st.Page(
            "pages/5_Decision_Support.py",
            title="Decision Support",
            icon="🎯"
        )
    ]
}


# =========================================================
# RUN SELECTED PAGE
# =========================================================

navigation = st.navigation(pages)

navigation.run()
