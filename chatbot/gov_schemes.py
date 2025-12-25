import json
import os

DATA_FILE = os.path.join("data", "gov_scheme.json")

def get_schemes():
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)