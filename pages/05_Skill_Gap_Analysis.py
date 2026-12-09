import html
import pandas as pd
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go

from src.data_loader import load_recommendation_data

from src.recommendation_engine import parse_json_list

from src.skill_gap import (
    analyze_career_skill_gap,
    analyze_job_skill_gap
)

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
    page_title="Skill Gap Analyzer | CareerIntel AI",
    page_icon=":material/target:",
    layout="wide"
)

apply_global_style()


# ==========================================
# CUSTOM PAGE STYLING
# ==========================================

st.html("""
<style>

.ci-gap-tag {
    display: inline-block;
    padding: 7px 13px;
    margin: 4px 4px 4px 0;
    border-radius: 8px;
    font-size: 13px;
    font-weight: 500;
    max-width: 100%;
    overflow-wrap: anywhere;
}

.ci-gap-existing {
    background: rgba(45, 212, 191, 0.12);
    color: #5EEAD4;
    border: 1px solid rgba(45, 212, 191, 0.25);
}

.ci-gap-missing {
    background: rgba(251, 191, 36, 0.10);
    color: #FCD34D;
    border: 1px solid rgba(251, 191, 36, 0.25);
}

.ci-gap-neutral {
    background: rgba(139, 92, 246, 0.12);
    color: #C4B5FD;
    border: 1px solid rgba(139, 92, 246, 0.25);
}

.ci-gap-heading {
    font-size: 13px;
    font-weight: 700;
    letter-spacing: 1px;
    margin-bottom: 12px;
}

.ci-gap-job-title {
    font-size: 26px;
    font-weight: 750;
    color: #F8FAFC;
    margin-bottom: 10px;
    overflow-wrap: anywhere;
}

.ci-gap-job-description {
    color: #94A3B8;
    font-size: 14px;
    line-height: 1.8;
}

</style>
""")


# ==========================================
# REUSABLE DISPLAY FUNCTIONS
# ==========================================

def default_index(options, preferred):

    return (
        options.index(preferred)
        if preferred in options
        else 0
    )


def format_percentage(value):

    if pd.isna(value):
        return "Unavailable"

    return f"{value:.2f}%"


def parse_skills(value):

    return [
        skill.strip()
        for skill in value.split(",")
        if skill.strip()
    ]


def safe_text(value):

    if pd.isna(value):
        return "Not Available"

    return html.escape(str(value))


def render_skill_tags(skills, tag_type):

    if not skills:
        return

    tags = "".join(
        f'<span class="ci-gap-tag '
        f'ci-gap-{tag_type}">'
        f'{html.escape(str(skill))}'
        f'</span>'
        for skill in skills
    )

    st.html(tags)


def render_coverage_chart(
    existing_count,
    missing_count,
    coverage
):

    if existing_count + missing_count == 0:

        st.info(
            "Skill coverage is unavailable."
        )

        return

    fig = go.Figure(
        data=[
            go.Pie(
                labels=[
                    "Existing Skills",
                    "Missing Skills"
                ],
                values=[
                    existing_count,
                    missing_count
                ],
                hole=0.72,
                marker=dict(
                    colors=[
                        "#2DD4BF",
                        "#FBBF24"
                    ],
                    line=dict(
                        color="#151D30",
                        width=3
                    )
                ),
                textinfo="none",
                sort=False,
                hovertemplate=(
                    "%{label}<br>"
                    "Skills: %{value}<br>"
                    "%{percent}"
                    "<extra></extra>"
                )
            )
        ]
    )

    fig = style_chart(
        fig,
        height=380
    )

    fig.update_layout(
        annotations=[
            dict(
                text=(
                    f"<b>{format_percentage(coverage)}</b>"
                    "<br>"
                    "<span style='font-size:12px'>"
                    "Skill Coverage"
                    "</span>"
                ),
                x=0.5,
                y=0.5,
                font=dict(
                    size=24,
                    color="#F8FAFC"
                ),
                showarrow=False
            )
        ],
        legend=dict(
            orientation="h",
            y=-0.12,
            x=0.5,
            xanchor="center"
        ),
        margin=dict(
            l=20,
            r=20,
            t=20,
            b=60
        )
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
        theme=None
    )


