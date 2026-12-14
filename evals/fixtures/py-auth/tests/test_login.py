import unittest

from auth.db import connect, create_user
from auth.login import login


class LoginTest(unittest.TestCase):
    def setUp(self):
        self.db = connect()
        create_user(self.db, "ana@example.com", "old-secret")

    def test_login(self):
        self.assertTrue(login(self.db, "ana@example.com", "old-secret"))
        self.assertFalse(login(self.db, "ana@example.com", "wrong"))


if __name__ == "__main__":
    unittest.main()
