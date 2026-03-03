# %%
import json
import random
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score

# %%
# Simulated previous phase output
top_recommendations = [
    {"item": "Garlic Bread", "category": "Sides"},
    {"item": "Coke", "category": "Beverage"},
    {"item": "Brownie", "category": "Dessert"},
    {"item": "Cheese Dip", "category": "Addon"},
    {"item": "Cold Coffee", "category": "Beverage"}
]

# %%
# Simulate historical click/purchase data
data = []

for i in range(500):
    item = random.choice(["Garlic Bread", "Coke", "Brownie", "Cheese Dip", "Cold Coffee"])
    category = random.choice(["Sides", "Beverage", "Dessert", "Addon"])
    
    cart_value = random.randint(200, 1000)
    time_of_day = random.choice(["Lunch", "Dinner"])
    
    # Simulate conversion probability
    purchased = 1 if random.random() > 0.4 else 0
    
    data.append([item, category, cart_value, time_of_day, purchased])

df = pd.DataFrame(data, columns=["item", "category", "cart_value", "time_of_day", "purchased"])
df.head()

# %%
# Convert categorical variables
df_encoded = pd.get_dummies(df, columns=["item", "category", "time_of_day"])

X = df_encoded.drop("purchased", axis=1)
y = df_encoded["purchased"]

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2)

# %%
model = RandomForestClassifier()
model.fit(X_train, y_train)

predictions = model.predict(X_test)

accuracy = accuracy_score(y_test, predictions)
print("Model Accuracy:", accuracy)

# %%
# Create test input for current cart
current_cart_value = 550
current_time = "Dinner"

recommendation_scores = []

for rec in top_recommendations:
    temp_df = pd.DataFrame([{
        "item": rec["item"],
        "category": rec["category"],
        "cart_value": current_cart_value,
        "time_of_day": current_time
    }])
    
    temp_encoded = pd.get_dummies(temp_df)
    temp_encoded = temp_encoded.reindex(columns=X.columns, fill_value=0)
    
    score = model.predict_proba(temp_encoded)[0][1]
    
    recommendation_scores.append({
        "item": rec["item"],
        "category": rec["category"],
        "AI_score": round(score, 3)
    })

recommendation_scores

# %%
final_ranked = sorted(recommendation_scores, key=lambda x: x["AI_score"], reverse=True)

print("\n🔥 Final AI Ranked Recommendations\n")
for i, item in enumerate(final_ranked, 1):
    print(f"{i}. {item['item']} ({item['category']}) - Confidence: {item['AI_score']}")

# %%
# Simulate user selecting first recommendation
selected_item = final_ranked[0]["item"]

print(f"\nUser selected: {selected_item}")

# Boost that item in model memory (simple simulation)
df_boost = df.copy()
df_boost.loc[df_boost["item"] == selected_item, "purchased"] = 1

print("Feedback learning simulated.")

# %%
phase7_output = {
    "model_accuracy": accuracy,
    "top_recommendation": final_ranked[0],
    "total_recommendations": len(final_ranked)
}

print(json.dumps(phase7_output, indent=4))

# %%



