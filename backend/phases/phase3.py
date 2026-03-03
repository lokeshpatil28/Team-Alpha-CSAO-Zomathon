import pandas as pd

# Menu Data
menu_df = pd.DataFrame([
    {"id":1, "name":"Veg Burger", "category":"main", "cuisine":"fast_food", "price":120, "prep_time":12, "popularity":0.8},
    {"id":2, "name":"Fries", "category":"side", "cuisine":"fast_food", "price":80, "prep_time":8, "popularity":0.9},
    {"id":3, "name":"Coke", "category":"beverage", "cuisine":"beverage", "price":50, "prep_time":2, "popularity":0.95},
    {"id":4, "name":"Brownie", "category":"dessert", "cuisine":"bakery", "price":90, "prep_time":6, "popularity":0.7},
    {"id":5, "name":"Chicken Biryani", "category":"main", "cuisine":"indian", "price":250, "prep_time":20, "popularity":0.85}
])


def analyze_cart(cart, menu_df):
    categories = set()
    cuisines = set()
    total_price = 0
    max_prep_time = 0

    for item in cart:
        menu_item = menu_df[menu_df["id"] == item["id"]].iloc[0]
        categories.add(menu_item["category"])
        cuisines.add(menu_item["cuisine"])
        total_price += menu_item["price"] * item["quantity"]
        max_prep_time = max(max_prep_time, menu_item["prep_time"])

    return {
        "categories": categories,
        "cuisines": cuisines,
        "total_price": total_price,
        "max_prep_time": max_prep_time
    }


def detect_missing_components(categories):
    required = {"main", "beverage", "dessert"}
    return required - categories


def calculate_score(item, cart_dna, missing_components):
    affinity_score = 1 if item["cuisine"] in cart_dna["cuisines"] else 0.5
    missing_score = 1 if item["category"] in missing_components else 0.5
    price_score = 1 if item["price"] < (0.5 * cart_dna["total_price"] + 1) else 0.6
    prep_time_score = 1 if item["prep_time"] <= cart_dna["max_prep_time"] else 0.7
    popularity_score = item["popularity"]

    score = (
        0.30 * affinity_score +
        0.25 * missing_score +
        0.15 * price_score +
        0.15 * prep_time_score +
        0.15 * popularity_score
    )

    return round(score, 3)


def run_phase3(cart_items):
    cart = [{"id": item_id, "quantity": 1} for item_id in cart_items]

    cart_dna = analyze_cart(cart, menu_df)
    missing_components = detect_missing_components(cart_dna["categories"])

    recommendations = []

    for _, item in menu_df.iterrows():
        if item["id"] in cart_items:
            continue

        score = calculate_score(item, cart_dna, missing_components)

        reason = (
            "Completes your meal"
            if item["category"] in missing_components
            else "Pairs well with your order"
        )

        recommendations.append({
            "item": item["name"],
            "score": score,
            "reason": reason
        })

    recommendations = sorted(recommendations, key=lambda x: x["score"], reverse=True)

    return recommendations[:3]