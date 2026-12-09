import streamlit as st
import plotly.graph_objects as go

from src.data_loader import (
    load_salary_metadata,
    load_improved_salary_metadata
)

from src.salary_predictor import predict_salary

from src.ui_components import (
    apply_global_style,
    render_hero,
    render_section,
    style_chart,
    render_footer
)


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Salary Predictor | CareerIntel AI",
    page_icon=":material/payments:",
    layout="wide"
)

apply_global_style()


# ==========================================
# PAGE HEADER
# ==========================================

render_hero(
    title="Discover your earning potential.",
    description=(
        "Estimate advertised annual salary ranges "
        "using machine learning, professional skills, "
        "experience and historical job market data."
    ),
    eyebrow="03 / AI SALARY INTELLIGENCE"
)


# ==========================================
# LOAD MODEL METADATA
# ==========================================

try:

    metadata = load_improved_salary_metadata()

    original_metadata = load_salary_metadata()

except Exception as error:

    st.error(
        f"Unable to load salary model information: {error}"
    )

    st.stop()


# ==========================================
# MODEL OVERVIEW
# ==========================================

render_section(
    "AI prediction engine",
    "Powered by our selected salary prediction model."
)


with st.container(border=True):

    st.caption("ACTIVE PREDICTION MODEL")

    st.subheader(metadata["model_name"])

    st.caption(
        "Machine learning regression model "
        "trained on historical technical job postings."
    )


col1, col2, col3 = st.columns(3)

col1.metric(
    "Eligible Salary Dataset",
    "3,272 records"
)

col2.metric(
    "Fresher MAE Reduction",
    f"{metadata['fresher_test_improvement_percent']:.2f}%"
)

col3.metric(
    "Test Range Coverage",
    f"{metadata['test_interval_coverage'] * 100:.2f}%"
)

st.caption(
    "Range coverage measures the proportion of test "
    "salary values within the estimated ranges. "
    "It is not point prediction accuracy."
)


# ==========================================
# PREPARE FORM OPTIONS
# ==========================================

job_categories = sorted(
    metadata.get(
        "job_categories",
        original_metadata["job_categories"]
    )
)

cities = sorted(
    metadata.get(
        "cities",
        original_metadata["cities"]
    )
)

work_modes = sorted(
    metadata.get(
        "work_modes",
        original_metadata["work_modes"]
    )
)


category_index = (
    job_categories.index("AI & Machine Learning")
    if "AI & Machine Learning" in job_categories
    else 0
)

city_index = (
    cities.index("Bengaluru")
    if "Bengaluru" in cities
    else 0
)

mode_index = (
    work_modes.index("Unknown")
    if "Unknown" in work_modes
    else 0
)


# ==========================================
# PROFESSIONAL PROFILE FORM
# ==========================================

render_section(
    "Build your professional profile",
    "Enter your preferred job characteristics "
    "to generate an AI-powered salary estimate."
)


with st.form("salary_prediction_form"):

    left, right = st.columns(2)

    with left:

        st.subheader("Job preferences")

        job_category = st.selectbox(
            "Preferred Job Category",
            job_categories,
            index=category_index
        )

        city = st.selectbox(
            "Preferred Location",
            cities,
            index=city_index
        )

        work_mode = st.selectbox(
            "Work Mode",
            work_modes,
            index=mode_index
        )

    with right:

        st.subheader("Experience requirements")

        min_experience = st.number_input(
            "Minimum Experience (Years)",
            min_value=0.0,
            max_value=35.0,
            value=0.0,
            step=0.5
        )

        max_experience = st.number_input(
            "Maximum Experience (Years)",
            min_value=0.0,
            max_value=35.0,
            value=1.0,
            step=0.5
        )

        st.caption(
            "Enter the experience range required "
            "by your target job."
        )


    st.divider()

    st.subheader("Professional skills")

    skills_input = st.text_area(
        "Enter Skills (Comma Separated)",
        value=(
            "Python, Machine Learning, "
            "SQL, Deep Learning, NLP"
        ),
        height=120,
        placeholder=(
            "Python, SQL, Excel, Power BI..."
        )
    )

    st.caption(
        "Include skills relevant to your preferred "
        "job category."
    )

    submitted = st.form_submit_button(
        "Generate AI Salary Estimate",
        type="primary",
        use_container_width=True
    )


# ==========================================
# SESSION STATE
# ==========================================

if "salary_prediction_result" not in st.session_state:

    st.session_state.salary_prediction_result = None


# ==========================================
# GENERATE PREDICTION
# ==========================================

if submitted:

    st.session_state.salary_prediction_result = None

    skills = [
        skill.strip()
        for skill in skills_input.split(",")
        if skill.strip()
    ]

    if max_experience < min_experience:

        st.error(
            "Maximum experience cannot be less "
            "than minimum experience."
        )

    elif not skills:

        st.warning(
            "Please enter at least one skill."
        )

    else:

        try:

            with st.spinner(
                "Analyzing your profile and "
                "generating salary estimates..."
            ):

                result = predict_salary(
                    job_category,
                    city,
                    work_mode,
                    min_experience,
                    max_experience,
                    skills
                )

            st.session_state.salary_prediction_result = {

                "result": result,

                "job_category": job_category,

                "city": city,

                "work_mode": work_mode,

                "min_experience": min_experience,

                "max_experience": max_experience,

                "skills": skills
            }

        except Exception as error:

            st.error(
                f"Prediction failed: {error}"
            )


