import unittest
from catalog.tax import price_with_tax


class TaxTests(unittest.TestCase):
    def test_adds_tax(self):
        self.assertEqual(price_with_tax(100, 0.1), 110.0)
