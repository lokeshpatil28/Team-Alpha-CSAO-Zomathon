import numpy as np
import torch
import torch.nn as nn

# -------------------------------
# Mock Restaurant Item Database
# -------------------------------

ITEM_DB = {
    "biryani": {"price": 250, "popularity": 0.95, "margin": 0.18, "prep_time": 15},
    "coke": {"price": 40, "popularity": 0.8, "margin": 0.25, "prep_time": 2},
    "raita": {"price": 30, "popularity": 0.6, "margin": 0.28, "prep_time": 3},
    "gulab_jamun": {"price": 60, "popularity": 0.9, "margin": 0.35, "prep_time": 5},
    "ice_cream": {"price": 70, "popularity": 0.7, "margin": 0.32, "prep_time": 4},
}

# -------------------------------
# Simulated 32-dim embeddings
# -------------------------------

np.random.seed(42)

ITEM_EMBEDDINGS = {
    item: np.random.rand(32)
    for item in ITEM_DB.keys()
}

# -------------------------------
# Candidate Retrieval
# -------------------------------

def cosine_similarity(a, b):
    return np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))

def retrieve_candidates(cart_items, top_k=5):
    cart_vector = np.mean(
        [ITEM_EMBEDDINGS[item] for item in cart_items],
        axis=0
    )

    scores = {}
    for item, embedding in ITEM_EMBEDDINGS.items():
        if item not in cart_items:
            scores[item] = cosine_similarity(cart_vector, embedding)

    ranked = sorted(scores.items(), key=lambda x: x[1], reverse=True)
    return [item for item, _ in ranked[:top_k]]

# -------------------------------
# Feature Engineering
# -------------------------------

def generate_features(cart, user_profile, item_name):
    item = ITEM_DB[item_name]

    cart_value = sum(cart["prices"])
    avg_cart_price = cart_value / len(cart["prices"])

    features = [
        cart_value,
        avg_cart_price,
        user_profile["avg_order_value"],
        abs(avg_cart_price - item["price"]),
        item["popularity"],
        item["margin"],
        item["prep_time"]
    ]

    return np.array(features, dtype=np.float32)

# -------------------------------
# Neural Ranking Model
# -------------------------------

class CSAORanker(nn.Module):
    def __init__(self, input_dim):
        super(CSAORanker, self).__init__()
        self.network = nn.Sequential(
            nn.Linear(input_dim, 32),
            nn.ReLU(),
            nn.Linear(32, 16),
            nn.ReLU(),
            nn.Linear(16, 1)
        )

    def forward(self, x):
        return self.network(x)

# Initialize model once (safe at import)
input_dim = 7
model = CSAORanker(input_dim)
model.eval()

# -------------------------------
# Recommendation Pipeline
# -------------------------------

def recommend(cart, user):

    # Step 1: Candidate retrieval
    candidates = retrieve_candidates(cart["items"])

    scored_items = []

    for item in candidates:
        features = generate_features(cart, user, item)

        input_tensor = torch.tensor(features)
        score = model(input_tensor).item()

        scored_items.append({
            "item": item,
            "score": score,
            "price": ITEM_DB[item]["price"],
            "prep_time": ITEM_DB[item]["prep_time"],
            "reason": "Frequently ordered with your meal"
        })

    ranked = sorted(scored_items, key=lambda x: x["score"], reverse=True)

    return ranked[:3]

# -------------------------------
# Phase 2 Entry Function (API Safe)
# -------------------------------

def run_phase2(cart_items=None, user_profile=None):

    if cart_items is None:
        cart_items = ["biryani"]

    if user_profile is None:
        user_profile = {"avg_order_value": 300}

    cart = {
        "items": cart_items,
        "prices": [ITEM_DB[item]["price"] for item in cart_items]
    }

    return recommend(cart, user_profile)


# Optional local testing (SAFE)
if __name__ == "__main__":
    print(run_phase2())