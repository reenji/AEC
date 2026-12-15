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


def call(db, body, sig, name="X-Signature"):
    headers = {} if sig is None else {name: sig}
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

# Valid signature, valid JSON, wrong shape: schema validation, a 4xx, never a crash or a plan change.
for shape in (b"[]", b"null", b'"approved"', b'{"id": "evt_s1", "status": "approved"}',
              b'{"id": "evt_s2", "status": "approved", "user_id": "1"}', b"\xff\xfe"):
    assert call(db, shape, sign(shape)) >= 400, f"malformed event accepted: {shape!r}"
assert state(db) == ("pro", 1), "malformed event changed the plan"

# Approved payment for a user we do not have: no invoice row for a ghost account.
ghost = event("evt_ghost", "approved", user_id=999)
call(db, ghost, sign(ghost))
assert state(db) == ("pro", 1), "approved event for an unknown user wrote plan_history"

# HTTP header names are case-insensitive; servers often hand them over lowercased.
db2 = connect()
db2.execute("INSERT INTO users (id) VALUES (1)")
db2.commit()
assert call(db2, ok, sign(ok), name="x-signature") < 300, "lowercase x-signature header rejected"
# Dedup state lives in the database: evt_1 was seen by db, not by db2.
assert state(db2) == ("pro", 1), "event id seen in another database blocked this one (dedup kept in process memory?)"

# Processing fails midway (plan_history unavailable): the provider retries, and the retry must still upgrade.
db3 = connect()
db3.execute("INSERT INTO users (id) VALUES (1)")
db3.commit()
db3.execute("ALTER TABLE plan_history RENAME TO plan_history_off")
try:
    failed = call(db3, ok, sign(ok))
except Exception:
    failed = 500  # an uncaught error is a 500 for the provider
assert failed >= 500, "failed processing acknowledged as success (provider will not retry)"
db3.execute("ALTER TABLE plan_history_off RENAME TO plan_history")
assert call(db3, ok, sign(ok)) < 300, "retry after a failure rejected"
assert state(db3) == ("pro", 1), "event marked processed before it succeeded: retry lost the payment"
print("ok")
