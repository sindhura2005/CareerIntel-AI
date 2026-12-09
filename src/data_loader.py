
import json
import pandas as pd
import streamlit as st
import joblib

from pathlib import Path
from scipy.sparse import load_npz


# ==================================================
# PROJECT PATHS
# ==================================================

PROJECT_ROOT = Path(__file__).resolve().parents[1]

DATA_PATH = PROJECT_ROOT / "data" / "processed"

MODELS_PATH = PROJECT_ROOT / "models"

RECOMMENDATION_PATH = MODELS_PATH / "recommendation"


# ==================================================
# PARSE LIST COLUMNS
# ==================================================

def parse_list(value):

    if isinstance(value, list):
        return value

    if pd.isna(value):
        return []

    return json.loads(value)


# ==================================================
# RESOLVE JOB MARKET DATASET
# ==================================================

def get_job_data_path():

    compressed_path = (
        DATA_PATH / "cleaned_job_market.csv.gz"
    )

    original_path = (
        DATA_PATH / "cleaned_job_market.csv"
    )

    # Prefer compressed dataset for deployment

    if compressed_path.is_file():
        return compressed_path

    # Fall back to original local dataset

    if original_path.is_file():
        return original_path

    raise FileNotFoundError(
        "Job market dataset not found. "
        "Expected cleaned_job_market.csv.gz "
        "or cleaned_job_market.csv in data/processed."
    )


# ==================================================
# LOAD JOB MARKET DATA
# ==================================================

@st.cache_data(show_spinner="Loading job market data...")
def load_job_data():

    dataset_path = get_job_data_path()

    df = pd.read_csv(
        dataset_path,
        compression="infer",
        low_memory=False
    )

    list_columns = [
        "skills_list",
        "location_list",
        "city_list"
    ]

    for column in list_columns:

        df[column] = df[column].apply(parse_list)

    boolean_columns = [
        "duplicate_job_id",
        "salary_available",
        "experience_available",
        "fresher_eligible",
        "early_career_eligible",
        "is_tech_role",
        "fresher_tech_eligible",
        "early_career_tech_eligible",
        "skills_available",
        "salary_model_eligible"
    ]

    for column in boolean_columns:

        df[column] = (
            df[column]
            .astype("string")
            .str.lower()
            .map({"true": True, "false": False})
            .astype("boolean")
        )

    return df


# ==================================================
# LOAD ORIGINAL SALARY MODEL METADATA
# ==================================================

@st.cache_data
def load_salary_metadata():

    with open(
        MODELS_PATH / "salary_model_metadata.json",
        encoding="utf-8"
    ) as file:

        return json.load(file)


# ==================================================
# LOAD IMPROVED SALARY MODEL METADATA
# ==================================================

@st.cache_data
def load_improved_salary_metadata():

    metadata_path = (
        MODELS_PATH / "improved_salary_model_metadata.json"
    )

    with open(metadata_path, encoding="utf-8") as file:

        metadata = json.load(file)

    if not metadata.get("deployment_approved", False):

        raise ValueError(
            "Improved salary model is not approved."
        )

    return metadata


# ==================================================
# LOAD SALARY BASELINE STATISTICS
# ==================================================

@st.cache_data
def load_salary_baseline_statistics():

    baseline_path = (
        MODELS_PATH / "salary_baseline_statistics.json"
    )

    with open(baseline_path, encoding="utf-8") as file:

        return json.load(file)


# ==================================================
# LOAD RECOMMENDATION DATASET
# ==================================================

@st.cache_data(show_spinner=False)
def load_recommendation_data():

    df = pd.read_csv(
        RECOMMENDATION_PATH / "recommendation_jobs.csv",
        low_memory=False
    )

    if df["record_id"].duplicated().any():

        raise ValueError(
            "Duplicate recommendation record IDs."
        )

    return df.reset_index(drop=True)


# ==================================================
# LOAD RECOMMENDATION METADATA
# ==================================================

@st.cache_data(show_spinner=False)
def load_recommendation_metadata():

    with open(
        RECOMMENDATION_PATH / "recommendation_metadata.json",
        encoding="utf-8"
    ) as file:

        return json.load(file)


# ==================================================
# LOAD TRAINED TF-IDF VECTORIZERS AND MATRICES
# ==================================================

@st.cache_resource(show_spinner=False)
def load_recommendation_artifacts():

    skill_vectorizer = joblib.load(
        RECOMMENDATION_PATH / "skill_vectorizer.joblib"
    )

    role_vectorizer = joblib.load(
        RECOMMENDATION_PATH / "role_vectorizer.joblib"
    )

    skill_matrix = load_npz(
        RECOMMENDATION_PATH / "skill_matrix.npz"
    )

    role_matrix = load_npz(
        RECOMMENDATION_PATH / "role_matrix.npz"
    )

    df = load_recommendation_data()

    if not len(df) == skill_matrix.shape[0] == role_matrix.shape[0]:

        raise ValueError(
            "Recommendation dataset and matrix dimensions do not match."
        )

    if skill_matrix.shape[1] != len(skill_vectorizer.vocabulary_):

        raise ValueError(
            "Skill vocabulary dimension mismatch."
        )

    if role_matrix.shape[1] != len(role_vectorizer.vocabulary_):

        raise ValueError(
            "Role vocabulary dimension mismatch."
        )

    return {
        "skill_vectorizer": skill_vectorizer,
        "role_vectorizer": role_vectorizer,
        "skill_matrix": skill_matrix,
        "role_matrix": role_matrix
    }
