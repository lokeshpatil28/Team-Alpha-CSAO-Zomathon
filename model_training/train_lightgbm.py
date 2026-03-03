import pandas as pd
import numpy as np
import lightgbm as lgb
import pickle
import os

from sklearn.model_selection import train_test_split
from sklearn.metrics import roc_auc_score

# ===================================
# STEP 1 — Load Data
# ===================================

df = pd.read_csv("../data_generation/feature_matrix.csv")

print("Dataset Shape:", df.shape)

# Separate features and label
X = df.drop(columns=["label", "cart_id"])  # IMPORTANT
y = df["label"]

cart_ids = df["cart_id"]  # Keep separately for ranking

# ===================================
# STEP 2 — Train/Test Split (Stratified)
# ===================================

X_train, X_test, y_train, y_test, cart_train, cart_test = train_test_split(
    X,
    y,
    cart_ids,
    test_size=0.2,
    random_state=42,
    stratify=y
)

print("Train size:", X_train.shape)
print("Test size:", X_test.shape)
print("Train positive ratio:", y_train.mean())
print("Test positive ratio:", y_test.mean())

# ===================================
# STEP 3 — Train LightGBM
# ===================================

model = lgb.LGBMClassifier(
    objective="binary",
    metric="auc",
    num_leaves=31,
    learning_rate=0.05,
    n_estimators=200,
    max_depth=-1,
    random_state=42,
    class_weight="balanced"
)

model.fit(X_train, y_train)

# ===================================
# STEP 4 — AUC Evaluation
# ===================================

train_preds = model.predict_proba(X_train)[:, 1]
test_preds = model.predict_proba(X_test)[:, 1]

train_auc = roc_auc_score(y_train, train_preds)
test_auc = roc_auc_score(y_test, test_preds)

print("\nTrain AUC:", round(train_auc, 4))
print("Test AUC:", round(test_auc, 4))

# ===================================
# STEP 5 — Ranking Evaluation
# ===================================

test_df = X_test.copy()
test_df["label"] = y_test.values
test_df["pred"] = test_preds
test_df["cart_id"] = cart_test.values

precision_list = []
recall_list = []
ndcg_list = []

for cart_id, group in test_df.groupby("cart_id"):

    group = group.sort_values("pred", ascending=False)
    top_k = group.head(3)

    true_positives = group["label"].sum()
    top_k_positives = top_k["label"].sum()

    # Precision@3
    precision = top_k_positives / 3
    precision_list.append(precision)

    # Recall@3
    recall = top_k_positives / true_positives if true_positives > 0 else 0
    recall_list.append(recall)

    # NDCG@3
    dcg = 0
    for i, rel in enumerate(top_k["label"]):
        dcg += (2**rel - 1) / np.log2(i + 2)

    ideal_group = group.sort_values("label", ascending=False)
    ideal_top_k = ideal_group.head(3)

    idcg = 0
    for i, rel in enumerate(ideal_top_k["label"]):
        idcg += (2**rel - 1) / np.log2(i + 2)

    ndcg = dcg / idcg if idcg > 0 else 0
    ndcg_list.append(ndcg)

precision_at_3 = np.mean(precision_list)
recall_at_3 = np.mean(recall_list)
ndcg_at_3 = np.mean(ndcg_list)

print("\nPrecision@3:", round(precision_at_3, 4))
print("Recall@3:", round(recall_at_3, 4))
print("NDCG@3:", round(ndcg_at_3, 4))

# ===================================
# STEP 6 — Popularity Baseline
# ===================================

baseline_precision = []
baseline_ndcg = []

for cart_id, group in test_df.groupby("cart_id"):

    group = group.sort_values("candidate_popularity_score", ascending=False)
    top_k = group.head(3)

    top_k_positives = top_k["label"].sum()

    precision = top_k_positives / 3
    baseline_precision.append(precision)

    # NDCG
    dcg = 0
    for i, rel in enumerate(top_k["label"]):
        dcg += (2**rel - 1) / np.log2(i + 2)

    ideal_group = group.sort_values("label", ascending=False)
    ideal_top_k = ideal_group.head(3)

    idcg = 0
    for i, rel in enumerate(ideal_top_k["label"]):
        idcg += (2**rel - 1) / np.log2(i + 2)

    ndcg = dcg / idcg if idcg > 0 else 0
    baseline_ndcg.append(ndcg)

print("\nBaseline Precision@3:", round(np.mean(baseline_precision), 4))
print("Baseline NDCG@3:", round(np.mean(baseline_ndcg), 4))

# ===================================
# STEP 7 — Feature Importance
# ===================================

importance_df = pd.DataFrame({
    "feature": X.columns,
    "importance": model.feature_importances_
}).sort_values("importance", ascending=False)

print("\nTop 10 Important Features:")
print(importance_df.head(10))

# ===================================
# STEP 8 — Save Model
# ===================================

with open("model.pkl", "wb") as f:
    pickle.dump(model, f)

print("\nModel saved successfully:", os.path.exists("model.pkl"))

print("\nBLOCK 3 COMPLETE")