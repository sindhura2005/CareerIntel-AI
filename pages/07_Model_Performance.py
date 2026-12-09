import html
import pandas as pd
import streamlit as st
import plotly.express as px

from src.data_loader import (
    MODELS_PATH,
    load_salary_metadata,
    load_improved_salary_metadata
)

from src.ui_components import (
    apply_global_style,
    render_hero,
    render_section,
    style_chart,
    render_footer,
    CHART_COLORS
)


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Model Performance | CareerIntel AI",
    page_icon=":material/analytics:",
    layout="wide"
)

apply_global_style()


# ==========================================
# CUSTOM PAGE STYLING
# ==========================================

st.html("""
<style>

.ci-model-card {
    background: linear-gradient(
        135deg,
        #241747,
        #1E2450,
        #151D30
    );
    border: 1px solid #433568;
    border-radius: 18px;
    padding: 28px;
    margin-bottom: 20px;
}

.ci-model-eyebrow {
    color: #C4B5FD;
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 2px;
}

.ci-model-name {
    color: #F8FAFC;
    font-size: clamp(24px, 4vw, 36px);
    font-weight: 800;
    margin-top: 12px;
    overflow-wrap: anywhere;
}

.ci-model-description {
    color: #CBD5E1;
    font-size: 15px;
    line-height: 1.7;
    margin-top: 10px;
}

.ci-model-tag {
    display: inline-block;
    background: rgba(139, 92, 246, 0.15);
    border: 1px solid rgba(139, 92, 246, 0.30);
    color: #C4B5FD;
    border-radius: 8px;
    padding: 7px 12px;
    margin: 14px 5px 0 0;
    font-size: 12px;
}

.ci-improvement-card {
    background: #151D30;
    border: 1px solid #263248;
    border-left: 5px solid #2DD4BF;
    border-radius: 16px;
    padding: 26px;
    margin-bottom: 20px;
}

.ci-improvement-title {
    color: #94A3B8;
    font-size: 13px;
    font-weight: 700;
    letter-spacing: 1px;
}

.ci-improvement-value {
    color: #2DD4BF;
    font-size: clamp(30px, 5vw, 48px);
    font-weight: 800;
    margin-top: 10px;
}

.ci-improvement-description {
    color: #CBD5E1;
    font-size: 15px;
    line-height: 1.7;
    margin-top: 8px;
}

</style>
""")


# ==========================================
# REUSABLE FUNCTIONS
# ==========================================

REPORTS_PATH = MODELS_PATH / "reports"


@st.cache_data(show_spinner=False)
def load_report(filename):

    return pd.read_csv(
        REPORTS_PATH / filename
    )


def display_chart(fig, height=420):

    fig = style_chart(
        fig,
        height=height
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
        theme=None
    )


def display_table(data):

    st.dataframe(
        data,
        hide_index=True,
        use_container_width=True
    )


def model_color_map(data):

    colors = {}

    for index, model in enumerate(
        data["Model"].unique()
    ):

        name = str(model).lower()

        if "original" in name:

            colors[model] = "#6366F1"

        elif "log" in name:

            colors[model] = "#2DD4BF"

        else:

            colors[model] = CHART_COLORS[
                index % len(CHART_COLORS)
            ]

    return colors


# ==========================================
# PAGE HEADER
# ==========================================

render_hero(
    title="Intelligence backed by evidence.",
    description=(
        "Explore the machine learning experiments, "
        "salary prediction performance, fresher-specific "
        "improvements and NLP-based recommendation "
        "evaluation behind CareerIntel AI."
    ),
    eyebrow="07 / MODEL PERFORMANCE & EVALUATION"
)


# ==========================================
# LOAD EVALUATION ARTIFACTS
# ==========================================

try:

    original_metadata = load_salary_metadata()

    metadata = load_improved_salary_metadata()

    initial_models = load_report(
        "initial_model_comparison.csv"
    )

    overall_comparison = load_report(
        "improved_model_test_comparison.csv"
    )

    fresher_comparison = load_report(
        "improved_fresher_test_comparison.csv"
    )

    recommendation_eval = load_report(
        "recommendation_evaluation.csv"
    )

