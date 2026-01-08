"""Starter file generation for cvgen init command."""

from __future__ import annotations

from pathlib import Path

STARTER_RESUME = """\
# =============================================================================
# Resume YAML Configuration
# =============================================================================
# This file contains your resume data. Edit the sections below to customize.
# 
# TIPS FOR EDITING:
# - Add a new job by copying an existing experience block
# - Add a new skill by adding to the skills list under a category
# - Use tags to filter content for different job applications
# - Set enabled: false to hide any entry without deleting it
# - Use priority: 1-5 to control ordering (1 = highest priority)
# =============================================================================

contact:
  name: "Shamkhal Hajiyev"
  title: "Data Scientist | Machine Learning Engineer"
  email: "hajiyev.shamkhal@gmail.com"
  phone: "+48 576 086 031"
  location: "Wrocław, Poland"
  linkedin: "linkedin.com/in/shamkhal-hajiyev"
  github: "github.com/ShamkhalHajiyev"
  website: ""
  photo: "assets/photo.jpg"

# Summary can appear in sidebar or main column (set summary_in_sidebar)
summary: |
  Results-oriented Data Scientist & Machine Learning Engineer with 4+ years of experience. 
  Skilled in Python, SQL, and cloud platforms (Azure ML, Databricks, PySpark). 
  Proven expertise in scalable ML pipelines and ETL automation with Airflow.

summary_in_sidebar: false

# Order of sections in the main column
sections_order:
  - summary
  - experience
  - education
  - projects

# =============================================================================
# SKILLS
# =============================================================================
skills:
  - category: "Programming"
    priority: 1
    enabled: true
    skills:
      - name: "Python"
        level: 5
        tags: [core, ml, data]
        enabled: true
      - name: "R"
        level: 3
        tags: [data, statistics]
        enabled: true
      - name: "SQL"
        level: 5
        tags: [core, data]
        enabled: true
      - name: "Git"
        level: 4
        tags: [core]
        enabled: true
      - name: "Docker"
        level: 4
        tags: [devops, cloud]
        enabled: true
      - name: "Bash"
        level: 3
        tags: [devops]
        enabled: true

  - category: "ML & AI"
    priority: 2
    enabled: true
    skills:
      - name: "Statistics"
        level: 5
        tags: [ml, data]
        enabled: true
      - name: "Deep Learning"
        level: 4
        tags: [ml, ai]
        enabled: true
      - name: "Time Series"
        level: 5
        tags: [ml, forecasting]
        enabled: true
      - name: "GenAI"
        level: 4
        tags: [ml, ai, llm]
        enabled: true
      - name: "LLMs"
        level: 4
        tags: [ml, ai, llm]
        enabled: true

  - category: "Data Engineering"
    priority: 3
    enabled: true
    skills:
      - name: "ETL"
        level: 5
        tags: [data, engineering]
        enabled: true
      - name: "Data Wrangling"
        level: 5
        tags: [data]
        enabled: true
      - name: "Airflow"
        level: 4
        tags: [data, engineering]
        enabled: true
      - name: "API Integration"
        level: 4
        tags: [engineering]
        enabled: true

  - category: "Cloud & Big Data"
    priority: 4
    enabled: true
    skills:
      - name: "Azure ML"
        level: 5
        tags: [cloud, ml]
        enabled: true
      - name: "Databricks"
        level: 4
        tags: [cloud, data]
        enabled: true
      - name: "Fabric"
        level: 3
        tags: [cloud, data]
        enabled: true
      - name: "PySpark"
        level: 4
        tags: [cloud, data]
        enabled: true

# =============================================================================
# EXPERIENCE
# =============================================================================
experience:
  - id: "align-ds"
    company: "Align Technology"
    location: "Wrocław, Poland"
    title: "Data Science Specialist"
    start_date: "01/2023"
    end_date: "Present"
    tags: [ml, cloud, leadership]
    enabled: true
    priority: 1
    bullets:
      - text: "Designed and deployed an ensemble model in Azure ML (CatBoost, LightGBM, XGBoost) to predict order conversion probability, delivering real-time Power BI insights with SHAP-based interpretability."
        tags: [ml, azure, explainability]
        sub_bullets: []
        enabled: true
      - text: "Built an Azure ML model to forecast conversion timelines, integrating results into Power BI dashboards for accurate sales planning."
        tags: [ml, azure, forecasting]
        sub_bullets: []
        enabled: true
      - text: "Developed and deployed a churn prediction system in Azure ML with scalable feature engineering and ensemble modeling."
        tags: [ml, azure]
        sub_bullets: []
        enabled: true
      - text: "Integrated SHAP explanations and automated reporting for actionable retention insights."
        tags: [ml, explainability]
        sub_bullets: []
        enabled: true
      - text: "Designed and deployed LSTM and ARIMA models to generate monthly/quarterly forecasts to predict feature sales."
        tags: [ml, forecasting, deep-learning]
        sub_bullets: []
        enabled: true
      - text: "Engineered a high-performance analytics pipeline using Polars and multiprocessing for millions of records."
        tags: [data, engineering]
        sub_bullets: []
        enabled: true
      - text: "Built an advanced k-Nearest Neighbors pipeline in Azure ML with automated KPI calculations and data warehouse integration."
        tags: [ml, azure, data]
        sub_bullets: []
        enabled: true

  - id: "crisil-ds"
    company: "CRISIL Irevna Poland"
    location: "Wrocław, Poland"
    title: "Data Scientist – Research Analyst"
    start_date: "04/2021"
    end_date: "12/2022"
    tags: [data, finance, engineering]
    enabled: true
    priority: 2
    bullets:
      - text: "Developed and deployed a Dash web application (Python, Docker, MySQL) for portfolio managers to analyze risk exposure and optimize asset allocation."
        tags: [data, visualization, finance]
        sub_bullets: []
        enabled: true
      - text: "Maintained and optimized a MySQL Server database, ensuring integrity and consistency across financial datasets."
        tags: [data, database]
        sub_bullets: []
        enabled: true
      - text: "Automated and streamlined ETL workflows using Airflow, Luigi, Pandas, Polars, and NumPy."
        tags: [data, engineering, etl]
        sub_bullets: []
        enabled: true

# =============================================================================
# EDUCATION
# =============================================================================
education:
  - id: "uw-masters"
    institution: "University of Warsaw"
    degree: "Master of Arts"
    field: "Data Science and Business Analytics"
    location: "Warsaw, Poland"
    start_date: "10/2019"
    end_date: "07/2021"
    gpa: null
    honors: []
    enabled: true
    priority: 1

  - id: "ada-bachelors"
    institution: "ADA University"
    degree: "Bachelor of Science"
    field: "Economics"
    location: "Baku, Azerbaijan"
    start_date: "09/2014"
    end_date: "07/2019"
    gpa: null
    honors: []
    enabled: true
    priority: 2

# =============================================================================
# PROJECTS (Optional - uncomment to include)
# =============================================================================
projects: []
#  - id: "project-example"
#    name: "Example Project"
#    description: "Brief description of the project"
#    url: "https://github.com/username/project"
#    technologies: ["Python", "TensorFlow", "Docker"]
#    tags: [ml, deep-learning]
#    enabled: true
#    priority: 1
#    bullets:
#      - text: "Key achievement or contribution"
#        tags: []
#        sub_bullets: []
#        enabled: true

# =============================================================================
# CERTIFICATIONS
# =============================================================================
certificates:
  - id: "dp-100"
    name: "Azure Data Scientist Associate"
    issuer: "Microsoft"
    date: "2023"
    url: null
    enabled: true

  - id: "dl-ml-spec"
    name: "ML Specialization"
    issuer: "DeepLearning.AI"
    date: "2022"
    url: null
    enabled: true

  - id: "ai-900"
    name: "Azure AI Fundamentals"
    issuer: "Microsoft"
    date: "2022"
    url: null
    enabled: true

  - id: "dp-900"
    name: "Azure Data Fundamentals"
    issuer: "Microsoft"
    date: "2021"
    url: null
    enabled: true

  - id: "az-900"
    name: "Azure Fundamentals"
    issuer: "Microsoft"
    date: "2021"
    url: null
    enabled: true

# =============================================================================
# LANGUAGES
# =============================================================================
languages:
  - name: "Azerbaijani"
    level: "Native"
    enabled: true
  - name: "English"
    level: "Fluent"
    enabled: true
  - name: "Turkish"
    level: "Fluent"
    enabled: true
  - name: "Polish"
    level: "Basic"
    enabled: true

# =============================================================================
# HOBBIES / INTERESTS
# =============================================================================
hobbies:
  - "Machine Learning Research"
  - "Open Source Contributing"
  - "Tech Blogging"
"""

