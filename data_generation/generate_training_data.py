import pandas as pd
import ast
import numpy as np

# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

snapshots_df = pd.read_csv("snapshots.csv")
item_df = pd.read_csv("items.csv")

snapshots_df["cart_items"] = snapshots_df["cart_items"].apply(ast.literal_eval)

# --------------------------------------------------
# PRECOMPUTATIONS
# --------------------------------------------------

cuisine_item_map = (
    item_df.groupby("cuisine")["item_id"]
    .apply(list)
    .to_dict()
)

item_category_map = dict(zip(item_df["item_id"], item_df["category"]))
item_cuisine_map = dict(zip(item_df["item_id"], item_df["cuisine"]))

# --------------------------------------------------
# STRONG CONTEXT BIAS
# --------------------------------------------------

city_bias = {
    "Hyderabad": "Mughlai",
    "Mumbai": "Chinese",
    "Bangalore": "Italian",
    "Delhi": "North Indian"
}

training_rows = []

# --------------------------------------------------
# DATA GENERATION
# --------------------------------------------------

for _, row in snapshots_df.iterrows():

    cart_id = row["cart_id"]
    cart = row["cart_items"]
    cuisine = row["cuisine"]
    city = row["city"]
    meal_time = row["meal_time"]

    cuisine_items = cuisine_item_map[cuisine]
    candidates = list(set(cuisine_items) - set(cart))

    for candidate in candidates:

        candidate_category = item_category_map[candidate]
        candidate_cuisine = item_cuisine_map[candidate]

        # --------------------------------------------------
        # FINAL BALANCED PROBABILITY MODEL
        # --------------------------------------------------

        base = 0.02

        # 🔹 VERY WEAK CUISINE PRIOR (permanent reduction)
        if candidate_cuisine == cuisine:
            base += 0.06

        # 🔹 STRONG MEAL-TIME SIGNAL
        if meal_time == "Dinner" and candidate_category == "Dessert":
            base += 0.32

        if meal_time == "Lunch" and candidate_category == "Drink":
            base += 0.28

        if meal_time == "Breakfast" and candidate_category == "Drink":
            base += 0.24

        if meal_time == "Snacks" and candidate_category == "Side":
            base += 0.28

        # 🔹 STRONG CITY-CUISINE SIGNAL
        if city in city_bias and candidate_cuisine == city_bias[city]:
            base += 0.30

        # Cap to avoid over-saturation
        prob = min(base, 0.70)

        label = np.random.binomial(1, prob)

        training_rows.append({
            "cart_id": cart_id,
            "cart_items": cart,
            "candidate_item": candidate,
            "label": label,
            "city": city,
            "meal_time": meal_time,
            "cuisine": cuisine
        })

# --------------------------------------------------
# SAVE
# --------------------------------------------------

training_df = pd.DataFrame(training_rows)

training_df.to_csv("training_data.csv", index=False)

print("Training rows generated:", len(training_df))
print("Unique cart_ids:", training_df["cart_id"].nunique())
print("Overall label mean:", training_df["label"].mean())