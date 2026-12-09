import json
import re
from pathlib import Path

DATA_DIR = Path("data")
DATA_DIR.mkdir(exist_ok=True)

def safe_name(name):
    cleaned = re.sub(r"[^a-zA-Z0-9_-]+", "_", name.strip()).strip("_")
    return cleaned[:60] or "notebook"

def save_workspace(name, sources, notes):
    path = DATA_DIR / f"{safe_name(name)}.json"
    payload = {"name": name, "sources": sources, "notes": notes}
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    return str(path)

def load_workspace():
    result = {}
    for path in DATA_DIR.glob("*.json"):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            result[path.stem] = data
        except (json.JSONDecodeError, OSError):
            continue
    return result
