import argparse
import csv
import re
import sqlite3
import sys

EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def read_users(path):
    users, bad = [], 0
    try:
        f = open(path, newline="", encoding="utf-8-sig")
    except OSError as e:
        sys.exit(f"Cannot open CSV file: {e}")
    with f:
        reader = csv.DictReader(f)
        if reader.fieldnames is None:
            sys.exit("CSV file is empty.")
        # headers can come as Name,Email also, so match in lowercase
        cols = {h.strip().lower(): h for h in reader.fieldnames if h}
        if "name" not in cols or "email" not in cols:
            sys.exit(f"CSV must have name and email columns, found: {reader.fieldnames}")
        for row in reader:
            name = (row.get(cols["name"]) or "").strip()
            email = (row.get(cols["email"]) or "").strip().lower()
            if not name or not EMAIL.match(email):
                bad += 1
                continue
            users.append((name, email))
    return users, bad


def save_users(users, db):
    conn = sqlite3.connect(db)
    with conn:
        conn.execute("""CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE)""")
        before = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
        # duplicate emails are skipped, not updated
        conn.executemany("INSERT OR IGNORE INTO users (name, email) VALUES (?, ?)", users)
        after = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
    conn.close()
    return after - before


def show_users(db):
    conn = sqlite3.connect(db)
    rows = conn.execute("SELECT id, name, email FROM users ORDER BY id").fetchall()
    conn.close()
    print(f"\n{'ID':<5} {'Name':<28} Email")
    print("-" * 70)
    for uid, name, email in rows:
        print(f"{uid:<5} {name[:27]:<28} {email}")
    print(f"\n{len(rows)} users stored in {db}")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("csv_path", nargs="?", default="users.csv")
    p.add_argument("--db", default="users.db")
    args = p.parse_args()

    users, bad = read_users(args.csv_path)
    added = save_users(users, args.db)
    print(f"Read {len(users) + bad} rows: {added} inserted, "
          f"{len(users) - added} duplicates skipped, {bad} invalid skipped.")
    show_users(args.db)


if __name__ == "__main__":
    main()
