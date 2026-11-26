"""Print feedback and nutrition charts directly in the terminal.

Run from the project root (the folder containing database/):
    python -m pip install plotext pymongo
    python terminal_analytics_all_graphs.py

Reads from the existing MongoDB database only. It does not modify collections
or change the Streamlit application.
"""
from collections import Counter, defaultdict
from datetime import date, datetime
from difflib import SequenceMatcher
import math
import re

import plotext as plt
from database.connection import db

FEEDBACK = db["Feedback"]
RECIPES = db["Recipes"]
NUTRITION = db["Nutrition"]

# These are the three meals shown in the current Weight Loss test screenshot.
# Update these names if you demonstrate a different recommendation result.
TOP_MEALS = ["Roast chicken", "Chicken curry", "Handi chicken"]

NAME_KEYS = [
    "meal_name", "final_food_name", "food_name", "Food Name", "food",
    "Food", "name", "Name", "recipe_name", "Recipe Name", "title"
]
NUTRIENT_KEYS = {
    "Calories (kcal)": ["Calories (kcal)", "calories", "calories_kcal", "calorie", "energy_kcal"],
    "Protein (g)": ["Protein (g)", "protein", "protein_g"],
    "Carbohydrates (g)": ["Carbohydrates (g)", "carbohydrates", "carbs", "carbohydrates_g", "carbs_g"],
    "Fat (g)": ["Fats (g)", "Fat (g)", "fats", "fat", "fats_g", "fat_g"],
    "Fibre (g)": ["Fibre (g)", "Fiber (g)", "fibre", "fiber", "fibre_g", "fiber_g"],
    "Sodium (mg)": ["Sodium (mg)", "sodium", "sodium_mg"],
}


def clean_text(value, max_len=30):
    text = str(value if value is not None else "")
    return text.replace("\n", " ").strip()[:max_len]


def normalize_key(value):
    return re.sub(r"[^a-z0-9]", "", str(value).lower())


def numeric_value(value):
    """Convert numeric values or strings such as '199.9 kcal' into floats."""
    if isinstance(value, bool) or value is None:
        return None
    if isinstance(value, (int, float)):
        number = float(value)
        return number if math.isfinite(number) else None
    match = re.search(r"-?\d+(?:\.\d+)?", str(value).replace(",", ""))
    if not match:
        return None
    try:
        number = float(match.group())
        return number if math.isfinite(number) else None
    except ValueError:
        return None


def field_value(record, aliases):
    """Find a field case-insensitively, tolerating spaces and unit suffixes."""
    key_map = {normalize_key(key): value for key, value in record.items()}
    for alias in aliases:
        key = normalize_key(alias)
        if key in key_map and key_map[key] is not None:
            return key_map[key]
    # Some imported files use slightly different header wording.
    for alias in aliases:
        key = normalize_key(alias)
        if len(key) >= 5:
            for actual, value in key_map.items():
                if value is not None and (key in actual or actual in key):
                    return value
    return None


def meal_name(record):
    value = field_value(record, NAME_KEYS)
    return str(value).strip() if value is not None else ""


def load_feedback():
    return list(FEEDBACK.find({}, {"_id": 0}))


def print_summary(records):
    rated = []
    for row in records:
        rating = numeric_value(row.get("rating"))
        if rating is not None:
            rated.append((row, rating))

    print("\n" + "=" * 72)
    print("SMART CANTEEN — TERMINAL ANALYTICS")
    print("=" * 72)
    print(f"Total feedback records : {len(records)}")
    if rated:
        scores = [rating for _, rating in rated]
        print(f"Average rating         : {sum(scores) / len(scores):.2f} / 5")
        print(f"Highest rating         : {max(scores):.0f} / 5")
    else:
        print("Average / highest rating: not available yet")

    print("\nRECENT FEEDBACK")
    print("-" * 90)
    print(f"{'Meal':24} {'Health goal':20} {'Rating':>6}  {'Review':28}")
    print("-" * 90)
    recent = sorted(records, key=lambda row: str(row.get("timestamp", "")), reverse=True)[:8]
    if not recent:
        print("No feedback records found.")
    for row in recent:
        print(f"{clean_text(row.get('meal_name', 'Unknown'), 24):24} "
              f"{clean_text(row.get('health_goal', 'Unknown'), 20):20} "
              f"{str(row.get('rating', '-')):>6}  "
              f"{clean_text(row.get('review', ''), 28):28}")
    print("-" * 90)


def draw_bar(title, labels, values, max_x=None, value_label="Count"):
    """Render one horizontal bar chart in the terminal."""
    if not labels or not values:
        print(f"\n{title}: no data to plot yet.")
        return
    fig = plt.figure
    fig.clear()
    fig.plot_size(100, max(10, min(28, len(labels) * 2 + 5)))
    fig.draw(fig.bar(labels, values, orientation="horizontal", labeled=True))
    fig.title(title)
    upper = max_x if max_x is not None else max(max(values), 1) * 1.15
    fig.ruler("x").lim(0, upper if upper > 0 else 1)
    fig.show()


def graph_average_rating_by_meal(records):
    grouped = defaultdict(list)
    for row in records:
        meal = clean_text(row.get("meal_name", ""), 35)
        rating = numeric_value(row.get("rating"))
        if meal and rating is not None:
            grouped[meal].append(rating)
    meals = sorted(grouped)
    averages = [round(sum(grouped[m]) / len(grouped[m]), 2) for m in meals]
    draw_bar("1. AVERAGE RATING BY MEAL (OUT OF 5)", meals, averages, max_x=5)


