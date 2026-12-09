import html
import pandas as pd
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go

from src.data_loader import load_recommendation_data
from src.recommendation_engine import parse_json_list
from src.career_roadmap import generate_career_roadmap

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
    page_title="Career Roadmap | CareerIntel AI",
    page_icon=":material/route:",
    layout="wide"
)

apply_global_style()


# ==========================================
# LEARNING STAGE CONFIGURATION
# ==========================================

STAGE_COLORS = {
    "Foundation": "#2DD4BF",
    "Core": "#8B5CF6",
    "Advanced": "#FBBF24"
}

STAGE_DESCRIPTIONS = {
    "Foundation": (
        "Build essential knowledge before "
        "moving to specialized skills."
    ),
    "Core": (
        "Develop practical competencies "
        "relevant to your target career."
    ),
    "Advanced": (
        "Strengthen specialized technical "
        "and professional capabilities."
    )
}

STAGES = [
    "Foundation",
    "Core",
    "Advanced"
]


# ==========================================
# CUSTOM PAGE STYLING
# ==========================================

st.html("""
<style>

.ci-roadmap-stage {
    border: 1px solid #263248;
    border-left: 5px solid;
    background: #151D30;
    border-radius: 14px;
    padding: 22px;
    margin-top: 20px;
    margin-bottom: 12px;
}

.ci-stage-number {
    font-size: 12px;
    font-weight: 800;
    letter-spacing: 2px;
    margin-bottom: 8px;
}

.ci-stage-title {
    font-size: 26px;
    font-weight: 750;
    color: #F8FAFC;
    margin-bottom: 8px;
}

.ci-stage-description {
    font-size: 14px;
    color: #94A3B8;
    line-height: 1.7;
}

.ci-stage-summary {
    font-size: 13px;
    color: #CBD5E1;
    margin-top: 14px;
}

.ci-topic-number {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 38px;
    height: 38px;
    border-radius: 10px;
    background: rgba(139, 92, 246, 0.15);
    color: #C4B5FD;
    font-size: 15px;
    font-weight: 800;
    margin-right: 12px;
}

.ci-topic-title {
    font-size: 21px;
    font-weight: 700;
    color: #F8FAFC;
    overflow-wrap: anywhere;
}

.ci-roadmap-tag {
    display: inline-block;
    padding: 7px 12px;
    margin: 4px 4px 4px 0;
    border-radius: 8px;
    background: rgba(139, 92, 246, 0.12);
    border: 1px solid rgba(139, 92, 246, 0.25);
    color: #C4B5FD;
    font-size: 12px;
    max-width: 100%;
    overflow-wrap: anywhere;
}

.ci-learning-summary {
    background: linear-gradient(
        135deg,
        #241747,
        #1E2450,
        #151D30
    );
    border: 1px solid #433568;
    border-radius: 18px;
    padding: 26px;
    margin-bottom: 20px;
}

.ci-learning-eyebrow {
    color: #C4B5FD;
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 2px;
}

.ci-learning-duration {
    color: #F8FAFC;
    font-size: 42px;
    font-weight: 800;
    margin-top: 12px;
}

.ci-learning-description {
    color: #CBD5E1;
    font-size: 15px;
    line-height: 1.7;
    margin-top: 8px;
}

@media (max-width: 768px) {

    .ci-roadmap-stage {
        padding: 16px;
    }

    .ci-stage-title {
        font-size: 22px;
    }

    .ci-learning-summary {
        padding: 20px;
    }

    .ci-learning-duration {
        font-size: 32px;
    }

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


def render_skill_tags(skills):

    if not skills:
        return

    tags = "".join(
        f'<span class="ci-roadmap-tag">'
        f'{html.escape(str(skill))}'
        f'</span>'
        for skill in skills
    )

    st.html(tags)


def render_stage_header(
    stage,
    stage_number,
    stage_data
):

    color = STAGE_COLORS[stage]

    topic_count = len(stage_data)

    total_hours = int(
        stage_data["estimated_hours"].sum()
    )

    if stage_data.empty:

        schedule_text = "No scheduled topics"

    else:

        start_day = int(
            stage_data["start_day"].min()
        )

        end_day = int(
            stage_data["end_day"].max()
        )

        schedule_text = (
            f"Day {start_day} - {end_day}"
        )

    st.html(f"""
    <div class="ci-roadmap-stage"
         style="border-left-color:{color};">

        <div class="ci-stage-number"
             style="color:{color};">
            LEARNING STAGE {stage_number:02d}
        </div>

        <div class="ci-stage-title">
            {html.escape(stage)}
        </div>

        <div class="ci-stage-description">
            {html.escape(STAGE_DESCRIPTIONS[stage])}
        </div>

        <div class="ci-stage-summary">
            {topic_count} learning topics
            &nbsp; | &nbsp;
            {total_hours} estimated hours
            &nbsp; | &nbsp;
            {schedule_text}
        </div>

    </div>
    """)


# ==========================================
# PAGE HEADER
# ==========================================

render_hero(
    title="Your ambition. Your roadmap.",
    description=(
        "Transform your skill gaps into a "
        "structured, market-driven learning "
        "journey based on your career goals "
        "and available study time."
    ),
    eyebrow="06 / PERSONALIZED CAREER ROADMAP"
)


# ==========================================
# LOAD DATASET
# ==========================================

try:

    df = load_recommendation_data()

except Exception as error:

    st.error(
        f"Unable to load roadmap data: {error}"
    )

    st.stop()


# ==========================================
# OVERVIEW METRICS
# ==========================================

render_section(
    "Plan your career growth",
    "Personalized learning recommendations "
    "supported by historical job market intelligence."
)

col1, col2, col3 = st.columns(3)

col1.metric(
    "Technical Job Records",
    f"{len(df):,}"
)

col2.metric(
    "Career Categories",
    df["job_category"].nunique()
)

col3.metric(
    "Learning Stages",
    3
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
# CAREER PROFILE FORM
# ==========================================

render_section(
    "Design your learning journey",
    "Choose your target career, existing "
    "skills and daily study availability."
)

with st.form("career_roadmap_form"):

    left, right = st.columns(2)

    with left:

        st.subheader("Career preferences")

        job_category = st.selectbox(
            "Target Career Category",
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

    with right:

        st.subheader("Learning preferences")

        daily_study_hours = st.slider(
            "Daily Study Hours",
            min_value=0.5,
            max_value=8.0,
            value=2.0,
            step=0.5
        )

        max_skills = st.selectbox(
            "Maximum Learning Topics",
            [5, 10, 15, 20],
            index=1
        )

        st.caption(
            "Your learning duration is calculated "
            "using the selected daily study hours "
            "and recommended learning topics."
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
        "Leave this field empty if you are "
        "starting your learning journey from scratch."
    )

    submitted = st.form_submit_button(
        "Generate My Career Roadmap",
        type="primary",
        use_container_width=True
    )


# ==========================================
# GENERATE CAREER ROADMAP
# ==========================================

if submitted:

    st.session_state.pop(
        "career_roadmap_result",
        None
    )

    st.session_state.pop(
        "career_roadmap_profile",
        None
    )

    user_skills = [
        skill.strip()
        for skill in skills_input.split(",")
        if skill.strip()
    ]

    try:

        with st.spinner(
            "Analyzing market demand and "
            "building your personalized learning plan..."
        ):

            result = generate_career_roadmap(

                user_skills=user_skills,

                job_category=job_category,

                experience_years=(
                    None
                    if ignore_experience
                    else experience_years
                ),

                preferred_location=preferred_location,

                daily_study_hours=daily_study_hours,

                max_skills=max_skills
            )

        st.session_state[
            "career_roadmap_result"
        ] = result

        st.session_state[
            "career_roadmap_profile"
        ] = {

            "user_skills": user_skills,

            "job_category": job_category,

            "preferred_location": preferred_location,

            "experience_years": (
                None
                if ignore_experience
                else experience_years
            ),

            "daily_study_hours": daily_study_hours,

            "max_skills": max_skills
        }

    except Exception as error:

        st.error(
            f"Roadmap generation failed: {error}"
        )


# ==========================================
# DISPLAY SAVED ROADMAP
# ==========================================

result = st.session_state.get(
    "career_roadmap_result"
)

saved_profile = st.session_state.get(
    "career_roadmap_profile"
)


if result is not None:

    roadmap = result["roadmap"].copy()

    render_section(
        "Your personalized learning plan",
        f"Target career: {result['job_category']}"
    )


    # ======================================
    # EMPTY ROADMAP
    # ======================================

    if roadmap.empty:

        st.warning(
            "No additional learning topics were "
            "identified for the selected profile "
            "and filters."
        )

        col1, col2 = st.columns(2)

        col1.metric(
            "Target Job Records",
            result["target_jobs"]
        )

        col2.metric(
            "Jobs with Skill Information",
            result["jobs_with_skills"]
        )

        st.info(
            "Try another location, experience "
            "level or career category. You may "
            "also already know the selected "
            "market-demanded skills."
        )


    else:

        st.success(
            "Your personalized career roadmap "
            "has been generated successfully."
        )


        # ==================================
        # LEARNING JOURNEY SUMMARY
        # ==================================

        total_days = result[
            "total_estimated_days"
        ]

        total_hours = result[
            "total_estimated_hours"
        ]

        total_weeks = result[
            "total_estimated_weeks"
        ]

        topic_count = result[
            "recommended_skill_count"
        ]

        study_hours = result[
            "daily_study_hours"
        ]

        career_name = html.escape(
            str(result["job_category"])
        )

        st.html(f"""
        <div class="ci-learning-summary">

            <div class="ci-learning-eyebrow">
                YOUR PERSONALIZED LEARNING JOURNEY
            </div>

            <div class="ci-learning-duration">
                {total_days:,} estimated days
            </div>

            <div class="ci-learning-description">
                Your roadmap for
                <b>{career_name}</b>
                includes {topic_count} learning topics
                and approximately {total_hours} study hours.
                At {study_hours:g} hours per day,
                your estimated learning duration is
                {total_weeks:.2f} weeks.
            </div>

        </div>
        """)


        # ==================================
        # MARKET COVERAGE METRICS
        # ==================================

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Target Job Records",
            f"{result['target_jobs']:,}"
        )

        col2.metric(
            "Jobs with Skill Information",
            f"{result['jobs_with_skills']:,}"
        )

        col3.metric(
            "Recommended Learning Topics",
            topic_count
        )


        # ==================================
        # LEARNING DURATION METRICS
        # ==================================

        render_section(
            "Your estimated study commitment"
        )

        col1, col2, col3, col4 = st.columns(4)

        col1.metric(
            "Daily Study Hours",
            f"{study_hours:g} hrs"
        )

        col2.metric(
            "Total Learning Hours",
            f"{total_hours:,} hrs"
        )

        col3.metric(
            "Estimated Days",
            f"{total_days:,}"
        )

        col4.metric(
            "Estimated Weeks",
            f"{total_weeks:.2f}"
        )

        st.caption(
            "Duration assumes consistent daily "
            "study without scheduled rest days. "
            "Actual learning time depends on "
            "prior knowledge, practice and "
            "topic complexity."
        )

        if result["jobs_with_skills"] < 30:

            st.warning(
                "This roadmap is based on a small "
                "historical job sample. Interpret "
                "market demand carefully."
            )


        # ==================================
        # SUBMITTED LEARNING PROFILE
        # ==================================

        if saved_profile is not None:

            with st.expander(
                "View your submitted learning profile"
            ):

                left, right = st.columns(2)

                with left:

                    st.write(
                        "**Target Career:**",
                        saved_profile["job_category"]
                    )

                    st.write(
                        "**Preferred Location:**",
                        saved_profile["preferred_location"]
                    )

                    experience = saved_profile[
                        "experience_years"
                    ]

                    st.write(
                        "**Experience:**",
                        (
                            "All experience levels"
                            if experience is None
                            else f"{experience:g} years"
                        )
                    )

                with right:

                    st.write(
                        "**Daily Study Hours:**",
                        saved_profile["daily_study_hours"]
                    )

                    st.write(
                        "**Maximum Learning Topics:**",
                        saved_profile["max_skills"]
                    )

                    st.write(
                        "**Unique Existing Skills:**",
                        result["existing_skill_count"]
                    )

                st.caption("YOUR SUBMITTED SKILLS")

                if saved_profile["user_skills"]:

                    render_skill_tags(
                        saved_profile["user_skills"]
                    )

                else:

                    st.caption(
                        "No existing skills entered."
                    )


        # ==================================
        # LEARNING STAGE DISTRIBUTION
        # ==================================

        render_section(
            "Understand your learning priorities",
            "Explore the distribution of learning "
            "topics and their historical market demand."
        )

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Foundation Topics",
            result["foundation_skills"]
        )

        col2.metric(
            "Core Topics",
            result["core_skills"]
        )

        col3.metric(
            "Advanced Topics",
            result["advanced_skills"]
        )

        stage_df = pd.DataFrame({

            "Stage": STAGES,

            "Topics": [
                result["foundation_skills"],
                result["core_skills"],
                result["advanced_skills"]
            ]
        })

        left, right = st.columns([1, 1.4])

        with left:

            st.subheader(
                "Learning Topic Distribution"
            )

            fig = go.Figure(
                data=[
                    go.Pie(
                        labels=stage_df["Stage"],
                        values=stage_df["Topics"],
                        hole=0.72,
                        sort=False,
                        textinfo="none",
                        marker=dict(
                            colors=[
                                STAGE_COLORS[stage]
                                for stage in STAGES
                            ],
                            line=dict(
                                color="#151D30",
                                width=3
                            )
                        ),
                        hovertemplate=(
                            "%{label}<br>"
                            "Topics: %{value}<br>"
                            "%{percent}"
                            "<extra></extra>"
                        )
                    )
                ]
            )

            fig = style_chart(
                fig,
                height=400
            )

            fig.update_layout(
                annotations=[
                    dict(
                        text=(
                            f"<b>{topic_count}</b>"
                            "<br>"
                            "<span style='font-size:12px'>"
                            "Learning Topics"
                            "</span>"
                        ),
                        x=0.5,
                        y=0.5,
                        showarrow=False,
                        font=dict(
                            size=30,
                            color="#F8FAFC"
                        )
                    )
                ],
                legend=dict(
                    orientation="h",
                    x=0.5,
                    xanchor="center",
                    y=-0.12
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


        with right:

            st.subheader(
                "Market Demand for Learning Topics"
            )

            demand_df = roadmap.sort_values(
                ["demand_percentage", "skill"],
                ascending=[True, False]
            )

            fig = px.bar(
                demand_df,
                x="demand_percentage",
                y="skill",
                color="learning_stage",
                orientation="h",
                custom_data=["job_count"],
                color_discrete_map=STAGE_COLORS,
                category_orders={
                    "skill": demand_df["skill"].tolist(),
                    "learning_stage": STAGES
                },
                labels={
                    "demand_percentage": (
                        "Historical Demand (%)"
                    ),
                    "skill": "Learning Topic",
                    "learning_stage": "Stage"
                }
            )

            fig.update_traces(
                hovertemplate=(
                    "<b>%{y}</b><br>"
                    "Historical Demand: %{x:.2f}%<br>"
                    "Reference Jobs: %{customdata[0]}"
                    "<extra></extra>"
                )
            )

            fig = style_chart(
                fig,
                height=max(
                    400,
                    len(roadmap) * 30 + 100
                )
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


        # ==================================
        # LEARNING JOURNEY STAGES
        # ==================================

        render_section(
            "Your step-by-step learning journey",
            "Follow the recommended learning "
            "sequence from foundational knowledge "
            "to specialized career skills."
        )


        for stage_number, stage in enumerate(
            STAGES,
            start=1
        ):

            stage_data = roadmap[
                roadmap["learning_stage"] == stage
            ]

            render_stage_header(
                stage,
                stage_number,
                stage_data
            )

            if stage_data.empty:

                st.info(
                    "No additional learning topics "
                    "were selected for this stage."
                )

                continue


            for _, topic in stage_data.iterrows():

                with st.container(border=True):

                    topic_name = html.escape(
                        str(topic["skill"]).title()
                    )

                    order = int(
                        topic["learning_order"]
                    )

                    st.html(f"""
                    <div>
                        <span class="ci-topic-number">
                            {order:02d}
                        </span>

                        <span class="ci-topic-title">
                            {topic_name}
                        </span>
                    </div>
                    """)


                    col1, col2, col3 = st.columns(3)

                    col1.metric(
                        "Historical Demand",
                        (
                            f"{topic['demand_percentage']:.2f}%"
                        )
                    )

                    col2.metric(
                        "Estimated Study Hours",
                        f"{int(topic['estimated_hours'])} hrs"
                    )

                    col3.metric(
                        "Learning Schedule",
                        (
                            f"Day {int(topic['start_day'])}"
                            f" - {int(topic['end_day'])}"
                        )
                    )

                    st.caption(
                        "RELATED LEARNING TOPICS"
                    )

                    related_topics = [
                        skill.strip()
                        for skill in str(
                            topic["related_topics"]
                        ).split(",")
                        if skill.strip()
                    ]

                    render_skill_tags(
                        related_topics
                    )

                    st.write(
                        "**Historical Demand Reference:**",
                        f"{int(topic['job_count']):,}",
                        "job records"
                    )

                    st.caption(
                        "Historical market demand"
                    )

                    st.progress(
                        min(
                            max(
                                float(
                                    topic["demand_percentage"]
                                ) / 100,
                                0.0
                            ),
                            1.0
                        )
                    )


        # ==================================
        # LEARNING SCHEDULE VISUALIZATION
        # ==================================

        render_section(
            "Your learning timeline",
            "Visualize the recommended learning "
            "sequence using cumulative study time."
        )

        schedule = roadmap.sort_values(
            "learning_order"
        ).copy()


        # Calculate exact cumulative study time
        # to avoid artificial overlaps caused by
        # rounded start and end day values.

        schedule["Elapsed Start Hours"] = (
            schedule["estimated_hours"].cumsum()
            - schedule["estimated_hours"]
        )

        schedule["Elapsed Start Days"] = (
            schedule["Elapsed Start Hours"]
            / study_hours
        )

        schedule["Study Duration Days"] = (
            schedule["estimated_hours"]
            / study_hours
        )

        schedule["Topic Label"] = (
            schedule["learning_order"].astype(str)
            + ". "
            + schedule["skill"].astype(str)
        )

        fig = px.bar(
            schedule,
            x="Study Duration Days",
            y="Topic Label",
            base="Elapsed Start Days",
            color="learning_stage",
            orientation="h",
            color_discrete_map=STAGE_COLORS,
            category_orders={
                "Topic Label": (
                    schedule["Topic Label"].tolist()
                ),
                "learning_stage": STAGES
            },
            custom_data=[
                "start_day",
                "end_day",
                "estimated_hours"
            ],
            labels={
                "Topic Label": "Learning Topic",
                "learning_stage": "Stage",
                "Study Duration Days": "Study Days"
            }
        )

        fig.update_traces(
            hovertemplate=(
                "<b>%{y}</b><br>"
                "Start Day: %{customdata[0]}<br>"
                "End Day: %{customdata[1]}<br>"
                "Study Hours: %{customdata[2]}"
                "<extra></extra>"
            )
        )

        fig = style_chart(
            fig,
            height=max(
                400,
                len(schedule) * 38 + 100
            )
        )

        fig.update_yaxes(
            autorange="reversed",
            title=None,
            automargin=True
        )

        fig.update_xaxes(
            title="Elapsed Study Days",
            rangemode="tozero"
        )

        fig.update_layout(
            barmode="overlay",
            legend=dict(
                orientation="h",
                y=1.08,
                x=0
            )
        )

        st.plotly_chart(
            fig,
            use_container_width=True,
            theme=None
        )

        st.caption(
            "The timeline uses cumulative study hours "
            "converted into elapsed days. Two topics "
            "may share a calendar study day when "
            "the first topic finishes before the "
            "daily study session ends."
        )


        # ==================================
        # COMPLETE LEARNING PLAN
        # ==================================

        render_section(
            "Your complete learning plan",
            "Review your recommended topics, "
            "learning sequence and estimated schedule."
        )

        display_roadmap = roadmap.drop(
            columns=["stage_order"]
        ).rename(columns={

            "learning_order": "Order",

            "skill": "Learning Topic",

            "related_topics": "Related Topics",

            "learning_stage": "Stage",

            "job_count": "Demand Reference Jobs",

            "demand_percentage": "Demand (%)",

            "estimated_hours": "Study Hours",

            "start_day": "Start Day",

            "end_day": "End Day"
        })

        st.dataframe(
            display_roadmap,
            hide_index=True,
            use_container_width=True
        )


        # ==================================
        # DOWNLOAD ROADMAP
        # ==================================

        st.download_button(
            label="Download My Career Roadmap (CSV)",
            data=display_roadmap.to_csv(
                index=False
            ).encode("utf-8-sig"),
            file_name="careerintel_career_roadmap.csv",
            mime="text/csv",
            use_container_width=True,
            on_click="ignore"
        )


else:

    with st.container(border=True):

        st.subheader(
            "Your learning journey starts here"
        )

        st.write(
            "Complete your career profile and "
            "select Generate My Career Roadmap "
            "to discover personalized learning "
            "topics, study hours and a structured "
            "learning timeline."
        )


# ==========================================
# NEXT CAREER STEPS
# ==========================================

render_section(
    "Continue your career journey",
    "Explore related career intelligence tools."
)

left, right = st.columns(2)

with left:

    with st.container(border=True):

        st.subheader("Skill Gap Analyzer")

        st.write(
            "Compare your current skills "
            "with historical market requirements."
        )

        st.page_link(
            "pages/05_Skill_Gap_Analysis.py",
            label="Explore My Skill Gaps",
            icon=":material/target:",
            use_container_width=True
        )

with right:

    with st.container(border=True):

        st.subheader("AI Job Matcher")

        st.write(
            "Discover relevant job profiles "
            "based on your professional skills."
        )

        st.page_link(
            "pages/04_Job_Recommendations.py",
            label="Explore Matching Jobs",
            icon=":material/work:",
            use_container_width=True
        )


# ==========================================
# ROADMAP METHODOLOGY
# ==========================================

render_section(
    "Understanding your career roadmap"
)

with st.expander(
    "How is your career roadmap generated?"
):

    st.markdown("""
    1. Historical jobs are filtered by
       career category, experience and location.

    2. Frequently listed market skills
       are identified.

    3. Existing skills are compared
       with market requirements.

    4. Broad skill labels are excluded
       and related learning topics are grouped.

    5. Missing learning topics are
       prioritized by historical market demand.

    6. Topics are organized into Foundation,
       Core and Advanced learning stages.

    7. Estimated learning hours are
       converted into a personalized schedule
       using daily study availability.
    """)


with st.expander(
    "How are learning durations estimated?"
):

    duration_table = pd.DataFrame({

        "Learning Stage": [
            "Foundation",
            "Core",
            "Advanced"
        ],

        "Estimated Hours per Topic": [
            12,
            20,
            35
        ]
    })

    st.dataframe(
        duration_table,
        hide_index=True,
        use_container_width=True
    )

    st.markdown("""
    **Total estimated hours**

    Sum of the estimated learning hours
    for all recommended topics.

    **Estimated days**

    Total learning hours divided by daily
    study hours, rounded upward.

    **Estimated weeks**

    Estimated days divided by seven.

    These durations are rule-based planning
    estimates rather than machine learning
    predictions.
    """)


with st.expander(
    "Roadmap limitations"
):

    st.markdown("""
    - Recommendations are based on
      historical job market records.

    - Learning stages are assigned
      using predefined skill rules.

    - Skills without an explicit stage
      assignment default to the Core stage.

    - Grouped topics use the highest
      individual skill demand rather
      than combined unique job counts.

    - Learning durations are approximate
      planning estimates.

    - Market demand may change over time.

    - Learning order does not represent
      a complete prerequisite dependency model.

    - Completing the roadmap does not
      guarantee proficiency or employment.
    """)


st.info(
    "Use this roadmap as a flexible career "
    "planning guide. Adjust your learning pace "
    "according to your progress, practical "
    "experience and individual goals."
)


# ==========================================
# FOOTER
# ==========================================

render_footer()