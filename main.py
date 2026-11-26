from services.admin_service import (
    browse_recipes,
    view_today_menu,
    remove_meal
)
from services.feedback_service import (
    submit_feedback,
    view_feedback_analytics
)

from services.recommendation_service import recommend_meals
from database.connection import db


while True:

    print("\n" + "=" * 55)
    print("     SMART UNIVERSITY CANTEEN SYSTEM")
    print("=" * 55)

    print("1. Admin")
    print("2. Student")
    print("3. Exit")

    choice = input("\nEnter Choice : ")

    # ================= ADMIN =================

    if choice == "1":

        while True:

            print("\n========== ADMIN PANEL ==========")

            print("1. Browse Recipes & Add Meal")
            print("2. View Today's Menu")
            print("3. Remove Meal")
            print("4. Clear Today's Menu")
            print("5. View Feedback Analytics")
            print("6. Back")

            admin_choice = input("\nEnter Choice : ")

            if admin_choice == "1":

                browse_recipes()

            elif admin_choice == "2":

                view_today_menu()

            elif admin_choice == "3":

                remove_meal()

            elif admin_choice == "4":

                confirm = input(
                    "\nAre you sure you want to clear Today's Menu? (Y/N): "
                ).upper()

                if confirm == "Y":

                    db["Today_Menu"].delete_many({})

                    print("\nToday's Menu Cleared Successfully!")

            elif admin_choice == "5":

                view_feedback_analytics()

            elif admin_choice == "6":

                break

            else:

                print("\nInvalid Choice")

    # ================= STUDENT =================

    elif choice == "2":

        while True:

            print("\n========== STUDENT PORTAL ==========")

            print("Choose Your Health Goal\n")

            print("1. Weight Loss")
            print("2. Muscle Gain")
            print("3. Balanced Diet")
            print("4. High Energy")
            print("5. Back")

            goal = input("\nEnter Choice : ")

            if goal == "5":

                break

            if goal not in ["1", "2", "3", "4"]:

                print("\nInvalid Choice")

                continue

            recommendations = recommend_meals(goal)

            if len(recommendations) == 0:

                print("\nNo meals available in Today's Menu.")

                continue

            print("\n========== TOP 3 RECOMMENDATIONS ==========\n")

            medals = ["🥇", "🥈", "🥉"]

            for i, meal in enumerate(recommendations):

                print(f"{medals[i]} {i+1}. {meal['meal_name']}")
                print(f"   Recommendation Score : {meal['score']}")
                print(f"   Reason : {meal['reason']}\n")

            try:

                meal_choice = int(
                    input("Select Meal Number (0 to Go Back): ")
                )

            except ValueError:

                print("Invalid Input")

                continue

            if meal_choice == 0:

                continue

            if meal_choice < 1 or meal_choice > len(recommendations):

                print("Invalid Choice")

                continue

            recipe = recommendations[meal_choice - 1]["recipe"]

            print("\n========== NUTRITION INFORMATION ==========\n")

            print(f"Meal Name      : {recipe.get('final_food_name')}")
            print(f"Cuisine        : {recipe.get('Cuisine')}")
            print(f"Calories       : {recipe.get('Calories (kcal)', 0)} kcal")
            print(f"Protein        : {recipe.get('Protein (g)', 0)} g")
            print(f"Carbohydrates  : {recipe.get('Carbohydrates (g)', 0)} g")
            print(f"Fat            : {recipe.get('Fats (g)', 0)} g")
            print(f"Fibre          : {recipe.get('Fibre (g)', 0)} g")
            print(f"Sodium         : {recipe.get('Sodium (mg)', 0)} mg")

            goal_names = {

    "1": "Weight Loss",
    "2": "Muscle Gain",
    "3": "Balanced Diet",
    "4": "High Energy"

}

            submit_feedback(

    recipe["final_food_name"],

    goal_names[goal]

)

    # ================= EXIT =================

    elif choice == "3":

        print("\nThank You for using Smart University Canteen System!")

        break

    else:

        print("\nInvalid Choice")