def graph_health_goal_distribution(records):
    counts = Counter(
        clean_text(row.get("health_goal") or "Unknown", 35)
        for row in records
    )
    labels = sorted(counts)
    draw_bar("2. HEALTH GOAL DISTRIBUTION (FEEDBACK RECORDS)", labels,
             [counts[label] for label in labels])


def graph_rating_distribution(records):
    counts = Counter()
    for row in records:
        rating = numeric_value(row.get("rating"))
        if rating is not None and 1 <= rating <= 5:
            rounded = int(rating)
            if rounded == rating:
                counts[rounded] += 1
    labels = [f"{star} star" for star in range(1, 6)]
    values = [counts[star] for star in range(1, 6)]
    draw_bar("3. RATING DISTRIBUTION (NUMBER OF REVIEWS)", labels, values)


def graph_feedback_count_by_meal(records):
    counts = Counter(
        clean_text(row.get("meal_name") or "Unknown", 35)
        for row in records
    )
    top = sorted(counts.items(), key=lambda item: (-item[1], item[0]))[:10]
    draw_bar("4. FEEDBACK COUNT BY MEAL (TOP 10)",
             [item[0] for item in top], [item[1] for item in top])


def get_best_record(target_name, documents):
    target = normalize_key(target_name)
    best_record, best_score = None, 0.0
    for record in documents:
        candidate = normalize_key(meal_name(record))
        if not candidate:
            continue
        if candidate == target:
            return record, 1.0
        if target in candidate or candidate in target:
            score = 0.88
        else:
            score = SequenceMatcher(None, target, candidate).ratio()
        if score > best_score:
            best_record, best_score = record, score
    return (best_record, best_score) if best_score >= 0.68 else (None, best_score)


def find_nutrition_for_meal(target_name, recipe_docs, nutrition_docs):
    """Merge matching nutrition fields from both existing collections."""
    merged = {}
    found_name = ""
    # Prefer Nutrition records first, then fill missing fields from Recipes.
    for docs in (nutrition_docs, recipe_docs):
        record, score = get_best_record(target_name, docs)
        if record:
            found_name = meal_name(record) or found_name
            for key, value in record.items():
                if value is not None and key not in merged:
                    merged[key] = value
    values = {
        label: numeric_value(field_value(merged, aliases))
        for label, aliases in NUTRIENT_KEYS.items()
    }
    return found_name, values


def graph_nutrition_comparison():
    recipe_docs = list(RECIPES.find({}, {"_id": 0}))
    nutrition_docs = list(NUTRITION.find({}, {"_id": 0}))
    meal_data = {}
    print("\nNUTRITION LOOKUP — using existing Recipes and Nutrition collections")
    for target in TOP_MEALS:
        matched_name, nutrients = find_nutrition_for_meal(target, recipe_docs, nutrition_docs)
        if not any(value is not None for value in nutrients.values()):
            print(f"  Could not find nutrient values for '{target}'. Check the meal-name and nutrient field names in MongoDB.")
        else:
            print(f"  {target}: matched database record '{matched_name or target}'")
            meal_data[target] = nutrients

    # Use separate plots for each nutrient so calories do not dwarf gram-based values.
    metrics = ["Calories (kcal)", "Protein (g)", "Carbohydrates (g)", "Fat (g)"]
    for metric in metrics:
        labels, values = [], []
        for target in TOP_MEALS:
            if target in meal_data:
                value = meal_data[target].get(metric)
                if value is not None:
                    labels.append(target)
                    values.append(round(value, 2))
        if values:
            draw_bar(f"5. NUTRITION COMPARISON — {metric.upper()}", labels, values)
        else:
            print(f"\nNutrition comparison — {metric}: no matching numeric values found in the database.")


def parse_date(value):
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    if isinstance(value, str):
        text = value.strip()
        try:
            return datetime.fromisoformat(text.replace("Z", "+00:00")).date()
        except ValueError:
            for fmt in ("%Y-%m-%d", "%d-%m-%Y", "%Y/%m/%d"):
                try:
                    return datetime.strptime(text[:10], fmt).date()
                except ValueError:
                    pass
    return None


def graph_feedback_over_time(records):
    counts = Counter()
    for row in records:
        day = parse_date(row.get("timestamp"))
        if day:
            counts[day] += 1
    if not counts:
        print("\n6. FEEDBACK OVER TIME: no parseable timestamps found.")
        return
    days = sorted(counts)
    labels = [day.strftime("%d %b") for day in days]
    draw_bar("6. FEEDBACK OVER TIME (RECORDS PER DAY)", labels, [counts[d] for d in days])


def main():
    try:
        records = load_feedback()
        print_summary(records)
        print("\n\n========== FEEDBACK CHARTS ==========")
        graph_average_rating_by_meal(records)
        graph_health_goal_distribution(records)
        graph_rating_distribution(records)
        graph_feedback_count_by_meal(records)
        print("\n\n========== NUTRITION COMPARISON ==========")
        graph_nutrition_comparison()
        print("\n\n========== TIME-BASED FEEDBACK ==========")
        graph_feedback_over_time(records)
        print("\nAll terminal analytics completed. No database records were changed.")
    except Exception as exc:
        print("\nCould not display terminal analytics.")
        print(f"Error: {exc}")
        print("Check that MongoDB is running, the required packages are installed, and you ran this script from the project root.")
        raise


if __name__ == "__main__":
    main()