VARIANT_ML_ENGINEER = """\
# =============================================================================
# ML Engineer Variant
# =============================================================================
# This variant tailors the base resume for ML Engineer positions.
# It emphasizes machine learning and cloud skills.
# =============================================================================

name: "ML Engineer"
description: "Tailored for Machine Learning Engineer positions"

merge_strategy:
  experience: by_id
  education: by_id
  skills: replace
  projects: by_id
  certificates: by_id

# Override the summary to emphasize ML engineering
summary: |
  Machine Learning Engineer with 4+ years of experience building and deploying 
  production ML systems. Expert in Python, Azure ML, and MLOps practices. 
  Proven track record of developing ensemble models, time series forecasting, 
  and scalable ML pipelines that drive business value.

# Reorder skills to emphasize ML
skills:
  - category: "Machine Learning"
    priority: 1
    enabled: true
    skills:
      - name: "PyTorch"
        level: 4
        tags: [ml, deep-learning]
        enabled: true
      - name: "TensorFlow"
        level: 4
        tags: [ml, deep-learning]
        enabled: true
      - name: "Scikit-learn"
        level: 5
        tags: [ml]
        enabled: true
      - name: "XGBoost"
        level: 5
        tags: [ml]
        enabled: true
      - name: "LightGBM"
        level: 5
        tags: [ml]
        enabled: true
      - name: "CatBoost"
        level: 5
        tags: [ml]
        enabled: true

  - category: "MLOps & Cloud"
    priority: 2
    enabled: true
    skills:
      - name: "Azure ML"
        level: 5
        tags: [cloud, ml]
        enabled: true
      - name: "MLflow"
        level: 4
        tags: [mlops]
        enabled: true
      - name: "Docker"
        level: 4
        tags: [devops]
        enabled: true
      - name: "Kubernetes"
        level: 3
        tags: [devops, cloud]
        enabled: true
      - name: "Databricks"
        level: 4
        tags: [cloud]
        enabled: true

  - category: "Programming"
    priority: 3
    enabled: true
    skills:
      - name: "Python"
        level: 5
        tags: [core]
        enabled: true
      - name: "SQL"
        level: 5
        tags: [core]
        enabled: true
      - name: "Git"
        level: 4
        tags: [core]
        enabled: true
      - name: "Bash"
        level: 3
        tags: [core]
        enabled: true

# Override specific experience entries to emphasize ML aspects
experience_overrides:
  align-ds:
    title: "Machine Learning Engineer"
"""

