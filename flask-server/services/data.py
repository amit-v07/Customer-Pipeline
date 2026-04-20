import json
import os

DATA_FILE = os.path.join(os.path.dirname(__file__), "..", "data", "customers.json")


def get_customers_data() -> list:
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return []
