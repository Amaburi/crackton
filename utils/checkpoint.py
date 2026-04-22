import json
import os

CHECKPOINT_FILE = "checkpoint.json"

def save_checkpoint(target_hash: str, offset: int, wordlist_path: str, stats: dict = None):
    data = {
        "target_hash": target_hash,
        "offset": offset,
        "wordlist": wordlist_path,
        "stats": stats or {}
    }
    with open(CHECKPOINT_FILE, "w") as f:
        json.dump(data, f)

def load_checkpoint(target_hash: str):
    if not os.path.exists(CHECKPOINT_FILE):
        return None
    try:
        with open(CHECKPOINT_FILE, "r") as f:
            data = json.load(f)
            if data.get("target_hash") == target_hash:
                return data
    except Exception:
        pass
    return None

def clear_checkpoint():
    if os.path.exists(CHECKPOINT_FILE):
        os.remove(CHECKPOINT_FILE)
