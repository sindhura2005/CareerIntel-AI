import numpy as np
import pandas as pd
import joblib
import streamlit as st

from src.data_loader import (
    MODELS_PATH,
    load_improved_salary_metadata,
    load_salary_baseline_statistics
)


@st.cache_resource(show_spinner="Loading salary model...")
def load_salary_model():

    metadata = load_improved_salary_metadata()

    model_file = metadata["model_file"]

    if model_file is None:
        return None

    return joblib.load(MODELS_PATH / model_file)


# Determine experience level

def get_experience_level(min_experience):

    if min_experience == 0:
        return "Fresher Eligible"

    elif min_experience <= 2:
        return "Entry Level"

    elif min_experience <= 5:
        return "Mid Level"

    elif min_experience <= 10:
        return "Senior Level"

    else:
        return "Highly Experienced"


# Historical salary baseline

def predict_baseline_salary(job_category, experience_level):

    statistics = load_salary_baseline_statistics()

    minimum_records = statistics["minimum_group_records"]

    for group in statistics["category_experience_statistics"]:

        if (
            group["job_category"] == job_category
            and group["experience_level"] == experience_level
            and group["records"] >= minimum_records
        ):

            return {
                "salary": group["median_salary"],
                "source": "Category and experience median",
                "records": group["records"]
            }

    for group in statistics["experience_statistics"]:

        if (
            group["experience_level"] == experience_level
            and group["records"] >= minimum_records
        ):

            return {
                "salary": group["median_salary"],
                "source": "Experience-level median",
                "records": group["records"]
            }

    return {
        "salary": statistics["global_salary_median"],
        "source": "Global salary median",
        "records": sum(
            group["records"]
            for group in statistics["experience_statistics"]
        )
    }


# Main prediction function

def predict_salary(
    job_category,
    city,
    work_mode,
    min_experience,
    max_experience,
    skills
):

    metadata = load_improved_salary_metadata()

    if not np.isfinite(
        [min_experience, max_experience]
    ).all():

        raise ValueError("Experience must be finite.")

    if min_experience < 0:

        raise ValueError(
            "Minimum experience cannot be negative."
        )

    if max_experience < min_experience:

        raise ValueError(
            "Maximum experience cannot be less than minimum."
        )

    if not isinstance(skills, list):

        raise ValueError("Skills must be provided as a list.")

    cleaned_skills = list(dict.fromkeys(
        " ".join(str(skill).lower().split())
        for skill in skills
        if str(skill).strip()
    ))

    if not cleaned_skills:

        raise ValueError("Enter at least one skill.")

    experience_level = get_experience_level(
        min_experience
    )

    is_fresher = experience_level == "Fresher Eligible"

    model_name = metadata["model_name"]

    input_data = pd.DataFrame([{

        "job_category": job_category,

        "primary_city": city,

        "work_mode": work_mode,

        "minimum_experience_years": min_experience,

        "maximum_experience_years": max_experience,

        "skill_count": len(cleaned_skills),

        "skills_text": " | ".join(cleaned_skills)
    }])

    input_data = input_data[
        metadata["feature_columns"]
    ]

    baseline = predict_baseline_salary(
        job_category,
        experience_level
    )

    use_baseline = (
        model_name == "Experience-Based Baseline"
        or (
            metadata["hybrid_model"]
            and is_fresher
        )
    )

    if use_baseline:

        raw_prediction = float(baseline["salary"])

        prediction_method = "Experience-Based Baseline"

    else:

        model = load_salary_model()

        raw_prediction = float(
            model.predict(input_data)[0]
        )

        if metadata["target_transformation"] == "log1p":

            raw_prediction = float(
                np.expm1(raw_prediction)
            )

        prediction_method = model_name

    if not np.isfinite(raw_prediction):

        raise ValueError(
            "Model returned an invalid prediction."
        )

    if is_fresher:

        error_margin = float(
            metadata["fresher_error_margin"]
        )

    else:

        error_margin = float(
            metadata["non_fresher_error_margin"]
        )

    predicted_salary = max(0.0, raw_prediction)

    lower_salary = max(
        0.0,
        raw_prediction - error_margin
    )

    upper_salary = max(
        predicted_salary,
        raw_prediction + error_margin
    )

    return {

        "predicted_salary": round(predicted_salary, 2),

        "lower_salary": round(lower_salary, 2),

        "upper_salary": round(upper_salary, 2),

        "model_name": model_name,

        "prediction_method": prediction_method,

        "experience_level": experience_level,

        "skill_count": len(cleaned_skills),

        "error_margin": round(error_margin, 2),

        "historical_median": round(
            baseline["salary"], 2
        ),

        "historical_records": baseline["records"],

        "historical_source": baseline["source"],

        "is_fresher": is_fresher
    }