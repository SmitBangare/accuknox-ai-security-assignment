import argparse
import sqlite3
import sys

import requests

URL = "https://openlibrary.org/search.json?q=python&limit=10"


def get_books(url):
    try:
        r = requests.get(url, timeout=15)
        r.raise_for_status()
        data = r.json()
    except requests.RequestException as e:
        sys.exit(f"API request failed: {e}")
    except ValueError:
        sys.exit("API did not return valid JSON.")

    # open library keeps results under "docs", a plain list also works
    rows = data.get("docs", []) if isinstance(data, dict) else data
    if not isinstance(rows, list):
        sys.exit("Unexpected API response.")

    books = []
    for row in rows:
        if not isinstance(row, dict):
            continue
        title = (row.get("title") or "").strip()
        if not title:
            continue
        author = row.get("author") or row.get("author_name")
        if isinstance(author, list):
            author = ", ".join(author) if author else None
        year = row.get("publication_year") or row.get("first_publish_year")
        try:
            year = int(year) if year is not None else None
        except (TypeError, ValueError):
            year = None
        books.append((title, author, year))
    return books


def save_books(books, db):
    conn = sqlite3.connect(db)
    with conn:
        conn.execute("""CREATE TABLE IF NOT EXISTS books (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            author TEXT,
            publication_year INTEGER,
            UNIQUE(title, author, publication_year))""")
        before = conn.total_changes
        # INSERT OR IGNORE = duplicates are skipped, safe to re-run
        conn.executemany(
            "INSERT OR IGNORE INTO books (title, author, publication_year) VALUES (?, ?, ?)",
            books)
        added = conn.total_changes - before
    conn.close()
    return added


def show_books(db):
    conn = sqlite3.connect(db)
    rows = conn.execute(
        "SELECT title, author, publication_year FROM books "
        "ORDER BY publication_year IS NULL, publication_year, title LIMIT 15").fetchall()
    total = conn.execute("SELECT COUNT(*) FROM books").fetchone()[0]
    conn.close()
    print(f"\n{'Title':<55} {'Author':<28} Year")
    print("-" * 92)
    for title, author, year in rows:
        print(f"{title[:54]:<55} {(author or '-')[:27]:<28} {year or '-'}")
    print(f"\nShowing {len(rows)} of {total} books stored in {db}")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--url", default=URL)
    p.add_argument("--db", default="books.db")
    args = p.parse_args()

    books = get_books(args.url)
    print(f"Fetched {len(books)} books from the API.")
    added = save_books(books, args.db)
    print(f"Inserted {added} new rows, {len(books) - added} duplicates skipped.")
    show_books(args.db)


if __name__ == "__main__":
    main()