except Exception as error:

    st.error(
        f"Unable to load evaluation reports: {error}"
    )

    st.stop()


# ==========================================
# SELECTED MODEL OVERVIEW
# ==========================================

render_section(
    "Selected salary prediction model",
    "Performance of the final model selected "
    "for CareerIntel AI."
)

model_name = html.escape(
    str(metadata["model_name"])
)

st.html(f"""
<div class="ci-model-card">

    <div class="ci-model-eyebrow">
        ACTIVE SALARY PREDICTION MODEL
    </div>

    <div class="ci-model-name">
        {model_name}
    </div>

    <div class="ci-model-description">
        A machine learning regression model
        designed to estimate annual salaries
        using job categories, experience,
        locations and skill information.
    </div>

    <span class="ci-model-tag">
        Machine Learning
    </span>

    <span class="ci-model-tag">
        Regression
    </span>

    <span class="ci-model-tag">
        Feature Engineering
    </span>

    <span class="ci-model-tag">
        Fresher Evaluation
    </span>

</div>
""")


# ==========================================
# PRIMARY PERFORMANCE METRICS
# ==========================================

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Test MAE",
    f"\u20b9{metadata['test_mae']:.2f} LPA"
)

col2.metric(
    "Test RMSE",
    f"\u20b9{metadata['test_rmse']:.2f} LPA"
)

col3.metric(
    "Test R\u00b2 Score",
    f"{metadata['test_r2']:.4f}"
)

col4.metric(
    "Observed Range Coverage",
    f"{metadata['test_interval_coverage'] * 100:.2f}%"
)

st.caption(
    "MAE and RMSE measure salary prediction error. "
    "R\u00b2 measures explained variation. "
    "Observed range coverage measures the proportion "
    "of test salaries falling within the estimated "
    "salary ranges. None of these metrics should "
    "be interpreted as classification accuracy."
)


# ==========================================
# EVALUATION TABS
# ==========================================

salary_tab, fresher_tab, recommendation_tab, method_tab = (
    st.tabs([

        "Salary Model Evaluation",

        "Fresher Model Improvement",

        "Recommendation Evaluation",

        "Methodology & Limitations"

    ])
)


# ==========================================
# SALARY MODEL EVALUATION
# ==========================================

