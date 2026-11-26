from datetime import datetime, date
from collections import Counter
import re

from database.connection import db

feedback = db["Feedback"]
recipes = db["Recipes"]
nutrition = db["Nutrition"]


def _clean(value):
    return re.sub(r"[^a-z0-9]", "", str(value).lower())


def _number(value):
    if isinstance(value, bool) or value is None:
        return None
    if isinstance(value, (int, float)):
        return float(value)
    match = re.search(r"-?\d+(?:\.\d+)?", str(value).replace(",", ""))
    return float(match.group()) if match else None


def _chart(title, labels, values, y_label="Count"):
    if not labels or not values:
        print(f"\n[No data available for {title}]")
        return
    try:
        import plotext as plt
    except ImportError:
        print("\nInstall terminal charts with: python -m pip install plotext")
        return
    try:
        plt.clear_figure()
        plt.bar([str(x) for x in labels], [0 if v is None else v for v in values])
        plt.title(title)
        plt.xlabel("Category")
        plt.ylabel(y_label)
        plt.show()
    except Exception as exc:
        print(f"Could not display {title}: {exc}")


def submit_feedback(meal_name, health_goal):
    """Collect a 1-5 rating and optional review and save it in MongoDB."""
    print("\n========== SUBMIT FEEDBACK ==========")
    print(f"Meal: {meal_name}")
    print(f"Health goal: {health_goal}")

    while True:
        try:
            rating = int(input("Rate this meal (1-5): ").strip())
            if 1 <= rating <= 5:
                break
            print("Enter a rating from 1 to 5.")
        except ValueError:
            print("Enter a valid whole number.")

    review = input("Write your review (optional): ").strip()
    feedback.insert_one({
        "meal_name": meal_name,
        "health_goal": health_goal,
        "rating": rating,
        "review": review,
        "timestamp": datetime.now()
    })
    print("\nFeedback submitted successfully!")


def _get_meal_name(doc):
    for key in ("final_food_name", "meal_name", "food_name",
                "recipe_name", "recipe", "food", "name", "title"):
        for actual_key, value in doc.items():
            if _clean(actual_key) == _clean(key) and isinstance(value, str):
                return value.strip()
    return None


def _get_metric(doc, aliases):
    for key, value in doc.items():
        normal_key = _clean(key)
        for alias in aliases:
            if normal_key.startswith(_clean(alias)):
                number = _number(value)
                if number is not None:
                    return number
    return None


def _nutrition_charts():
    """Read-only comparison of the three test meals from existing collections."""
    meals = ["Roast Chicken", "Chicken Curry", "Handi Chicken"]
    docs = list(recipes.find({})) + list(nutrition.find({}))
    metrics = {
        "Calories (kcal)": ("calories", "calorie", "energy"),
        "Protein (g)": ("protein",),
        "Carbohydrates (g)": ("carbohydrates", "carbohydrate", "carbs", "carb"),
        "Fat (g)": ("fats", "fat", "totalfat")
    }

    found_any = False
    for metric_name, aliases in metrics.items():
        labels, values = [], []
        for meal in meals:
            matching = []
            for doc in docs:
                name = _get_meal_name(doc)
                if name and _clean(name) == _clean(meal):
                    matching.append(doc)

            value = None
            for doc in matching:
                value = _get_metric(doc, aliases)
                if value is not None:
                    break

            if value is not None:
                labels.append(meal)
                values.append(value)

        if values:
            found_any = True
            _chart(f"Nutrition Comparison - {metric_name}", labels, values, metric_name)

    if not found_any:
        print(
            "\nNutrition comparison skipped: matching meal names or nutrition "
            "fields were not found in Recipes/Nutrition. The database was not changed."
        )


