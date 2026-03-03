import pandas as pd
import numpy as np
import random

np.random.seed(42)

cuisines = ["North Indian", "Mughlai", "Chinese", "Pizza", "South Indian"]

categories = {
    "Main": 0.4,
    "Side": 0.25,
    "Drink": 0.2,
    "Dessert": 0.15
}

def generate_price(category):
    if category == "Main":
        return np.random.randint(180, 450)
    elif category == "Side":
        return np.random.randint(80, 200)
    elif category == "Drink":
        return np.random.randint(40, 150)
    elif category == "Dessert":
        return np.random.randint(90, 220)

items = []
item_id = 1

for _ in range(150):
    cuisine = random.choice(cuisines)
    category = np.random.choice(
        list(categories.keys()),
        p=list(categories.values())
    )

    item = {
        "item_id": item_id,
        "item_name": f"{cuisine}_{category}_{item_id}",
        "cuisine": cuisine,
        "category": category,
        "veg_flag": np.random.choice([0,1], p=[0.6,0.4]),
        "price": generate_price(category),
        "popularity_score": round(np.random.uniform(0.1, 1.0), 3),
        "margin": round(np.random.uniform(0.2, 0.6), 3)
    }

    items.append(item)
    item_id += 1

item_df = pd.DataFrame(items)

item_df.to_csv("items.csv", index=False)

print("Items generated:", len(item_df))