def render_demand_chart(
    skill_table,
    height=500
):

    if skill_table.empty:

        st.info(
            "No market skill demand information available."
        )

        return

    chart_data = (
        skill_table
        .sort_values(
            ["job_count", "skill"],
            ascending=[True, False]
        )
    )

    fig = px.bar(
        chart_data,
        x="demand_percentage",
        y="skill",
        color="status",
        orientation="h",
        custom_data=["job_count"],
        labels={
            "demand_percentage": "Market Demand (%)",
            "skill": "Skill",
            "status": "Skill Status"
        },
        color_discrete_map={
            "Existing Skill": "#2DD4BF",
            "Missing Skill": "#FBBF24"
        },
        category_orders={
            "skill": chart_data["skill"].tolist()
        }
    )

    fig.update_traces(
        hovertemplate=(
            "<b>%{y}</b><br>"
            "Market Demand: %{x:.2f}%<br>"
            "Job Records: %{customdata[0]}"
            "<extra></extra>"
        )
    )

    fig = style_chart(
        fig,
        height=height
    )

    fig.update_layout(
        legend=dict(
            orientation="h",
            y=1.08,
            x=0
        )
    )

    fig.update_xaxes(
        ticksuffix="%",
        rangemode="tozero"
    )

    fig.update_yaxes(
        title=None,
        automargin=True
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
        theme=None
    )


# ==========================================
# PAGE HEADER
# ==========================================

render_hero(
    title="Bridge the gap. Build your future.",
    description=(
        "Compare your existing skills with "
        "historical industry requirements, "
        "identify missing competencies and "
        "discover your learning priorities."
    ),
    eyebrow="05 / SKILL GAP INTELLIGENCE"
)


# ==========================================
# LOAD DATASET
# ==========================================

try:

    df = load_recommendation_data()

except Exception as error:

    st.error(
        f"Unable to load skill gap data: {error}"
    )

    st.stop()


# ==========================================
# OVERVIEW METRICS
# ==========================================

render_section(
    "Understand your skill gaps",
    "Explore career-level and individual-job "
    "skill requirements."
)

col1, col2, col3 = st.columns(3)

col1.metric(
    "Technical Job Records",
    f"{len(df):,}"
)

col2.metric(
    "Technical Job Categories",
    df["job_category"].nunique()
)

col3.metric(
    "Analysis Modes",
    2
)


# ==========================================
# PREPARE FILTER OPTIONS
# ==========================================

categories = sorted(
    df["job_category"]
    .dropna()
    .unique()
    .tolist()
)

cities = set()

for value in df["city_list"]:

    for city in parse_json_list(value):

        if str(city).strip():

            cities.add(
                str(city).strip()
            )

locations = ["All"] + sorted(cities)


# ==========================================
# SESSION STATE
# ==========================================

if "career_gap_result" not in st.session_state:

    st.session_state.career_gap_result = None


if "individual_gap_result" not in st.session_state:

    st.session_state.individual_gap_result = None


# ==========================================
# ANALYSIS TABS
# ==========================================

career_tab, job_tab = st.tabs([

    "Career Skill Gap",

    "Individual Job Skill Gap"

])


# ==========================================
# CAREER-SPECIFIC SKILL GAP
# ==========================================

