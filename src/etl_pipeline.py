"""
Healthcare Appointment No-Show ETL Pipeline

This script:
1. Extracts raw appointment data from CSV
2. Cleans and transforms the dataset
3. Creates new analysis-friendly columns
4. Loads clean data into CSV and SQLite
5. Exports summary reports for portfolio/dashboard use
"""

from pathlib import Path
import sqlite3
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DATA_PATH = BASE_DIR / "data" / "raw" / "medical-appointments-no-show-en.csv"
PROCESSED_DIR = BASE_DIR / "data" / "processed"
REPORTS_DIR = BASE_DIR / "outputs" / "reports"
DB_PATH = BASE_DIR / "outputs" / "appointments.db"

CLEAN_DATA_PATH = PROCESSED_DIR / "clean_appointments.csv"
SPECIALTY_REPORT_PATH = REPORTS_DIR / "no_show_by_specialty.csv"
SHIFT_REPORT_PATH = REPORTS_DIR / "no_show_by_shift.csv"
WEATHER_REPORT_PATH = REPORTS_DIR / "no_show_by_weather.csv"
AGE_GROUP_REPORT_PATH = REPORTS_DIR / "no_show_by_age_group.csv"

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
REPORTS_DIR.mkdir(parents=True, exist_ok=True)


def extract_data() -> pd.DataFrame:
    """Read the raw CSV file."""
    return pd.read_csv(RAW_DATA_PATH)


def clean_text_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Standardize text columns to lowercase and remove extra spaces."""
    text_columns = df.select_dtypes(include="object").columns

    for col in text_columns:
        df[col] = (
            df[col]
            .astype("string")
            .str.strip()
            .str.lower()
        )

    return df


def create_age_group(age):
    """Convert numeric age into portfolio-friendly age groups."""
    if pd.isna(age):
        return "unknown"
    if age < 12:
        return "under 12"
    if age < 18:
        return "12-17"
    if age < 35:
        return "18-34"
    if age < 60:
        return "35-59"
    return "60+"


def transform_data(df: pd.DataFrame) -> pd.DataFrame:
    """Clean, transform, and prepare the dataset for analysis."""
    df = df.copy()

    # Remove duplicate rows
    df = df.drop_duplicates()

    # Standardize text fields
    df = clean_text_columns(df)
    df["specialty"] = df["specialty"].replace({"sem especialidade": "no specialty"})
    df["specialty"] = df["specialty"].replace({"enf" : "nurse"})
    df["specialty"] = df["specialty"].replace({"pedagogo" : "education"})


    # Convert date columns
    date_columns = ["appointment_date", "date_of_birth", "entry_service_date"]
    for col in date_columns:
        if col in df.columns:
            df[col] = pd.to_datetime(df[col], errors="coerce")

    # Create no-show flag: yes = 1, no = 0
    df["no_show_flag"] = df["no_show"].map({"yes": 1, "no": 0})

    # Fill missing categories with "unknown"
    category_columns = [
        "specialty",
        "gender",
        "disability",
        "city",
        "appointment_shift",
        "rain_intensity",
        "heat_intensity",
        "no_show_reason",
    ]

    for col in category_columns:
        if col in df.columns:
            df[col] = df[col].fillna("unknown")

    # Fill numeric weather values with the median
    numeric_columns = [
        "age",
        "average_temp_day",
        "average_rain_day",
        "max_temp_day",
        "max_rain_day",
    ]

    for col in numeric_columns:
        if col in df.columns:
            df[col] = df[col].fillna(df[col].median())

    # Feature engineering
    df["appointment_weekday"] = df["appointment_date"].dt.day_name()
    df["appointment_month_number"] = df["appointment_date"].dt.month
    df["age_group"] = df["age"].apply(create_age_group)

    return df


def calculate_no_show_summary(df: pd.DataFrame, group_column: str) -> pd.DataFrame:
    """Create a no-show summary grouped by a selected column."""
    summary = (
        df.groupby(group_column)
        .agg(
            total_appointments=("no_show_flag", "count"),
            no_show_count=("no_show_flag", "sum"),
            no_show_rate=("no_show_flag", "mean"),
        )
        .reset_index()
    )

    summary["no_show_rate"] = (summary["no_show_rate"] * 100).round(2)
    summary = summary.sort_values("no_show_rate", ascending=False)

    return summary


def load_outputs(df: pd.DataFrame) -> None:
    """Save clean data, reports, and SQLite database."""
    # Save clean CSV
    df.to_csv(CLEAN_DATA_PATH, index=False)

    # Save SQLite database
    with sqlite3.connect(DB_PATH) as conn:
        df.to_sql("appointments", conn, if_exists="replace", index=False)

    # Save summary reports
    calculate_no_show_summary(df, "specialty").to_csv(SPECIALTY_REPORT_PATH, index=False)
    calculate_no_show_summary(df, "appointment_shift").to_csv(SHIFT_REPORT_PATH, index=False)
    calculate_no_show_summary(df, "rain_intensity").to_csv(WEATHER_REPORT_PATH, index=False)
    calculate_no_show_summary(df, "age_group").to_csv(AGE_GROUP_REPORT_PATH, index=False)


def run_pipeline() -> None:
    print("Starting ETL pipeline...")

    raw_df = extract_data()
    print(f"Extracted {len(raw_df):,} raw rows.")

    clean_df = transform_data(raw_df)
    print(f"Transformed dataset into {len(clean_df):,} clean rows.")

    load_outputs(clean_df)
    print("Saved clean dataset, SQLite database, and summary reports.")

    overall_no_show_rate = clean_df["no_show_flag"].mean() * 100
    print(f"Overall no-show rate: {overall_no_show_rate:.2f}%")
    print("ETL pipeline completed successfully.")


if __name__ == "__main__":
    run_pipeline()
