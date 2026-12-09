import pandas as pd


def get_market_kpis(df):

    companies = df.loc[
        df["companyName"].notna()
        & df["companyName"].ne("Unknown"),
        "companyName"
    ]

    return {
        "total_jobs": len(df),

        "technical_jobs": int(
            df["is_tech_role"].sum()
        ),

        "unique_companies": companies.str.strip().str.lower().nunique(),

        "fresher_jobs": int(
            df["fresher_eligible"].sum()
        ),

        "fresher_technical_jobs": int(
            df["fresher_tech_eligible"].sum()
        ),

        "early_career_technical_jobs": int(
            df["early_career_tech_eligible"].sum()
        )
    }


def get_category_demand(df, top_n=10):

    return (
        df["job_category"]
        .value_counts()
        .head(top_n)
        .rename_axis("Job Category")
        .reset_index(name="Jobs")
    )


def get_location_demand(df, top_n=10):

    locations = (
        df[["record_id", "city_list"]]
        .explode("city_list")
        .dropna(subset=["city_list"])
        .drop_duplicates()
    )

    return (
        locations["city_list"]
        .value_counts()
        .head(top_n)
        .rename_axis("Location")
        .reset_index(name="Jobs")
    )


def get_company_demand(df, top_n=10):

    companies = df.loc[
        df["companyName"].notna()
        & df["companyName"].ne("Unknown"),
        "companyName"
    ]

    return (
        companies.value_counts()
        .head(top_n)
        .rename_axis("Company")
        .reset_index(name="Jobs")
    )


def get_experience_distribution(df):

    return (
        df["experience_level"]
        .value_counts()
        .rename_axis("Experience Level")
        .reset_index(name="Jobs")
    )


def get_domain_distribution(df):

    return (
        df["job_domain"]
        .value_counts()
        .rename_axis("Job Domain")
        .reset_index(name="Jobs")
    )
def get_skill_data(df):

    skills = (
        df[["record_id", "skills_list"]]
        .explode("skills_list")
        .dropna(subset=["skills_list"])
        .rename(columns={"skills_list": "Skill"})
    )

    skills = skills[
        skills["Skill"].astype(str).str.strip().ne("")
    ]

    return skills.drop_duplicates(
        subset=["record_id", "Skill"]
    )


def get_skill_kpis(df):

    skills = get_skill_data(df)

    return {
        "total_skill_mentions": len(skills),

        "unique_skills": skills["Skill"].nunique(),

        "jobs_with_skills": skills["record_id"].nunique(),

        "technical_skill_mentions": len(
            get_skill_data(
                df[df["is_tech_role"].fillna(False)]
            )
        ),

        "fresher_technical_skill_mentions": len(
            get_skill_data(
                df[
                    df["fresher_tech_eligible"]
                    .fillna(False)
                ]
            )
        ),

        "early_career_technical_skill_mentions": len(
            get_skill_data(
                df[
                    df["early_career_tech_eligible"]
                    .fillna(False)
                ]
            )
        )
    }


def get_skill_demand(df, top_n=15):

    skills = get_skill_data(df)

    return (
        skills["Skill"]
        .value_counts()
        .head(top_n)
        .rename_axis("Skill")
        .reset_index(name="Jobs")
    )


def get_individual_skill_analysis(df, selected_skill):

    matching_jobs = df[
        df["skills_list"].apply(
            lambda skills: selected_skill in skills
        )
    ]

    return matching_jobs