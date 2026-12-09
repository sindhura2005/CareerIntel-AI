import pandas as pd
import numpy as np

from collections import Counter

from src.data_loader import load_recommendation_data

from src.recommendation_engine import (
    normalize_skills,
    parse_json_list,
    calculate_skill_match,
    normalize_location
)


# Job-specific skill gap analysis

def analyze_job_skill_gap(user_skills, record_id):

    df = load_recommendation_data()

    job = df[df["record_id"] == record_id]

    if job.empty:
        raise ValueError("Job record not found.")

    job = job.iloc[0]

    required_skills = parse_json_list(
        job["normalized_skills"]
    )

    result = calculate_skill_match(
        user_skills,
        required_skills
    )

    result.update({

        "record_id": record_id,

        "job_title": job["title"],

        "company": job["companyName"],

        "job_category": job["job_category"],

        "location": job["city_cleaned"]
    })

    return result


# Filter historical jobs for career analysis

def get_target_jobs(
    job_category,
    experience_years=None,
    preferred_location="All"
):

    df = load_recommendation_data().copy()

    if job_category != "All":

        df = df[
            df["job_category"] == job_category
        ]

    if experience_years is not None:

        if not np.isfinite(experience_years):
            raise ValueError("Experience must be finite.")

        if experience_years < 0:
            raise ValueError("Experience cannot be negative.")

        available = (
            df["experience_available"]
            .astype(str)
            .str.strip()
            .str.lower()
            .eq("true")
        )

        minimum = pd.to_numeric(
            df["minimum_experience_years"],
            errors="coerce"
        )

        maximum = pd.to_numeric(
            df["maximum_experience_years"],
            errors="coerce"
        )

        df = df[
            available
            & (minimum <= experience_years)
            & (maximum >= experience_years)
        ]

    if preferred_location.strip().lower() != "all":

        target = normalize_location(
            preferred_location
        )

        matches = df["city_list"].apply(

            lambda value: target in [
                normalize_location(city)
                for city in parse_json_list(value)
            ]
        )

        df = df[matches]

    return df.copy()


# Career-specific skill gap analysis

def analyze_career_skill_gap(
    user_skills,
    job_category,
    experience_years=None,
    preferred_location="All",
    top_n=20
):

    if not isinstance(user_skills, list):
        raise ValueError("Skills must be a list.")

    if not isinstance(top_n, int) or top_n <= 0:
        raise ValueError("Top N must be a positive integer.")

    user_skills = set(
        normalize_skills(user_skills)
    )

    target_jobs = get_target_jobs(
        job_category,
        experience_years,
        preferred_location
    )

    total_jobs = len(target_jobs)

    skill_counter = Counter()

    jobs_with_skills = 0

    # Count each skill once per job

    for value in target_jobs["normalized_skills"]:

        skills = normalize_skills(
            parse_json_list(value)
        )

        if skills:

            jobs_with_skills += 1

            skill_counter.update(skills)


    # Create market skill demand table

    rows = []

    ranked_skills = sorted(
        skill_counter.items(),
        key=lambda item: (-item[1], item[0])
    )

    for skill, count in ranked_skills[:top_n]:

        demand_percentage = (
            count / jobs_with_skills * 100
            if jobs_with_skills > 0
            else 0
        )

        status = (
            "Existing Skill"
            if skill in user_skills
            else "Missing Skill"
        )

        rows.append({

            "skill": skill,

            "job_count": count,

            "demand_percentage": round(
                demand_percentage, 2
            ),

            "status": status
        })

    skill_table = pd.DataFrame(
        rows,
        columns=[
            "skill",
            "job_count",
            "demand_percentage",
            "status"
        ]
    )


    # Separate existing and missing skills

    existing = skill_table[
        skill_table["status"] == "Existing Skill"
    ].copy()

    missing = skill_table[
        skill_table["status"] == "Missing Skill"
    ].copy()

    total_target_skills = len(skill_table)

    coverage = (
        len(existing) / total_target_skills * 100
        if total_target_skills > 0
        else np.nan
    )


    # Calculate demand-weighted skill coverage

    total_demand = skill_table["job_count"].sum()

    matched_demand = existing["job_count"].sum()

    weighted_coverage = (
        matched_demand / total_demand * 100
        if total_demand > 0
        else np.nan
    )


    # Return complete skill gap report

    return {

        "job_category": job_category,

        "total_jobs": total_jobs,

        "jobs_with_skills": jobs_with_skills,

        "total_target_skills": total_target_skills,

        "existing_skill_count": len(existing),

        "missing_skill_count": len(missing),

        "skill_coverage_percentage": round(
            coverage, 2
        ),

        "weighted_coverage_percentage": round(
            weighted_coverage, 2
        ),

        "skill_table": skill_table,

        "existing_skills": existing,

        "missing_skills": missing
    }