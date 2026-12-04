import unittest

from datetime import date, datetime, timezone
from decimal import Decimal

from data_generator.record_generator import generate_payments


class TestGeneratePayments(unittest.TestCase):

    def setUp(self):
        self.org_id = "ORG_001"
        self.processing_date = date(2026, 11, 10)

        self.orders = [
            {
                "order_id": "ORG_001_ORD_0001",
                "org_id": "ORG_001",
                "order_status": "PENDING",
                "total_amount": Decimal("5000.00")
            },
            {
                "order_id": "ORG_001_ORD_0002",
                "org_id": "ORG_001",
                "order_status": "CONFIRMED",
                "total_amount": Decimal("12000.00")
            }
        ]

    def test_generate_correct_number_of_payments(self):
        payments = generate_payments(
            self.org_id, 5, self.orders, self.processing_date
        )
        self.assertEqual(len(payments), 5)

    def test_payment_ids_are_unique(self):
        payments = generate_payments(
            self.org_id, 5, self.orders, self.processing_date
        )
        payment_ids = [payment["payment_id"] for payment in payments]
        self.assertEqual(len(payment_ids), len(set(payment_ids)))

    def test_payment_ids_include_organisation_and_entity_code(self):
        payments = generate_payments(
            self.org_id, 3, self.orders, self.processing_date
        )
        for payment in payments:
            self.assertRegex(
                payment["payment_id"],
                r"^ORG_001_PAY_\d{4}$"
            )

    def test_payments_reference_valid_orders(self):
        payments = generate_payments(
            self.org_id, 5, self.orders, self.processing_date
        )
        order_ids = {order["order_id"] for order in self.orders}

        for payment in payments:
            self.assertIn(payment["order_id"], order_ids)

    def test_payment_amount_matches_order_total(self):
        payments = generate_payments(
            self.org_id, 5, self.orders, self.processing_date
        )
        order_amounts = {
            order["order_id"]: order["total_amount"]
            for order in self.orders
        }

        for payment in payments:
            self.assertEqual(
                payment["amount"],
                order_amounts[payment["order_id"]]
            )

    def test_payment_methods_are_valid(self):
        payments = generate_payments(
            self.org_id, 20, self.orders, self.processing_date
        )
        valid_methods = {
            "CARD", "BANK_TRANSFER", "USSD", "MOBILE_MONEY"
        }

        for payment in payments:
            self.assertIn(payment["payment_method"], valid_methods)

    def test_payment_statuses_are_valid(self):
        payments = generate_payments(
            self.org_id, 20, self.orders, self.processing_date
        )
        valid_statuses = {"PENDING", "SUCCESSFUL", "FAILED"}

        for payment in payments:
            self.assertIn(payment["payment_status"], valid_statuses)

    def test_transaction_references_are_unique(self):
        payments = generate_payments(
            self.org_id, 5, self.orders, self.processing_date
        )
        references = [
            payment["transaction_reference"] for payment in payments
        ]

        self.assertEqual(len(references), len(set(references)))

    def test_payment_dates_match_processing_date(self):
        payments = generate_payments(
            self.org_id, 3, self.orders, self.processing_date
        )
        expected_datetime = datetime.combine(
            self.processing_date,
            datetime.min.time(),
            tzinfo=timezone.utc
        )

        for payment in payments:
            self.assertEqual(payment["created_at"], expected_datetime)
            self.assertEqual(payment["updated_at"], expected_datetime)

    def test_reject_orders_from_another_organisation(self):
        invalid_orders = [
            {
                "order_id": "ORG_002_ORD_0001",
                "org_id": "ORG_002",
                "order_status": "PENDING",
                "total_amount": Decimal("5000.00")
            }
        ]

        with self.assertRaises(ValueError):
            generate_payments(
                self.org_id, 1, invalid_orders, self.processing_date
            )

    def test_reject_invalid_order_amount(self):
        invalid_orders = [
            {
                "order_id": "ORG_001_ORD_0001",
                "org_id": "ORG_001",
                "order_status": "PENDING",
                "total_amount": 5000.00
            }
        ]

        with self.assertRaises(ValueError):
            generate_payments(
                self.org_id, 1, invalid_orders, self.processing_date
            )

    def test_reject_invalid_processing_date(self):
        with self.assertRaises(ValueError):
            generate_payments(
                self.org_id, 1, self.orders, "2026-11-10"
            )

    def test_generate_zero_payments(self):
        payments = generate_payments(
            self.org_id, 0, self.orders, self.processing_date
        )
        self.assertEqual(payments, [])


if __name__ == "__main__":
    unittest.main()