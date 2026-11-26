from pymongo import MongoClient

client = MongoClient("mongodb://localhost:27017/")

db = client["University_Canteen"]

recipes = db["Recipes"]
nutrition = db["Nutrition"]
feedback = db["Feedback"]

print("Connected Successfully\n")

print("Recipes Collection :", recipes.count_documents({}))
print("Nutrition Collection :", nutrition.count_documents({}))
print("Feedback Collection :", feedback.count_documents({}))