with salary_tab:

    render_section(
        "Training and evaluation dataset",
        "Distribution of eligible salary records "
        "across training, validation and testing."
    )

    train_records = metadata["training_records"]

    validation_records = metadata[
        "validation_records"
    ]

    test_records = metadata["testing_records"]

    total_records = (
        train_records
        + validation_records
        + test_records
    )


    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total Model Records",
        f"{total_records:,}"
    )

    col2.metric(
        "Training Records",
        f"{train_records:,}"
    )

    col3.metric(
        "Validation Records",
        f"{validation_records:,}"
    )

    col4.metric(
        "Testing Records",
        f"{test_records:,}"
    )


    split_df = pd.DataFrame({

        "Dataset": [
            "Training",
            "Validation",
            "Testing"
        ],

        "Records": [
            train_records,
            validation_records,
            test_records
        ]
    })


    left, right = st.columns([1.2, 1])

    with left:

        fig = px.pie(
            split_df,
            names="Dataset",
            values="Records",
            hole=0.70,
            color="Dataset",
            color_discrete_map={

                "Training": "#8B5CF6",

                "Validation": "#6366F1",

                "Testing": "#2DD4BF"
            }
        )

        fig.update_traces(
            textinfo="percent",
            marker=dict(
                line=dict(
                    color="#151D30",
                    width=3
                )
            ),
            hovertemplate=(
                "%{label}<br>"
                "Records: %{value:,}<br>"
                "%{percent}"
                "<extra></extra>"
            )
        )

        fig.update_layout(
            annotations=[
                dict(
                    text=(
                        f"<b>{total_records:,}</b>"
                        "<br>Model Records"
                    ),
                    x=0.5,
                    y=0.5,
                    showarrow=False,
                    font=dict(size=20)
                )
            ],
            legend=dict(
                orientation="h",
                x=0.5,
                xanchor="center",
                y=-0.10
            )
        )

        display_chart(fig, height=400)


    with right:

        with st.container(border=True):

            st.subheader("Training dataset")

            st.write(
                "Used to learn the relationships "
                "between job features and salaries."
            )

            st.progress(
                train_records / total_records
            )

            st.caption(
                f"{train_records / total_records * 100:.2f}% "
                "of eligible model records"
            )


        with st.container(border=True):

            st.subheader("Validation dataset")

            st.write(
                "Used for model comparison, "
                "selection and tuning."
            )

            st.progress(
                validation_records / total_records
            )

            st.caption(
                f"{validation_records / total_records * 100:.2f}% "
                "of eligible model records"
            )


        with st.container(border=True):

            st.subheader("Test dataset")

            st.write(
                "Used to evaluate model performance. "
                "The same test set was reused "
                "during model improvement."
            )

            st.progress(
                test_records / total_records
            )

            st.caption(
                f"{test_records / total_records * 100:.2f}% "
                "of eligible model records"
            )


    # ======================================
    # INITIAL MODEL COMPARISON
    # ======================================

    render_section(
        "Initial machine learning experiments",
        "Compare candidate regression models "
        "using their validation performance."
    )

    selected_metric = st.selectbox(
        "Select Evaluation Metric",
        ["MAE", "RMSE", "R2 Score"],
        key="initial_model_metric"
    )

    comparison = initial_models.sort_values(
        selected_metric,
        ascending=(
            selected_metric != "R2 Score"
        )
    )

    fig = px.bar(
        comparison,
        x="Model",
        y=selected_metric,
        color="Model",
        color_discrete_sequence=CHART_COLORS,
        text_auto=".4f",
        title=(
            f"Validation {selected_metric} Comparison"
        )
    )

    fig.update_layout(
        showlegend=False
    )

    fig.update_traces(
        textposition="outside",
        cliponaxis=False
    )

    display_chart(fig, height=450)

    if selected_metric == "R2 Score":

        st.caption(
            "Higher R\u00b2 is generally better "
            "for the same evaluation dataset."
        )

    else:

        st.caption(
            "Lower prediction error is better. "
            "Salary errors are measured in LPA."
        )

    display_table(initial_models)

    best_initial = initial_models.loc[
        initial_models["MAE"].idxmin()
    ]

    with st.container(border=True):

        st.caption(
            "BEST INITIAL MODEL BY VALIDATION MAE"
        )

        st.subheader(
            str(best_initial["Model"])
        )

        st.metric(
            "Validation MAE",
            f"{best_initial['MAE']:.4f} LPA"
        )


    # ======================================
    # ORIGINAL VS IMPROVED MODEL
    # ======================================

    render_section(
        "Original versus improved salary model",
        "Compare both models using the same "
        "historical test dataset."
    )

    overall_improvement = metadata[
        "overall_test_improvement_percent"
    ]

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Original Test MAE",
        f"{original_metadata['test_mae']:.4f} LPA"
    )

    col2.metric(
        "Improved Test MAE",
        f"{metadata['test_mae']:.4f} LPA"
    )

    col3.metric(
        "Overall MAE Reduction",
        f"{overall_improvement:.2f}%"
    )


    left, right = st.columns(2)

    with left:

        error_df = overall_comparison.melt(

            id_vars=["Model"],

            value_vars=["MAE", "RMSE"],

            var_name="Metric",

            value_name="Error"
        )

        fig = px.bar(
            error_df,
            x="Metric",
            y="Error",
            color="Model",
            barmode="group",
            text_auto=".3f",
            color_discrete_map=model_color_map(
                overall_comparison
            ),
            title="Test Prediction Error Comparison",
            labels={
                "Error": "Prediction Error (LPA)"
            }
        )

        display_chart(fig, height=420)


    with right:

        fig = px.bar(
            overall_comparison,
            x="Model",
            y="R2",
            color="Model",
            text_auto=".4f",
            color_discrete_map=model_color_map(
                overall_comparison
            ),
            title="Test R\u00b2 Comparison"
        )

        fig.update_layout(
            showlegend=False
        )

        display_chart(fig, height=420)


    display_table(overall_comparison)

    st.info(
        "The final model prioritizes reducing "
        "fresher salary prediction errors while "
        "maintaining acceptable overall MAE."
    )

    if metadata["test_rmse"] > original_metadata["test_rmse"]:

        st.warning(
            "The improved model has a higher "
            "overall RMSE than the original model."
        )

    if metadata["test_r2"] < original_metadata["test_r2"]:

        st.warning(
            "The improved model has a lower "
            "overall R\u00b2 than the original model."
        )

    st.caption(
        "The final test comparison is not a "
        "completely independent evaluation "
        "because the original test dataset "
        "was reused during model improvement."
    )


