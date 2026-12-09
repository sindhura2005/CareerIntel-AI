import streamlit as st
import plotly.express as px

from src.data_loader import load_job_data

from src.analytics import (
    get_market_kpis,
    get_category_demand,
    get_location_demand,
    get_company_demand,
    get_experience_distribution,
    get_domain_distribution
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
    page_title="Market Analytics | CareerIntel AI",
    page_icon=":material/monitoring:",
    layout="wide"
)

apply_global_style()


# ==========================================
# PAGE HEADER
# ==========================================

render_hero(
    title="Understand the job market.",
    description=(
        "Explore historical hiring patterns, "
        "industry demand, experience requirements "
        "and geographic career opportunities."
    ),
    eyebrow="01 / MARKET INTELLIGENCE"
)


# ==========================================
# LOAD DATA
# ==========================================

try:

    df = load_job_data()

except Exception as error:

    st.error(f"Unable to load market data: {error}")
    st.stop()


# ==========================================
# INTERACTIVE FILTERS
# ==========================================

render_section(
    "Explore market segments",
    "Customize your analysis using the filters below."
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
            "Number of Results",
            min_value=5,
            max_value=20,
            value=10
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
        "No job records match the selected filters. "
        "Try changing your filter selections."
    )

    render_footer()

    st.stop()


# ==========================================
# FILTER COVERAGE
# ==========================================

coverage = (
    len(filtered_df) / len(df) * 100
)

st.caption(
    f"Analyzing {len(filtered_df):,} of "
    f"{len(df):,} job records "
    f"({coverage:.2f}% of the dataset)."
)

st.progress(
    min(coverage / 100, 1.0)
)


# ==========================================
# MARKET KPI CARDS
# ==========================================

render_section(
    "Market overview",
    "Key indicators for your selected market segment."
)

kpis = get_market_kpis(filtered_df)


col1, col2, col3 = st.columns(3)

col1.metric(
    "Total Job Records",
    f"{kpis['total_jobs']:,}"
)

col2.metric(
    "Technical Jobs",
    f"{kpis['technical_jobs']:,}"
)

