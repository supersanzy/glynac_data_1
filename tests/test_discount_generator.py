import unittest
from datetime import date
from decimal import Decimal

from data_generator.record_generator import generate_discounts


class TestGenerateDiscounts(unittest.TestCase):

    def setUp(self):
        self.org_id = "ORG_001"
        self.processing_date = date(2026, 11, 10)

    def test_generate_correct_number_of_discounts(self):
        discounts = generate_discounts(
            self.org_id, 5, self.processing_date
        )

        self.assertEqual(len(discounts), 5)

    def test_discount_ids(self):
        discounts = generate_discounts(
            self.org_id, 3, self.processing_date
        )

        expected_ids = [
            "ORG_001_DISC_0001",
            "ORG_001_DISC_0002",
            "ORG_001_DISC_0003"
        ]

        actual_ids = [discount["discount_id"] for discount in discounts]

        self.assertEqual(actual_ids, expected_ids)

    def test_discount_ids_are_unique(self):
        discounts = generate_discounts(
            self.org_id, 5, self.processing_date
        )

        discount_ids = [
            discount["discount_id"] for discount in discounts
        ]

        self.assertEqual(len(discount_ids), len(set(discount_ids)))

    def test_discount_percentage_uses_decimal(self):
        discounts = generate_discounts(
            self.org_id, 5, self.processing_date
        )

        for discount in discounts:
            self.assertIsInstance(
                discount["discount_percentage"],
                Decimal
            )

    def test_discount_percentage_is_valid(self):
        discounts = generate_discounts(
            self.org_id, 5, self.processing_date
        )

        for discount in discounts:
            self.assertGreater(discount["discount_percentage"], 0)
            self.assertLessEqual(discount["discount_percentage"], 100)

    def test_discount_validity_dates(self):
        discounts = generate_discounts(
            self.org_id, 5, self.processing_date
        )

        for discount in discounts:
            self.assertLessEqual(
                discount["valid_from"],
                discount["valid_until"]
            )

    def test_active_status_matches_processing_date(self):
        discounts = generate_discounts(
            self.org_id, 5, date(2026, 11, 10)
        )

        for discount in discounts:
            expected_status = (
                discount["valid_from"]
                <= date(2026, 11, 10)
                <= discount["valid_until"]
            )

            self.assertEqual(discount["is_active"], expected_status)

    def test_incremental_discount_generation(self):
        discounts = generate_discounts(
            self.org_id,
            2,
            date(2026, 11, 15),
            start_number=6
        )

        self.assertEqual(
            discounts[0]["discount_id"],
            "ORG_001_DISC_0006"
        )

        self.assertEqual(
            discounts[-1]["discount_id"],
            "ORG_001_DISC_0007"
        )

    def test_future_discount_is_not_active(self):
        discounts = generate_discounts(
            self.org_id, 1, date(2026, 11, 10),
            start_number=6
        )

        self.assertFalse(discounts[0]["is_active"])

    def test_zero_discounts(self):
        discounts = generate_discounts(
            self.org_id, 0, self.processing_date
        )

        self.assertEqual(discounts, [])


if __name__ == "__main__":
    unittest.main()