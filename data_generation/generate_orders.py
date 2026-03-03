import pandas as pd
import numpy as np
import random

np.random.seed(42)

item_df = pd.read_csv("items.csv")

cities = {
    "Bangalore": {"Italian":0.3, "South Indian":0.3, "Chinese":0.2, "North Indian":0.1, "Mughlai":0.1},
    "Delhi": {"Mughlai":0.35, "North Indian":0.3, "Chinese":0.15, "Italian":0.1, "South Indian":0.1},
    "Mumbai": {"North Indian":0.25, "Chinese":0.25, "Italian":0.2, "Mughlai":0.15, "South Indian":0.15},
    "Hyderabad": {"Mughlai":0.4, "North Indian":0.25, "Chinese":0.15, "Italian":0.1, "South Indian":0.1}
}


def add_side_probability(cuisine):
    if cuisine == "Mughlai":
        return 0.7
    elif cuisine == "North Indian":
        return 0.6
    elif cuisine == "Chinese":
        return 0.5
    elif cuisine == "Italian":
        return 0.4
    return 0.3

def add_drink_probability(cuisine):
    if cuisine == "Italian":
        return 0.7
    elif cuisine == "Chinese":
        return 0.6
    return 0.4

def add_dessert_probability(meal_time):
    if meal_time == "Dinner":
        return 0.5
    return 0.2

orders = []

for order_id in range(10000):

    city = random.choice(list(cities.keys()))
    meal_time = random.choices(
        ["Breakfast", "Lunch", "Snacks", "Dinner"],
        weights=[0.2, 0.35, 0.2, 0.25],
        k=1
    )[0]
    cuisine_probs = cities[city]
    cuisine = np.random.choice(
        list(cuisine_probs.keys()),
        p=list(cuisine_probs.values())
    )

    cuisine_items = item_df[item_df["cuisine"] == cuisine]

    main_item = cuisine_items[cuisine_items["category"]=="Main"].sample(1).iloc[0]
    cart = [int(main_item["item_id"])]

    if random.random() < add_side_probability(cuisine):
        side = cuisine_items[cuisine_items["category"]=="Side"].sample(1).iloc[0]
        cart.append(int(side["item_id"]))

    if random.random() < add_drink_probability(cuisine):
        drink = cuisine_items[cuisine_items["category"]=="Drink"].sample(1).iloc[0]
        cart.append(int(drink["item_id"]))

    if random.random() < add_dessert_probability(meal_time):
        dessert = cuisine_items[cuisine_items["category"]=="Dessert"].sample(1).iloc[0]
        cart.append(int(dessert["item_id"]))

    orders.append({
        "order_id": order_id,
        "city": city,
        "meal_time": meal_time,
        "cuisine": cuisine,
        "items": cart
    })

orders_df = pd.DataFrame(orders)

orders_df.to_csv("orders.csv", index=False)

print("Orders generated:", len(orders_df))