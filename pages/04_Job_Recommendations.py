import html
import pandas as pd
import streamlit as st

from src.data_loader import load_recommendation_data

from src.recommendation_engine import (
    recommend_jobs,
    parse_json_list
)

from src.ui_components import (
    apply_global_style,
    render_hero,
    render_section,
    render_footer
)


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="AI Job Matcher | CareerIntel AI",
    page_icon=":material/work:",
    layout="wide"
)

apply_global_style()


# ==========================================
# CUSTOM PAGE STYLING
# ==========================================

st.html("""
<style>

.ci-job-rank {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 44px;
    height: 44px;
    background: rgba(139, 92, 246, 0.18);
    color: #C4B5FD;
    border: 1px solid #433568;
    border-radius: 12px;
    font-size: 18px;
    font-weight: 800;
    margin-bottom: 10px;
}

.ci-job-title {
    font-size: 24px;
    font-weight: 750;
    color: #F8FAFC;
    margin-bottom: 8px;
    overflow-wrap: anywhere;
}

.ci-job-company {
    font-size: 15px;
    color: #C4B5FD;
    font-weight: 600;
    margin-bottom: 8px;
}

.ci-job-location {
    color: #94A3B8;
    font-size: 13px;
    line-height: 1.6;
}

.ci-match-score {
    font-size: 36px;
    font-weight: 800;
    color: #2DD4BF;
    text-align: center;
}

.ci-match-label {
    font-size: 12px;
    color: #94A3B8;
    text-align: center;
    margin-bottom: 10px;
}

.ci-skill-tag {
    display: inline-block;
    padding: 6px 12px;
    margin: 4px 4px 4px 0;
    border-radius: 8px;
    font-size: 12px;
    font-weight: 500;
    overflow-wrap: anywhere;
    max-width: 100%;
}

.ci-skill-matched {
    background: rgba(45, 212, 191, 0.12);
    color: #5EEAD4;
    border: 1px solid rgba(45, 212, 191, 0.25);
}

.ci-skill-missing {
    background: rgba(251, 191, 36, 0.10);
    color: #FCD34D;
    border: 1px solid rgba(251, 191, 36, 0.25);
}

.ci-skill-neutral {
    background: rgba(139, 92, 246, 0.12);
    color: #C4B5FD;
    border: 1px solid rgba(139, 92, 246, 0.25);
}

.ci-skill-heading {
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 1px;
    margin-top: 12px;
    margin-bottom: 8px;
}

</style>
""")


# ==========================================
# REUSABLE DISPLAY FUNCTIONS
# ==========================================

def safe_text(value):

    if pd.isna(value):
        return "Not Available"

    return html.escape(str(value))


def render_skill_tags(skills, tag_type):

    if not skills:
        return

    tags = "".join(
        f'<span class="ci-skill-tag '
        f'ci-skill-{tag_type}">'
        f'{html.escape(str(skill))}'
        f'</span>'
        for skill in skills
    )

    st.html(tags)


def default_index(options, preferred):

    return (
        options.index(preferred)
        if preferred in options
        else 0
    )


# ==========================================
# PAGE HEADER
# ==========================================

render_hero(
    title="Find opportunities that fit you.",
    description=(
        "Discover relevant technical job profiles "
        "based on your professional skills, "
        "career interests, experience and location "
        "using NLP-powered recommendation intelligence."
    ),
    eyebrow="04 / AI JOB MATCHER"
)


# ==========================================
# LOAD RECOMMENDATION DATA
# ==========================================

try:

    df = load_recommendation_data()

except Exception as error:

    st.error(
        f"Unable to load recommendation data: {error}"
    )

    st.stop()


# ==========================================
# RECOMMENDATION ENGINE OVERVIEW
# ==========================================

render_section(
    "Intelligent job discovery",
    "Personalized recommendations powered by "
    "natural language processing."
)


col1, col2, col3 = st.columns(3)

col1.metric(
    "Technical Job Records",
    f"{len(df):,}"
)

col2.metric(
    "Recommendation Method",
    "TF-IDF"
)

col3.metric(
    "Similarity Method",
    "Cosine Similarity"
)


# ==========================================
# PREPARE FILTER OPTIONS
# ==========================================

categories = ["All"] + sorted(
    df["job_category"]
    .dropna()
    .unique()
    .tolist()
)

