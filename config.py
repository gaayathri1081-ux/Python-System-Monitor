
import json
import os

CONFIG_FILE = "config.json"

def load_config():
    default_config = {
        "monitor_path": "C:/Users/admin/Downloads",
        "threshold": 80
    }

    if os.path.exists(CONFIG_FILE):
        with open(CONFIG_FILE, "r") as file:
            return json.load(file)

    return default_config