with career_tab:

    render_section(
        "Define your career goals",
        "Compare your skills against the most "
        "frequently listed skills in your "
        "preferred technical career category."
    )


    # ======================================
    # CAREER PROFILE FORM
    # ======================================

    with st.form("career_skill_gap_form"):

        left, right = st.columns(2)

        with left:

            st.subheader("Career preferences")

            job_category = st.selectbox(
                "Target Job Category",
                categories,
                index=default_index(
                    categories,
                    "Data Analytics & BI"
                )
            )

            preferred_location = st.selectbox(
                "Preferred Location",
                locations
            )

            top_n = st.selectbox(
                "Number of Market Skills",
                [10, 15, 20, 25, 30],
                index=1
            )

        with right:

            st.subheader("Experience profile")

            experience_years = st.number_input(
                "Your Experience (Years)",
                min_value=0.0,
                max_value=35.0,
                value=0.0,
                step=0.5
            )

            ignore_experience = st.checkbox(
                "Include all experience levels",
                value=False
            )

            st.caption(
                "Experience filtering selects jobs "
                "whose advertised experience range "
                "includes your experience."
            )


        st.divider()

        st.subheader("Your existing skills")

        skills_input = st.text_area(
            "Your Existing Skills (Comma Separated)",
            value="Python, SQL, Excel, Power BI",
            height=120,
            placeholder=(
                "Python, SQL, Machine Learning..."
            )
        )

        st.caption(
            "You can leave this field empty "
            "to explore all selected target skills."
        )

        submitted = st.form_submit_button(
            "Analyze My Skill Gaps",
            type="primary",
            use_container_width=True
        )


    # ======================================
    # GENERATE CAREER ANALYSIS
    # ======================================

    if submitted:

        st.session_state.career_gap_result = None

        user_skills = parse_skills(
            skills_input
        )

        try:

            with st.spinner(
                "Analyzing historical market "
                "skill requirements..."
            ):

                result = analyze_career_skill_gap(

                    user_skills=user_skills,

                    job_category=job_category,

                    experience_years=(
                        None
                        if ignore_experience
                        else experience_years
                    ),

                    preferred_location=preferred_location,

                    top_n=top_n
                )

            st.session_state.career_gap_result = {

                "result": result,

                "user_skills": user_skills,

                "job_category": job_category,

                "preferred_location": preferred_location,

                "experience_years": (
                    None
                    if ignore_experience
                    else experience_years
                ),

                "top_n": top_n
            }

        except Exception as error:

            st.error(
                f"Skill gap analysis failed: {error}"
            )


    # ======================================
    # DISPLAY CAREER ANALYSIS
    # ======================================

    saved_career = (
        st.session_state.career_gap_result
    )


    if saved_career is not None:

        result = saved_career["result"]

        render_section(
            "Your career skill insights",
            f"Target career: "
            f"{saved_career['job_category']}"
        )


        if result["skill_table"].empty:

            st.warning(
                "No skill requirements were found "
                "for the selected filters."
            )

            st.info(
                "Try another location, "
                "experience level or job category."
            )

        else:

            st.success(
                "Career skill gap analysis "
                "completed successfully."
            )


            # ==============================
            # DATA COVERAGE METRICS
            # ==============================

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Target Job Records",
                f"{result['total_jobs']:,}"
            )

            col2.metric(
                "Jobs with Available Skills",
                f"{result['jobs_with_skills']:,}"
            )

            col3.metric(
                "Target Market Skills",
                result["total_target_skills"]
            )


            # ==============================
            # SKILL COVERAGE METRICS
            # ==============================

            col1, col2, col3, col4 = st.columns(4)

            col1.metric(
                "Existing Target Skills",
                result["existing_skill_count"]
            )

            col2.metric(
                "Missing Target Skills",
                result["missing_skill_count"]
            )

            col3.metric(
                "Skill Coverage",
                format_percentage(
                    result["skill_coverage_percentage"]
                )
            )

            col4.metric(
                "Demand-Weighted Coverage",
                format_percentage(
                    result["weighted_coverage_percentage"]
                )
            )


            coverage = result[
                "skill_coverage_percentage"
            ]

            if pd.notna(coverage):

                st.progress(
                    min(
                        max(
                            float(coverage) / 100,
                            0.0
                        ),
                        1.0
                    )
                )

            st.caption(
                "Coverage represents the proportion "
                "of selected target skills that "
                "match your entered skills."
            )


            if result["jobs_with_skills"] < 30:

                st.warning(
                    "This analysis uses a small "
                    "number of historical job records. "
                    "Interpret market demand "
                    "percentages carefully."
                )


            # ==============================
            # SUBMITTED PROFILE
            # ==============================

            with st.expander(
                "View your submitted career profile"
            ):

                left, right = st.columns(2)

                with left:

                    st.write(
                        "**Target Career:**",
                        saved_career["job_category"]
                    )

                    st.write(
                        "**Preferred Location:**",
                        saved_career["preferred_location"]
                    )

                with right:

                    submitted_experience = (
                        saved_career["experience_years"]
                    )

                    st.write(
                        "**Experience:**",
                        (
                            "All experience levels"
                            if submitted_experience is None
                            else (
                                f"{submitted_experience:g}"
                                " years"
                            )
                        )
                    )

                    st.write(
                        "**Requested Target Skills:**",
                        saved_career["top_n"]
                    )

                st.caption("YOUR SUBMITTED SKILLS")

                if saved_career["user_skills"]:

                    render_skill_tags(
                        saved_career["user_skills"],
                        "neutral"
                    )

                else:

                    st.caption(
                        "No existing skills entered."
                    )


            # ==============================
            # SKILL COVERAGE VISUALIZATION
            # ==============================

            render_section(
                "Visualize your skill coverage",
                "Understand the relationship between "
                "your existing skills and "
                "historical market demand."
            )

            left, right = st.columns([1, 1.5])

            with left:

                st.subheader(
                    "Skill Coverage Distribution"
                )

                render_coverage_chart(
                    result["existing_skill_count"],
                    result["missing_skill_count"],
                    coverage
                )

            with right:

                st.subheader(
                    "Market Skill Demand"
                )

                render_demand_chart(
                    result["skill_table"],
                    height=max(
                        420,
                        len(result["skill_table"]) * 30 + 100
                    )
                )


            # ==============================
            # EXISTING AND MISSING SKILLS
            # ==============================

            render_section(
                "Your skill portfolio",
                "Identify your strengths and "
                "the skills you should develop."
            )

            existing = result["existing_skills"]

            missing = result["missing_skills"]

            left, right = st.columns(2)

            with left:

                with st.container(border=True):

                    st.html("""
                    <div class="ci-gap-heading"
                         style="color:#2DD4BF;">
                        EXISTING TARGET SKILLS
                    </div>
                    """)

                    if existing.empty:

                        st.info(
                            "None of your entered skills "
                            "matched the selected "
                            "top market skills."
                        )

                    else:

                        render_skill_tags(
                            existing["skill"].tolist(),
                            "existing"
                        )

            with right:

                with st.container(border=True):

                    st.html("""
                    <div class="ci-gap-heading"
                         style="color:#FBBF24;">
                        SKILLS TO DEVELOP
                    </div>
                    """)

                    if missing.empty:

                        st.success(
                            "All selected target skills "
                            "matched your entered skills."
                        )

                    else:

                        render_skill_tags(
                            missing["skill"].tolist(),
                            "missing"
                        )


            # ==============================
            # PRIORITY LEARNING SKILLS
            # ==============================

            render_section(
                "Your learning priorities",
                "Missing skills ranked by "
                "historical market demand."
            )

            if missing.empty:

                st.success(
                    "No missing skills were identified "
                    "among the selected target skills."
                )

            else:

                priority_data = (
                    missing
                    .sort_values(
                        ["job_count", "skill"],
                        ascending=[False, True]
                    )
                    .reset_index(drop=True)
                )

                top_priority = priority_data.iloc[0]

                with st.container(border=True):

                    st.caption(
                        "HIGHEST-DEMAND MISSING SKILL"
                    )

                    st.subheader(
                        str(top_priority["skill"])
                    )

                    col1, col2 = st.columns(2)

                    col1.metric(
                        "Market Demand",
                        format_percentage(
                            top_priority[
                                "demand_percentage"
                            ]
                        )
                    )

                    col2.metric(
                        "Historical Job Records",
                        f"{top_priority['job_count']:,}"
                    )


                render_demand_chart(
                    priority_data,
                    height=max(
                        350,
                        len(priority_data) * 30 + 100
                    )
                )


                priority_display = (
                    priority_data.rename(
                        columns={
                            "skill": "Skill to Learn",
                            "job_count": "Job Records",
                            "demand_percentage": "Demand (%)",
                            "status": "Status"
                        }
                    )
                )

                priority_display.insert(
                    0,
                    "Priority",
                    range(
                        1,
                        len(priority_display) + 1
                    )
                )

                st.dataframe(
                    priority_display,
                    hide_index=True,
                    use_container_width=True
                )

                st.caption(
                    "Priority is based on historical "
                    "market demand, not learning "
                    "difficulty or prerequisite order."
                )


            # ==============================
            # COMPLETE SKILL GAP REPORT
            # ==============================

            render_section(
                "Complete skill gap report",
                "Review and download your "
                "personalized skill analysis."
            )

            report = result[
                "skill_table"
            ].rename(columns={

                "skill": "Skill",

                "job_count": "Job Records",

                "demand_percentage": "Demand (%)",

                "status": "Skill Status"
            })

            st.dataframe(
                report,
                hide_index=True,
                use_container_width=True
            )

            st.download_button(
                label="Download Skill Gap Report (CSV)",
                data=result["skill_table"].to_csv(
                    index=False
                ).encode("utf-8-sig"),
                file_name="careerintel_skill_gap.csv",
                mime="text/csv",
                use_container_width=True,
                on_click="ignore"
            )


    else:

        with st.container(border=True):

            st.subheader(
                "Your career skill report "
                "will appear here"
            )

            st.write(
                "Complete your career profile "
                "and select Analyze My Skill Gaps "
                "to discover existing skills, "
                "missing skills and learning priorities."
            )


