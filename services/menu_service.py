from database.connection import db

today_menu = db["Today_Menu"]

def get_today_menu():
    return list(
        today_menu.find(
            {},
            {
                "_id": 0,
                "final_food_name": 1,
                "Calories (kcal)": 1,
                "Protein (g)": 1
            }
        )
    )