work_modes = ["All"] + sorted(
    df["work_mode"]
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
# PROFESSIONAL PROFILE FORM
# ==========================================

render_section(
    "Create your career profile",
    "Tell us about your skills and career "
    "preferences to discover relevant job profiles."
)


with st.form("recommendation_form"):

    left, right = st.columns(2)

    with left:

        st.subheader("Career preferences")

        preferred_role = st.text_input(
            "Preferred Job Role",
            value="Data Analyst",
            placeholder="Example: AI Engineer"
        )

        job_category = st.selectbox(
            "Preferred Job Category",
            categories
        )

        preferred_location = st.selectbox(
            "Preferred Location",
            locations,
            index=default_index(
                locations,
                "Bengaluru"
            )
        )

    with right:

        st.subheader("Experience and work preferences")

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

        work_mode = st.selectbox(
            "Preferred Work Mode",
            work_modes
        )

        top_n = st.selectbox(
            "Number of Recommendations",
            [5, 10, 15, 20],
            index=1
        )


    st.divider()

    st.subheader("Your professional skills")

    skills_input = st.text_area(
        "Your Skills (Comma Separated)",
        value=(
            "Python, SQL, Power BI, "
            "Excel, Machine Learning"
        ),
        height=120,
        placeholder=(
            "Python, SQL, Machine Learning..."
        )
    )

    st.caption(
        "Enter your existing skills. "
        "The recommendation engine will identify "
        "relevant job profiles and skill gaps."
    )

    submitted = st.form_submit_button(
        "Find My Best Matches",
        type="primary",
        use_container_width=True
    )


# ==========================================
# SESSION STATE
# ==========================================

if "job_matcher_result" not in st.session_state:

    st.session_state.job_matcher_result = None


# ==========================================
# GENERATE RECOMMENDATIONS
# ==========================================

if submitted:

    st.session_state.job_matcher_result = None

    user_skills = [
        skill.strip()
        for skill in skills_input.split(",")
        if skill.strip()
    ]

    if not user_skills and not preferred_role.strip():

        st.error(
            "Enter at least one skill "
            "or a preferred job role."
        )

    else:

        try:

            with st.spinner(
                "Analyzing your career profile "
                "and finding relevant job matches..."
            ):

                results = recommend_jobs(

                    user_skills=user_skills,

                    preferred_role=preferred_role,

                    experience_years=(
                        None
                        if ignore_experience
                        else experience_years
                    ),

                    preferred_location=preferred_location,

                    job_category=job_category,

                    work_mode=work_mode,

                    top_n=top_n
                )


            st.session_state.job_matcher_result = {

                "results": results,

                "preferred_role": preferred_role,

                "user_skills": user_skills,

                "job_category": job_category,

                "preferred_location": preferred_location,

                "experience_years": (
                    None
                    if ignore_experience
                    else experience_years
                ),

                "work_mode": work_mode,

                "top_n": top_n
            }

        except Exception as error:

            st.error(
                f"Recommendation failed: {error}"
            )


# ==========================================
# DISPLAY RECOMMENDATION RESULTS
# ==========================================

saved_result = st.session_state.job_matcher_result


if saved_result is not None:

    results = saved_result["results"]

    render_section(
        "Your personalized recommendations",
        "Ranked historical job profiles based "
        "on your submitted career preferences."
    )


    # ======================================
    # EMPTY RESULTS
    # ======================================

    if results.empty:

        st.warning(
            "No matching jobs were found "
            "with your selected filters."
        )

        st.info(
            "Try another location, job category, "
            "experience level, preferred role "
            "or skill combination."
        )


    else:

        st.success(
            f"{len(results)} relevant job profiles "
            "were returned successfully."
        )


        # ==================================
        # RECOMMENDATION SUMMARY
        # ==================================

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Matching Jobs Returned",
            f"{len(results):,}"
        )

        col2.metric(
            "Highest Recommendation Score",
            f"{results['recommendation_score'].max():.2f}%"
        )

        average_match = (
            results["skill_match_percentage"].mean()
        )

        col3.metric(
            "Average Listed Skill Match",
            (
                f"{average_match:.2f}%"
                if pd.notna(average_match)
                else "Unavailable"
            )
        )

        st.caption(
            "Recommendation scores measure "
            "text similarity, not hiring probability."
        )


        # ==================================
        # SUBMITTED PROFILE
        # ==================================

        with st.expander(
            "View your submitted career profile"
        ):

            left, right = st.columns(2)

            with left:

                st.write(
                    "**Preferred Role:**",
                    saved_result["preferred_role"]
                    or "Not specified"
                )

                st.write(
                    "**Job Category:**",
                    saved_result["job_category"]
                )

                st.write(
                    "**Location:**",
                    saved_result["preferred_location"]
                )

            with right:

                submitted_experience = (
                    saved_result["experience_years"]
                )

                st.write(
                    "**Experience:**",
                    (
                        "All experience levels"
                        if submitted_experience is None
                        else f"{submitted_experience:g} years"
                    )
                )

                st.write(
                    "**Work Mode:**",
                    saved_result["work_mode"]
                )

                st.write(
                    "**Requested Recommendations:**",
                    saved_result["top_n"]
                )

            st.caption("YOUR SUBMITTED SKILLS")

            render_skill_tags(
                saved_result["user_skills"],
                "neutral"
            )


        # ==================================
        # RECOMMENDATION CARDS
        # ==================================

        render_section(
            "Explore your best matches",
            "Compare relevance scores, skill "
            "coverage and individual job requirements."
        )


        for rank, (_, job) in enumerate(
            results.iterrows(),
            start=1
        ):

            with st.container(border=True):

                # ==========================
                # JOB CARD HEADER
                # ==========================

                left, right = st.columns([4, 1])

                with left:

                    st.html(f"""
                    <div class="ci-job-rank">
                        {rank:02d}
                    </div>

                    <div class="ci-job-title">
                        {safe_text(job["title"])}
                    </div>

                    <div class="ci-job-company">
                        {safe_text(job["companyName"])}
                    </div>

                    <div class="ci-job-location">
                        {safe_text(job["city_cleaned"])}
                        &nbsp; | &nbsp;
                        {safe_text(job["job_category"])}
                        &nbsp; | &nbsp;
                        {safe_text(job["work_mode"])}
                    </div>
                    """)

                with right:

                    st.html(f"""
                    <div class="ci-match-score">
                        {job["recommendation_score"]:.2f}%
                    </div>

                    <div class="ci-match-label">
                        Relevance Score
                    </div>
                    """)


                st.divider()


                # ==========================
                # JOB CARD METRICS
                # ==========================

                col1, col2, col3 = st.columns(3)

                skill_match = job[
                    "skill_match_percentage"
                ]

                col1.metric(
                    "Listed Skill Match",
                    (
                        f"{skill_match:.2f}%"
                        if pd.notna(skill_match)
                        else "Unavailable"
                    )
                )

                col2.metric(
                    "Matched Skills",
                    (
                        f"{job['matched_skill_count']}"
                        f" / "
                        f"{job['required_skill_count']}"
                    )
                )


                salary_available = (
                    str(job["salary_available"])
                    .strip()
                    .lower() == "true"
                )

                salary = job["average_salary_lpa"]

                col3.metric(
                    "Advertised Salary Midpoint",
                    (
                        f"\u20b9{float(salary):.2f} LPA"
                        if salary_available
                        and pd.notna(salary)
                        else "Not Available"
                    )
                )


                # ==========================
                # SKILL COVERAGE PROGRESS
                # ==========================

                if pd.notna(skill_match):

                    st.caption(
                        f"Listed skill coverage: "
                        f"{skill_match:.2f}%"
                    )

                    st.progress(
                        min(
                            max(
                                float(skill_match) / 100,
                                0.0
                            ),
                            1.0
                        )
                    )

                else:

                    st.caption(
                        "Skill coverage unavailable."
                    )


                # ==========================
                # EXPERIENCE DETAILS
                # ==========================

                min_exp = job[
                    "minimum_experience_years"
                ]

                max_exp = job[
                    "maximum_experience_years"
                ]

                if (
                    pd.notna(min_exp)
                    and pd.notna(max_exp)
                ):

                    st.write(
                        "**Required Experience:** "
                        f"{float(min_exp):g} - "
                        f"{float(max_exp):g} years"
                    )

                else:

                    st.write(
                        "**Required Experience:** Unknown"
                    )


                # ==========================
                # MATCHED AND MISSING SKILLS
                # ==========================

                left, right = st.columns(2)

                with left:

                    st.html("""
                    <div class="ci-skill-heading"
                         style="color:#2DD4BF;">
                        MATCHED SKILLS
                    </div>
                    """)

                    if job["matched_skills"]:

                        render_skill_tags(
                            job["matched_skills"],
                            "matched"
                        )

                    else:

                        st.caption(
                            "No exact skill matches."
                        )


                with right:

                    st.html("""
                    <div class="ci-skill-heading"
                         style="color:#FBBF24;">
                        SKILLS TO DEVELOP
                    </div>
                    """)

                    if job["missing_skills"]:

                        render_skill_tags(
                            job["missing_skills"],
                            "missing"
                        )

                    elif job["required_skill_count"] == 0:

                        st.caption(
                            "Skill requirements unavailable."
                        )

                    else:

                        st.success(
                            "All listed skills matched."
                        )


                # ==========================
                # DETAILED RECOMMENDATION
                # ==========================

                with st.expander(
                    "Explore recommendation details"
                ):

                    col1, col2 = st.columns(2)

                    col1.metric(
                        "Skill Similarity",
                        f"{job['skill_similarity']:.2f}%"
                    )

                    col2.metric(
                        "Role Similarity",
                        f"{job['role_similarity']:.2f}%"
                    )

                    st.write(
                        "**Matched Skill Count:**",
                        job["matched_skill_count"]
                    )

                    st.write(
                        "**Total Listed Skills:**",
                        job["required_skill_count"]
                    )

                    st.write(
                        "**Record ID:**",
                        job["record_id"]
                    )

                    st.caption(
                        "Relevance is calculated using "
                        "weighted text similarity. "
                        "Listed skill match is calculated "
                        "using exact normalized skill matching."
                    )


        # ==================================
        # RECOMMENDATION SUMMARY TABLE
        # ==================================

        render_section(
            "Recommendation summary",
            "Compare your recommended job profiles "
            "in a structured table."
        )

        summary_columns = [
            "title",
            "companyName",
            "city_cleaned",
            "job_category",
            "recommendation_score",
            "skill_match_percentage"
        ]

        summary = results[
            summary_columns
        ].rename(columns={

            "title": "Job Title",

            "companyName": "Company",

            "city_cleaned": "Location",

            "job_category": "Category",

            "recommendation_score": (
                "Recommendation Score (%)"
            ),

            "skill_match_percentage": (
                "Skill Match (%)"
            )
        })


        st.dataframe(
            summary,
            use_container_width=True,
            hide_index=True
        )


        # ==================================
        # DOWNLOAD RECOMMENDATIONS
        # ==================================

        export_data = results.copy()

        for column in [
            "matched_skills",
            "missing_skills"
        ]:

            export_data[column] = (
                export_data[column].apply(
                    lambda skills: ", ".join(skills)
                )
            )

        st.download_button(
            label="Download Recommendations (CSV)",
            data=export_data.to_csv(
                index=False
            ).encode("utf-8-sig"),
            file_name="careerintel_recommendations.csv",
            mime="text/csv",
            use_container_width=True,
            on_click="ignore"
        )


