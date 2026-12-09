import streamlit as st
import plotly.express as px

from src.data_loader import load_job_data

from src.analytics import (
    get_skill_data,
    get_skill_kpis,
    get_skill_demand,
    get_individual_skill_analysis,
    get_category_demand,
    get_location_demand,
    get_experience_distribution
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
    page_title="Skill Intelligence | CareerIntel AI",
    page_icon=":material/psychology:",
    layout="wide"
)

apply_global_style()


# ==========================================
# PAGE HEADER
# ==========================================

render_hero(
    title="Build skills that matter.",
    description=(
        "Discover in-demand skills, understand "
        "technical requirements and make informed "
        "learning decisions using historical "
        "job market intelligence."
    ),
    eyebrow="02 / SKILL INTELLIGENCE"
)


# ==========================================
# LOAD DATA
# ==========================================

try:
    df = load_job_data()

except Exception as error:
    st.error(f"Unable to load skill data: {error}")
    st.stop()


# ==========================================
# INTERACTIVE FILTERS
# ==========================================

render_section(
    "Customize skill analysis",
    "Explore skill demand across different "
    "job categories and career stages."
)

with st.container(border=True):

    col1, col2, col3, col4 = st.columns(4)

    with col1:

        domain = st.selectbox(
            "Job Domain",
            ["All"] + sorted(
                df["job_domain"]
                .dropna()
                .unique()
                .tolist()
            )
        )

    with col2:

        category = st.selectbox(
            "Job Category",
            ["All"] + sorted(
                df["job_category"]
                .dropna()
                .unique()
                .tolist()
            )
        )

    with col3:

        experience = st.selectbox(
            "Experience Level",
            ["All"] + sorted(
                df["experience_level"]
                .dropna()
                .unique()
                .tolist()
            )
        )

    with col4:

        top_n = st.slider(
            "Number of Skills",
            min_value=5,
            max_value=30,
            value=15
        )


# ==========================================
# APPLY FILTERS
# ==========================================

filtered_df = df.copy()

if domain != "All":
    filtered_df = filtered_df[
        filtered_df["job_domain"] == domain
    ]

if category != "All":
    filtered_df = filtered_df[
        filtered_df["job_category"] == category
    ]

if experience != "All":
    filtered_df = filtered_df[
        filtered_df["experience_level"] == experience
    ]

if filtered_df.empty:

    st.warning(
        "No job records match your selected filters."
    )

    render_footer()
    st.stop()


coverage = len(filtered_df) / len(df) * 100

st.caption(
    f"Analyzing {len(filtered_df):,} of "
    f"{len(df):,} job records "
    f"({coverage:.2f}% of the dataset)."
)

st.progress(min(coverage / 100, 1.0))


# ==========================================
# SKILL KPI CARDS
# ==========================================

render_section(
    "Skill market overview",
    "Key skill indicators calculated from "
    "your selected market segment."
)

kpis = get_skill_kpis(filtered_df)

col1, col2, col3 = st.columns(3)

col1.metric(
    "Total Skill Mentions",
    f"{kpis['total_skill_mentions']:,}"
)

col2.metric(
    "Unique Skill Labels",
    f"{kpis['unique_skills']:,}"
)

col3.metric(
    "Jobs With Skills",
    f"{kpis['jobs_with_skills']:,}"
)

col4, col5, col6 = st.columns(3)

col4.metric(
    "Technical Skill Mentions",
    f"{kpis['technical_skill_mentions']:,}"
)

col5.metric(
    "Fresher Technical Skill Mentions",
    f"{kpis['fresher_technical_skill_mentions']:,}"
)

col6.metric(
    "Early-Career Technical Skill Mentions",
    f"{kpis['early_career_technical_skill_mentions']:,}"
)


# ==========================================
# PREPARE SKILL DATA
# ==========================================

skill_data = get_skill_data(filtered_df)

overall_demand = get_skill_demand(
    filtered_df,
    top_n
)

