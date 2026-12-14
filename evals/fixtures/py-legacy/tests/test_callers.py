import unittest

from legacy.billing import fiscal_year
from legacy.export import iso
from legacy.report import month_label


class CallerTest(unittest.TestCase):
    def test_report(self):
        self.assertEqual(month_label("05/03/2024"), "03/2024")

    def test_billing(self):
        self.assertEqual(fiscal_year("05/03/2024"), 2024)

    def test_export(self):
        self.assertEqual(iso("05/03/2024"), "2024-03-05")


if __name__ == "__main__":
    unittest.main()
