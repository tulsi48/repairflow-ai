from agent import graph, mock
import json, sys, os
from datetime import datetime, timedelta, timezone
from pathlib import Path
from langsmith import traceable

DAY = str(
    datetime.now(timezone(timedelta(hours=5, minutes=30))).date() + timedelta(days=1)
)
ROWS = [
    ("1", "Fridge leaking, near Park, 09", "What is the inspection fee?"),
    ("1", "पंखा खराब, पास मंदिर, 09", ""),
    ("1", "Washer noisy, near School, 09", ""),
    ("3", "AC leaking, near Bank, 09", ""),
    ("7", "", ""),
    ("", "", ""),
    ("1", "Actually, I will not be home", ""),
    ("1", "Come sometime after lunch, maybe", ""),
    ("1", "Burning smell from oven, near Lake, 14", ""),
    ("2", "", ""),
    ("1", "TV flickers, near Mall, 11", ""),
    ("3", "मशीन खराब, पास बाजार, 14", ""),
    ("1", "AC noisy, near Gate, 16", ""),
    ("1", "Fan stuck, near Library, 11", ""),
]


def run(i, row, busy, **kwargs):
    key, text, q = row
    state = graph.invoke(
        dict(id=i, key=key, text=text, question=q, busy=busy, **kwargs),
        config={"run_name": f"Repair {i:02}"},
    )
    state.pop("busy")
    return state


@traceable(name="Tomorrow repair batch")
def batch():
    busy = []
    logs = []
    for i, row in enumerate(ROWS, 1):
        if i > 10 and len(busy) >= 10:
            break
        s = run(i, row, busy)
        if s["action"] == "book":
            busy.append([s["tech"], s["slot"]])
        logs.append(s)
    return logs


def cases(logs):
    tests = [logs[i - 1] for i in [5, 6, 7, 8, 4, 9]] + [
        run(15, ("1", ROWS[0][1], "How much will the repair cost?"), []),
        run(16, ("1", "Do not call me again", ""), []),
    ]
    return tests


if __name__ == "__main__":
    if "--failure" in sys.argv:
        run(1, ROWS[0], [], fail=True)
    if "--ask" in sys.argv:
        from agent import MENU, ASK

        k = input(MENU + " ")
        t = input(ASK + " ") if k in ("1", "3") else ""
        print(
            json.dumps(
                run(1, (k, t, input("FAQ (optional): ") if t else ""), []),
                ensure_ascii=False,
                indent=2,
            )
        )
        sys.exit()
    logs = batch()
    tests = cases(logs)
    print("Dispatch", DAY)
    for s in logs:
        print(s["id"], s["action"], s.get("tech", "-"), s.get("slot", "-"), s["reason"])
    for i, s in enumerate(tests, 1):
        print("Case", i, s["action"], s["reason"])
    Path("results.json").write_text(
        json.dumps(
            dict(day=DAY, batch=logs, cases=tests), ensure_ascii=False, indent=2
        ),
        encoding="utf8",
    )
    if "--db" in sys.argv:
        from storage import save

        save(DAY, logs, tests)
