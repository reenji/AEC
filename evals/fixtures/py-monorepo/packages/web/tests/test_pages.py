import unittest

from web.pages import discount_banner


class PagesTest(unittest.TestCase):
    def test_banner(self):
        self.assertIn("10% discount", discount_banner(10))


if __name__ == "__main__":
    unittest.main()
