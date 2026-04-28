"""
Healthcare No-Show AI Insights Assistant

This is a lightweight portfolio dashboard.
It uses the cleaned ETL output and gives natural-language style insights.

Run:
    streamlit run app.py
"""

from pathlib import Path
import pandas as pd
import streamlit as st

BASE_DIR = Path(__file__).resolve().parent
CLEAN_DATA_PATH = BASE_DIR / "data" / "processed" / "clean_appointments.csv"

st.set_page_config(
    page_title="Healthcare No-Show Insights",
    layout="wide"
)

st.title("Healthcare Appointment No-Show ETL + AI Insights Assistant")
st.write(
    "This dashboard uses a cleaned healthcare appointment dataset to explore no-show trends "
    "by specialty, shift, age group, and weather-related factors."
)

if not CLEAN_DATA_PATH.exists():
    st.error("Clean dataset not found. Run `python src/etl_pipeline.py` first.")
    st.stop()

df = pd.read_csv(CLEAN_DATA_PATH)

total_appointments = len(df)
no_show_count = int(df["no_show_flag"].sum())
no_show_rate = df["no_show_flag"].mean() * 100

col1, col2, col3 = st.columns(3)
col1.metric("Total Appointments", f"{total_appointments:,}")
col2.metric("No-Shows", f"{no_show_count:,}")
col3.metric("No-Show Rate", f"{no_show_rate:.2f}%")

st.divider()

st.subheader("Explore No-Show Trends")

analysis_option = st.selectbox(
    "Choose a trend to analyze",
    [
        "No-show rate by specialty",
        "No-show rate by appointment shift",
        "No-show rate by age group",
        "No-show rate by rain intensity",
        "No-show rate by heat intensity",
    ],
)

column_map = {
    "No-show rate by specialty": "specialty",
    "No-show rate by appointment shift": "appointment_shift",
    "No-show rate by age group": "age_group",
    "No-show rate by rain intensity": "rain_intensity",
    "No-show rate by heat intensity": "heat_intensity",
}

selected_column = column_map[analysis_option]

summary = (
    df.groupby(selected_column)
    .agg(
        total_appointments=("no_show_flag", "count"),
        no_show_count=("no_show_flag", "sum"),
        no_show_rate=("no_show_flag", "mean"),
    )
    .reset_index()
)

summary["no_show_rate"] = (summary["no_show_rate"] * 100).round(2)
summary = summary.sort_values("no_show_rate", ascending=False)

st.dataframe(summary, use_container_width="stretch")

chart_data = summary.set_index(selected_column)["no_show_rate"]
st.bar_chart(chart_data)

st.divider()

st.subheader("Ask the AI-Style Insight Assistant")

question = st.text_input(
    "Ask a question about the dataset",
    placeholder="Example: Which specialty has the highest no-show rate?"
)


def answer_question(user_question: str) -> str:
    q = user_question.lower().strip()

    if not q:
        return "Ask a question to generate an insight."

    if "specialty" in q or "highest" in q:
        specialty_summary = (
            df.groupby("specialty")["no_show_flag"]
            .mean()
            .mul(100)
            .sort_values(ascending=False)
        )
        top_specialty = specialty_summary.index[0]
        top_rate = specialty_summary.iloc[0]
        return (
            f"The specialty with the highest no-show rate is **{top_specialty}** "
            f"with a no-show rate of **{top_rate:.2f}%**."
        )

    if "shift" in q or "morning" in q or "afternoon" in q:
        shift_summary = (
            df.groupby("appointment_shift")["no_show_flag"]
            .mean()
            .mul(100)
            .sort_values(ascending=False)
        )
        top_shift = shift_summary.index[0]
        top_rate = shift_summary.iloc[0]
        return (
            f"The appointment shift with the highest no-show rate is **{top_shift}** "
            f"at **{top_rate:.2f}%**."
        )

    if "age" in q:
        age_summary = (
            df.groupby("age_group")["no_show_flag"]
            .mean()
            .mul(100)
            .sort_values(ascending=False)
        )
        top_age_group = age_summary.index[0]
        top_rate = age_summary.iloc[0]
        return (
            f"The age group with the highest no-show rate is **{top_age_group}** "
            f"at **{top_rate:.2f}%**."
        )

    if "rain" in q or "weather" in q:
        rain_summary = (
            df.groupby("rain_intensity")["no_show_flag"]
            .mean()
            .mul(100)
            .sort_values(ascending=False)
        )
        top_rain = rain_summary.index[0]
        top_rate = rain_summary.iloc[0]
        return (
            f"Based on rain intensity, **{top_rain}** has the highest no-show rate "
            f"at **{top_rate:.2f}%**."
        )

    if "trend" in q or "pattern" in q:
        return (
        "No-show rates vary by specialty, appointment shift, and patient demographics. "
        "Certain categories, such as unassigned specialties or specific time slots, "
        "show higher no-show patterns, indicating scheduling improvements may be needed."
    )

    if "recommend" in q or "reduce" in q:
        return (
            "Three possible recommendations are: "
            "1) send reminders for higher-risk appointment groups, "
            "2) review scheduling patterns by specialty and shift, and "
            "3) offer flexible rescheduling options during weather conditions linked to higher no-show rates."
        )

    return (
        "I can answer questions about specialty, appointment shift, age group, weather, "
        "and recommendations to reduce no-shows. Try asking: "
        "'Which specialty has the highest no-show rate?'"
    )


if question:
    st.markdown(answer_question(question))