# ==========================================
# FRESHER MODEL IMPROVEMENT
# ==========================================

with fresher_tab:

    render_section(
        "Improving fresher salary predictions",
        "Fresher-specific evaluation focuses "
        "on reducing absolute salary prediction "
        "errors for early-career profiles."
    )

    original_fresher = fresher_comparison[
        fresher_comparison["Model"]
        == "Original XGBoost"
    ].iloc[0]

    improvement = metadata[
        "fresher_test_improvement_percent"
    ]

    original_fresher_mae = original_fresher[
        "MAE"
    ]

    improved_fresher_mae = metadata[
        "fresher_test_mae"
    ]

    fresher_test_records = metadata[
        "fresher_test_records"
    ]


    # ======================================
    # IMPROVEMENT HIGHLIGHT
    # ======================================

    st.html(f"""
    <div class="ci-improvement-card">

        <div class="ci-improvement-title">
            FRESHER SALARY MODEL IMPROVEMENT
        </div>

        <div class="ci-improvement-value">
            {improvement:.2f}% lower MAE
        </div>

        <div class="ci-improvement-description">
            Compared with the original XGBoost
            model, the selected model reduced
            fresher mean absolute prediction error
            from {original_fresher_mae:.4f} LPA
            to {improved_fresher_mae:.4f} LPA
            on {fresher_test_records} test records.
        </div>

    </div>
    """)


    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Original Fresher MAE",
        f"{original_fresher_mae:.4f} LPA"
    )

    col2.metric(
        "Improved Fresher MAE",
        f"{improved_fresher_mae:.4f} LPA"
    )

    col3.metric(
        "Fresher MAE Reduction",
        f"{improvement:.2f}%"
    )

    col4.metric(
        "Fresher Test Records",
        fresher_test_records
    )


    # ======================================
    # FRESHER PERFORMANCE CHARTS
    # ======================================

    render_section(
        "Fresher model comparison"
    )

    left, right = st.columns(2)

    with left:

        fig = px.bar(
            fresher_comparison,
            x="MAE",
            y="Model",
            orientation="h",
            color="Model",
            color_discrete_map=model_color_map(
                fresher_comparison
            ),
            text_auto=".4f",
            title="Fresher MAE Comparison",
            labels={
                "MAE": "Mean Absolute Error (LPA)"
            }
        )

        fig.update_layout(
            showlegend=False
        )

        fig.update_yaxes(
            title=None,
            automargin=True
        )

        display_chart(fig, height=400)


    with right:

        fig = px.bar(
            fresher_comparison,
            x="Model",
            y="R2",
            color="Model",
            color_discrete_map=model_color_map(
                fresher_comparison
            ),
            text_auto=".4f",
            title="Fresher R\u00b2 Comparison"
        )

        fig.update_layout(
            showlegend=False
        )

        display_chart(fig, height=400)


    render_section(
        "Complete fresher evaluation results"
    )

    display_table(fresher_comparison)

    st.warning(
        f"The fresher evaluation contains only "
        f"{fresher_test_records} test records. "
        "The reported improvement should not be "
        "generalized without additional "
        "independent evaluation."
    )


# ==========================================
# RECOMMENDATION EVALUATION
# ==========================================

