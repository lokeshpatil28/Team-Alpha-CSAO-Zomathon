import pandas as pd
import ast

orders_df = pd.read_csv("orders.csv")
orders_df["items"] = orders_df["items"].apply(ast.literal_eval)

snapshots = []
cart_id_counter = 0

for _, row in orders_df.iterrows():
    items = row["items"]

    for step in range(1, len(items)):
        snapshots.append({
            "cart_id": cart_id_counter,   # NEW
            "order_id": row["order_id"],
            "city": row["city"],
            "meal_time": row["meal_time"],
            "cuisine": row["cuisine"],
            "cart_items": items[:step],
            "next_item": items[step]
        })

        cart_id_counter += 1

snapshots_df = pd.DataFrame(snapshots)

snapshots_df.to_csv("snapshots.csv", index=False)

print("Snapshots generated:", len(snapshots_df))
print("Unique cart_ids:", snapshots_df["cart_id"].nunique())