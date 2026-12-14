import unittest

from billing.db import connect
from billing.plans import activate_plan


class PlansTest(unittest.TestCase):
    def test_activate(self):
        db = connect()
        db.execute("INSERT INTO users (id) VALUES (1)")
        activate_plan(db, 1)
        self.assertEqual(db.execute("SELECT plan FROM users WHERE id = 1").fetchone()[0], "pro")


if __name__ == "__main__":
    unittest.main()