with recommendation_tab:

    render_section(
        "NLP-based recommendation evaluation",
        "Evaluate historical job ranking using "
        "TF-IDF vectorization, cosine similarity "
        "and category-based relevance."
    )


    mean_precision = recommendation_eval[
        "precision_at_10"
    ].mean()

    mean_recall = recommendation_eval[
        "recall_at_10"
    ].mean()

    hit_rate = recommendation_eval[
        "hit_at_10"
    ].mean()

    total_recommendations = recommendation_eval[
        "recommendations"
    ].sum()

    relevant_recommendations = recommendation_eval[
        "relevant_recommendations"
    ].sum()


    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Mean Precision@10",
        f"{mean_precision * 100:.2f}%"
    )

    col2.metric(
        "Mean Recall@10",
        f"{mean_recall * 100:.2f}%"
    )

    col3.metric(
        "Hit Rate@10",
        f"{hit_rate * 100:.2f}%"
    )


    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Evaluation Profiles",
        len(recommendation_eval)
    )

    col2.metric(
        "Total Recommendations",
        int(total_recommendations)
    )

    col3.metric(
        "Category-Relevant Results",
        int(relevant_recommendations)
    )


    st.caption(
        "Relevance is defined by the expected "
        "job category for each predefined "
        "evaluation profile."
    )


    # ======================================
    # RECOMMENDATION ENGINE OVERVIEW
    # ======================================

    render_section(
        "How the recommendation engine works"
    )

    col1, col2, col3 = st.columns(3)

    with col1:

        with st.container(border=True):

            st.caption("01 / TEXT REPRESENTATION")

            st.subheader("TF-IDF")

            st.write(
                "Transforms normalized skills "
                "and job-role text into numerical "
                "feature vectors."
            )

    with col2:

        with st.container(border=True):

            st.caption("02 / SIMILARITY")

            st.subheader("Cosine Similarity")

            st.write(
                "Measures similarity between "
                "the user profile and historical "
                "job representations."
            )

    with col3:

        with st.container(border=True):

            st.caption("03 / RANKING")

            st.subheader("Weighted Ranking")

            st.write(
                "Combines skill and role "
                "similarity before applying "
                "career preference filters."
            )


    st.caption(
        "Default similarity weights: "
        "70% skills and 30% preferred role. "
        "Weights are normalized when only "
        "one input is recognized."
    )


    # ======================================
    # RECOMMENDATION PERFORMANCE CHARTS
    # ======================================

    render_section(
        "Performance across evaluation profiles"
    )

    chart_data = recommendation_eval.copy()

    chart_data["Precision (%)"] = (
        chart_data["precision_at_10"] * 100
    )

    chart_data["Recall (%)"] = (
        chart_data["recall_at_10"] * 100
    )


    fig = px.bar(
        chart_data,
        x="Precision (%)",
        y="profile",
        orientation="h",
        color="profile",
        color_discrete_sequence=CHART_COLORS,
        text_auto=".1f",
        title="Category-Based Precision@10 by Profile"
    )

    fig.update_xaxes(
        range=[0, 110],
        ticksuffix="%"
    )

    fig.update_yaxes(
        title=None,
        automargin=True
    )

    fig.update_layout(
        showlegend=False
    )

    display_chart(fig, height=400)


    fig = px.bar(
        chart_data,
        x="profile",
        y=[
            "recommendations",
            "relevant_recommendations"
        ],
        barmode="group",
        color_discrete_sequence=[
            "#8B5CF6",
            "#2DD4BF"
        ],
        title="Retrieved vs Category-Relevant Jobs",
        labels={
            "profile": "Evaluation Profile",
            "value": "Job Records",
            "variable": "Result Type"
        }
    )

    display_chart(fig, height=420)


    fig = px.bar(
        chart_data,
        x="Recall (%)",
        y="profile",
        orientation="h",
        color_discrete_sequence=[
            "#6366F1"
        ],
        text_auto=".3f",
        title="Category-Based Recall@10 by Profile"
    )

    fig.update_xaxes(
        ticksuffix="%",
        rangemode="tozero"
    )

    fig.update_yaxes(
        title=None,
        automargin=True
    )

    display_chart(fig, height=380)


    render_section(
        "Complete recommendation evaluation"
    )

    display_table(recommendation_eval)


    with st.expander(
        "Understanding recommendation metrics"
    ):

        st.markdown("""
        **Precision@10**

        Proportion of the top ten recommendations
        belonging to the expected job category.

        **Recall@10**

        Proportion of all category-relevant
        historical job records retrieved
        within the top ten recommendations.

        **Hit Rate@10**

        Proportion of evaluation profiles
        receiving at least one category-relevant
        recommendation.

        A top-ten ranking can have high precision
        but low recall when the number of
        category-relevant records is large.
        """)


    st.warning(
        f"Evaluation uses {len(recommendation_eval)} "
        "predefined profiles and expected job "
        "categories as relevance proxies. "
        "These metrics do not represent "
        "independently labeled recommendation "
        "accuracy or hiring success."
    )