# ==========================================
# INDIVIDUAL JOB SKILL GAP
# ==========================================

with job_tab:

    render_section(
        "Analyze a specific job",
        "Compare your existing skills with "
        "the listed requirements of an "
        "individual historical job posting."
    )


    selected_category = st.selectbox(
        "Filter Job Category",
        ["All"] + categories,
        key="specific_job_category"
    )

    filtered_jobs = df.copy()

    if selected_category != "All":

        filtered_jobs = filtered_jobs[
            filtered_jobs["job_category"]
            == selected_category
        ]


    # ======================================
    # JOB SEARCH
    # ======================================

    job_search = st.text_input(
        "Search Job Title or Company",
        placeholder=(
            "Example: Data Analyst"
        ),
        key="specific_job_search"
    )

    if job_search.strip():

        search_term = job_search.strip()

        title_matches = (
            filtered_jobs["title"]
            .fillna("")
            .astype(str)
            .str.contains(
                search_term,
                case=False,
                regex=False,
                na=False
            )
        )

        company_matches = (
            filtered_jobs["companyName"]
            .fillna("")
            .astype(str)
            .str.contains(
                search_term,
                case=False,
                regex=False,
                na=False
            )
        )

        filtered_jobs = filtered_jobs[
            title_matches | company_matches
        ]


    st.caption(
        f"{len(filtered_jobs):,} historical "
        "job records available for selection."
    )


    job_labels = {

        row.record_id: (
            f"{row.title} | "
            f"{row.companyName} | "
            f"ID: {row.record_id}"
        )

        for row in filtered_jobs[
            [
                "record_id",
                "title",
                "companyName"
            ]
        ].itertuples(index=False)
    }


    # ======================================
    # INDIVIDUAL JOB PROFILE FORM
    # ======================================

    if not job_labels:

        st.warning(
            "No jobs are available "
            "for the selected filters."
        )

    else:

        with st.form("specific_job_gap_form"):

            selected_record = st.selectbox(
                "Select Historical Job Posting",
                options=list(job_labels.keys()),
                format_func=lambda value: (
                    job_labels[value]
                )
            )

            job_skills_input = st.text_area(
                "Your Skills (Comma Separated)",
                value="Python, SQL, Azure DevOps",
                height=120,
                key="specific_job_skills"
            )

            job_submitted = st.form_submit_button(
                "Analyze Job Skill Gap",
                type="primary",
                use_container_width=True
            )


        # ==================================
        # GENERATE INDIVIDUAL ANALYSIS
        # ==================================

        if job_submitted:

            st.session_state.individual_gap_result = None

            user_skills = parse_skills(
                job_skills_input
            )

            try:

                with st.spinner(
                    "Comparing your skills with "
                    "the selected job requirements..."
                ):

                    result = analyze_job_skill_gap(
                        user_skills,
                        selected_record
                    )

                st.session_state.individual_gap_result = {

                    "result": result,

                    "user_skills": user_skills
                }

            except Exception as error:

                st.error(
                    f"Job skill gap analysis failed: {error}"
                )


    # ======================================
    # DISPLAY INDIVIDUAL ANALYSIS
    # ======================================

    saved_job = (
        st.session_state.individual_gap_result
    )

    if saved_job is not None:

        result = saved_job["result"]

        render_section(
            "Your individual job skill report",
            "Results for the last submitted "
            "historical job profile."
        )

        with st.container(border=True):

            st.html(f"""
            <div class="ci-gap-job-title">
                {safe_text(result["job_title"])}
            </div>

            <div class="ci-gap-job-description">
                <b>Company:</b>
                {safe_text(result["company"])}
                <br>

                <b>Job Category:</b>
                {safe_text(result["job_category"])}
                <br>

                <b>Location:</b>
                {safe_text(result["location"])}
                <br>

                <b>Record ID:</b>
                {safe_text(result["record_id"])}
            </div>
            """)


        col1, col2, col3, col4 = st.columns(4)

        col1.metric(
            "Required Skills",
            result["required_skill_count"]
        )

        col2.metric(
            "Matched Skills",
            result["matched_skill_count"]
        )

        col3.metric(
            "Missing Skills",
            len(result["missing_skills"])
        )

        col4.metric(
            "Listed Skill Match",
            format_percentage(
                result["skill_match_percentage"]
            )
        )


        if pd.notna(
            result["skill_match_percentage"]
        ):

            st.progress(
                min(
                    max(
                        float(
                            result["skill_match_percentage"]
                        ) / 100,
                        0.0
                    ),
                    1.0
                )
            )


        with st.expander(
            "View your submitted skills"
        ):

            if saved_job["user_skills"]:

                render_skill_tags(
                    saved_job["user_skills"],
                    "neutral"
                )

            else:

                st.caption(
                    "No existing skills entered."
                )


        if result["required_skill_count"] == 0:

            st.warning(
                "Listed skill requirements are "
                "unavailable for this job record."
            )

        else:

            left, right = st.columns([1, 1.2])

            with left:

                st.subheader(
                    "Job Skill Coverage"
                )

                render_coverage_chart(
                    result["matched_skill_count"],
                    len(result["missing_skills"]),
                    result["skill_match_percentage"]
                )

            with right:

                with st.container(border=True):

                    st.html("""
                    <div class="ci-gap-heading"
                         style="color:#2DD4BF;">
                        MATCHED SKILLS
                    </div>
                    """)

                    if result["matched_skills"]:

                        render_skill_tags(
                            result["matched_skills"],
                            "existing"
                        )

                    else:

                        st.info(
                            "No exact skill matches found."
                        )


                with st.container(border=True):

                    st.html("""
                    <div class="ci-gap-heading"
                         style="color:#FBBF24;">
                        MISSING SKILLS
                    </div>
                    """)

                    if result["missing_skills"]:

                        render_skill_tags(
                            result["missing_skills"],
                            "missing"
                        )

                    else:

                        st.success(
                            "All listed skills matched."
                        )


            # ==============================
            # INDIVIDUAL JOB REPORT EXPORT
            # ==============================

            job_report = pd.DataFrame(

                [
                    {
                        "skill": skill,
                        "status": "Matched Skill"
                    }
                    for skill in result["matched_skills"]
                ]

                +

                [
                    {
                        "skill": skill,
                        "status": "Missing Skill"
                    }
                    for skill in result["missing_skills"]
                ]
            )

            job_report.insert(
                0,
                "record_id",
                result["record_id"]
            )

            job_report.insert(
                1,
                "job_title",
                result["job_title"]
            )

            render_section(
                "Individual job skill report"
            )

            st.dataframe(
                job_report,
                hide_index=True,
                use_container_width=True
            )

            st.download_button(
                label="Download Job Skill Gap Report (CSV)",
                data=job_report.to_csv(
                    index=False
                ).encode("utf-8-sig"),
                file_name="careerintel_job_skill_gap.csv",
                mime="text/csv",
                use_container_width=True,
                on_click="ignore"
            )


    else:

        with st.container(border=True):

            st.subheader(
                "Your individual job analysis "
                "will appear here"
            )

            st.write(
                "Select a historical job posting "
                "and enter your skills to identify "
                "matched and missing requirements."
            )