else:

    with st.container(border=True):

        st.subheader(
            "Your personalized job matches "
            "will appear here"
        )

        st.write(
            "Complete your career profile "
            "and select Find My Best Matches "
            "to discover relevant job profiles, "
            "skill coverage and learning gaps."
        )


# ==========================================
# NEXT CAREER STEPS
# ==========================================

render_section(
    "Turn insights into action",
    "Identify your skill gaps and build "
    "a personalized learning plan."
)

left, right = st.columns(2)

with left:

    with st.container(border=True):

        st.subheader("Skill Gap Analyzer")

        st.write(
            "Identify missing skills for "
            "your preferred career category."
        )

        st.page_link(
            "pages/05_Skill_Gap_Analysis.py",
            label="Analyze My Skill Gaps",
            icon=":material/target:",
            use_container_width=True
        )


with right:

    with st.container(border=True):

        st.subheader("Career Roadmap")

        st.write(
            "Create a structured learning "
            "roadmap based on market demand."
        )

        st.page_link(
            "pages/06_Career_Roadmap.py",
            label="Build My Career Roadmap",
            icon=":material/route:",
            use_container_width=True
        )


# ==========================================
# RECOMMENDATION METHODOLOGY
# ==========================================

render_section(
    "Understanding the recommendation engine"
)