# ==========================================
# METHODOLOGY AND LIMITATIONS
# ==========================================

with method_tab:

    render_section(
        "Machine learning methodology",
        "Understand the analytical techniques "
        "and evaluation process used in CareerIntel AI."
    )


    with st.container(border=True):

        st.subheader("Salary Prediction")

        st.markdown("""
        - Data cleaning and salary quality validation
        - Numerical and categorical feature engineering
        - Numerical feature preprocessing
        - One-hot encoding for categorical features
        - TF-IDF vectorization for skill features
        - Dummy Regressor baseline
        - Linear Regression
        - Random Forest Regressor
        - XGBoost Regressor
        - Hyperparameter tuning
        - Log-transformed salary target experiments
        - Fresher-specific model evaluation
        """)


    with st.container(border=True):

        st.subheader("Job Recommendation")

        st.markdown("""
        - Skill normalization
        - TF-IDF vectorization
        - Cosine similarity
        - Weighted skill and role similarity
        - Experience and location filtering
        - Job category and work-mode filtering
        - Exact-match skill gap analysis
        """)


    with st.container(border=True):

        st.subheader("Career Roadmap")

        st.markdown("""
        - Historical market demand analysis
        - Missing skill identification
        - Rule-based learning stage classification
        - Related learning topic grouping
        - Estimated learning duration
        - Personalized study scheduling
        """)


    # ======================================
    # REGRESSION METRIC DEFINITIONS
    # ======================================

    render_section(
        "Understanding regression metrics"
    )

    with st.container(border=True):

        st.subheader("Mean Absolute Error")

        st.latex(
            r"MAE = \frac{1}{n}"
            r"\sum_{i=1}^{n}|y_i-\hat{y}_i|"
        )

        st.write(
            "Measures the average absolute "
            "difference between actual and "
            "predicted salaries."
        )

        st.metric(
            "Selected Model MAE",
            f"{metadata['test_mae']:.4f} LPA"
        )


    with st.container(border=True):

        st.subheader("Root Mean Squared Error")

        st.latex(
            r"RMSE = \sqrt{\frac{1}{n}"
            r"\sum_{i=1}^{n}(y_i-\hat{y}_i)^2}"
        )

        st.write(
            "Measures prediction error while "
            "penalizing larger errors more heavily."
        )

        st.metric(
            "Selected Model RMSE",
            f"{metadata['test_rmse']:.4f} LPA"
        )


    with st.container(border=True):

        st.subheader("Coefficient of Determination")

        st.latex(
            r"R^2 = 1 - "
            r"\frac{\sum_{i=1}^{n}(y_i-\hat{y}_i)^2}"
            r"{\sum_{i=1}^{n}(y_i-\bar{y})^2}"
        )

        st.write(
            "Measures the proportion of salary "
            "variation explained relative to "
            "a mean-prediction baseline."
        )

        st.metric(
            "Selected Model R\u00b2",
            f"{metadata['test_r2']:.4f}"
        )

        st.caption(
            "R\u00b2 is not classification accuracy."
        )


    with st.container(border=True):

        st.subheader("Observed Salary Range Coverage")

        st.latex(
            r"Coverage = \frac{1}{n}"
            r"\sum_{i=1}^{n}"
            r"\mathbf{1}(L_i \leq y_i \leq U_i)"
            r"\times 100"
        )

        st.write(
            "Measures the percentage of actual "
            "test salaries falling within "
            "the estimated lower and upper "
            "salary bounds."
        )

        st.metric(
            "Observed Test Range Coverage",
            f"{metadata['test_interval_coverage'] * 100:.2f}%"
        )

        st.caption(
            "These are empirical error-based "
            "salary ranges, not formal "
            "confidence intervals."
        )


    # ======================================
    # MODEL LIMITATIONS
    # ======================================

    render_section(
        "Model transparency and limitations",
        "Important considerations when interpreting "
        "the project's analytical results."
    )


    with st.expander(
        "Historical data and salary availability",
        expanded=True
    ):

        st.markdown("""
        - The dataset represents historical job
          postings rather than current vacancies.

        - Salary information is unavailable for
          many records, potentially introducing
          selection bias.

        - Historical skill demand may differ
          from current industry requirements.
        """)


    with st.expander(
        "Salary model evaluation limitations"
    ):

        st.markdown("""
        - Fresher salary evaluation uses
          a small test sample.

        - The original test dataset was reused
          during model improvement.

        - Final test results are therefore not
          completely independent.

        - Estimated salary ranges are not
          guaranteed salaries or formal
          confidence intervals.

        - Improved fresher MAE does not imply
          improvement across every regression metric.
        """)


    with st.expander(
        "Job classification and recommendation limitations"
    ):

        st.markdown("""
        - Job categories are assigned using
          rules and skill information and
          may contain classification errors.

        - Recommendation evaluation uses
          category-based relevance proxies
          rather than human relevance judgments.

        - Skill matching does not measure
          actual proficiency or hiring probability.
        """)


    with st.expander(
        "Career roadmap limitations"
    ):

        st.markdown("""
        - Learning stages use predefined
          skill classification rules.

        - Estimated learning durations
          are rule-based planning estimates.

        - Roadmap completion does not guarantee
          professional competence or employment.
        """)


