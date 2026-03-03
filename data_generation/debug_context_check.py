import pandas as pd

# Load data
df = pd.read_csv("training_data.csv")
item_df = pd.read_csv("items.csv")

print("Overall label mean:", df["label"].mean())

print("\nLabel by meal_time:")
print(df.groupby("meal_time")["label"].mean())

print("\nLabel by city:")
print(df.groupby("city")["label"].mean())

merged = df.merge(
    item_df[["item_id", "category"]],
    left_on="candidate_item",
    right_on="item_id"
)

print("\nMeal time vs Category:")
print(
    merged.groupby(["meal_time","category"])["label"].mean()
)

import pandas as pd

snap = pd.read_csv("snapshots.csv")
print(snap["meal_time"].value_counts())

snap = pd.read_csv("snapshots.csv")
print(snap["meal_time"].value_counts())


importance = pd.DataFrame({
    "feature": FEATURES,
    "importance": ranker.feature_importances_
}).sort_values("importance", ascending=False)

print(importance.head(15))