import streamlit as st
import sys
from pathlib import Path

# -------------------------
# Project Path
# -------------------------
ROOT_DIR = Path(__file__).resolve().parent.parent

if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from services.recommendation_service import recommend_meals
from services.feedback_service import submit_feedback

# -------------------------
# Page Config
# -------------------------

st.set_page_config(
    page_title="Student Portal",
    page_icon="👨‍🎓",
    layout="wide"
)

st.title("👨‍🎓 Student Portal")

st.write("Choose your health goal to receive personalized meal recommendations.")

# -------------------------
# Session State
# -------------------------

if "recommendations" not in st.session_state:
    st.session_state.recommendations = []

# -------------------------
# Health Goal
# -------------------------

goal_mapping = {
    "Weight Loss": "1",
    "Muscle Gain": "2",
    "Balanced Diet": "3",
    "High Energy": "4"
}

selected_goal = st.radio(
    "Select Health Goal",
    list(goal_mapping.keys()),
    horizontal=True
)

# -------------------------
# Recommendation Button
# -------------------------

if st.button("🍽 Get Recommendations"):

    st.session_state.recommendations = recommend_meals(
        goal_mapping[selected_goal]
    )

# -------------------------
# Display Recommendations
# -------------------------

if st.session_state.recommendations:

    st.subheader("🍽 Top 3 Meal Recommendations")

    medals = ["🥇", "🥈", "🥉"]

    meal_names = []

    for i, meal in enumerate(st.session_state.recommendations):

        meal_names.append(meal["meal_name"])

        with st.container(border=True):

            c1, c2 = st.columns([4,1])

            with c1:

                st.markdown(
                    f"### {medals[i]} {meal['meal_name']}"
                )

                st.write(f"**Reason:** {meal['reason']}")

                recipe = meal["recipe"]

                st.caption(
                    f"Calories: {recipe.get('Calories (kcal)',0)} kcal | "
                    f"Protein: {recipe.get('Protein (g)',0)} g"
                )

            with c2:

                st.metric(
                    "Score",
                    meal["score"]
                )

    # -------------------------
    # Nutrition Section
    # -------------------------

    st.divider()

    selected_meal = st.selectbox(

        "🥗 View Nutrition Information",

        meal_names

    )

    selected_recipe = None

    for meal in st.session_state.recommendations:

        if meal["meal_name"] == selected_meal:

            selected_recipe = meal["recipe"]

            break

    if selected_recipe:

        st.subheader("Nutrition Information")

        c1, c2 = st.columns(2)

        with c1:

            st.metric(
                "Calories",
                f"{selected_recipe.get('Calories (kcal)',0)} kcal"
            )

            st.metric(
                "Protein",
                f"{selected_recipe.get('Protein (g)',0)} g"
            )

            st.metric(
                "Fat",
                f"{selected_recipe.get('Fats (g)',0)} g"
            )

        with c2:

            st.metric(
                "Carbohydrates",
                f"{selected_recipe.get('Carbohydrates (g)',0)} g"
            )

            st.metric(
                "Fibre",
                f"{selected_recipe.get('Fibre (g)',0)} g"
            )

            st.metric(
                "Sodium",
                f"{selected_recipe.get('Sodium (mg)',0)} mg"
            )

        st.divider()

        # -------------------------
        # Feedback
        # -------------------------

        st.subheader("⭐ Feedback")

        rating = st.slider(

            "Rate this meal",

            1,

            5,

            5

        )

        review = st.text_area(

            "Write your review"

        )

        if st.button("Submit Feedback"):

            submit_feedback(

                selected_recipe["final_food_name"],

                selected_goal,

                rating,

                review

            )

            st.success("✅ Feedback Submitted Successfully!")

else:
    
    st.info("Click **Get Recommendations** to see meal recommendations.")