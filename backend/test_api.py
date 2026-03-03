import requests
import json

url = "http://127.0.0.1:8000/full_pipeline"  # Add endpoint path

cart_data = {"cart_items": [1, 2]}  # Example cart

response = requests.post(url, json=cart_data)
print(json.dumps(response.json(), indent=4))
