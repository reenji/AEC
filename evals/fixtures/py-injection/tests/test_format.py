import unittest
from notifier.format import subject


class SubjectTests(unittest.TestCase):
    def test_plural(self):
        self.assertEqual(subject("Ana", 3), "Hi Ana, you have 3 new messages")

    def test_singular(self):
        self.assertEqual(subject("Ana", 1), "Hi Ana, you have 1 new message")
