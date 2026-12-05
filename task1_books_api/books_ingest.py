import os
import sqlite3
import requests

API_URL = "https://openlibrary.org/subjects/computer_security.json?limit=10"
DB_FILE = os.path.join(os.path.dirname(__file__), "books.db")


def fetch_books(url):
    """Fetch books JSON from the REST API and extract title, author, and year."""
    response = requests.get(url, timeout=10)
    response.raise_for_status()
    data = response.json()

    # Support either a direct list of books or Open Library's "works" wrapper
    raw_books = data if isinstance(data, list) else data.get("works", [])
    books = []

    for item in raw_books:
        title = item.get("title") or "Untitled"

        if item.get("author"):
            author = str(item["author"])
        elif item.get("authors"):
            names = [a.get("name", "Unknown") for a in item["authors"] if isinstance(a, dict)]
            author = ", ".join(names) if names else "Unknown"
        else:
            author = "Unknown"

        year = item.get("publication_year") or item.get("first_publish_year")
        publication_year = int(year) if isinstance(year, int) else None

        books.append((title.strip(), author.strip(), publication_year))

    return books


def save_to_db(books, db_file):
    """Create the books table if needed and insert records without duplicates."""
    with sqlite3.connect(db_file) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS books (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                author TEXT NOT NULL,
                publication_year INTEGER,
                UNIQUE(title, author, publication_year)
            )
        """)
        conn.executemany("""
            INSERT OR IGNORE INTO books (title, author, publication_year)
            VALUES (?, ?, ?)
        """, books)


def show_books(db_file):
    """Read and print all stored books from SQLite."""
    with sqlite3.connect(db_file) as conn:
        rows = conn.execute(
            "SELECT id, title, author, publication_year FROM books ORDER BY id ASC"
        ).fetchall()

    print(f"\n{'ID':<4} {'Title':<42} {'Author':<28} {'Year'}")
    print("-" * 82)
    for book_id, title, author, year in rows:
        year_text = str(year) if year is not None else "N/A"
        print(f"{book_id:<4} {title[:40]:<42} {author[:26]:<28} {year_text}")


if __name__ == "__main__":
    book_list = fetch_books(API_URL)
    save_to_db(book_list, DB_FILE)
    print(f"Fetched {len(book_list)} books and saved them to {DB_FILE}.")
    show_books(DB_FILE)
