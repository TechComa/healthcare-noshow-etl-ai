"""
Create portfolio-ready charts from the cleaned appointment dataset.
Run this after running etl_pipeline.py.
"""

from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

BASE_DIR = Path(__file__).resolve().parent.parent
CLEAN_DATA_PATH = BASE_DIR / "data" / "processed" / "clean_appointments.csv"
CHARTS_DIR = BASE_DIR / "outputs" / "charts"

CHARTS_DIR.mkdir(parents=True, exist_ok=True)


def save_no_show_by_specialty(df: pd.DataFrame):
    summary = (
        df.groupby("specialty")["no_show_flag"]
        .mean()
        .mul(100)
        .sort_values(ascending=False)
        .head(10)
    )

    plt.figure(figsize=(10, 6))
    summary.plot(kind="bar")
    plt.title("Top No-Show Rates by Specialty")
    plt.xlabel("Specialty")
    plt.ylabel("No-Show Rate (%)")
    plt.xticks(rotation=45, ha="right")
    plt.tight_layout()
    plt.savefig(CHARTS_DIR / "no_show_by_specialty.png")
    plt.close()


def save_no_show_by_shift(df: pd.DataFrame):
    summary = df.groupby("appointment_shift")["no_show_flag"].mean().mul(100)

    plt.figure(figsize=(8, 5))
    summary.plot(kind="bar")
    plt.title("No-Show Rate by Appointment Shift")
    plt.xlabel("Appointment Shift")
    plt.ylabel("No-Show Rate (%)")
    plt.xticks(rotation=0)
    plt.tight_layout()
    plt.savefig(CHARTS_DIR / "no_show_by_shift.png")
    plt.close()


def save_no_show_by_age_group(df: pd.DataFrame):
    order = ["under 12", "12-17", "18-34", "35-59", "60+", "unknown"]
    summary = df.groupby("age_group")["no_show_flag"].mean().mul(100)
    summary = summary.reindex([x for x in order if x in summary.index])

    plt.figure(figsize=(8, 5))
    summary.plot(kind="bar")
    plt.title("No-Show Rate by Age Group")
    plt.xlabel("Age Group")
    plt.ylabel("No-Show Rate (%)")
    plt.xticks(rotation=0)
    plt.tight_layout()
    plt.savefig(CHARTS_DIR / "no_show_by_age_group.png")
    plt.close()


def main():
    df = pd.read_csv(CLEAN_DATA_PATH)

    save_no_show_by_specialty(df)
    save_no_show_by_shift(df)
    save_no_show_by_age_group(df)

    print("Charts saved to outputs/charts.")


if __name__ == "__main__":
    main()
