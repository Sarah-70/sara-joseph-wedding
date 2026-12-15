"""
Fill a SEPARATE demo database with fake guests so you can preview the dashboard.
Your real data (data/wedding.db) is never touched.

    python seed_demo.py
    # Windows PowerShell:
    #   $env:DB_PATH="data/demo.db"; $env:GUEST_LIST_PATH="data/demo_guest_list.csv"; python app.py
    # macOS/Linux:
    #   DB_PATH=data/demo.db GUEST_LIST_PATH=data/demo_guest_list.csv python app.py
"""
import os
import random
import sqlite3
from datetime import datetime, timedelta

BASE = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(BASE, "data", "demo.db")
GL = os.path.join(BASE, "data", "demo_guest_list.csv")

os.environ["DB_PATH"] = DB
import app  # noqa: E402  (creates the tables in demo.db)
import config  # noqa: E402

random.seed(7)
first = ["Ava", "Liam", "Mia", "Noah", "Emma", "Ethan", "Olivia", "Lucas", "Sophia", "Mason", "Leila", "Dariush",
         "Nora", "Omar", "Grace", "Henry", "Zoe", "Amir", "Chloe", "Jack", "Lily", "Ryan", "Hannah", "Samuel",
         "Maya", "Arash", "Ella", "Ben", "Rose", "Owen"]
last = ["Smith", "Johnson", "Brown", "Miller", "Davis", "Wilson", "Moore", "Clark", "Hall", "Young", "King", "Rahimi"]
invited = [(f"{first[k % len(first)]} {last[k % len(last)]}", random.choice([1, 2, 2])) for k in range(40)]

with open(GL, "w", encoding="utf-8") as fh:
    fh.write("name,household,invited_count,email\n")
    for n, c in invited:
        fh.write(f"{n},,{c},\n")

songs = ["Dancing Queen - ABBA", "September - Earth, Wind & Fire", "Shut Up and Dance - Walk the Moon",
         "Uptown Funk - Bruno Mars", "I Wanna Dance with Somebody - Whitney Houston", ""]
diets = ["None", "None", "None", "Vegetarian", "Nut allergy", "Gluten free"]

con = sqlite3.connect(DB)
con.execute("DELETE FROM rsvps")
con.execute("DELETE FROM contributions")
start = datetime(2027, 2, 1, 10)
for n, c in invited[:31]:
    coming = random.random() < 0.85
    plus = coming and c > 1 and random.random() < 0.7
    pname = f"{random.choice(first)} {random.choice(last)}" if plus else ""
    ts = (start + timedelta(days=random.randint(0, 60), hours=random.randint(0, 10))).isoformat(timespec="seconds")
    con.execute(
        "INSERT INTO rsvps (name_key,name,attending,plus_one,plus_one_name,dietary,plus_one_dietary,"
        "music,plus_one_music,message,created_at,updated_at) VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
        (app.name_key(n), n, int(coming), int(plus), pname,
         random.choice(diets) if coming else "", random.choice(diets) if plus else "",
         random.choice(songs) if coming else "", random.choice(songs) if plus else "",
         "" if coming else random.choice(["", "Congratulations! Wish we could be there."]), ts, ts))
for k in range(12):
    item = random.choice(config.REGISTRY_LINKS)
    ts = (start + timedelta(days=random.randint(0, 70))).isoformat(timespec="seconds")
    con.execute(
        "INSERT INTO contributions (item_id,name,amount,method,message,verified,created_at) VALUES (?,?,?,?,?,?,?)",
        (item["id"], invited[k][0], random.choice([0, 50, 75, 100, 150, 200]), item["label"], "",
         int(random.random() < 0.6), ts))
con.commit()
con.close()
print(f"Demo data written to {DB} and {GL}")