def view_feedback_analytics():
    """Print feedback summary and render terminal graphs; imported by main.py."""
    print("\n========== FEEDBACK ANALYTICS ==========")
    total = feedback.count_documents({})
    print(f"Total Reviews: {total}")

    if total == 0:
        print("No feedback available.")
        return

    summary = list(feedback.aggregate([{
        "$group": {
            "_id": None,
            "average": {"$avg": "$rating"},
            "highest": {"$max": "$rating"},
            "lowest": {"$min": "$rating"}
        }
    }]))

    if summary:
        print(f"Average Rating: {summary[0].get('average', 0):.2f}/5")
        print(f"Highest Rating: {summary[0].get('highest', 0)}/5")
        print(f"Lowest Rating: {summary[0].get('lowest', 0)}/5")

    avg_by_meal = list(feedback.aggregate([
        {"$group": {"_id": "$meal_name",
                    "average": {"$avg": "$rating"},
                    "reviews": {"$sum": 1}}},
        {"$sort": {"average": -1}}
    ]))

    goals = list(feedback.aggregate([
        {"$group": {"_id": "$health_goal", "count": {"$sum": 1}}},
        {"$sort": {"count": -1}}
    ]))

    ratings = list(feedback.aggregate([
        {"$group": {"_id": "$rating", "count": {"$sum": 1}}},
        {"$sort": {"_id": 1}}
    ]))
    rating_counts = {i: 0 for i in range(1, 6)}
    for item in ratings:
        try:
            rating = int(item["_id"])
            if rating in rating_counts:
                rating_counts[rating] = item["count"]
        except (TypeError, ValueError):
            pass

    meal_counts = list(feedback.aggregate([
        {"$group": {"_id": "$meal_name", "count": {"$sum": 1}}},
        {"$sort": {"count": -1}}
    ]))

    print("\n========== TOP RATED MEALS ==========")
    for item in avg_by_meal:
        print(f"{item.get('_id', 'Unknown')}: {item.get('average', 0):.2f}/5 "
              f"({item.get('reviews', 0)} reviews)")

    print("\n========== HEALTH GOAL DISTRIBUTION ==========")
    for item in goals:
        print(f"{item.get('_id', 'Unknown')}: {item.get('count', 0)}")

    print("\n========== RECENT FEEDBACK ==========")
    recent = list(feedback.find(
        {}, {"_id": 0, "meal_name": 1, "health_goal": 1, "rating": 1,
             "review": 1, "timestamp": 1}
    ).sort("timestamp", -1).limit(10))

    for item in recent:
        print(
            f"Meal: {item.get('meal_name', 'N/A')} | "
            f"Goal: {item.get('health_goal', 'N/A')} | "
            f"Rating: {item.get('rating', 'N/A')}/5 | "
            f"Review: {item.get('review') or 'No review'} | "
            f"Time: {item.get('timestamp', 'N/A')}"
        )

    print("\n========== TERMINAL GRAPHS ==========")
    _chart("1. Average Rating by Meal",
           [str(x.get("_id", "Unknown")) for x in avg_by_meal],
           [x.get("average", 0) for x in avg_by_meal], "Average rating")

    _chart("2. Health Goal Distribution",
           [str(x.get("_id", "Unknown")) for x in goals],
           [x.get("count", 0) for x in goals], "Feedback count")

    _chart("3. Rating Distribution (1-5)",
           [str(i) for i in rating_counts],
           [rating_counts[i] for i in rating_counts], "Number of ratings")

    _chart("4. Feedback Count by Meal",
           [str(x.get("_id", "Unknown")) for x in meal_counts],
           [x.get("count", 0) for x in meal_counts], "Number of reviews")

    # Feedback over time, grouped by the date stored in each timestamp.
    date_counts = Counter()
    for item in feedback.find({}, {"timestamp": 1, "_id": 0}):
        stamp = item.get("timestamp")
        if isinstance(stamp, (datetime, date)):
            label = stamp.strftime("%Y-%m-%d")
            date_counts[label] += 1
        elif isinstance(stamp, str) and stamp:
            date_counts[stamp[:10]] += 1

    if date_counts:
        ordered = sorted(date_counts.items())
        _chart("5. Feedback Submissions Over Time",
               [x[0] for x in ordered], [x[1] for x in ordered],
               "Feedback count")
    else:
        print("[No valid timestamps available for feedback-over-time chart]")

    print("\n========== NUTRITION COMPARISON ==========")
    _nutrition_charts()
    print("\nAnalytics completed.\n")
