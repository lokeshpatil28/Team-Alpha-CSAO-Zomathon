# %%
import json
import time
import random
import statistics
from functools import lru_cache

# %%
products = [
    {"id": 1, "name": "Garlic Bread", "category": "side", "price": 120},
    {"id": 2, "name": "Coke", "category": "beverage", "price": 60},
    {"id": 3, "name": "Brownie", "category": "dessert", "price": 90},
    {"id": 4, "name": "Fries", "category": "side", "price": 100},
    {"id": 5, "name": "Ice Cream", "category": "dessert", "price": 80},
    {"id": 6, "name": "Pizza", "category": "main", "price": 300},
    {"id": 7, "name": "Burger", "category": "main", "price": 250},
]

# %%
def extract_cart_dna(cart_items):
    categories = [item["category"] for item in cart_items]
    
    return {
        "has_main": "main" in categories,
        "has_side": "side" in categories,
        "has_beverage": "beverage" in categories,
        "has_dessert": "dessert" in categories,
        "total_price": sum(item["price"] for item in cart_items)
    }

# %%
def generate_recommendations(cart_items):
    cart_dna = extract_cart_dna(cart_items)
    recommendations = []
    
    if cart_dna["has_main"] and not cart_dna["has_beverage"]:
        recommendations += [p for p in products if p["category"] == "beverage"]
        
    if cart_dna["has_main"] and not cart_dna["has_side"]:
        recommendations += [p for p in products if p["category"] == "side"]
        
    if not cart_dna["has_dessert"]:
        recommendations += [p for p in products if p["category"] == "dessert"]
    
    return recommendations[:3]

# %%
@lru_cache(maxsize=128)
def csao_api_cached(cart_signature):
    cart_items = json.loads(cart_signature)
    return generate_recommendations(cart_items)

# %%
def csao_api(cart_items):
    start_time = time.time()
    
    cart_signature = json.dumps(cart_items)
    recommendations = csao_api_cached(cart_signature)
    
    end_time = time.time()
    latency_ms = (end_time - start_time) * 1000
    
    return {
        "recommendations": recommendations,
        "latency_ms": latency_ms
    }

# %%
sample_cart = [
    {"id": 6, "name": "Pizza", "category": "main", "price": 300}
]

response = csao_api(sample_cart)

print(json.dumps(response, indent=4))

# %%
def generate_random_cart():
    cart_size = random.randint(1, 3)
    return random.sample(products, cart_size)

latencies = []

for _ in range(1000):
    cart = generate_random_cart()
    response = csao_api(cart)
    latencies.append(response["latency_ms"])

print("Average Latency:", round(statistics.mean(latencies), 2), "ms")
print("Max Latency:", round(max(latencies), 2), "ms")
print("Min Latency:", round(min(latencies), 2), "ms")

# %%
def evaluate_performance(latencies):
    print("="*50)
    print("CSAO PERFORMANCE REPORT")
    print("="*50)
    
    print("Requests Tested:", len(latencies))
    print("Average Latency:", round(statistics.mean(latencies), 2), "ms")
    print("Median Latency:", round(statistics.median(latencies), 2), "ms")
    print("95th Percentile:", round(sorted(latencies)[int(0.95*len(latencies))], 2), "ms")
    print("Max Latency:", round(max(latencies), 2), "ms")
    
    if statistics.mean(latencies) < 100:
        print("\n✅ Meets Zomathon <100ms requirement!")
    else:
        print("\n❌ Needs optimization!")

evaluate_performance(latencies)

# %%



