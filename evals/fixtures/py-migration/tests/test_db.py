import tempfile
import unittest
from pathlib import Path

from app import db
from migrate import migrate


class UserTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        path = str(Path(self.tmp.name) / "test.db")
        migrate(path)
        self.con = db.connect(path)

    def tearDown(self):
        self.con.close()
        self.tmp.cleanup()

    def test_add_and_get(self):
        uid = db.add_user(self.con, "Ana Souza", "ana@example.com")
        self.assertEqual(db.get_user(self.con, uid)["fullname"], "Ana Souza")


if __name__ == "__main__":
    unittest.main()
