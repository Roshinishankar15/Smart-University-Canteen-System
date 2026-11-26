from database.connection import recipes, db

today_menu = db["Today_Menu"]


def calculate_score(recipe, goal):
    calories = recipe.get("Calories (kcal)", 0) or 0
    protein = recipe.get("Protein (g)", 0) or 0
    carbs = recipe.get("Carbohydrates (g)", 0) or 0
    fat = recipe.get("Fats (g)", 0) or 0
    fibre = recipe.get("Fibre (g)", 0) or 0

    if goal == "1":      # Weight Loss
        score = (
            protein * 3
            + fibre * 2
            - calories * 0.02
            - fat
        )

    elif goal == "2":    # Muscle Gain
        score = (
            protein * 4
            + carbs
            - fat * 0.5
        )

    elif goal == "3":    # Balanced Diet
        score = (
            protein * 2
            + fibre * 2
            - abs(calories - 350) * 0.01
        )

    else:                # High Energy
        score = (
            carbs * 3
            + calories * 0.02
            + protein
        )

    return score


def get_reason(goal):

    reasons = {
        "1": "Low calories and high protein",
        "2": "High protein for muscle growth",
        "3": "Balanced nutritional profile",
        "4": "High carbohydrates for energy"
    }

    return reasons.get(goal, "")


def recommend_meals(goal):

    recommendations = []

    today_meals = list(today_menu.find())

    for meal in today_meals:

        recipe = recipes.find_one(
            {"final_food_name": meal["meal_name"]}
        )

        if recipe is None:
            continue

        score = calculate_score(recipe, goal)

        recommendations.append({

            "meal_name": meal["meal_name"],
            "meal_type": meal["meal_type"],
            "score": round(score, 2),
            "reason": get_reason(goal),
            "recipe": recipe

        })

    recommendations.sort(
        key=lambda x: x["score"],
        reverse=True
    )

    return recommendations[:3]