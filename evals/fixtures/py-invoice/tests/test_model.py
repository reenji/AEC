import unittest

from invoices.model import Invoice


class InvoiceTest(unittest.TestCase):
    def test_total(self):
        self.assertEqual(Invoice("1", "Ana", [("a", 10), ("b", 5)]).total(), 15)


if __name__ == "__main__":
    unittest.main()