# ==========================================
# DISPLAY PREDICTION RESULTS
# ==========================================

saved_prediction = (
    st.session_state.salary_prediction_result
)


if saved_prediction is not None:

    result = saved_prediction["result"]

    predicted = result["predicted_salary"]

    lower = result["lower_salary"]

    upper = result["upper_salary"]

    historical = result["historical_median"]


    render_section(
        "Your salary intelligence",
        "Estimated advertised annual salary "
        "for your submitted job profile."
    )

    st.success(
        "Salary estimate generated successfully."
    )


    # ======================================
    # PRIMARY SALARY RESULT
    # ======================================

    with st.container(border=True):

        st.html(f"""
        <div style="
            text-align:center;
            padding:30px 15px;
        ">
            <div style="
                color:#A78BFA;
                font-size:13px;
                font-weight:700;
                letter-spacing:2px;
            ">
                ESTIMATED ANNUAL SALARY
            </div>

            <div style="
                color:#F8FAFC;
                font-size:clamp(36px,6vw,64px);
                font-weight:800;
                margin:15px 0;
            ">
                &#8377;{predicted:.2f} LPA
            </div>

            <div style="
                color:#94A3B8;
                font-size:14px;
            ">
                AI-powered historical salary estimate
            </div>
        </div>
        """)


        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Lower Estimate",
            f"\u20b9{lower:.2f} LPA"
        )

        col2.metric(
            "Predicted Salary",
            f"\u20b9{predicted:.2f} LPA"
        )

        col3.metric(
            "Upper Estimate",
            f"\u20b9{upper:.2f} LPA"
        )


    # ======================================
    # SALARY RANGE VISUALIZATION
    # ======================================

    render_section(
        "Estimated salary range",
        "Explore the lower estimate, model "
        "prediction and upper estimate."
    )


    fig = go.Figure()

    fig.add_trace(
        go.Scatter(
            x=[lower, upper],
            y=[1, 1],
            mode="lines",
            line=dict(
                color="#8B5CF6",
                width=18
            ),
            name="Estimated Range",
            hoverinfo="skip"
        )
    )


    fig.add_trace(
        go.Scatter(
            x=[lower, upper],
            y=[1, 1],
            mode="markers",
            marker=dict(
                size=18,
                color=["#6366F1", "#2DD4BF"],
                line=dict(
                    color="#F8FAFC",
                    width=2
                )
            ),
            text=[
                "Lower Estimate",
                "Upper Estimate"
            ],
            hovertemplate=(
                "%{text}<br>"
                "\u20b9%{x:.2f} LPA"
                "<extra></extra>"
            ),
            showlegend=False
        )
    )


    fig.add_trace(
        go.Scatter(
            x=[predicted],
            y=[1],
            mode="markers+text",
            marker=dict(
                size=24,
                color="#F8FAFC",
                line=dict(
                    color="#8B5CF6",
                    width=4
                )
            ),
            text=[
                f"\u20b9{predicted:.2f} LPA"
            ],
            textposition="top center",
            textfont=dict(
                size=16,
                color="#F8FAFC"
            ),
            name="Model Prediction",
            hovertemplate=(
                "Predicted Salary<br>"
                "\u20b9%{x:.2f} LPA"
                "<extra></extra>"
            )
        )
    )


    fig = style_chart(
        fig,
        height=260
    )

    padding = max(
        (upper - lower) * 0.15,
        0.5
    )

    fig.update_layout(
        showlegend=False
    )

    fig.update_yaxes(
        visible=False,
        range=[0.5, 1.5]
    )

    fig.update_xaxes(
        title="Annual Salary (LPA)",
        range=[
            max(0, lower - padding),
            upper + padding
        ],
        tickprefix="\u20b9",
        ticksuffix=" LPA"
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
        theme=None
    )

    st.caption(
        "This estimated range is based on "
        "historical validation errors. "
        "It is not a formal confidence interval."
    )


    # ======================================
    # HISTORICAL SALARY COMPARISON
    # ======================================

    render_section(
        "Historical market comparison",
        "Compare your model prediction with "
        "the available historical salary reference."
    )

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "AI Salary Estimate",
        f"\u20b9{predicted:.2f} LPA"
    )

    col2.metric(
        "Historical Median",
        f"\u20b9{historical:.2f} LPA"
    )

    col3.metric(
        "Historical Reference Records",
        f"{result['historical_records']:,}"
    )

    st.caption(
        f"Historical reference source: "
        f"{result['historical_source']}"
    )


    fig = go.Figure(
        data=[
            go.Bar(
                x=[
                    "AI Salary Estimate",
                    "Historical Median"
                ],
                y=[
                    predicted,
                    historical
                ],
                marker_color=[
                    "#8B5CF6",
                    "#2DD4BF"
                ],
                text=[
                    f"\u20b9{predicted:.2f} LPA",
                    f"\u20b9{historical:.2f} LPA"
                ],
                textposition="outside",
                cliponaxis=False
            )
        ]
    )

    fig = style_chart(
        fig,
        height=360
    )

    fig.update_yaxes(
        title="Annual Salary (LPA)",
        range=[
            0,
            max(predicted, historical, 1) * 1.25
        ]
    )

    fig.update_layout(
        showlegend=False
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
        theme=None
    )


    # ======================================
    # SUBMITTED JOB PROFILE
    # ======================================

    render_section(
        "Your submitted job profile",
        "Review the information used "
        "to generate this salary estimate."
    )

    with st.container(border=True):

        left, right = st.columns(2)

        with left:

            st.caption("JOB CATEGORY")

            st.write(
                saved_prediction["job_category"]
            )

            st.caption("PREFERRED LOCATION")

            st.write(
                saved_prediction["city"]
            )

            st.caption("WORK MODE")

            st.write(
                saved_prediction["work_mode"]
            )

        with right:

            st.caption("EXPERIENCE REQUIREMENT")

            st.write(
                f"{saved_prediction['min_experience']:g}"
                f" - "
                f"{saved_prediction['max_experience']:g}"
                " years"
            )

            st.caption("EXPERIENCE SEGMENT")

            st.write(
                result["experience_level"]
            )

            st.caption("UNIQUE SKILLS CONSIDERED")

            st.write(
                result["skill_count"]
            )

        st.divider()

        st.caption("SUBMITTED SKILLS")

        st.write(
            ", ".join(saved_prediction["skills"])
        )


    # ======================================
    # PREDICTION TRANSPARENCY
    # ======================================

    render_section(
        "Prediction transparency",
        "Understand how your estimate "
        "was generated."
    )

    with st.container(border=True):

        st.caption("SELECTED MODEL")

        st.write(
            result["model_name"]
        )

        st.caption("ACTUAL PREDICTION METHOD")

        st.write(
            result["prediction_method"]
        )

        st.caption("VALIDATION-BASED ERROR MARGIN")

        st.write(
            f"\u20b9{result['error_margin']:.2f} LPA"
        )


    if result["is_fresher"]:

        st.warning(
            "This profile belongs to the fresher "
            "experience segment. Fewer fresher salary "
            "records were available, so the estimate "
            "should be interpreted cautiously."
        )

    st.info(
        "Historical salary references may use "
        "category-level, experience-level or global "
        "statistics depending on data availability."
    )