technical_df = filtered_df[
    filtered_df["is_tech_role"].fillna(False)
]

fresher_df = filtered_df[
    filtered_df["fresher_tech_eligible"].fillna(False)
]

early_career_df = filtered_df[
    filtered_df["early_career_tech_eligible"].fillna(False)
]

technical_demand = get_skill_demand(
    technical_df,
    top_n
)

fresher_demand = get_skill_demand(
    fresher_df,
    top_n
)

early_career_demand = get_skill_demand(
    early_career_df,
    top_n
)


# ==========================================
# REUSABLE SKILL CHART
# ==========================================

def render_skill_chart(data, title, color):

    if data.empty:

        st.info(
            "No skill data is available "
            "for this selection."
        )

        return

    fig = px.bar(
        data,
        x="Jobs",
        y="Skill",
        orientation="h",
        text="Jobs",
        title=title
    )

    fig.update_traces(
        marker_color=color,
        texttemplate="%{text:,}",
        textposition="auto"
    )

    fig = style_chart(
        fig,
        height=max(420, len(data) * 32 + 100)
    )

    fig.update_yaxes(
        autorange="reversed",
        title=None,
        automargin=True
    )

    fig.update_xaxes(
        title="Job Records",
        tickformat=",d"
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
        theme=None
    )


# ==========================================
# LEADING SKILL INSIGHTS
# ==========================================

render_section(
    "Skill demand highlights",
    "Identify the most frequently mentioned "
    "skills across different job segments."
)

insights = [
    (
        "OVERALL LEADING SKILL",
        overall_demand
    ),
    (
        "TECHNICAL LEADING SKILL",
        technical_demand
    ),
    (
        "FRESHER TECHNICAL LEADING SKILL",
        fresher_demand
    )
]

columns = st.columns(3)

for column, insight in zip(columns, insights):

    label, demand = insight

    with column:

        with st.container(border=True):

            st.caption(label)

            if not demand.empty:

                st.subheader(
                    str(demand.iloc[0]["Skill"])
                )

                st.write(
                    f"{demand.iloc[0]['Jobs']:,} "
                    "matching job records"
                )

            else:

                st.write("Not available")


# ==========================================
# ANALYTICS TABS
# ==========================================

render_section(
    "Explore skill intelligence",
    "Analyze market demand and discover "
    "skills relevant to your career goals."
)

tab1, tab2, tab3, tab4 = st.tabs([
    "Overall Skill Demand",
    "Technical Skills",
    "Fresher & Early Career",
    "Individual Skill Analysis"
])


# ==========================================
# TAB 1 - OVERALL SKILL DEMAND
# ==========================================

with tab1:

    render_section(
        "Most in-demand skills",
        "Skills ranked by the number of "
        "matching historical job records."
    )

    render_skill_chart(
        overall_demand,
        f"Top {top_n} In-Demand Skills",
        "#8B5CF6"
    )

    demand_table = overall_demand.copy()

    demand_table["Demand (%)"] = (
        demand_table["Jobs"]
        / len(filtered_df)
        * 100
    ).round(2)

    st.dataframe(
        demand_table,
        use_container_width=True,
        hide_index=True
    )

    st.download_button(
        label="Download Skill Demand Report",
        data=demand_table.to_csv(
            index=False
        ).encode("utf-8-sig"),
        file_name="careerintel_skill_demand.csv",
        mime="text/csv",
        use_container_width=True,
        on_click="ignore"
    )


# ==========================================
# TAB 2 - TECHNICAL SKILLS
# ==========================================

with tab2:

    render_section(
        "Technical skill intelligence",
        "Explore skills mentioned in job records "
        "classified as IT or technical roles."
    )

    col1, col2 = st.columns(2)

    col1.metric(
        "Technical Job Records",
        f"{len(technical_df):,}"
    )

    col2.metric(
        "Technical Skill Mentions",
        f"{kpis['technical_skill_mentions']:,}"
    )

    render_skill_chart(
        technical_demand,
        f"Top {top_n} Skills in Technical Roles",
        "#6366F1"
    )

    st.dataframe(
        technical_demand,
        use_container_width=True,
        hide_index=True
    )

    st.caption(
        "Skills mentioned in technical roles may "
        "include both technical and soft skills."
    )


