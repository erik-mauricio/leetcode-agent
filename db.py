# db.py
import json
import os
from datetime import datetime

DB_FILE = "leetcode_data.json"

DEFAULT_DB = {
    "problems": [],
    "last_updated": None,
}

def read_db():
    if not os.path.exists(DB_FILE):
        write_db(DEFAULT_DB)
    with open(DB_FILE, "r") as f:
        return json.load(f)

def write_db(data):
    data["last_updated"] = datetime.now().isoformat()
    with open(DB_FILE, "w") as f:
        json.dump(data, f, indent=2)