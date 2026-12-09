
# CareerIntel AI

### AI-Powered Job Market Intelligence System

![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![Machine Learning](https://img.shields.io/badge/Machine%20Learning-XGBoost-orange)
![Streamlit](https://img.shields.io/badge/Streamlit-Deployed-red)
![PostgreSQL](https://img.shields.io/badge/Database-PostgreSQL-blue)
![Power BI](https://img.shields.io/badge/Analytics-Power%20BI-yellow)
![Status](https://img.shields.io/badge/Status-Deployed-brightgreen)

## Live Application

**[Launch CareerIntel AI](https://careerintel-ai-2026.streamlit.app)**

CareerIntel AI is an end-to-end machine learning and data analytics platform designed to help students, fresh graduates and professionals make informed career decisions using historical job market data.

The platform combines interactive market analytics, salary prediction, NLP-based job recommendations, skill gap analysis and personalized learning roadmaps.

## Problem Statement

Job seekers often struggle to identify in-demand skills, understand salary expectations, discover suitable job opportunities and determine which skills they need to develop.

CareerIntel AI addresses these challenges by integrating data analytics, machine learning and natural language processing into a unified career intelligence platform.

## Project Objectives

- Analyze historical job market trends.
- Identify industry-specific skill requirements.
- Predict estimated annual salary ranges.
- Recommend relevant jobs based on candidate profiles.
- Identify skill gaps for target career roles.
- Generate personalized career learning roadmaps.
- Present actionable career insights through an interactive web application.

## Dataset Overview

| Metric | Count |
|---|---:|
| Cleaned job records | 97,681 |
| Technical job records | 21,938 |
| Companies identified | 18,560 |
| Fresher-eligible jobs | 12,304 |
| Fresher technical jobs | 518 |
| Early-career technical jobs | 3,933 |
| Salary modeling records | 3,272 |

The application uses historical Indian job market data rather than live job listings.

## Application Features

### 1. Market Analytics

- Job market distribution and trends.
- Industry and role analysis.
- Experience requirement analysis.
- Location and company insights.
- Interactive filters and visualizations.

### 2. Skill Intelligence

- Overall skill demand analysis.
- Technical skill analysis.
- Fresher and early-career skill requirements.
- Individual skill demand analysis.

### 3. AI Salary Predictor

- Machine learning-based annual salary estimation.
- Estimated salary ranges in LPA.
- Experience-aware predictions.
- Historical salary comparisons.

### 4. AI Job Matcher

- NLP-based job recommendations.
- TF-IDF vectorization.
- Cosine similarity-based ranking.
- Skill matching and missing skill identification.
- Location, experience and job category filtering.

### 5. Skill Gap Analyzer

- Career-specific skill gap analysis.
- Individual job skill comparison.
- Market demand-weighted skill coverage.
- Identification of missing and existing skills.

### 6. Career Roadmap

- Personalized learning recommendations.
- Foundation, Core and Advanced learning stages.
- Estimated learning hours and duration.
- Market demand-based skill prioritization.
- Adjustable daily study hours.

### 7. Model Performance

- Salary model evaluation.
- Model comparison visualizations.
- Fresher-specific performance analysis.
- Recommendation system evaluation.
- Evaluation methodology and limitations.

## Technology Stack

| Category | Technologies |
|---|---|
| Programming | Python |
| Data Processing | Pandas, NumPy |
| Machine Learning | Scikit-learn, XGBoost |
| Natural Language Processing | TF-IDF, Cosine Similarity |
| Database | PostgreSQL, SQL |
| Business Intelligence | Power BI |
| Web Application | Streamlit |
| Visualization | Plotly |
| Model Serialization | Joblib |
| Sparse Matrix Processing | SciPy |
| Version Control | Git, GitHub |
| Development | VS Code, Jupyter Notebook |
| Cloud Deployment | Streamlit Community Cloud |

## Project Development Workflow

1. Dataset collection and exploration.
2. Data cleaning and preprocessing.
3. Feature engineering and job classification.
4. Exploratory data analysis.
5. PostgreSQL database integration and SQL analytics.
6. Salary prediction model development.
7. NLP-based recommendation engine development.
8. Power BI dashboard development.
9. Skill gap and career roadmap development.
10. Streamlit application development.
11. Application testing and cloud deployment.

## System Architecture

```mermaid
flowchart TD
    A[Historical Job Market Dataset] --> B[Data Cleaning and Preprocessing]
    B --> C[Exploratory Data Analysis]
    B --> D[PostgreSQL Database]
    B --> E[Machine Learning Pipeline]
    B --> F[NLP Recommendation Engine]
    D --> G[SQL Analytics]
    G --> P[Power BI Dashboard]
    C --> P
    B --> H[Processed Data]
    H --> I[Streamlit Application]
    E --> I
    F --> I
    I --> J[Market and Skill Intelligence]
    I --> K[Salary Prediction]
    I --> L[Job Recommendations]
    I --> M[Skill Gap Analysis]
    I --> N[Career Roadmap]
    I --> O[Model Performance]
```

## Machine Learning Performance

The salary prediction pipeline evaluates multiple regression approaches, including Linear Regression, Random Forest and XGBoost.

The selected deployment model uses log-transformed salary targets with XGBoost.

| Evaluation Metric | Result |
|---|---:|
| Salary Model MAE | 4.35 LPA |
| Salary Model RMSE | 6.73 LPA |
| R-squared | 0.5357 |
| Estimated Range Coverage | 85.13% |
| Fresher Salary MAE | 1.14 LPA |
| Fresher MAE Reduction | 32.73% |

### Evaluation Notes

- The salary modeling dataset contains 3,272 eligible technical job records.
- The test dataset contains 491 records.
- The fresher-specific evaluation contains 29 test records.
- Range coverage measures the proportion of test salaries falling within the estimated salary intervals.
- Fresher MAE reduction is measured against the original salary prediction model.
- The test set was reused during model improvement comparisons.
- These results are not an independent external validation.

## Recommendation System Performance

The recommendation engine uses TF-IDF vectorization and cosine similarity to rank historical job records according to candidate profiles.

| Evaluation Metric | Result |
|---|---:|
| Precision@10 | 94% |
| Recall@10 | 77.34% |
| Hit Rate@10 | 100% |

These results are based on five predefined evaluation profiles using job category-based relevance criteria.

They do not represent independently measured real-world recommendation accuracy or hiring outcomes.

## Project Structure

```text
CareerIntel-AI/
|
|-- app.py
|-- requirements.txt
|-- README.md
|-- DATA_LICENSE.md
|-- .gitignore
|
|-- .streamlit/
|   |-- config.toml
|
|-- pages/
|   |-- 00_Home.py
|   |-- 01_Market_Analytics.py
|   |-- 02_Skill_Intelligence.py
|   |-- 03_Salary_Prediction.py
|   |-- 04_Job_Recommendations.py
|   |-- 05_Skill_Gap_Analysis.py
|   |-- 06_Career_Roadmap.py
|   |-- 07_Model_Performance.py
|
|-- src/
|   |-- __init__.py
|   |-- analytics.py
|   |-- career_roadmap.py
|   |-- data_loader.py
|   |-- recommendation_engine.py
|   |-- salary_predictor.py
|   |-- skill_gap.py
|   |-- ui_components.py
|
|-- data/
|   |-- processed/
|       |-- cleaned_job_market.csv.gz
|
|-- models/
|   |-- recommendation/
|
|-- sql/
```

The repository includes the processed dataset and model artifacts required for application deployment.

Raw datasets, local development notebooks, virtual environments and development-only outputs are excluded from the deployment repository.

## Local Installation

Python 3.10 or 3.11 is recommended.

### 1. Clone the repository

```bash
git clone https://github.com/sindhura2005/CareerIntel-AI.git
cd CareerIntel-AI
```

Repository access is required if the repository is private.

### 2. Create a virtual environment

```bash
python -m venv venv
```

### 3. Activate the environment on Windows

```powershell
.\venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Run the application

```bash
streamlit run app.py
```

Open the local application at:

http://localhost:8501

The processed dataset, trained salary model, recommendation vectorizers, sparse matrices and metadata must remain in their expected project directories.

## Real-World Applications

- Career planning for students and fresh graduates.
- Data-driven skill development.
- Salary expectation analysis.
- Job market research.
- Career transition planning.
- Educational and placement support.
- Identification of industry-specific learning priorities.

## Limitations

- The application uses historical job market data.
- Salary estimates are not guaranteed salary offers.
- Salary information is unavailable for many job records.
- Job classification is based partly on rule-based methods.
- Recommendation scores measure profile similarity.
- Learning durations are approximate estimates.
- Model evaluation has not been independently validated.
- The application does not provide live job availability.

## Deployment

| Component | Status |
|---|---|
| Data preprocessing | Completed |
| Exploratory data analysis | Completed |
| PostgreSQL and SQL analytics | Completed |
| Machine learning pipeline | Completed |
| NLP recommendation engine | Completed |
| Power BI dashboard | Completed |
| Streamlit web application | Deployed |
| GitHub version control | Synchronized |
| Cloud deployment | Deployed |

**Hosting Platform:** Streamlit Community Cloud

**Cloud Python Version:** Python 3.11

**Application URL:** https://careerintel-ai-2026.streamlit.app

Application access may depend on the configured sharing permissions.

## Dataset Attribution and License

This project uses the Indian Job Market Dataset 2025 by Shivam Shrivastava, available on Kaggle under the Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International license.

**Dataset Source:**

https://www.kaggle.com/datasets/shivamshrivastava21/indian-job-market-dataset-2025-2026

**Dataset License:**

https://creativecommons.org/licenses/by-nc-sa/4.0/

The dataset has been modified through data cleaning, duplicate removal, feature engineering, salary and experience normalization, skill extraction and job classification.

CareerIntel AI is intended for educational, research and noncommercial portfolio purposes.

See [DATA_LICENSE.md](DATA_LICENSE.md) for detailed attribution, modifications and applicable license terms.

## Future Enhancements

- Live job market data integration.
- Resume-based job recommendations.
- Automated dataset updates.
- Advanced model explainability.
- Improved job classification.
- Expanded recommendation evaluation.
- Independent model validation.

## Developer

**Koramutla Sai Sindhura**

B.Tech Computer Science and Engineering  
Specialization in Artificial Intelligence and Machine Learning  
Alliance University, Bengaluru

**GitHub:** https://github.com/sindhura2005

---

CareerIntel AI | Data-Driven Career Intelligence
