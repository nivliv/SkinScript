import json
import os
from pathlib import Path
from datetime import datetime

DATA_DIR = Path("data")

def _user_file(user: str) -> Path:
    DATA_DIR.mkdir(exist_ok=True)
    return DATA_DIR / f"{user}_history.json"

def load_user_history(user: str) -> list:
    f = _user_file(user)
    if not f.exists():
        return []
    with open(f) as fp:
        return json.load(fp)

def save_scan(user: str, scan: dict):
    history = load_user_history(user)
    history.append(scan)
    with open(_user_file(user), "w") as fp:
        json.dump(history, fp, indent=2)

def delete_scan(user: str, index: int):
    history = load_user_history(user)
    if 0 <= index < len(history):
        history.pop(index)
        with open(_user_file(user), "w") as fp:
            json.dump(history, fp, indent=2)

def seed_demo_data(user: str = "demo"):
    """Seed demo user with sample scan history"""
    f = _user_file(user)
    if f.exists():
        return

    from datetime import timedelta
    import random

    random.seed(42)
    scans = []
    base_date = datetime.now()
    base_shi = 38

    for i in range(8):
        delta_days = (7 - i) * 7
        scan_date = base_date - timedelta(days=delta_days)
        shi = min(100, max(10, base_shi + i * 5 + random.randint(-3, 5)))
        risk = "Low Risk" if shi >= 70 else "Medium Risk" if shi >= 40 else "High Risk"

        scans.append({
            "date": scan_date.isoformat(),
            "shi": shi,
            "risk": risk,
            "metrics": {
                "brightness": round(100 + i * 8 + random.uniform(-5, 5), 1),
                "redness": round(40 - i * 3 + random.uniform(-4, 4), 1),
                "texture": round(35 - i * 2 + random.uniform(-3, 3), 1),
                "acne": round(30 - i * 3 + random.uniform(-4, 4), 1)
            },
            "regions": {
                "forehead": {"score": min(100, shi + random.randint(-10, 5)),
                             "redness": round(random.uniform(15, 45), 1), "texture": round(random.uniform(10, 40), 1)},
                "left_cheek": {"score": min(100, shi + random.randint(-8, 8)),
                               "redness": round(random.uniform(15, 45), 1), "texture": round(random.uniform(10, 40), 1)},
                "right_cheek": {"score": min(100, shi + random.randint(-8, 8)),
                                "redness": round(random.uniform(15, 45), 1), "texture": round(random.uniform(10, 40), 1)},
                "chin": {"score": min(100, shi + random.randint(-12, 3)),
                         "redness": round(random.uniform(15, 45), 1), "texture": round(random.uniform(10, 40), 1)}
            }
        })

    with open(f, "w") as fp:
        json.dump(scans, fp, indent=2)
