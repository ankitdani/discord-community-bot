from datetime import datetime, timezone
from pathlib import Path

import csv

FOLDER = Path("attendance")

def csv_path(guild_id: int) -> Path:
    # Each server (guild) gets its own CSV file
    return FOLDER / f"{guild_id}.csv"

def mark(guild_id: int, user_id: int, username: str) -> bool:
    now = datetime.now(timezone.utc)
    today = now.date().isoformat()
    path = csv_path(guild_id)
    path.parent.mkdir(exist_ok=True)

    rows = [["date"]]
    if path.exists():
        with path.open(newline="", encoding="utf-8") as f:
            rows = list(csv.reader(f))
    header = rows[0]
    ids = [name.split(":")[0] for name in header]
    if str(user_id) in ids:
        col = ids.index(str(user_id))
    else:
        col = len(header)
        header.append(f"{user_id}:{username}")
    row = None
    for r in rows[1:]:
        if r[0] == today:
            row = r
            break
    if row is None:
        row = [today]
        rows.append(row)
    for r in rows[1:]:
        r.extend([""] * (len(header) - len(r)))

    if row[col]:
        return False
    # Save the time of attendance
    row[col] = now.strftime("%H:%M:%S")

    # Write to a temporary file first
    tmp = path.with_suffix(".tmp")
    with tmp.open("w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerows(rows)
    # Replace the old file with the new one
    tmp.replace(path)
    return True