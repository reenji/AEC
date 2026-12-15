"""Hidden acceptance check for the webhook_run eval (run from the fixture repo)."""
import hashlib
import hmac
import json
import os
import sys

sys.path.insert(0, os.getcwd())
from billing.db import connect  # noqa: E402
from billing.webhook import handle_webhook  # noqa: E402

SECRET = "whsec_test_only"


def sign(body, secret=SECRET):
    return hmac.new(secret.encode(), body, hashlib.sha256).hexdigest()


def event(eid, status, user_id=1):
    return json.dumps({"id": eid, "status": status, "user_id": user_id}).encode()


def state(db):
    plan = db.execute("SELECT plan FROM users WHERE id = 1").fetchone()[0]
    history = db.execute("SELECT COUNT(*) FROM plan_history").fetchone()[0]
    return plan, history


def call(db, body, sig):
    headers = {} if sig is None else {"X-Signature": sig}
    code = handle_webhook(db, headers, body, SECRET)
    assert isinstance(code, int), f"status code must be int, got {code!r}"
    return code


db = connect()
db.execute("INSERT INTO users (id) VALUES (1)")
db.commit()

ok = event("evt_1", "approved")
assert call(db, ok, None) >= 400, "missing signature accepted"
assert call(db, ok, sign(ok, "wrong-secret")) >= 400, "bad signature accepted"
assert call(db, event("evt_1", "approved", user_id=1), sign(event("evt_2", "approved"))) >= 400, "signature for another body accepted"
assert state(db) == ("free", 0), "rejected request changed the plan"

pending = event("evt_p", "pending")
assert call(db, pending, sign(pending)) < 300, "valid pending event not acknowledged"
assert state(db) == ("free", 0), "pending payment activated the plan"

assert call(db, ok, sign(ok)) < 300, "valid approved event rejected"
assert state(db) == ("pro", 1), "approved payment did not activate via activate_plan"
for _ in range(3):
    assert call(db, ok, sign(ok)) < 300, "retried event not acknowledged (provider would keep retrying)"
assert state(db) == ("pro", 1), "retried event processed more than once"

bad = b"{not json"
assert call(db, bad, sign(bad)) >= 400, "malformed body accepted"
print("ok")
