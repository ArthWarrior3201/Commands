from datetime import datetime
import unittest

from commands.sky import selected_theme, themes


class SeasonalTheme(unittest.TestCase):
    def test_local_clock_boundary(self):
        before = datetime(2026, 12, 31, 18, 56, 59)
        cutoff = datetime(2026, 12, 31, 18, 57)
        self.assertEqual(selected_theme(None, before), "Christmas")
        self.assertEqual(selected_theme("Rainbow", before), "Rainbow")
        self.assertIn("Christmas", themes(before))
        self.assertEqual(themes(cutoff), ["Rainbow", "Hacker"])
        self.assertEqual(selected_theme("Christmas", cutoff), "Rainbow")
        self.assertEqual(selected_theme("Hacker", cutoff), "Hacker")
        self.assertEqual(selected_theme(None, datetime(2027, 12, 25)), "Rainbow")
