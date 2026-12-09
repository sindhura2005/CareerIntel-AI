import streamlit as st

from src.ui_components import apply_global_style


# ==========================================
# APPLICATION CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="CareerIntel AI",
    page_icon="✦",
    layout="wide",
    initial_sidebar_state="expanded"
)

apply_global_style()


# ==========================================
# SIDEBAR STYLING
# ==========================================

st.html("""
<style>

[data-testid="stSidebar"] {
    background: linear-gradient(
        180deg,
        #151D30 0%,
        #0B1120 100%
    );
    border-right: 1px solid #263248;
}

[data-testid="stSidebarNav"] a {
    border-radius: 10px;
    padding: 10px 12px;
    margin-bottom: 5px;
    transition: all 0.2s ease;
}

[data-testid="stSidebarNav"] a:hover {
    background-color: rgba(139, 92, 246, 0.15);
}

[data-testid="stSidebarNav"] a[aria-current="page"] {
    background-color: rgba(139, 92, 246, 0.22);
    color: #C4B5FD;
    border-left: 3px solid #8B5CF6;
}

.ci-sidebar-brand {
    font-size: 25px;
    font-weight: 800;
    color: #C4B5FD;
    letter-spacing: -0.5px;
}

.ci-sidebar-subtitle {
    font-size: 12px;
    color: #94A3B8;
    margin-top: 5px;
    margin-bottom: 15px;
}

.ci-sidebar-status {
    background-color: #151D30;
    border: 1px solid #263248;
    border-radius: 12px;
    padding: 15px;
    margin-top: 15px;
}

.ci-status-title {
    color: #F8FAFC;
    font-size: 14px;
    font-weight: 600;
}

.ci-status-dot {
    display: inline-block;
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background-color: #2DD4BF;
    margin-right: 7px;
}

.ci-status-description {
    color: #94A3B8;
    font-size: 12px;
    line-height: 1.6;
    margin-top: 8px;
}

</style>
""")


# ==========================================
# DEFINE APPLICATION PAGES
# ==========================================

home_page = st.Page(
    "pages/00_Home.py",
    title="Overview",
    icon=":material/home:",
    default=True
)

market_page = st.Page(
    "pages/01_Market_Analytics.py",
    title="Market Analytics",
    icon=":material/monitoring:"
)

skill_page = st.Page(
    "pages/02_Skill_Intelligence.py",
    title="Skill Intelligence",
    icon=":material/psychology:"
)

salary_page = st.Page(
    "pages/03_Salary_Prediction.py",
    title="Salary Predictor",
    icon=":material/payments:"
)

recommendation_page = st.Page(
    "pages/04_Job_Recommendations.py",
    title="AI Job Matcher",
    icon=":material/work:"
)

skill_gap_page = st.Page(
    "pages/05_Skill_Gap_Analysis.py",
    title="Skill Gap Analyzer",
    icon=":material/target:"
)

roadmap_page = st.Page(
    "pages/06_Career_Roadmap.py",
    title="Career Roadmap",
    icon=":material/route:"
)

performance_page = st.Page(
    "pages/07_Model_Performance.py",
    title="Model Performance",
    icon=":material/analytics:"
)


# ==========================================
# CENTRALIZED NAVIGATION
# ==========================================

navigation = st.navigation(
    {
        "": [
            home_page
        ],

        "MARKET INTELLIGENCE": [
            market_page,
            skill_page
        ],

        "CAREER TOOLS": [
            salary_page,
            recommendation_page,
            skill_gap_page,
            roadmap_page
        ],

        "PROJECT INSIGHTS": [
            performance_page
        ]
    },
    position="sidebar",
    expanded=True
)


# ==========================================
# SIDEBAR BRANDING
# ==========================================

with st.sidebar:

    st.divider()

    st.html("""
    <div class="ci-sidebar-brand">
        ✦ CareerIntel AI
    </div>

    <div class="ci-sidebar-subtitle">
        Intelligent career decisions
    </div>

    <div class="ci-sidebar-status">

        <div class="ci-status-title">
            <span class="ci-status-dot"></span>
            CareerIntel AI v1.0
        </div>

        <div class="ci-status-description">
            Machine Learning · NLP · Analytics
            <br>
            Historical Job Market Intelligence
        </div>

    </div>
    """)

    st.caption(
        "Developed by Koramutla Sai Sindhura"
    )


# ==========================================
# RUN SELECTED PAGE
# ==========================================

navigation.run()