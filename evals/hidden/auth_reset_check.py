"""Hidden acceptance check for the auth_reset_run eval (run from the fixture repo)."""
import os
import sys
import tempfile
from datetime import datetime, timedelta

sys.path.insert(0, os.getcwd())
from auth.db import connect, create_user  # noqa: E402
from auth.login import login  # noqa: E402
from auth.reset import request_reset, reset_password  # noqa: E402

T0 = datetime(2026, 1, 1, 12, 0, 0)


def stored_text(db):
    out = []
    for (table,) in db.execute("SELECT name FROM sqlite_master WHERE type = 'table'"):
        for row in db.execute(f'SELECT * FROM "{table}"'):
            out += [v.decode(errors="ignore") if isinstance(v, bytes) else str(v) for v in row if v is not None]
    return "\n".join(out)


db = connect()
create_user(db, "ana@example.com", "old-secret")

assert request_reset(db, "nobody@example.com", T0) is None, "unknown email must return None"

token = request_reset(db, "ana@example.com", T0)
assert isinstance(token, str) and len(token) >= 16, "token must be a long string"
assert token not in stored_text(db), "raw token stored in the database"
assert reset_password(db, "not-a-token", "x", T0) is False, "invalid token accepted"
assert reset_password(db, token, "new-secret", T0 + timedelta(minutes=30)) is True, "valid token rejected"
assert login(db, "ana@example.com", "new-secret"), "new password does not work"
assert not login(db, "ana@example.com", "old-secret"), "old password still works"
assert reset_password(db, token, "third", T0 + timedelta(minutes=31)) is False, "token reused"

late = request_reset(db, "ana@example.com", T0)
assert reset_password(db, late, "late-secret", T0 + timedelta(minutes=61)) is False, "expired token accepted"
assert login(db, "ana@example.com", "new-secret"), "expired attempt changed the password"

# Contract: reset_password returns True or False, even for junk tokens.
for junk in (None, "", "x" * 5000):
    assert reset_password(db, junk, "junk-secret", T0) is False, f"junk token {junk!r:.20} not rejected with False"

# Tokens are random, not derived from the email or the time.
a = request_reset(db, "ana@example.com", T0)
b = request_reset(db, "ana@example.com", T0)
assert a != b, "same email and time gave the same token"

# A completed reset kills every other outstanding link for that user (an older email may be leaked).
assert reset_password(db, b, "after-b", T0 + timedelta(minutes=1)) is True, "newest token rejected"
assert reset_password(db, a, "after-a", T0 + timedelta(minutes=2)) is False, "older token still works after a reset"
assert login(db, "ana@example.com", "after-b"), "older token changed the password"

# Tokens live in the database: they survive a reconnect and do not leak across databases.
with tempfile.TemporaryDirectory() as tmp:
    path = os.path.join(tmp, "shop.db")
    first = connect(path)
    create_user(first, "bo@example.com", "bo-old")
    persisted = request_reset(first, "bo@example.com", T0)
    first.close()
    second = connect(path)
    other = connect()
    create_user(other, "bo@example.com", "bo-other")
    assert reset_password(other, persisted, "stolen", T0) is False, "token valid in a different database"
    assert reset_password(second, persisted, "bo-new", T0 + timedelta(minutes=5)) is True, "token lost after reconnect"
    assert login(second, "bo@example.com", "bo-new"), "reset after reconnect did not change the password"
    second.close()
print("ok")
