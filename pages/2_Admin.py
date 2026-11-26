import streamlit as st
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from database.connection import recipes, db

today_menu = db["Today_Menu"]

st.set_page_config(page_title="Admin", page_icon="👨‍💼")

st.title("👨‍💼 Admin Dashboard")

menu = st.sidebar.selectbox(
    "Choose Operation",
    (
        "Add Today's Meal",
        "View Today's Menu",
        "Remove Meal",
        "Clear Menu"
    )
)

# ---------------- Add Meal ----------------

if menu == "Add Today's Meal":

    cuisines = sorted(recipes.distinct("Cuisine"))

    cuisine = st.selectbox(
        "Select Cuisine",
        cuisines
    )

    recipe_list = list(
        recipes.find(
            {"Cuisine": cuisine},
            {
                "_id": 0,
                "final_food_name": 1
            }
        )
    )

    meal_names = [x["final_food_name"] for x in recipe_list]

    selected_meal = st.selectbox(
        "Select Meal",
        meal_names
    )

    meal_type = st.selectbox(
        "Meal Type",
        ["Breakfast", "Lunch", "Dinner"]
    )

    if st.button("Add Meal"):

        if today_menu.find_one({"meal_name": selected_meal}):

            st.warning("Meal already exists!")

        else:

            today_menu.insert_one({

                "meal_name": selected_meal,
                "meal_type": meal_type,
                "available": True

            })

            st.success("Meal Added Successfully!")

# ---------------- View Menu ----------------

elif menu == "View Today's Menu":

    st.subheader("Today's Menu")

    meals = list(today_menu.find({}, {"_id": 0}))

    if len(meals) == 0:

        st.warning("No meals added.")

    else:

        st.table(meals)

# ---------------- Remove Meal ----------------

elif menu == "Remove Meal":

    meals = list(today_menu.find())

    if len(meals) == 0:

        st.warning("Menu Empty")

    else:

        names = [m["meal_name"] for m in meals]

        selected = st.selectbox(
            "Select Meal",
            names
        )

        if st.button("Remove"):

            today_menu.delete_one({

                "meal_name": selected

            })

            st.success("Meal Removed")

# ---------------- Clear ----------------

elif menu == "Clear Menu":

    st.warning("Delete all meals?")

    if st.button("Clear Today's Menu"):

        today_menu.delete_many({})

        st.success("Today's Menu Cleared!")