with st.expander(
    "How does the recommendation engine work?"
):

    st.markdown("""
    1. User skills and role preferences
       are normalized.

    2. TF-IDF converts text into numerical
       feature vectors.

    3. Cosine similarity measures
       job-profile relevance.

    4. Skill similarity receives 70% weight
       and role similarity receives 30%
       when both are recognized.

    5. Experience, location, category and
       work mode filters are applied.

    6. Relevant job profiles are ranked
       by recommendation score.

    7. Exact normalized skill matching
       identifies learning gaps.

    If only one similarity component is
    recognized, it receives the full weight.
    """)


with st.expander(
    "Recommendation limitations"
):

    st.markdown("""
    - Recommendations are based on
      historical job posting records.

    - Displayed opportunities are not
      verified current vacancies.

    - Recommendation scores measure
      text similarity, not hiring probability.

    - Listed skill coverage does not
      measure complete job eligibility.

    - Skill synonyms and extraction
      limitations may affect exact matching.

    - Salary information is available
      only for some historical records.

    - Recommendations do not guarantee
      interviews or employment.
    """)


st.info(
    "Use these recommendations to explore "
    "career opportunities and identify relevant "
    "skills, rather than as verified live job listings."
)


# ==========================================
# FOOTER
# ==========================================

render_footer()