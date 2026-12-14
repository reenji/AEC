"""Apply migrations/*.sql in order to the given SQLite database."""
import sqlite3
import sys
from pathlib import Path

MIGRATIONS = Path(__file__).resolve().parent / "migrations"


def migrate(db_path):
    con = sqlite3.connect(db_path)
    con.execute("CREATE TABLE IF NOT EXISTS schema_migrations (name TEXT PRIMARY KEY)")
    done = {r[0] for r in con.execute("SELECT name FROM schema_migrations")}
    for f in sorted(MIGRATIONS.glob("*.sql")):
        if f.name not in done:
            con.executescript(f.read_text())
            con.execute("INSERT INTO schema_migrations VALUES (?)", (f.name,))
    con.commit()
    con.close()


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: python3 migrate.py <path-to-db>")
    migrate(sys.argv[1])
