import html
import streamlit as st

from src.data_loader import (
    load_job_data,
    load_improved_salary_metadata
)

from src.analytics import get_market_kpis

from src.ui_components import (
    apply_global_style,
    render_hero,
    render_section,
    render_feature_card,
    render_footer
)


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="CareerIntel AI",
    page_icon="✦",
    layout="wide",
    initial_sidebar_state="expanded"
)

apply_global_style()


# ==========================================
# HOMEPAGE STYLING
# ==========================================

st.html("""
<style>

/* Keep the homepage brand clear of the fixed Streamlit header. */
[data-testid="stMainBlockContainer"] {
    padding-top: 4.5rem !important;
}

.ci-brand {
    line-height: 1.4;
    padding-top: 8px;
    overflow: visible;
    font-size: 28px;
    font-weight: 800;
    color: #C4B5FD;
    letter-spacing: -0.5px;
}

.ci-brand-caption {
    line-height: 1.5;
    color: #94A3B8;
    font-size: 13px;
    margin-bottom: 20px;
}

.ci-tag {
    display: inline-block;
    background: rgba(139,92,246,0.10);
    color: #C4B5FD;
    border: 1px solid #433568;
    border-radius: 20px;
    padding: 7px 14px;
    margin: 4px;
    font-size: 13px;
}

.ci-workflow {
    background-color: #151D30;
    border: 1px solid #263248;
    border-radius: 14px;
    padding: 20px;
    min-height: 160px;
    margin-bottom: 10px;
}

.ci-step-number {
    color: #A78BFA;
    font-size: 14px;
    font-weight: 700;
}

.ci-step-title {
    color: #F8FAFC;
    font-size: 18px;
    font-weight: 700;
    margin-top: 10px;
}

.ci-step-description {
    color: #94A3B8;
    font-size: 14px;
    line-height: 1.6;
    margin-top: 8px;
}

[data-testid="stPageLink"] a {
    border: 1px solid #433568;
    border-radius: 10px;
    background-color: rgba(139,92,246,0.10);
    padding: 12px;
    color: #C4B5FD;
}

[data-testid="stPageLink"] a:hover {
    background-color: rgba(139,92,246,0.22);
    border-color: #8B5CF6;
}

@media (max-width: 768px) {
    [data-testid="stMainBlockContainer"] {
        padding-top: 4.5rem !important;
    }
    .ci-workflow {
        min-height: auto;
    }
}

</style>
""")


# ==========================================
# LOAD DATA
# ==========================================

try:

    df = load_job_data()

    kpis = get_market_kpis(df)

    metadata = load_improved_salary_metadata()

except Exception as error:

    st.error(f"Unable to load project data: {error}")

    st.stop()


# ==========================================
# BRAND HEADER
# ==========================================

st.html("""
<div class="ci-brand">
    ✦ CareerIntel AI
</div>

<div class="ci-brand-caption">
    Your intelligent career companion
</div>
""")


# ==========================================
# HERO SECTION
# ==========================================

render_hero(

    title="Your career. Smarter decisions.",

    description=(
        "Discover what the job market demands, "
        "understand your skills, estimate salary "
        "expectations and build a personalized "
        "career development strategy with "
        "data-driven intelligence."
    ),

    eyebrow="AI-POWERED CAREER INTELLIGENCE"
)


cta1, cta2, cta3 = st.columns(3)

with cta1:

    if st.button(
        "Explore Market Insights →",
        type="primary",
        use_container_width=True
    ):

        st.switch_page(
            "pages/01_Market_Analytics.py"
        )

with cta2:

    if st.button(
        "Find Your Career Path →",
        use_container_width=True
    ):

        st.switch_page(
            "pages/06_Career_Roadmap.py"
        )

with cta3:

    if st.button(
        "Discover Matching Jobs →",
        use_container_width=True
    ):

        st.switch_page(
            "pages/04_Job_Recommendations.py"
        )


# ==========================================
# MARKET STATISTICS
# ==========================================

render_section(

    "The job market, in numbers",

    "Historical market insights calculated "
    "from our processed dataset."
)


col1, col2, col3 = st.columns(3)

col1.metric(
    "Job Records Analyzed",
    f"{kpis['total_jobs']:,}"
)

col2.metric(
    "Technical Job Records",
    f"{kpis['technical_jobs']:,}"
)

col3.metric(
    "Companies Analyzed",
    f"{kpis['unique_companies']:,}"
)


col4, col5, col6 = st.columns(3)

col4.metric(
    "Fresher-Eligible Jobs",
    f"{kpis['fresher_jobs']:,}"
)

col5.metric(
    "Fresher Technical Jobs",
    f"{kpis['fresher_technical_jobs']:,}"
)

col6.metric(
    "Early-Career Technical Jobs",
    f"{kpis['early_career_technical_jobs']:,}"
)


# ==========================================
# CAREER TOOLKIT
# ==========================================

render_section(

    "Your career intelligence toolkit",

    "Everything you need to explore career "
    "opportunities and make informed decisions."
)


