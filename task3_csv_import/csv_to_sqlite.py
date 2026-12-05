import csv
import os
import sqlite3

BASE_DIR = os.path.dirname(__file__)
CSV_FILE = os.path.join(BASE_DIR, "users.csv")
DB_FILE = os.path.join(BASE_DIR, "users.db")


def read_users_csv(csv_file):
    """Read and validate (name, email) records from a CSV file."""
    valid_users = []
    skipped = 0

    with open(csv_file, mode="r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        for row in reader:
            name = (row.get("name") or "").strip()
            email = (row.get("email") or "").strip().lower()

            if not name or "@" not in email or "." not in email:
                skipped += 1
                continue

            valid_users.append((name, email))

    return valid_users, skipped


def insert_users(users, db_file):
    """Create the users table if needed and insert unique user rows."""
    with sqlite3.connect(db_file) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE
            )
        """)
        conn.executemany("""
            INSERT OR IGNORE INTO users (name, email)
            VALUES (?, ?)
        """, users)


def show_users(db_file):
    """Print all stored users from SQLite."""
    with sqlite3.connect(db_file) as conn:
        rows = conn.execute("SELECT id, name, email FROM users ORDER BY id ASC").fetchall()

    print(f"\n{'ID':<4} {'Name':<20} {'Email'}")
    print("-" * 55)
    for user_id, name, email in rows:
        print(f"{user_id:<4} {name:<20} {email}")


if __name__ == "__main__":
    users_list, skipped_count = read_users_csv(CSV_FILE)
    insert_users(users_list, DB_FILE)
    print(f"Processed {len(users_list)} valid rows into {DB_FILE}.")
    print(f"Skipped {skipped_count} invalid rows.")
    show_users(DB_FILE)
