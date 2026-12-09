import math
import pandas as pd

from src.skill_gap import analyze_career_skill_gap
from src.recommendation_engine import normalize_skills


# Foundation skills

FOUNDATION_SKILLS = {
    "python",
    "sql",
    "excel",
    "statistics",
    "probability",
    "mathematics",
    "java",
    "c",
    "c++",
    "html",
    "css",
    "javascript",
    "linux",
    "git",
    "networking",
    "data analysis",
    "programming",
    "dbms",
    "operating systems",
    "manual testing"
}


# Core career skills

CORE_SKILLS = {
    "power bi",
    "tableau",
    "advanced excel",
    "pivot table",
    "conditional formatting",
    "hlookup",
    "vlookup",
    "mis reporting",
    "data visualization",
    "data cleaning",
    "pandas",
    "numpy",
    "machine learning",
    "scikit-learn",
    "data structures",
    "algorithms",
    "mysql",
    "postgresql",
    "selenium",
    "api testing",
    "software testing",
    "aws",
    "azure",
    "docker",
    "devops",
    "flask",
    "django",
    "react.js",
    "node.js",
    "rest api",
    "cybersecurity",
    "etl",
    "data modelling"
}


# Advanced career skills

ADVANCED_SKILLS = {
    "deep learning",
    "nlp",
    "artificial intelligence",
    "generative ai",
    "llm",
    "rag",
    "transformers",
    "tensorflow",
    "pytorch",
    "computer vision",
    "mlops",
    "kubernetes",
    "terraform",
    "apache spark",
    "hadoop",
    "kafka",
    "data engineering",
    "penetration testing",
    "cloud architecture",
    "prompt engineering",
    "agentic ai"
}


# Broad or non-actionable skill labels

EXCLUDED_SKILLS = {
    "data",
    "management",
    "others",
    "other",
    "na",
    "n/a",
    "none",
    "unknown",
    "not available",
    "technical",
    "technology",
    "skills",
    "computer",
    "work",
    "experience"
}


# Group related learning topics

LEARNING_GROUPS = {
    "pivot table": "advanced excel",
    "pivot tables": "advanced excel",
    "conditional formatting": "advanced excel",
    "hlookup": "advanced excel",
    "vlookup": "advanced excel",
    "xlookup": "advanced excel",
    "excel formulas": "advanced excel",
    "power query": "power query"
}


# Stage order

STAGE_ORDER = {
    "Foundation": 1,
    "Core": 2,
    "Advanced": 3
}


# Estimated learning hours per topic

STAGE_HOURS = {
    "Foundation": 12,
    "Core": 20,
    "Advanced": 35
}


# Identify learning stage

def get_learning_stage(skill):

    skill = skill.lower().strip()

    if skill in FOUNDATION_SKILLS:

        return "Foundation"

    if skill in ADVANCED_SKILLS:

        return "Advanced"

    if skill in CORE_SKILLS:

        return "Core"

    return "Core"


# Generate personalized career roadmap

def generate_career_roadmap(
    user_skills,
    job_category,
    experience_years=None,
    preferred_location="All",
    daily_study_hours=2,
    max_skills=15
):

    if not isinstance(user_skills, list):

        raise ValueError("Skills must be a list.")

    if not math.isfinite(daily_study_hours):

        raise ValueError("Study hours must be finite.")

    if daily_study_hours <= 0 or daily_study_hours > 24:

        raise ValueError(
            "Daily study hours must be between 0 and 24."
        )

    if not isinstance(max_skills, int) or max_skills <= 0:

        raise ValueError(
            "Maximum skills must be a positive integer."
        )

    user_skills = set(
        normalize_skills(user_skills)
    )


    # Retrieve market-demanded skills

    gap = analyze_career_skill_gap(
        user_skills=list(user_skills),
        job_category=job_category,
        experience_years=experience_years,
        preferred_location=preferred_location,
        top_n=max(50, max_skills * 3)
    )

    missing = gap["missing_skills"].copy()

    learning_topics = {}


    # Remove broad labels and group related topics

    for _, row in missing.iterrows():

        skill = row["skill"]

        if skill in EXCLUDED_SKILLS:

            continue

        topic = LEARNING_GROUPS.get(skill, skill)

        if topic in user_skills and topic == skill:

            continue

        if topic not in learning_topics:

            learning_topics[topic] = {
                "skill": topic,
                "related_topics": [],
                "job_count": 0,
                "demand_percentage": 0.0
            }

        item = learning_topics[topic]

        if skill not in item["related_topics"]:

            item["related_topics"].append(skill)

        # Use maximum demand instead of summing
        # overlapping job counts.

        item["job_count"] = max(
            item["job_count"],
            int(row["job_count"])
        )

        item["demand_percentage"] = max(
            item["demand_percentage"],
            float(row["demand_percentage"])
        )


    # Rank topics by market demand

    ranked_topics = sorted(
        learning_topics.values(),
        key=lambda item: (
            -item["job_count"],
            item["skill"]
        )
    )[:max_skills]


    # Assign learning stages

    rows = []

    for item in ranked_topics:

        stage = get_learning_stage(
            item["skill"]
        )

        estimated_hours = STAGE_HOURS[stage]

        rows.append({

            "skill": item["skill"],

            "related_topics": ", ".join(
                item["related_topics"]
            ),

            "learning_stage": stage,

            "stage_order": STAGE_ORDER[stage],

            "job_count": item["job_count"],

            "demand_percentage":
                item["demand_percentage"],

            "estimated_hours": estimated_hours
        })


    # Create roadmap table

    roadmap = pd.DataFrame(
        rows,
        columns=[
            "skill",
            "related_topics",
            "learning_stage",
            "stage_order",
            "job_count",
            "demand_percentage",
            "estimated_hours"
        ]
    )


    # Arrange learning sequence

    roadmap = roadmap.sort_values(
        ["stage_order", "job_count", "skill"],
        ascending=[True, False, True]
    ).reset_index(drop=True)

    roadmap.insert(
        0,
        "learning_order",
        range(1, len(roadmap) + 1)
    )


    # Calculate cumulative learning schedule

    cumulative_hours = 0

    start_days = []

    end_days = []

    for hours in roadmap["estimated_hours"]:

        start_day = (
            math.floor(
                cumulative_hours / daily_study_hours
            ) + 1
        )

        cumulative_hours += hours

        end_day = math.ceil(
            cumulative_hours / daily_study_hours
        )

        start_days.append(start_day)

        end_days.append(end_day)

    roadmap["start_day"] = start_days

    roadmap["end_day"] = end_days

    total_hours = int(
        roadmap["estimated_hours"].sum()
    )

    total_days = math.ceil(
        total_hours / daily_study_hours
    )

    total_weeks = round(
        total_days / 7,
        2
    )


    # Return complete roadmap

    return {

        "job_category": job_category,

        "target_jobs": gap["total_jobs"],

        "jobs_with_skills": gap["jobs_with_skills"],

        "existing_skill_count": len(user_skills),

        "recommended_skill_count": len(roadmap),

        "daily_study_hours": daily_study_hours,

        "total_estimated_hours": total_hours,

        "total_estimated_days": total_days,

        "total_estimated_weeks": total_weeks,

        "foundation_skills": int(
            (roadmap["learning_stage"]
             == "Foundation").sum()
        ),

        "core_skills": int(
            (roadmap["learning_stage"]
             == "Core").sum()
        ),

        "advanced_skills": int(
            (roadmap["learning_stage"]
             == "Advanced").sum()
        ),

        "roadmap": roadmap
    }