
# CareerIntel AI
### AI-Powered Job Market Intelligence System

CareerIntel AI is an end-to-end machine learning and data analytics
platform designed to help students, fresh graduates and professionals
make informed career decisions using historical job market data.

## Problem Statement

Job seekers often struggle to identify in-demand skills, understand
salary expectations, discover suitable job opportunities and determine
which skills they need to develop.

CareerIntel AI addresses these challenges by combining market analytics,
machine learning, natural language processing and personalized career
recommendations within a single interactive platform.

## Project Objectives

- Analyze historical job market trends.
- Identify industry-specific skill requirements.
- Predict estimated annual salary ranges.
- Recommend jobs based on candidate profiles.
- Identify skill gaps for target career roles.
- Generate personalized career learning roadmaps.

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

The application uses historical job market data rather than live
job listings.

Dataset source and redistribution permissions are pending verification.

## Application Features

### 1. Market Analytics
- Job market distribution
- Industry and role analysis
- Experience requirement analysis
- Location and company insights
- Interactive filters and visualizations

### 2. Skill Intelligence
- Overall skill demand
- Technical skill analysis
- Fresher and early-career skill requirements
- Individual skill analysis

### 3. AI Salary Predictor
- Machine learning-based salary estimation
- Estimated annual salary range
- Experience-aware prediction
- Historical salary comparison

### 4. AI Job Matcher
- NLP-based job recommendations
- TF-IDF vectorization
- Cosine similarity-based ranking
- Skill matching and missing skill identification
- Location and experience filtering

### 5. Skill Gap Analyzer
- Career-specific skill gap analysis
- Individual job skill comparison
- Market demand-weighted skill coverage
- Personalized skill improvement recommendations

### 6. Career Roadmap
- Personalized learning recommendations
- Foundation, Core and Advanced learning stages
- Estimated learning hours and duration
- Market demand-based skill prioritization

### 7. Model Performance
- Salary model evaluation
- Model comparison visualizations
- Fresher-specific performance analysis
- Recommendation system evaluation
- Methodology and limitations

## Technology Stack

| Category | Technologies |
|---|---|
| Programming | Python |
| Data Processing | Pandas, NumPy |
| Machine Learning | Scikit-learn, XGBoost |
| Natural Language Processing | TF-IDF, Cosine Similarity |
| Database | PostgreSQL, SQL |
| Business Intelligence | Power BI |
| Frontend | Streamlit |
| Visualization | Plotly |
| Model Serialization | Joblib |
| Version Control | Git, GitHub |
| Development | VS Code, Jupyter Notebook |

## System Architecture

```mermaid
flowchart TD
    A[Historical Job Market Dataset] --> B[Data Cleaning and Preprocessing]
    B --> C[Exploratory Data Analysis]
    B --> D[PostgreSQL Database]
    B --> E[Machine Learning Pipeline]
    B --> F[NLP Recommendation Engine]
    C --> G[Power BI Dashboard]
    C --> H[Streamlit Application]
    E --> H
    F --> H
    H --> I[Market and Skill Intelligence]
    H --> J[Salary Prediction]
    H --> K[Job Recommendations]
    H --> L[Skill Gap Analysis]
    H --> M[Career Roadmap]
```

## Machine Learning Performance

The salary prediction pipeline evaluates multiple regression models,
including Linear Regression, Random Forest and XGBoost.

The selected model uses log-transformed salary targets with XGBoost.

| Evaluation Metric | Result |
|---|---:|
| Salary Model MAE | 4.35 LPA |
| Salary Model RMSE | 6.73 LPA |
| R-squared | 0.5357 |
| Estimated Range Coverage | 85.13% |
| Fresher Salary MAE | 1.14 LPA |
| Fresher MAE Reduction | 32.73% |

The fresher-specific evaluation contains 29 test records.
The test set was reused during model improvement comparisons,
so these results are not an independent external validation.

## Recommendation System Performance

| Evaluation Metric | Result |
|---|---:|
| Precision@10 | 94% |
| Recall@10 | 77.34% |
| Hit Rate@10 | 100% |

These results are based on five predefined evaluation profiles
using job category-based relevance criteria.

They do not represent independently measured real-world
recommendation accuracy.

## Project Structure

```text
CareerIntel-AI/
|
|-- app.py
|-- requirements.txt
|-- README.md
|-- .gitignore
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
|-- models/
|-- notebooks/
|-- sql/
```

Data, model artifacts and development resources may be excluded
from the repository until publication permissions are verified.

## Local Installation

### Clone the repository

```bash
git clone https://github.com/sindhura2005/CareerIntel-AI.git
cd CareerIntel-AI
```

### Create a virtual environment

```bash
python -m venv venv
```

### Activate the environment on Windows

```bash
venv\Scripts\activate
```

### Install dependencies

```bash
pip install -r requirements.txt
```

### Required Data and Model Artifacts

The application requires the processed job market dataset,
trained salary model, recommendation vectorizers, similarity
matrices and model metadata.

These files must be available in their expected project directories
before running the application.

### Run the application

```bash
streamlit run app.py
```

Open the local application at:

http://localhost:8501

## Real-World Applications

- Career planning for students and fresh graduates
- Data-driven skill development
- Salary expectation analysis
- Job market research
- Career transition planning
- Educational and placement support

## Limitations

- The application uses historical job market data.
- Salary estimates are not guaranteed salary offers.
- Salary information is unavailable for many job records.
- Job classification is based partly on rule-based methods.
- Recommendation scores measure profile similarity.
- Learning durations are approximate estimates.
- The application does not provide live job availability.

## Deployment Status

Local application developed.

Cloud deployment and publication checks are in progress.

## Future Enhancements

- Live job market data integration
- Resume-based job recommendations
- Automated dataset updates
- Advanced model explainability
- Improved job classification
- Expanded recommendation evaluation

## Developer

**Koramutla Sai Sindhura**

B.Tech Computer Science and Engineering
Artificial Intelligence and Machine Learning

GitHub: https://github.com/sindhura2005

---

CareerIntel AI | Data-Driven Career Intelligence
## Dataset Attribution and License

This project uses the Indian Job Market Dataset 2025
by Shivam Shrivastava, available on Kaggle under
the CC BY-NC-SA 4.0 license.

CareerIntel AI is intended for educational and
noncommercial portfolio purposes.

See [DATA_LICENSE.md](DATA_LICENSE.md) for full
dataset attribution, modifications, and license terms.