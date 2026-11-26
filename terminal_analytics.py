"""Display MongoDB feedback analytics charts directly in a terminal.

Run from the project root:
    python terminal_analytics.py

Requires:
    python -m pip install plotext pymongo

This uses the existing database.connection module and the Feedback collection.
It does not change the database or the Streamlit analytics page.
"""
from collections import Counter, defaultdict
from statistics import mean

import plotext as plt
from database.connection import db

feedback_collection = db["Feedback"]


def load_feedback():
    """Return feedback records with a usable numeric rating."""
    records = list(
        feedback_collection.find(
            {},
            {
                "_id": 0,
                "meal_name": 1,
                "health_goal": 1,
                "rating": 1,
                "review": 1,
                "timestamp": 1,
            },
        )
    )
    return [
        record
        for record in records
        if isinstance(record.get("rating"), (int, float))
    ]


def print_summary(records):
    print("\n========== FEEDBACK ANALYTICS (TERMINAL) ==========")
    print(f"Total Reviews : {len(records)}")

    ratings = [float(record["rating"]) for record in records]
    if ratings:
        print(f"Average Rating: {mean(ratings):.2f} / 5")
        print(f"Highest Rating: {max(ratings):.0f} / 5")
    else:
        print("No numeric ratings are available yet.")

    print("\nRecent Feedback")
    print("-" * 74)
    print(f"{'Meal':24} {'Health Goal':18} {'Rating':>6}  Review")
    print("-" * 74)
    # Convert timestamp values to strings for safe sorting across record formats.
    recent = sorted(
        records,
        key=lambda item: str(item.get("timestamp", "")),
        reverse=True,
    )[:5]
    if not recent:
        print("No feedback records found.")
    for record in recent:
        meal = str(record.get("meal_name", "Unknown"))[:24]
        goal = str(record.get("health_goal", "Unknown"))[:18]
        rating = str(record.get("rating", "-"))
        review = str(record.get("review", ""))[:28]
        print(f"{meal:24} {goal:18} {rating:>6}  {review}")
    print("-" * 74)


def show_average_rating_by_meal(records):
    ratings_by_meal = defaultdict(list)
    for record in records:
        meal = str(record.get("meal_name", "")).strip()
        if meal:
            ratings_by_meal[meal].append(float(record["rating"]))

    if not ratings_by_meal:
        print("\nAverage Rating by Meal: no meal ratings to plot yet.")
        return

    meals = sorted(ratings_by_meal)
    averages = [round(mean(ratings_by_meal[meal]), 2) for meal in meals]

    fig = plt.figure
    fig.clear()
    fig.draw(fig.bar(meals, averages, orientation="horizontal"))
    fig.title("Average Rating by Meal (scale: 0-5)")
    fig.ruler("x").lim(0, 5)
    fig.show()


def show_health_goal_distribution(records):
    goals = Counter(
        str(record.get("health_goal", "Unknown")).strip() or "Unknown"
        for record in records
    )

    if not goals:
        print("\nHealth Goal Distribution: no feedback records to plot yet.")
        return

    labels = sorted(goals)
    counts = [goals[label] for label in labels]

    fig = plt.figure
    fig.clear()
    fig.draw(fig.bar(labels, counts))
    fig.title("Health Goal Distribution (number of feedback records)")
    fig.show()


def main():
    try:
        records = load_feedback()
        print_summary(records)
        show_average_rating_by_meal(records)
        show_health_goal_distribution(records)
    except Exception as exc:
        print("Could not display terminal analytics.")
        print(f"Error: {exc}")
        print("Check that MongoDB is running and database.connection imports correctly.")
        raise


if __name__ == "__main__":
    main()
