import pandas as pd
import numpy as np
import ast
from sklearn.preprocessing import LabelEncoder

print("Loading data...")

# ----------------------------------
# STEP 1 — Load data
# ----------------------------------
df = pd.read_csv("training_data.csv")
items = pd.read_csv("items.csv")

df["cart_items"] = df["cart_items"].apply(ast.literal_eval)

print("Rows:", len(df))

# ----------------------------------
# STEP 2 — Join candidate metadata
# ----------------------------------
items_candidate = items.add_prefix("candidate_")

df = df.merge(
    items_candidate,
    left_on="candidate_item",
    right_on="candidate_item_id",
    how="left"
)

# ----------------------------------
# STEP 3 — Fast cart aggregations
# ----------------------------------
item_dict = items.set_index("item_id").to_dict("index")

def aggregate_cart(cart_list):

    total_price = 0
    mains = sides = drinks = desserts = veg = 0

    for item_id in cart_list:
        if item_id in item_dict:
            item = item_dict[item_id]

            total_price += item["price"]

            cat = item["category"].lower()
            if cat == "main":
                mains += 1
            elif cat == "side":
                sides += 1
            elif cat == "drink":
                drinks += 1
            elif cat == "dessert":
                desserts += 1

            veg += item["veg_flag"]

    size = len(cart_list)
    veg_ratio = veg / size if size > 0 else 0

    return pd.Series({
        "cart_total_price": total_price,
        "cart_size": size,
        "number_of_mains": mains,
        "number_of_sides": sides,
        "number_of_drinks": drinks,
        "number_of_desserts": desserts,
        "veg_ratio": veg_ratio
    })

df = pd.concat([df, df["cart_items"].apply(aggregate_cart)], axis=1)

# ----------------------------------
# STEP 4 — Binary cart signals
# ----------------------------------
df["has_main"] = (df["number_of_mains"] > 0).astype(int)
df["has_side"] = (df["number_of_sides"] > 0).astype(int)
df["has_drink"] = (df["number_of_drinks"] > 0).astype(int)
df["has_dessert"] = (df["number_of_desserts"] > 0).astype(int)

# ----------------------------------
# STEP 5 — Encode context
# ----------------------------------
meal_map = {
    "Breakfast": 0,
    "Lunch": 1,
    "Snacks": 2,
    "Dinner": 3
}
df["meal_time"] = df["meal_time"].map(meal_map)

city_encoder = LabelEncoder()
df["city_encoded"] = city_encoder.fit_transform(df["city"])

# ⚠ REMOVE cuisine_encoded to avoid dominance
# cuisine_encoder = LabelEncoder()
# df["cuisine_encoded"] = cuisine_encoder.fit_transform(df["cuisine"])

# ----------------------------------
# STEP 6 — CROSS FEATURES (CRITICAL)
# ----------------------------------

# Basic cuisine match
df["cuisine_match"] = (
    df["candidate_cuisine"] == df["cuisine"]
).astype(int)

# 🔥 CITY-CUISINE MATCH
city_bias = {
    "Hyderabad": "Mughlai",
    "Mumbai": "Chinese",
    "Bangalore": "Italian",
    "Delhi": "North Indian"
}

df["city_cuisine_match"] = df.apply(
    lambda x: 1 if city_bias.get(x["city"], "") == x["candidate_cuisine"] else 0,
    axis=1
)

# 🔥 MEAL-CATEGORY MATCHES
df["is_dinner_dessert"] = (
    (df["meal_time"] == 3) &
    (df["candidate_category"].str.lower() == "dessert")
).astype(int)

df["is_lunch_drink"] = (
    (df["meal_time"] == 1) &
    (df["candidate_category"].str.lower() == "drink")
).astype(int)

df["is_breakfast_drink"] = (
    (df["meal_time"] == 0) &
    (df["candidate_category"].str.lower() == "drink")
).astype(int)

df["is_snacks_side"] = (
    (df["meal_time"] == 2) &
    (df["candidate_category"].str.lower() == "side")
).astype(int)

# 🔥 CONTEXTUAL SCORE FEATURE
df["contextual_score_boost"] = (
    0.35 * df["city_cuisine_match"] +
    0.25 * df["is_dinner_dessert"] +
    0.25 * df["is_lunch_drink"] +
    0.20 * df["is_snacks_side"]
)

# Other cross signals
df["missing_category_indicator"] = (
    (df["number_of_drinks"] == 0) &
    (df["candidate_category"].str.lower() == "drink")
).astype(int)

df["price_ratio"] = df["candidate_price"] / (df["cart_total_price"] + 1)

df["popularity_weighted_signal"] = (
    df["candidate_popularity_score"] * df["cart_size"]
)

# ----------------------------------
# STEP 7 — Drop raw columns
# ----------------------------------
df = df.drop(columns=[
    "cart_items",
    "candidate_item",
    "city",
    "cuisine",
    "candidate_category",
    "candidate_cuisine",
    "candidate_item_id",
    "candidate_item_name"
])

# ----------------------------------
# STEP 8 — Final Feature List
# ----------------------------------
final_columns = [
    "cart_id",

    "candidate_price",
    "candidate_popularity_score",
    "candidate_margin",
    "candidate_veg_flag",

    "cart_total_price",
    "cart_size",
    "number_of_mains",
    "number_of_sides",
    "number_of_drinks",
    "number_of_desserts",
    "veg_ratio",

    "has_main",
    "has_side",
    "has_drink",
    "has_dessert",

    "meal_time",
    "city_encoded",

    "cuisine_match",
    "city_cuisine_match",

    "is_dinner_dessert",
    "is_lunch_drink",
    "is_breakfast_drink",
    "is_snacks_side",

    "contextual_score_boost",

    "missing_category_indicator",
    "price_ratio",
    "popularity_weighted_signal",

    "label"
]

feature_matrix = df[final_columns]

feature_matrix.to_csv("feature_matrix.csv", index=False)

print("Feature matrix saved!")
print("Final Shape:", feature_matrix.shape)