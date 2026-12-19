"""Regression cases for common formats and dangerous false positives."""
from decimal import Decimal
import unittest

from salary import parse_salary


# Simple artificial rates keep the expected amounts easy to check by hand.
RATES = {k: Decimal(v) for k, v in {
    "UZS": "1", "USD": "12500.50", "RUB": "150", "EUR": "14000"
}.items()}


class SalaryTests(unittest.TestCase):
    def test_amounts_and_ranges(self):
        cases = {
            "3.000.000 dan 10.000.000 gacha": 6_500_000,
            "3 000 000 – 6 000 000 so‘m": 4_500_000,
            "3,500,000 UZS": 3_500_000,
            "2,5–3 mln soÆm": 2_750_000,
            "1 mln 200 ming": 1_200_000,
            "5 млн сум": 5_000_000,
            "3.000.000 mln": 3_000_000,
            "3.000.000-3.000.001": 3_000_001,
            "2.5 mln + 1 mln yoqilg'i + bonus": 2_500_000,
            "3 mln dan bonuslar bilan 8 mln gacha": 3_000_000,
            "500$-1500$": 12_500_500,
            "Up to 1,500 USD": 18_750_750,
            "700–800 yevro": 10_500_000,
            "66.000 p - 140.000 p": 15_450_000,
            "Kunlik: 2500 rubl | Oylik: 60.000 - 85.000 rubl": 10_875_000,
            "$60,000 - $84,000 per year": 75_003_000,
        }
        for text, expected in cases.items():
            with self.subTest(text=text):
                self.assertEqual(parse_salary(text, RATES), (expected, "reported"))

    def test_unusable_offers(self):
        for reason, examples in {
            "empty": ["", "   ", "N/A", "Not specified"],
            "negotiable": ["Kelishiladi", "Suhbat asosida", "Negotiable"],
            "nonmonthly": ["Kunlik 100$", "5 mln haftalik", "$100/hour", "2500 rubles per day"],
            "outlier": ["2.500", "0", "900,000,000 UZS", "100,000 USD"],
            "ambiguous": ["????", "20% + bonus", "3 mln so'm - $500",
                          "3 mln - 5 mln yoki 7 mln", "8 mln - 2 mln", "20% bonus 5 mln"],
        }.items():
            for text in examples:
                with self.subTest(text=text):
                    self.assertEqual(parse_salary(text, RATES), (None, reason))


if __name__ == "__main__":
    unittest.main()