VARIANT_ANALYTICS_LEAD = """\
# =============================================================================
# Analytics Lead Variant
# =============================================================================
# This variant tailors the resume for Analytics Lead / Senior Analyst positions.
# It emphasizes business analytics, data visualization, and leadership.
# =============================================================================

name: "Analytics Lead"
description: "Tailored for Analytics Lead and Senior Analyst positions"

merge_strategy:
  experience: by_id
  education: by_id
  skills: replace
  projects: by_id
  certificates: by_id

# Override summary to emphasize analytics leadership
summary: |
  Senior Data Analyst with 4+ years of experience transforming complex data 
  into actionable business insights. Expert in Power BI, SQL, and Python for 
  advanced analytics. Strong track record of building dashboards and reporting 
  systems that drive strategic decision-making.

# Reorder skills to emphasize analytics
skills:
  - category: "Analytics & Visualization"
    priority: 1
    enabled: true
    skills:
      - name: "Power BI"
        level: 5
        tags: [analytics, visualization]
        enabled: true
      - name: "SQL"
        level: 5
        tags: [analytics, data]
        enabled: true
      - name: "Excel"
        level: 5
        tags: [analytics]
        enabled: true
      - name: "Tableau"
        level: 3
        tags: [visualization]
        enabled: true
      - name: "Dash"
        level: 4
        tags: [visualization]
        enabled: true

  - category: "Data Analysis"
    priority: 2
    enabled: true
    skills:
      - name: "Python"
        level: 5
        tags: [core]
        enabled: true
      - name: "Pandas"
        level: 5
        tags: [data]
        enabled: true
      - name: "Statistics"
        level: 5
        tags: [analytics]
        enabled: true
      - name: "Forecasting"
        level: 4
        tags: [analytics]
        enabled: true

  - category: "Cloud & Tools"
    priority: 3
    enabled: true
    skills:
      - name: "Azure"
        level: 4
        tags: [cloud]
        enabled: true
      - name: "Databricks"
        level: 4
        tags: [cloud, data]
        enabled: true
      - name: "Airflow"
        level: 4
        tags: [engineering]
        enabled: true

# Override job title to emphasize analytics
experience_overrides:
  align-ds:
    title: "Senior Data Analyst"
  crisil-ds:
    title: "Data Analyst"
"""


def create_starter_files(directory: Path, force: bool = False) -> list[Path]:
    """Create starter files in the specified directory.

    Args:
        directory: Target directory
        force: If True, overwrite existing files

    Returns:
        List of created file paths
    """
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)

    created_files = []

    # Define files to create
    files = [
        (directory / "resume.yaml", STARTER_RESUME),
        (directory / "variants" / "ml_engineer.yaml", VARIANT_ML_ENGINEER),
        (directory / "variants" / "analytics_lead.yaml", VARIANT_ANALYTICS_LEAD),
    ]

    # Create assets directory
    assets_dir = directory / "assets"
    assets_dir.mkdir(parents=True, exist_ok=True)

    # Create placeholder for photo
    photo_placeholder = assets_dir / ".gitkeep"
    if not photo_placeholder.exists():
        photo_placeholder.touch()
        created_files.append(photo_placeholder)

    # Write files
    for file_path, content in files:
        if file_path.exists() and not force:
            raise FileExistsError(f"File already exists: {file_path}")

        file_path.parent.mkdir(parents=True, exist_ok=True)
        file_path.write_text(content, encoding="utf-8")
        created_files.append(file_path)

    return created_files