features = [

    (
        "◈",
        "Market Intelligence",
        "Explore historical hiring patterns, "
        "job categories, experience requirements "
        "and location-based demand.",
        "pages/01_Market_Analytics.py"
    ),

    (
        "✦",
        "Skill Intelligence",
        "Discover in-demand skills and understand "
        "technical skill requirements across "
        "different job categories.",
        "pages/02_Skill_Intelligence.py"
    ),

    (
        "₹",
        "Salary Predictor",
        "Estimate advertised salary midpoints "
        "and indicative salary ranges using "
        "machine learning.",
        "pages/03_Salary_Prediction.py"
    ),

    (
        "◎",
        "AI Job Matcher",
        "Discover relevant historical job profiles "
        "using NLP and personalized "
        "similarity-based ranking.",
        "pages/04_Job_Recommendations.py"
    ),

    (
        "◇",
        "Skill Gap Analyzer",
        "Compare your current skills against "
        "target career requirements and "
        "identify areas for improvement.",
        "pages/05_Skill_Gap_Analysis.py"
    ),

    (
        "↗",
        "Career Roadmap",
        "Create a personalized learning plan "
        "with skill priorities, learning stages "
        "and estimated study durations.",
        "pages/06_Career_Roadmap.py"
    )
]


for index in range(0, len(features), 3):

    columns = st.columns(3)

    for column, feature in zip(
        columns,
        features[index:index + 3]
    ):

        icon, title, description, page = feature

        with column:

            render_feature_card(
                icon,
                title,
                description
            )

            st.page_link(
                page,
                label="Explore module →",
                use_container_width=True
            )


# ==========================================
# HOW IT WORKS
# ==========================================

render_section(

    "How CareerIntel AI works",

    "From historical market data to "
    "personalized career intelligence."
)


workflow = [

    (
        "01",
        "Explore",
        "Understand job market trends "
        "and in-demand skills."
    ),

    (
        "02",
        "Analyze",
        "Estimate salaries and discover "
        "relevant job profiles."
    ),

    (
        "03",
        "Identify",
        "Understand your skill gaps "
        "for a selected career."
    ),

    (
        "04",
        "Grow",
        "Build a structured learning "
        "and career development plan."
    )
]


columns = st.columns(4)

for column, step in zip(columns, workflow):

    number, title, description = step

    with column:

        st.html(
            f"""
            <div class="ci-workflow">

                <div class="ci-step-number">
                    STEP {html.escape(number)}
                </div>

                <div class="ci-step-title">
                    {html.escape(title)}
                </div>

                <div class="ci-step-description">
                    {html.escape(description)}
                </div>

            </div>
            """
        )


# ==========================================
# MODEL PERFORMANCE
# ==========================================

render_section(

    "Built on machine learning",

    "Transparent evaluation of our existing "
    "salary prediction model."
)


st.markdown(
    f"**Selected model:** "
    f"{metadata['model_name']}"
)


col1, col2, col3 = st.columns(3)

col1.metric(
    "Fresher MAE Reduction",
    f"{metadata['fresher_test_improvement_percent']:.2f}%"
)

col2.metric(
    "Observed Salary Range Coverage",
    f"{metadata['test_interval_coverage'] * 100:.2f}%"
)

col3.metric(
    "Overall Test MAE (LPA)",
    f"{metadata['test_mae']:.2f}"
)


st.caption(
    "Observed range coverage is not "
    "point-prediction accuracy. Fresher model "
    "evaluation is based on a limited test sample."
)


st.page_link(
    "pages/07_Model_Performance.py",
    label="View detailed model performance →",
    use_container_width=True
)


# ==========================================
# TECHNOLOGY STACK
# ==========================================

render_section(

    "Powered by modern technologies",

    "An integrated data analytics and "
    "machine learning architecture."
)


technologies = [

    "Python",
    "Pandas",
    "NumPy",
    "PostgreSQL",
    "SQL",
    "Scikit-learn",
    "XGBoost",
    "NLP",
    "TF-IDF",
    "Cosine Similarity",
    "Power BI",
    "Plotly",
    "Matplotlib",
    "Seaborn",
    "Streamlit",
    "Git & GitHub"
]


technology_html = "".join(

    f'<span class="ci-tag">{html.escape(tech)}</span>'

    for tech in technologies
)


st.html(technology_html)


# ==========================================
# PROJECT INFORMATION
# ==========================================

render_section("About CareerIntel AI")


with st.expander("Project objectives"):

    st.markdown("""
    CareerIntel AI is an end-to-end job market
    intelligence platform designed to support
    freshers and early-career professionals.

    The platform integrates:

    - Data cleaning and preprocessing
    - Exploratory data analysis
    - SQL and PostgreSQL analytics
    - Machine learning salary estimation
    - NLP-based job recommendations
    - Personalized skill gap analysis
    - Career roadmap generation
    - Interactive data visualization
    """)


with st.expander("Dataset and model limitations"):

    st.markdown("""
    - Job records represent historical postings,
      not verified current vacancies.

    - Salary estimates are indicative and do
      not guarantee actual compensation.

    - Salary data is available for only a
      subset of job records.

    - Fresher salary evaluation uses a
      limited test sample.

    - Job matching scores represent similarity,
      not the probability of getting hired.

    - Career roadmap durations are
      rule-based estimates.
    """)


with st.expander("Project architecture"):

    st.markdown("""
    Raw Dataset → Data Preprocessing → EDA
    → SQL Analytics → Machine Learning & NLP
    → Interactive Career Intelligence Platform
    """)

    st.caption(
        "The Streamlit application uses processed "
        "CSV datasets and saved model artifacts. "
        "PostgreSQL and Power BI are separate "
        "project components."
    )


# ==========================================
# FOOTER
# ==========================================

render_footer()