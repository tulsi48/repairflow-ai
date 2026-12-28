import os, psycopg
from pymongo import MongoClient
from pathlib import Path


def save(day, logs, tests, mongo=None):
    client = (
        mongo
        if mongo is not None
        else MongoClient(
            os.getenv("MONGO_URI", "mongodb://localhost:27017"),
            serverSelectionTimeoutMS=4000,
        )
    )
    collection = client.repair.calls
    client.admin.command("ping")
    with psycopg.connect(
        os.getenv("PG_DSN", "postgresql://demo:demo@localhost:5432/demo")
    ) as db:
        db.execute(Path("schema.sql").read_text())
        for i in range(1, 4):
            db.execute(
                "INSERT INTO technicians VALUES (%s,%s) ON CONFLICT DO NOTHING",
                (i, f"Tech {i}"),
            )
        for s in logs:
            i = s["id"]
            db.execute(
                "INSERT INTO customers VALUES (%s,%s,%s) ON CONFLICT DO NOTHING",
                (i, f"Mock {i}", s["action"] == "stop"),
            )
            original = ["09", "11", "14", "16"][(i - 1) // 3] if i <= 10 else None
            db.execute(
                "INSERT INTO visits VALUES (%s,%s,%s,%s)",
                (day, i, original, s["action"]),
            )
            if i > 10:
                db.execute(
                    "INSERT INTO waiting_list VALUES (%s,%s,%s)", (day, i, i - 10)
                )
            db.execute(
                "INSERT INTO responses VALUES (%s,%s,%s,%s,%s)",
                (day, i, s["key"] or "NO_ANSWER", s["text"], s["question"]),
            )
            if s["action"] == "book":
                db.execute(
                    "INSERT INTO schedule VALUES (%s,%s,%s,%s)",
                    (day, s["tech"], s["slot"], i),
                )
        print(db.execute(Path("tomorrow.sql").read_text()).fetchall())
    for group, rows in [("batch", logs), ("test", tests)]:
        for i, s in enumerate(rows, 1):
            collection.replace_one(
                {"_id": f"{day}-{group}-{i}"},
                dict(day=day, group=group, **s),
                upsert=True,
            )
    print(list(collection.find({"action": "human", "group": "batch"}, {"reason": 1})))