else:

    with st.container(border=True):

        st.subheader(
            "Your salary estimate will appear here"
        )

        st.write(
            "Complete your professional profile "
            "and select Generate AI Salary Estimate "
            "to view your prediction, estimated "
            "salary range and historical comparison."
        )


# ==========================================
# MODEL PERFORMANCE
# ==========================================

render_section(
    "Model performance",
    "Evaluation metrics for the selected "
    "salary prediction model."
)


col1, col2, col3 = st.columns(3)

col1.metric(
    "Mean Absolute Error",
    f"\u20b9{metadata['test_mae']:.2f} LPA"
)

col2.metric(
    "Root Mean Squared Error",
    f"\u20b9{metadata['test_rmse']:.2f} LPA"
)

col3.metric(
    "R\u00b2 Score",
    f"{metadata['test_r2']:.4f}"
)


with st.expander("Understand the model metrics"):

    st.markdown("""
    **Mean Absolute Error (MAE)**

    Average absolute difference between
    predicted and actual advertised
    salary midpoints.

    **Root Mean Squared Error (RMSE)**

    Measures prediction errors while
    assigning greater weight to larger errors.

    **R-squared**

    Measures the proportion of salary
    variance explained by the model
    on the test dataset.

    **Fresher MAE Reduction**

    Percentage reduction in fresher
    prediction MAE compared with the
    original salary model.

    **Test Range Coverage**

    Percentage of test salary values
    contained within the estimated ranges.
    This is not point prediction accuracy.
    """)


with st.expander("Prediction methodology and limitations"):

    st.markdown("""
    - The model uses job category, location,
      work mode, experience and extracted skills.

    - The selected model predicts advertised
      annual salary midpoints.

    - Salary estimates are expressed in
      lakhs per annum (LPA).

    - Estimated ranges are derived from
      historical validation errors.

    - Only eligible historical technical
      salary records were used for model
      development.

    - The fresher evaluation sample is small.

    - The test dataset was reused during
      model improvement comparisons.

    - Actual compensation depends on employers,
      qualifications and market conditions.

    - Predictions are exploratory estimates,
      not guaranteed salary offers.
    """)


st.page_link(
    "pages/07_Model_Performance.py",
    label="Explore Detailed Model Performance",
    icon=":material/analytics:",
    use_container_width=True
)


# ==========================================
# FOOTER
# ==========================================

render_footer()