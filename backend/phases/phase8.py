# %%
import json
import time
import random

# %%
user_cart = {
    "user_id": 101,
    "items": ["Paneer Butter Masala", "Butter Naan"],
    "total_price": 420,
    "time_of_day": "dinner",
    "user_preference": "vegetarian"
}

# %%
def extract_cart_dna(cart):
    dna = {
        "is_veg": cart["user_preference"] == "vegetarian",
        "is_dinner": cart["time_of_day"] == "dinner",
        "total_price": cart["total_price"],
        "item_count": len(cart["items"])
    }
    return dna

# %%
def rule_based_recommendations(dna):
    recommendations = []

    if dna["is_veg"] and dna["is_dinner"]:
        recommendations.extend(["Gulab Jamun", "Jeera Rice"])

    if dna["total_price"] > 300:
        recommendations.append("Cold Drink")

    return recommendations

# %%
def personalize_recommendations(recommendations):
    scores = {}
    for item in recommendations:
        scores[item] = random.uniform(0.5, 1.0)
    return scores

# %%
def rank_recommendations(scores):
    ranked = sorted(scores.items(), key=lambda x: x[1], reverse=True)
    top_recommendations = [item[0] for item in ranked[:3]]
    return top_recommendations

# %%
def run_csao_engine(cart):
    start_time = time.time()

    dna = extract_cart_dna(cart)
    rule_recs = rule_based_recommendations(dna)
    personalized_scores = personalize_recommendations(rule_recs)
    final_recommendations = rank_recommendations(personalized_scores)

    end_time = time.time()
    latency = (end_time - start_time) * 1000  # in milliseconds

    final_output = {
        "cart_value": dna["total_price"],
        "recommendations": final_recommendations,
        "latency_ms": round(latency, 2)
    }

    return final_output

# %%
result = run_csao_engine(user_cart)
print(json.dumps(result, indent=4))

# %%



