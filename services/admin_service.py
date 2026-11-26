from database.connection import recipes, db

today_menu = db["Today_Menu"]


from database.connection import recipes, db

today_menu = db["Today_Menu"]


def browse_recipes():

    # Get all unique cuisines
    cuisines = sorted(recipes.distinct("Cuisine"))

    print("\n========== AVAILABLE CUISINES ==========\n")

    print("0. All Cuisines")

    for i, cuisine in enumerate(cuisines, start=1):
        print(f"{i}. {cuisine}")

    try:
        cuisine_choice = int(input("\nChoose Cuisine: "))

    except ValueError:
        print("Invalid choice.")
        return

    query = {}

    if cuisine_choice != 0:

        if cuisine_choice < 1 or cuisine_choice > len(cuisines):
            print("Invalid choice.")
            return

        query["Cuisine"] = cuisines[cuisine_choice - 1]

    meals = list(
        recipes.find(
            query,
            {
                "_id": 0,
                "final_food_name": 1,
                "Cuisine": 1
            }
        ).limit(20)
    )

    if not meals:
        print("No meals found.")
        return

    print("\n========== AVAILABLE RECIPES ==========\n")

    for i, meal in enumerate(meals, start=1):
        print(f"{i}. {meal['final_food_name']}")

    try:
        meal_choice = int(input("\nChoose Meal Number: "))

        if meal_choice < 1 or meal_choice > len(meals):
            print("Invalid choice.")
            return

    except ValueError:
        print("Invalid input.")
        return

    selected = meals[meal_choice - 1]

    meal_type = input(
        "Meal Type (Breakfast/Lunch/Dinner): "
    ).capitalize()

    if today_menu.find_one({"meal_name": selected["final_food_name"]}):

        print("\nMeal already exists.")

        return

    today_menu.insert_one({

        "meal_name": selected["final_food_name"],

        "meal_type": meal_type,

        "available": True

    })

    print("\nMeal Added Successfully!")

def view_today_menu():

    meals = list(today_menu.find({}, {"_id": 0}))

    if not meals:
        print("\nToday's Menu is Empty.")
        return

    print("\n========== TODAY'S MENU ==========\n")

    for i, meal in enumerate(meals, start=1):
        print(
            f"{i}. {meal.get('meal_name', 'Unknown')} "
            f"({meal.get('meal_type', 'Not Assigned')})"
        )


def remove_meal():

    meals = list(today_menu.find({}, {"_id": 0}))

    if len(meals) == 0:
        print("\nToday's Menu is Empty.")
        return

    print("\n========== TODAY'S MENU ==========\n")

    for i, meal in enumerate(meals, start=1):
        print(f"{i}. {meal['meal_name']}")

    try:
        choice = int(input("\nEnter Meal Number to Remove: "))

        if choice < 1 or choice > len(meals):
            print("❌ Invalid choice.")
            return

    except ValueError:
        print("❌ Please enter a valid number.")
        return

    selected = meals[choice - 1]

    today_menu.delete_one({
        "meal_name": selected["meal_name"]
    })

    print("\n✅ Meal Removed Successfully!")