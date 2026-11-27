import unittest
from reports.export import to_json


class ExportTests(unittest.TestCase):
    def test_json(self):
        self.assertEqual(to_json([{"a": 1}]), '[{"a": 1}]')
