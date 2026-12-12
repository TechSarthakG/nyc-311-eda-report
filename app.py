import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

DATA_URL = "https://data.cityofnewyork.us/resource/erm2-nwe9.csv?$limit=10000"

st.set_page_config(page_title="NYC 311 EDA Dashboard", layout="wide")
st.title("NYC 311 Service Requests")
st.caption("Exploring a 10,000-record sample from NYC Open Data.")

@st.cache_data(ttl=3600)
def load_data():
    data = pd.read_csv(DATA_URL, low_memory=False)

    for column in ["created_date", "closed_date"]:
        data[column] = pd.to_datetime(data[column], errors="coerce")

    data["resolution_hours"] = (
        data["closed_date"] - data["created_date"]
    ).dt.total_seconds() / 3600

    data["resolution_hours"] = data["resolution_hours"].where(
        data["resolution_hours"] >= 0
    )
    return data

try:
    df = load_data()
except Exception as error:
    st.error(f"Could not load the NYC data: {error}")
    st.stop()

boroughs = ["All boroughs"] + sorted(df["borough"].dropna().unique())
selected_borough = st.sidebar.selectbox("Choose a borough", boroughs)

if selected_borough != "All boroughs":
    df = df[df["borough"] == selected_borough]

median_hours = df["resolution_hours"].median()
left, right = st.columns(2)
left.metric("Requests shown", f"{len(df):,}")
right.metric(
    "Median closing time",
    f"{median_hours:.1f} hours" if pd.notna(median_hours) else "Not available"
)

left, right = st.columns(2)

with left:
    top_types = df["complaint_type"].fillna("Unknown").value_counts().head(10)
    figure, axis = plt.subplots(figsize=(8, 5))
    sns.barplot(x=top_types.values, y=top_types.index, ax=axis)
    axis.set_title("Top Request Types")
    axis.set_xlabel("Number of requests")
    axis.set_ylabel("")
    st.pyplot(figure)
    plt.close(figure)

with right:
    weekdays = ["Monday", "Tuesday", "Wednesday", "Thursday",
                "Friday", "Saturday", "Sunday"]
    weekday_counts = (
        df["created_date"].dropna().dt.day_name()
        .value_counts().reindex(weekdays, fill_value=0)
    )
    figure, axis = plt.subplots(figsize=(8, 5))
    sns.barplot(x=weekday_counts.index, y=weekday_counts.values, ax=axis)
    axis.set_title("Requests by Weekday")
    axis.set_xlabel("Weekday")
    axis.set_ylabel("Number of requests")
    axis.tick_params(axis="x", rotation=30)
    st.pyplot(figure)
    plt.close(figure)

st.caption("The sample may change as NYC Open Data is updated.")