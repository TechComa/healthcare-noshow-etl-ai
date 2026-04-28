# Healthcare Appointment No-Show ETL + AI Insights Assistant

## Project Overview

This project analyzes a healthcare appointment no-show dataset from a rehabilitation care context. The goal is to build a repeatable ETL pipeline that cleans raw appointment data, creates analysis-ready features, stores the results, and powers a simple AI-style insights dashboard.

This project was designed for a data/backend portfolio and demonstrates:

- ETL pipeline development
- Healthcare data cleaning
- Feature engineering
- CSV and SQLite output generation
- Data visualization
- Natural-language style data insights

## Dataset

The dataset includes 49,593 appointment records and 26 columns related to:

- Appointment specialty
- Appointment date and time
- No-show status
- No-show reason
- Disability-related fields
- Age groups
- Appointment shift
- Weather and rain intensity
- Heat intensity

## Tech Stack

- Python
- pandas
- SQLite
- Streamlit
- Matplotlib

## Project Structure

```text
healthcare-noshow-etl-ai/
│
├── data/
│   ├── raw/
│   │   └── medical-appointments-no-show-en.csv
│   └── processed/
│
├── outputs/
│   ├── reports/
│   └── charts/
│
├── src/
│   ├── etl_pipeline.py
│   └── create_charts.py
│
├── app.py
├── requirements.txt
└── README.md
```

## How to Run This Project

### 1. Create a virtual environment

```powershell
python -m venv venv
venv\Scripts\activate
```

### 2. Install dependencies

```powershell
pip install -r requirements.txt
```

### 3. Run the ETL pipeline

```powershell
python src/etl_pipeline.py
```

This creates:

- `data/processed/clean_appointments.csv`
- `outputs/appointments.db`
- Summary reports in `outputs/reports/`

### 4. Create charts

```powershell
python src/create_charts.py
```

This creates chart images in:

```text
outputs/charts/
```

### 5. Run the dashboard

```powershell
streamlit run app.py
```

## Portfolio Summary

Built a healthcare appointment no-show ETL pipeline using 49,000+ rehabilitation appointment records. The pipeline cleans raw CSV data, transforms dates and categories, engineers new features such as age group and appointment weekday, and exports cleaned data into CSV, SQLite, and summary reports. The project also includes a Streamlit AI-style insights dashboard that lets users ask plain-English questions about no-show trends by specialty, shift, age group, and weather patterns.

## Future Improvements

- Add a machine learning model to predict no-show risk
- Connect the dashboard to PostgreSQL
- Add a real LLM API for richer natural-language analysis
- Deploy the dashboard online
- Create a Power BI version of the reporting dashboard
