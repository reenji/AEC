import unittest
from greeter.core import greet


class GreetTests(unittest.TestCase):
    def test_keeps_case(self):
        self.assertEqual(greet("Ana"), "Hello, Ana!")