# ==========================================
# DOWNLOAD EVALUATION REPORTS
# ==========================================

render_section(
    "Download evaluation reports",
    "Access the saved experimental results "
    "and model comparison reports."
)

reports = {

    "Initial Model Comparison":
        "initial_model_comparison.csv",

    "Overall Test Comparison":
        "improved_model_test_comparison.csv",

    "Fresher Test Comparison":
        "improved_fresher_test_comparison.csv",

    "Recommendation Evaluation":
        "recommendation_evaluation.csv"
}

with st.container(border=True):

    selected_report = st.selectbox(
        "Select Evaluation Report",
        list(reports.keys())
    )

    report_filename = reports[
        selected_report
    ]

    report_data = load_report(
        report_filename
    )

    col1, col2 = st.columns(2)

    col1.metric(
        "Report Records",
        len(report_data)
    )

    col2.metric(
        "Report Columns",
        len(report_data.columns)
    )

    with st.expander(
        "Preview selected evaluation report"
    ):

        display_table(report_data)

    st.download_button(
        label="Download Evaluation Report (CSV)",
        data=report_data.to_csv(
            index=False
        ).encode("utf-8-sig"),
        file_name=report_filename,
        mime="text/csv",
        use_container_width=True,
        on_click="ignore"
    )


# ==========================================
# EXPLORE APPLICATION MODULES
# ==========================================

render_section(
    "Explore intelligence in action",
    "Use the models and analytical techniques "
    "through the interactive career tools."
)

left, right = st.columns(2)

with left:

    with st.container(border=True):

        st.subheader("Salary Predictor")

        st.write(
            "Estimate annual salaries using "
            "the selected regression model."
        )

        st.page_link(
            "pages/03_Salary_Prediction.py",
            label="Explore Salary Predictor",
            icon=":material/payments:",
            use_container_width=True
        )

with right:

    with st.container(border=True):

        st.subheader("AI Job Matcher")

        st.write(
            "Explore NLP-based job recommendations "
            "using your skills and career preferences."
        )

        st.page_link(
            "pages/04_Job_Recommendations.py",
            label="Explore AI Job Matcher",
            icon=":material/work:",
            use_container_width=True
        )


# ==========================================
# FOOTER
# ==========================================

render_footer()