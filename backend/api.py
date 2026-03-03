from fastapi import FastAPI
from pydantic import BaseModel
import pandas as pd
import numpy as np
import joblib

# ================================
# PATHS
# ================================

MODEL_PATH = "../model_training/model.pkl"
ITEMS_PATH = "../data_generation/items.csv"

# ================================
# LOAD ARTIFACTS
# ================================

model = joblib.load(MODEL_PATH)
items_df = pd.read_csv(ITEMS_PATH)
items_dict = items_df.set_index("item_id").to_dict(orient="index")

# ================================
# FEATURE ORDER (MUST MATCH TRAINING)
# ================================

FEATURE_COLUMNS = [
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
]

# ================================
# ENCODING MAPS
# ================================

MEAL_MAP = {
    "Breakfast": 0,
    "Lunch": 1,
    "Snacks": 2,
    "Dinner": 3
}

CITY_LIST = ["Bangalore", "Delhi", "Hyderabad", "Mumbai"]
CITY_MAP = {city: idx for idx, city in enumerate(CITY_LIST)}

city_bias = {
    "Hyderabad": "Mughlai",
    "Mumbai": "Chinese",
    "Bangalore": "Italian",
    "Delhi": "North Indian"
}

# ================================
# FASTAPI INIT
# ================================

app = FastAPI(title="CSAO ML Inference API")

class CartRequest(BaseModel):
    cart_items: list[int]
    city: str
    meal_time: str
    cuisine: str

@app.get("/")
def root():
    return {"message": "CSAO ML Inference API Running"}

# ================================
# CANDIDATE GENERATOR
# ================================

def generate_candidates(cart_items, cuisine):
    filtered = items_df[
        items_df["cuisine"].str.lower().str.strip()
        == cuisine.lower().strip()
    ]

    filtered = filtered[~filtered["item_id"].isin(cart_items)]

    filtered = filtered.sort_values(
        by="popularity_score",
        ascending=False
    ).head(25)

    return filtered["item_id"].tolist()

# ================================
# FEATURE BUILDER
# ================================

def build_features(cart_items, candidate_item, city, meal_time, cuisine):

    cart_items_data = [items_dict[i] for i in cart_items if i in items_dict]
    candidate_data = items_dict[candidate_item]

    cart_size = len(cart_items_data)
    cart_total_price = sum(i["price"] for i in cart_items_data)

    categories = [i["category"] for i in cart_items_data]

    number_of_mains = categories.count("Main")
    number_of_sides = categories.count("Side")
    number_of_drinks = categories.count("Drink")
    number_of_desserts = categories.count("Dessert")

    veg_ratio = (
        sum(i["veg_flag"] for i in cart_items_data) / cart_size
        if cart_size else 0
    )

    has_main = int(number_of_mains > 0)
    has_side = int(number_of_sides > 0)
    has_drink = int(number_of_drinks > 0)
    has_dessert = int(number_of_desserts > 0)

    candidate_price = candidate_data["price"]
    candidate_popularity_score = candidate_data["popularity_score"]
    candidate_margin = candidate_data["margin"]
    candidate_veg_flag = candidate_data["veg_flag"]

    meal_encoded = MEAL_MAP.get(meal_time, 0)
    city_encoded = CITY_MAP.get(city, 0)

    candidate_category = candidate_data["category"]
    candidate_cuisine = candidate_data["cuisine"]

    cuisine_match = int(candidate_cuisine == cuisine)

    city_cuisine_match = int(
        city in city_bias and candidate_cuisine == city_bias[city]
    )

    is_dinner_dessert = int(
        meal_encoded == 3 and candidate_category == "Dessert"
    )

    is_lunch_drink = int(
        meal_encoded == 1 and candidate_category == "Drink"
    )

    is_breakfast_drink = int(
        meal_encoded == 0 and candidate_category == "Drink"
    )

    is_snacks_side = int(
        meal_encoded == 2 and candidate_category == "Side"
    )

    contextual_score_boost = (
        0.35 * city_cuisine_match +
        0.25 * is_dinner_dessert +
        0.25 * is_lunch_drink +
        0.20 * is_snacks_side
    )

    missing_category_indicator = int(
        (candidate_category == "Drink" and not has_drink)
    )

    price_ratio = (
        candidate_price / cart_total_price
        if cart_total_price > 0 else 0
    )

    popularity_weighted_signal = (
        candidate_popularity_score * cart_size
    )

    return {
        "candidate_price": candidate_price,
        "candidate_popularity_score": candidate_popularity_score,
        "candidate_margin": candidate_margin,
        "candidate_veg_flag": candidate_veg_flag,
        "cart_total_price": cart_total_price,
        "cart_size": cart_size,
        "number_of_mains": number_of_mains,
        "number_of_sides": number_of_sides,
        "number_of_drinks": number_of_drinks,
        "number_of_desserts": number_of_desserts,
        "veg_ratio": veg_ratio,
        "has_main": has_main,
        "has_side": has_side,
        "has_drink": has_drink,
        "has_dessert": has_dessert,
        "meal_time": meal_encoded,
        "city_encoded": city_encoded,
        "cuisine_match": cuisine_match,
        "city_cuisine_match": city_cuisine_match,
        "is_dinner_dessert": is_dinner_dessert,
        "is_lunch_drink": is_lunch_drink,
        "is_breakfast_drink": is_breakfast_drink,
        "is_snacks_side": is_snacks_side,
        "contextual_score_boost": contextual_score_boost,
        "missing_category_indicator": missing_category_indicator,
        "price_ratio": price_ratio,
        "popularity_weighted_signal": popularity_weighted_signal,
    }

# ================================
# FULL PIPELINE
# ================================

@app.post("/full_pipeline")
def full_pipeline(data: CartRequest):

    cart_items = data.cart_items
    city = data.city
    meal_time = data.meal_time
    cuisine = data.cuisine

    candidates = generate_candidates(cart_items, cuisine)

    if not candidates:
        return {"recommendations": []}

    feature_rows = [
        build_features(cart_items, c, city, meal_time, cuisine)
        for c in candidates
    ]

    X = pd.DataFrame(feature_rows, columns=FEATURE_COLUMNS)

    # Raw ranking scores
    raw_scores = model.predict(X)

    # Sigmoid scaling for display only
    temperature = 2.0
    scaled_scores = raw_scores / temperature
    display_scores = 1 / (1 + np.exp(-scaled_scores))

    results = sorted(
        zip(candidates, display_scores),
        key=lambda x: x[1],
        reverse=True
    )[:10]

    response = [
        {
            "item_id": int(item_id),
            "item_name": items_dict[item_id]["item_name"],
            "score": float(round(score, 4))
        }
        for item_id, score in results
    ]

    return {"recommendations": response}