# ==========================================
# NEXT CAREER STEPS
# ==========================================

render_section(
    "Turn skill gaps into career growth",
    "Use your analysis to plan your next steps."
)

left, right = st.columns(2)

with left:

    with st.container(border=True):

        st.subheader("Career Roadmap")

        st.write(
            "Create a structured learning plan "
            "based on your missing skills "
            "and historical market demand."
        )

        st.page_link(
            "pages/06_Career_Roadmap.py",
            label="Build My Career Roadmap",
            icon=":material/route:",
            use_container_width=True
        )

with right:

    with st.container(border=True):

        st.subheader("AI Job Matcher")

        st.write(
            "Discover relevant job profiles "
            "based on your current skills "
            "and career preferences."
        )

        st.page_link(
            "pages/04_Job_Recommendations.py",
            label="Explore Matching Jobs",
            icon=":material/work:",
            use_container_width=True
        )


# ==========================================
# METHODOLOGY
# ==========================================

render_section(
    "Understanding skill gap intelligence"
)

with st.expander(
    "How is skill coverage calculated?"
):

    st.markdown("""
    **Skill Coverage**

    Number of existing target skills divided
    by the total number of selected target
    skills, multiplied by 100.

    **Demand-Weighted Coverage**

    Total job counts associated with matched
    target skills divided by total job counts
    across all selected target skills,
    multiplied by 100.

    **Market Demand**

    Number of target jobs mentioning a skill
    divided by the number of target jobs
    with available skill information,
    multiplied by 100.

    **Individual Job Skill Match**

    Number of matched listed skills divided
    by the total number of listed skills
    for that job, multiplied by 100.
    """)


with st.expander(
    "Analysis methodology and limitations"
):

    st.markdown("""
    - Skills are normalized before matching.

    - Each skill is counted once per job.

    - Historical market skills are ranked
      by job-record frequency.

    - Skill coverage uses normalized
      exact matches.

    - Related skills such as Excel and
      Advanced Excel may be treated separately.

    - Missing skills are ranked by market
      demand, not learning difficulty.

    - Results depend on the selected filters
      and available historical records.

    - Coverage percentages do not represent
      proficiency, employability or
      hiring probability.

    - Historical market demand may differ
      from current industry requirements.
    """)


st.info(
    "Use skill gap analysis as a career "
    "planning and learning prioritization tool, "
    "rather than a complete assessment "
    "of professional competence."
)


# ==========================================
# FOOTER
# ==========================================
render_footer()