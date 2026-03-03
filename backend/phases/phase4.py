# %%
import pandas as pd
import numpy as np
from collections import defaultdict

# %%
menu_data = [
    # Main Course
    {"item": "Paneer Butter Masala", "category": "main", "cuisine": "north_indian", "veg": True, "price": 250},
    {"item": "Butter Chicken", "category": "main", "cuisine": "north_indian", "veg": False, "price": 300},
    {"item": "Veg Biryani", "category": "main", "cuisine": "indian", "veg": True, "price": 220},
    {"item": "Chicken Biryani", "category": "main", "cuisine": "indian", "veg": False, "price": 280},

    # Breads & Rice
    {"item": "Butter Naan", "category": "bread", "cuisine": "north_indian", "veg": True, "price": 40},
    {"item": "Jeera Rice", "category": "rice", "cuisine": "indian", "veg": True, "price": 120},

    # Drinks
    {"item": "Sweet Lassi", "category": "drink", "cuisine": "indian", "veg": True, "price": 80},
    {"item": "Coke", "category": "drink", "cuisine": "global", "veg": True, "price": 60},

    # Desserts
    {"item": "Gulab Jamun", "category": "dessert", "cuisine": "indian", "veg": True, "price": 90},
    {"item": "Ice Cream", "category": "dessert", "cuisine": "global", "veg": True, "price": 100},
]

menu_df = pd.DataFrame(menu_data)
menu_df

# %%
co_order_data = {
    "Paneer Butter Masala": ["Butter Naan", "Jeera Rice", "Sweet Lassi", "Gulab Jamun"],
    "Butter Chicken": ["Butter Naan", "Jeera Rice", "Coke"],
    "Veg Biryani": ["Sweet Lassi", "Gulab Jamun"],
    "Chicken Biryani": ["Coke", "Ice Cream"]
}

# %%
def extract_cart_dna(cart_items):
    cart_df = menu_df[menu_df["item"].isin(cart_items)]

    cuisine = cart_df["cuisine"].mode()[0]
    veg_only = cart_df["veg"].all()
    avg_price = cart_df["price"].mean()
    categories = list(cart_df["category"])

    cart_dna = {
        "dominant_cuisine": cuisine,
        "veg_only": veg_only,
        "avg_price": avg_price,
        "categories": categories
    }

    return cart_dna

# %%
def generate_candidates(cart_items):
    candidates = set()

    # From co-order logic
    for item in cart_items:
        if item in co_order_data:
            candidates.update(co_order_data[item])

    # Remove items already in cart
    candidates = candidates - set(cart_items)

    return list(candidates)

# %%
def co_order_score(item, cart_items):
    score = 0
    for cart_item in cart_items:
        if cart_item in co_order_data:
            if item in co_order_data[cart_item]:
                score += 1
    return score


def complementarity_score(item, cart_dna):
    item_row = menu_df[menu_df["item"] == item].iloc[0]

    score = 0
    if item_row["cuisine"] == cart_dna["dominant_cuisine"]:
        score += 1

    if cart_dna["veg_only"] and not item_row["veg"]:
        score -= 2

    return score


def cart_gap_score(item, cart_dna):
    item_row = menu_df[menu_df["item"] == item].iloc[0]

    # If no drink in cart, boost drinks
    if "drink" not in cart_dna["categories"] and item_row["category"] == "drink":
        return 2

    # If no dessert in cart
    if "dessert" not in cart_dna["categories"] and item_row["category"] == "dessert":
        return 2

    return 0


def popularity_score(item):
    # Mock popularity score
    return np.random.uniform(0.5, 1.5)

# %%
def score_item(item, cart_items, cart_dna):
    W1 = 2   # co-order
    W2 = 1.5 # complementarity
    W3 = 1   # popularity
    W4 = 2   # gap score
    W5 = 1   # redundancy

    redundancy_penalty = 0
    item_category = menu_df[menu_df["item"] == item]["category"].values[0]

    if item_category in cart_dna["categories"]:
        redundancy_penalty = 1

    score = (
        W1 * co_order_score(item, cart_items) +
        W2 * complementarity_score(item, cart_dna) +
        W3 * popularity_score(item) +
        W4 * cart_gap_score(item, cart_dna) -
        W5 * redundancy_penalty
    )

    return score

# %%
def get_smart_addons(cart_items, top_n=3):
    cart_dna = extract_cart_dna(cart_items)
    candidates = generate_candidates(cart_items)

    scored_items = []

    for item in candidates:
        score = score_item(item, cart_items, cart_dna)
        scored_items.append((item, score))

    scored_items.sort(key=lambda x: x[1], reverse=True)

    top_items = [item[0] for item in scored_items[:top_n]]

    return top_items

# %%
cart = ["Paneer Butter Masala", "Butter Naan"]

recommendations = get_smart_addons(cart)

print("Cart:", cart)
print("Recommended Add-ons:", recommendations)

# %%



