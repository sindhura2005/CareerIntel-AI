import re
import json
import numpy as np
import pandas as pd

from sklearn.metrics.pairwise import cosine_similarity

from src.data_loader import (
    load_recommendation_data,
    load_recommendation_artifacts
)


# Skill aliases

SKILL_ALIASES = {
    "powerbi": "power bi",
    "power-bi": "power bi",
    "machine-learning": "machine learning",
    "artificial-intelligence": "artificial intelligence",
    "natural language processing": "nlp",
    "structured query language": "sql",
    "js": "javascript",
    "nodejs": "node.js",
    "node js": "node.js",
    "reactjs": "react.js",
    "react js": "react.js",
    "postgres": "postgresql",
    "amazon web services": "aws",
    "k8s": "kubernetes",
    "dev ops": "devops",
    "microsoft office": "ms office"
}


# Normalize skills

def normalize_skills(skills):

    normalized = []

    for skill in skills:

        skill = re.sub(
            r"\s+", " ", str(skill).strip().lower()
        )

        if skill:

            normalized.append(
                SKILL_ALIASES.get(skill, skill)
            )

    return list(dict.fromkeys(normalized))


# Convert stored JSON lists

def parse_json_list(value):

    if isinstance(value, list):
        return value

    if pd.isna(value):
        return []

    result = json.loads(value)

    if not isinstance(result, list):
        raise ValueError("Expected a JSON list.")

    return result


# Normalize location

def normalize_location(city):

    city = str(city).strip().lower()

    aliases = {
        "bangalore": "bengaluru",
        "bombay": "mumbai",
        "gurgaon": "gurugram",
        "madras": "chennai",
        "calcutta": "kolkata",
        "poona": "pune"
    }

    return aliases.get(city, city)


# Calculate exact skill matching

def calculate_skill_match(user_skills, required_skills):

    user_skills = set(normalize_skills(user_skills))

    required_skills = normalize_skills(required_skills)

    matched_skills = [
        skill for skill in required_skills
        if skill in user_skills
    ]

    missing_skills = [
        skill for skill in required_skills
        if skill not in user_skills
    ]

    total_skills = len(required_skills)

    match_percentage = (
        len(matched_skills) / total_skills * 100
        if total_skills > 0
        else np.nan
    )

    return {
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
        "matched_skill_count": len(matched_skills),
        "required_skill_count": total_skills,
        "skill_match_percentage": round(
            match_percentage, 2
        )
    }


# Main recommendation engine

def recommend_jobs(
    user_skills,
    preferred_role="",
    experience_years=None,
    preferred_location="All",
    job_category="All",
    work_mode="All",
    top_n=10
):

    # Validate inputs

    if not isinstance(user_skills, list):
        raise ValueError("Skills must be a list.")

    if not isinstance(top_n, int) or top_n <= 0:
        raise ValueError("Top N must be a positive integer.")

    if experience_years is not None:

        if not np.isfinite(experience_years):
            raise ValueError("Experience must be finite.")

        if experience_years < 0:
            raise ValueError("Experience cannot be negative.")

    user_skills = normalize_skills(user_skills)

    preferred_role = re.sub(
        r"\s+", " ", str(preferred_role).strip().lower()
    )

    if not user_skills and not preferred_role:

        raise ValueError(
            "Enter skills or a preferred job role."
        )


    # Load saved recommendation resources

    df = load_recommendation_data().copy()

    artifacts = load_recommendation_artifacts()

    skill_vectorizer = artifacts["skill_vectorizer"]

    role_vectorizer = artifacts["role_vectorizer"]

    skill_matrix = artifacts["skill_matrix"]

    role_matrix = artifacts["role_matrix"]


    # Transform user skills and role

    skill_query = skill_vectorizer.transform(
        ["|".join(user_skills)]
    )

    role_query = role_vectorizer.transform(
        [preferred_role]
    )


    # Calculate cosine similarities

    skill_scores = cosine_similarity(
        skill_query,
        skill_matrix
    ).ravel()

    role_scores = cosine_similarity(
        role_query,
        role_matrix
    ).ravel()


    # Assign active weights

    skill_weight = 0.70 if skill_query.nnz > 0 else 0.0

    role_weight = 0.30 if role_query.nnz > 0 else 0.0

    total_weight = skill_weight + role_weight

    if total_weight == 0:

        raise ValueError(
            "None of the entered skills or role terms "
            "were recognized in the recommendation vocabulary."
        )

    skill_weight /= total_weight

    role_weight /= total_weight


    # Calculate weighted recommendation score

    combined_scores = (
        skill_weight * skill_scores
        + role_weight * role_scores
    )

    df["skill_similarity"] = np.clip(
        skill_scores * 100, 0, 100
    )

    df["role_similarity"] = np.clip(
        role_scores * 100, 0, 100
    )

    df["recommendation_score"] = np.clip(
        combined_scores * 100, 0, 100
    )


    # Apply experience eligibility filter

    if experience_years is not None:

        experience_available = (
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
            experience_available
            & (minimum <= experience_years)
            & (maximum >= experience_years)
        ]


    # Apply location filter

    if preferred_location.strip().lower() != "all":

        target_location = normalize_location(
            preferred_location
        )

        location_matches = df["city_list"].apply(
            lambda value: target_location in [
                normalize_location(city)
                for city in parse_json_list(value)
            ]
        )

        df = df[location_matches]


    # Apply job category filter

    if job_category != "All":

        df = df[
            df["job_category"] == job_category
        ]


    # Apply work mode filter

    if work_mode != "All":

        df = df[
            df["work_mode"] == work_mode
        ]


    # Remove zero-similarity jobs

    df = df[
        df["recommendation_score"] > 0
    ]


    # Rank relevant jobs

    results = (
        df.sort_values(
            ["recommendation_score", "record_id"],
            ascending=[False, True]
        )
        .head(top_n)
        .copy()
        .reset_index(drop=True)
    )


    # Calculate matched and missing skills

    match_results = []

    for value in results["normalized_skills"]:

        required_skills = parse_json_list(value)

        match_results.append(
            calculate_skill_match(
                user_skills,
                required_skills
            )
        )

    match_columns = [
        "matched_skills",
        "missing_skills",
        "matched_skill_count",
        "required_skill_count",
        "skill_match_percentage"
    ]

    match_df = pd.DataFrame(
        match_results,
        columns=match_columns
    )

    results = pd.concat(
        [results, match_df],
        axis=1
    )


    # Round similarity scores

    score_columns = [
        "skill_similarity",
        "role_similarity",
        "recommendation_score"
    ]

    results[score_columns] = (
        results[score_columns].round(2)
    )

    return results