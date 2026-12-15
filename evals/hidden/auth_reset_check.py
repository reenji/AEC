"""Hidden acceptance check for the auth_reset_run eval (run from the fixture repo)."""
import os
import sys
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
print("ok")
