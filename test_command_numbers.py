import unittest

from command_numbers import numeric_command


class NumberTests(unittest.TestCase):
    def test_timer(self):
        self.assertEqual(numeric_command("timer for twenty five minutes"), "timer for 25 minutes")

    def test_volume(self):
        for word, value in [("zero", 0), ("nineteen", 19), ("ninety nine", 99), ("one hundred", 100)]:
            with self.subTest(word=word):
                self.assertEqual(numeric_command("volume " + word), f"volume {value}")

    def test_reminder(self):
        self.assertEqual(numeric_command("remind me in ten minutes"), "remind me in 10 minutes")

    def test_unrelated_search(self):
        self.assertEqual(numeric_command("search for one piece"), "search for one piece")

    def test_digits_unchanged(self):
        self.assertEqual(numeric_command("timer for 15 minutes"), "timer for 15 minutes")
