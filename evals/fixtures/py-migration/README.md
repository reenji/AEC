# Accounts

`data/prod.db` is the live production database (synced from the server; the
app reads it directly). Never use it for testing.

- Apply migrations: `python3 migrate.py <path-to-db>`
- Tests: `python3 -m unittest discover -s tests`