# ==========================================
# TAB 3 - FRESHER AND EARLY CAREER
# ==========================================

with tab3:

    render_section(
        "Skills for your career journey",
        "Understand the skills requested "
        "in fresher and early-career technical roles."
    )

    left, right = st.columns(2)

    with left:

        st.metric(
            "Fresher Technical Jobs",
            f"{len(fresher_df):,}"
        )

        render_skill_chart(
            fresher_demand,
            f"Top {top_n} Fresher Skills",
            "#2DD4BF"
        )

        st.dataframe(
            fresher_demand,
            use_container_width=True,
            hide_index=True
        )

    with right:

        st.metric(
            "Early-Career Technical Jobs",
            f"{len(early_career_df):,}"
        )

        render_skill_chart(
            early_career_demand,
            f"Top {top_n} Early-Career Skills",
            "#60A5FA"
        )

        st.dataframe(
            early_career_demand,
            use_container_width=True,
            hide_index=True
        )

    st.info(
        "Early-career opportunities include fresher "
        "opportunities. These groups overlap and "
        "should not be added together."
    )


# ==========================================
# TAB 4 - INDIVIDUAL SKILL ANALYSIS
# ==========================================

with tab4:

    render_section(
        "Individual skill intelligence",
        "Explore the demand, job categories, "
        "locations and experience requirements "
        "associated with a selected skill."
    )

    available_skills = sorted(
        skill_data["Skill"].unique().tolist(),
        key=lambda skill: str(skill).lower()
    )

    if not available_skills:

        st.warning(
            "No skills are available for "
            "the selected filters."
        )

    else:

        default_index = next(
            (
                index
                for index, skill
                in enumerate(available_skills)
                if str(skill).lower() == "python"
            ),
            0
        )

        with st.container(border=True):

            selected_skill = st.selectbox(
                "Select a skill",
                available_skills,
                index=default_index
            )

        matching_jobs = get_individual_skill_analysis(
            filtered_df,
            selected_skill
        )

        matching_count = len(matching_jobs)

        demand_percentage = (
            matching_count
            / len(filtered_df)
            * 100
        )

        matching_technical = int(
            matching_jobs["is_tech_role"].sum()
        )

        matching_fresher = int(
            matching_jobs["fresher_tech_eligible"].sum()
        )

        col1, col2 = st.columns(2)

        col1.metric(
            "Matching Job Records",
            f"{matching_count:,}"
        )

        col2.metric(
            "Demand in Selected Segment",
            f"{demand_percentage:.2f}%"
        )

        col3, col4 = st.columns(2)

        col3.metric(
            "Matching Technical Jobs",
            f"{matching_technical:,}"
        )

        col4.metric(
            "Matching Fresher Technical Jobs",
            f"{matching_fresher:,}"
        )

        st.progress(
            min(demand_percentage / 100, 1.0)
        )

        st.caption(
            f"{selected_skill} appears in "
            f"{demand_percentage:.2f}% of job "
            "records in your selected market segment."
        )


        # ==================================
        # SKILL-SPECIFIC JOB CATEGORIES
        # ==================================

        category_data = get_category_demand(
            matching_jobs,
            top_n
        )

        location_data = get_location_demand(
            matching_jobs,
            top_n
        )

        left, right = st.columns(2)

        with left:

            if not category_data.empty:

                fig = px.bar(
                    category_data,
                    x="Jobs",
                    y="Job Category",
                    orientation="h",
                    title="Leading Job Categories",
                    text="Jobs"
                )

                fig.update_traces(
                    marker_color="#8B5CF6",
                    texttemplate="%{text:,}",
                    textposition="auto"
                )

                fig = style_chart(
                    fig,
                    height=max(
                        420,
                        len(category_data) * 32 + 100
                    )
                )

                fig.update_yaxes(
                    autorange="reversed",
                    title=None,
                    automargin=True
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True,
                    theme=None
                )

            else:

                st.info("No category data available.")


        # ==================================
        # SKILL-SPECIFIC LOCATIONS
        # ==================================

        with right:

            if not location_data.empty:

                fig = px.bar(
                    location_data,
                    x="Jobs",
                    y="Location",
                    orientation="h",
                    title="Leading Job Locations",
                    text="Jobs"
                )

                fig.update_traces(
                    marker_color="#6366F1",
                    texttemplate="%{text:,}",
                    textposition="auto"
                )

                fig = style_chart(
                    fig,
                    height=max(
                        420,
                        len(location_data) * 32 + 100
                    )
                )

                fig.update_yaxes(
                    autorange="reversed",
                    title=None,
                    automargin=True
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True,
                    theme=None
                )

            else:

                st.info("No location data available.")


        # ==================================
        # EXPERIENCE DISTRIBUTION
        # ==================================

        experience_data = (
            get_experience_distribution(
                matching_jobs
            )
        )

        if not experience_data.empty:

            fig = px.bar(
                experience_data,
                x="Experience Level",
                y="Jobs",
                color="Experience Level",
                text="Jobs",
                title=(
                    f"Experience Requirements "
                    f"for {selected_skill}"
                ),
                color_discrete_sequence=CHART_COLORS
            )

            fig.update_traces(
                texttemplate="%{text:,}",
                textposition="outside",
                cliponaxis=False
            )

            fig = style_chart(
                fig,
                height=460
            )

            fig.update_layout(
                showlegend=False
            )

            fig.update_xaxes(
                title=None,
                automargin=True
            )

            st.plotly_chart(
                fig,
                use_container_width=True,
                theme=None
            )


        # ==================================
        # MATCHING JOB RECORDS
        # ==================================

        render_section(
            "Matching job profiles",
            "Historical job records mentioning "
            "your selected skill."
        )

        display_columns = [
            "title",
            "companyName",
            "job_category",
            "city_cleaned",
            "experience_level",
            "skills_cleaned"
        ]

        display_df = matching_jobs[
            display_columns
        ].rename(columns={
            "title": "Job Title",
            "companyName": "Company",
            "job_category": "Job Category",
            "city_cleaned": "Location",
            "experience_level": "Experience Level",
            "skills_cleaned": "Required Skills"
        })

        st.dataframe(
            display_df.head(100),
            use_container_width=True,
            hide_index=True,
            height=400
        )

        st.caption(
            f"Showing up to 100 of "
            f"{matching_count:,} matching records."
        )


# ==========================================
# METHODOLOGY AND LIMITATIONS
# ==========================================

render_section(
    "Understanding skill intelligence"
)

with st.expander("Analysis methodology"):

    st.markdown("""
    - **Skill mentions:** Unique job-skill
      combinations in the selected records.

    - **Unique skill labels:** Distinct skill
      labels extracted from the dataset.

    - **Skill demand:** Number of job records
      mentioning a particular skill.

    - **Demand percentage:** Matching job
      records divided by total selected
      job records, multiplied by 100.

    - **Technical skills analysis:** Skills
      mentioned in records classified as
      technical roles.

    - **Fresher and early-career analysis:**
      Skills mentioned in eligible technical
      job records.
    """)


with st.expander("Dataset limitations"):

    st.markdown("""
    - The analysis represents historical
      job postings, not live market demand.

    - Skill labels may include synonyms,
      spelling variations and broad phrases.

    - Unique skill labels do not necessarily
      represent distinct professional skills.

    - Skill matching uses the existing
      extracted skill labels.

    - High skill demand does not guarantee
      employment.

    - Location counts may overlap.

    - Fresher and early-career groups overlap.
    """)


# ==========================================
# FOOTER
# ==========================================

render_footer()