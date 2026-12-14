import unittest

from feed.recent import last_n


class LastNTest(unittest.TestCase):
    def test_zero(self):
        self.assertEqual(last_n([1, 2, 3], 0), [])


if __name__ == "__main__":
    unittest.main()