col3.metric(
    "Unique Companies",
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
# PREPARE CHART DATA
# ==========================================

domain_data = get_domain_distribution(
    filtered_df
)

category_data = get_category_demand(
    filtered_df,
    top_n
)

experience_data = get_experience_distribution(
    filtered_df
)

location_data = get_location_demand(
    filtered_df,
    top_n
)

company_data = get_company_demand(
    filtered_df,
    top_n
)


# ==========================================
# MARKET INSIGHTS
# ==========================================

render_section(
    "Market intelligence",
    "Discover the leading segments within "
    "your selected job records."
)


insight1, insight2, insight3 = st.columns(3)


with insight1:

    with st.container(border=True):

        st.caption("LEADING JOB CATEGORY")

        if not category_data.empty:

            st.subheader(
                str(category_data.iloc[0]["Job Category"])
            )

            st.write(
                f"{category_data.iloc[0]['Jobs']:,} "
                "job records"
            )

        else:

            st.write("Not available")


with insight2:

    with st.container(border=True):

        st.caption("LEADING LOCATION")

        if not location_data.empty:

            st.subheader(
                str(location_data.iloc[0]["Location"])
            )

            st.write(
                f"{location_data.iloc[0]['Jobs']:,} "
                "job records"
            )

        else:

            st.write("Not available")


with insight3:

    with st.container(border=True):

        st.caption("LEADING COMPANY")

        if not company_data.empty:

            st.subheader(
                str(company_data.iloc[0]["Company"])
            )

            st.write(
                f"{company_data.iloc[0]['Jobs']:,} "
                "job records"
            )

        else:

            st.write("Not available")


# ==========================================
# ANALYTICS DASHBOARD
# ==========================================

render_section(
    "Explore market intelligence",
    "Interactive visualizations of job demand, "
    "experience and geographic distribution."
)


tab1, tab2, tab3, tab4 = st.tabs([

    "Market Distribution",

    "Experience Intelligence",

    "Location & Companies",

    "Job Records"

])


# ==========================================
# TAB 1 - MARKET DISTRIBUTION
# ==========================================

with tab1:

    left, right = st.columns(2)

    with left:

        fig = px.pie(
            domain_data,
            names="Job Domain",
            values="Jobs",
            hole=0.65,
            title="Job Domain Distribution",
            color="Job Domain",
            color_discrete_map={
                "IT/Tech": "#2DD4BF",
                "Non-IT": "#6366F1",
                "Unclassified": "#8B5CF6",
                "Cross-functional": "#60A5FA"
            }
        )

        fig.update_traces(
            textposition="inside",
            textinfo="percent",
            marker=dict(
                line=dict(
                    color="#151D30",
                    width=2
                )
            )
        )

        fig.add_annotation(
            text=(
                f"<b>{len(filtered_df):,}</b>"
                "<br>Job records"
            ),
            x=0.5,
            y=0.5,
            showarrow=False,
            font=dict(
                size=16,
                color="#F8FAFC"
            )
        )

        fig = style_chart(fig, height=460)

        fig.update_layout(
            legend=dict(
                orientation="h",
                y=-0.15
            )
        )

        st.plotly_chart(
            fig,
            use_container_width=True,
            theme=None
        )


    with right:

        fig = px.bar(
            category_data,
            x="Jobs",
            y="Job Category",
            orientation="h",
            title=f"Top {top_n} Job Categories",
            text="Jobs"
        )

        fig.update_traces(
            marker_color="#8B5CF6",
            texttemplate="%{text:,}",
            textposition="auto"
        )

        fig = style_chart(
            fig,
            height=max(460, top_n * 32)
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


    st.caption(
        "Unclassified records are retained to "
        "represent the limitations of job category "
        "classification."
    )


# ==========================================
# TAB 2 - EXPERIENCE INTELLIGENCE
# ==========================================

with tab2:

    render_section(
        "Experience requirements",
        "Understand how opportunities are distributed "
        "across different career stages."
    )

    fig = px.bar(
        experience_data,
        x="Experience Level",
        y="Jobs",
        color="Experience Level",
        text="Jobs",
        title="Experience Level Distribution",
        color_discrete_sequence=CHART_COLORS
    )

    fig.update_traces(
        texttemplate="%{text:,}",
        textposition="outside",
        cliponaxis=False
    )

    fig = style_chart(fig, height=480)

    fig.update_layout(
        showlegend=False
    )

    fig.update_xaxes(
        title=None,
        automargin=True
    )

    fig.update_yaxes(
        title="Job Records",
        tickformat=",d"
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
        theme=None
    )


    col1, col2 = st.columns(2)

    with col1:

        with st.container(border=True):

            st.caption("FRESHER TECHNICAL OPPORTUNITIES")

            st.metric(
                "Job Records",
                f"{kpis['fresher_technical_jobs']:,}"
            )

            st.caption(
                "Technical roles eligible for "
                "candidates with zero years of experience."
            )

    with col2:

        with st.container(border=True):

            st.caption("EARLY-CAREER TECHNICAL OPPORTUNITIES")

            st.metric(
                "Job Records",
                f"{kpis['early_career_technical_jobs']:,}"
            )

            st.caption(
                "Technical roles requiring a minimum "
                "of two years of experience or less."
            )


    st.info(
        "Early-career opportunities include fresher "
        "opportunities. These two groups overlap "
        "and should not be added together."
    )


# ==========================================
# TAB 3 - LOCATION & COMPANIES
# ==========================================

with tab3:

    render_section(
        "Geographic and company intelligence",
        "Identify locations and organizations "
        "with the highest historical job demand."
    )

    left, right = st.columns(2)

    with left:

        fig = px.bar(
            location_data,
            x="Jobs",
            y="Location",
            orientation="h",
            text="Jobs",
            title=f"Top {top_n} Job Locations"
        )

        fig.update_traces(
            marker_color="#6366F1",
            texttemplate="%{text:,}",
            textposition="auto"
        )

        fig = style_chart(
            fig,
            height=max(480, top_n * 32)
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


    with right:

        fig = px.bar(
            company_data,
            x="Jobs",
            y="Company",
            orientation="h",
            text="Jobs",
            title=f"Top {top_n} Hiring Companies"
        )

        fig.update_traces(
            marker_color="#2DD4BF",
            texttemplate="%{text:,}",
            textposition="auto"
        )

        fig = style_chart(
            fig,
            height=max(480, top_n * 32)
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


    st.info(
        "A single job record may be associated "
        "with multiple locations. Location counts "
        "can therefore overlap."
    )


# ==========================================
# TAB 4 - EXPLORE JOB RECORDS
# ==========================================

with tab4:

    render_section(
        "Explore job records",
        "Browse historical job postings that "
        "match your selected filters."
    )


    search = st.text_input(
        "Search by job title or company",
        placeholder="Example: Data Analyst, Python, Accenture"
    )


    records = filtered_df.copy()


    if search.strip():

        search_text = search.strip()

        title_match = (
            records["title"]
            .fillna("")
            .str.contains(
                search_text,
                case=False,
                regex=False
            )
        )

        company_match = (
            records["companyName"]
            .fillna("")
            .str.contains(
                search_text,
                case=False,
                regex=False
            )
        )

        records = records[
            title_match | company_match
        ]


    display_columns = [

        "title",

        "companyName",

        "job_category",

        "city_cleaned",

        "experience_level",

        "skills_cleaned"

    ]


    display_df = records[
        display_columns
    ].rename(columns={

        "title": "Job Title",

        "companyName": "Company",

        "job_category": "Job Category",

        "city_cleaned": "Location",

        "experience_level": "Experience Level",

        "skills_cleaned": "Required Skills"

    })


    preview_limit = st.selectbox(
        "Records to display",
        [25, 50, 100, 250, 500],
        index=2
    )


    st.caption(
        f"{len(display_df):,} matching records"
    )


    if display_df.empty:

        st.warning(
            "No records match your search."
        )

    else:

        st.dataframe(
            display_df.head(preview_limit),
            use_container_width=True,
            hide_index=True,
            height=420
        )

        st.caption(
            f"Showing {min(preview_limit, len(display_df)):,} "
            f"of {len(display_df):,} matching records."
        )


        csv_data = display_df.to_csv(
            index=False
        ).encode("utf-8-sig")


        st.download_button(
            label="Download Filtered Job Records",
            data=csv_data,
            file_name="careerintel_market_records.csv",
            mime="text/csv",
            use_container_width=True,
            on_click="ignore"
        )


# ==========================================
# METHODOLOGY
# ==========================================

render_section(
    "Understanding the data"
)


with st.expander("Analysis methodology"):

    st.markdown("""
    - **Job records:** Number of cleaned job posting records.

    - **Technical jobs:** Records classified as IT or
      technical roles.

    - **Unique companies:** Distinct company names after
      basic case and whitespace normalization.

    - **Fresher opportunities:** Jobs with a minimum
      experience requirement of zero years.

    - **Early-career opportunities:** Jobs with a minimum
      experience requirement of two years or less.

    - **Location demand:** Unique job-location combinations.

    - **Company demand:** Historical posting counts
      grouped by the original company names.
    """)


with st.expander("Dataset limitations"):

    st.markdown("""
    - The dataset represents historical job postings,
      not verified current vacancies.

    - Job category classification is rule-based
      and includes unclassified records.

    - Company name variations may affect company rankings.

    - Multiple locations can be associated with one job.

    - Fresher and early-career groups overlap.

    - Posting counts do not represent confirmed hires
      or the total Indian job market.
    """)


# ==========================================
# FOOTER
# ==========================================

render_footer()