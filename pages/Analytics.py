import streamlit as st
import pandas as pd
import plotly.express as px
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from database.connection import db

feedback = db["Feedback"]

st.set_page_config(page_title="Analytics", page_icon="📊")

st.title("📊 Feedback Analytics")

data = list(feedback.find({}, {"_id": 0}))

if len(data) == 0:

    st.warning("No Feedback Available")

    st.stop()

df = pd.DataFrame(data)

# ---------------- Metrics ----------------

col1, col2, col3 = st.columns(3)

col1.metric("Total Reviews", len(df))

col2.metric(
    "Average Rating",
    round(df["rating"].mean(), 2)
)

col3.metric(
    "Highest Rating",
    df["rating"].max()
)

st.divider()

# ---------------- Ratings ----------------

meal_rating = (

    df.groupby("meal_name")["rating"]

    .mean()

    .reset_index()

)

fig = px.bar(

    meal_rating,

    x="meal_name",

    y="rating",

    title="Average Rating by Meal"

)

st.plotly_chart(fig, use_container_width=True)

# ---------------- Goal Distribution ----------------

goal = (

    df["health_goal"]

    .value_counts()

    .reset_index()

)

goal.columns = ["Health Goal", "Count"]

fig2 = px.pie(

    goal,

    names="Health Goal",

    values="Count",

    title="Health Goal Distribution"

)

st.plotly_chart(fig2, use_container_width=True)

# ---------------- Recent Feedback ----------------

st.subheader("Recent Feedback")

st.dataframe(df.sort_values("timestamp", ascending=False))