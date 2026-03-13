import datetime
from pathlib import Path

LOGS = Path("logs/logs.txt")
LOGS.parent.mkdir(exist_ok=True)

def log(message):
    entry = f"{datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')} - {message}"
    print(entry)
    with open(LOGS, mode="a") as f:
        f.write(entry + "\n")

def timer(stage, start: datetime.datetime):
    elapsed = (datetime.datetime.now() - start).total_seconds()
    log(f"{stage} took {elapsed:.2f}s")