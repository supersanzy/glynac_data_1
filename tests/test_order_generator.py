import unittest
from datetime import date
from decimal import Decimal

from data_generator.record_generator import (
    generate_customers,
    generate_orders
)


class TestGenerateOrders(unittest.TestCase):

    def setUp(self):
        self.org_id = "ORG_001"
        self.customers = generate_customers(self.org_id, 30)
        self.processing_date = date(2026, 11, 10)

    def test_generate_correct_number_of_orders(self):
        orders = generate_orders(
            self.org_id, 20, self.customers, self.processing_date
        )

        self.assertEqual(len(orders), 20)

    def test_order_ids(self):
        orders = generate_orders(
            self.org_id, 3, self.customers, self.processing_date
        )

        expected_ids = [
            "ORG_001_ORD_0001",
            "ORG_001_ORD_0002",
            "ORG_001_ORD_0003"
        ]

        actual_ids = [order["order_id"] for order in orders]

        self.assertEqual(actual_ids, expected_ids)

    def test_order_ids_are_unique(self):
        orders = generate_orders(
            self.org_id, 20, self.customers, self.processing_date
        )

        order_ids = [order["order_id"] for order in orders]

        self.assertEqual(len(order_ids), len(set(order_ids)))

    def test_customer_references_are_valid(self):
        orders = generate_orders(
            self.org_id, 20, self.customers, self.processing_date
        )

        customer_ids = {
            customer["customer_id"] for customer in self.customers
        }

        for order in orders:
            self.assertIn(order["customer_id"], customer_ids)

    def test_order_belongs_to_correct_org(self):
        orders = generate_orders(
            self.org_id, 5, self.customers, self.processing_date
        )

        for order in orders:
            self.assertEqual(order["org_id"], self.org_id)

    def test_initial_order_status_is_pending(self):
        orders = generate_orders(
            self.org_id, 10, self.customers, self.processing_date
        )

        for order in orders:
            self.assertEqual(order["order_status"], "PENDING")

    def test_initial_order_total_is_zero(self):
        orders = generate_orders(
            self.org_id, 10, self.customers, self.processing_date
        )

        for order in orders:
            self.assertEqual(order["total_amount"], Decimal("0.00"))

    def test_order_date_matches_processing_date(self):
        orders = generate_orders(
            self.org_id, 5, self.customers, self.processing_date
        )

        for order in orders:
            self.assertEqual(order["order_date"], self.processing_date)

    def test_incremental_order_generation(self):
        orders = generate_orders(
            self.org_id,
            5,
            self.customers,
            self.processing_date,
            start_number=61
        )

        self.assertEqual(
            orders[0]["order_id"],
            "ORG_001_ORD_0061"
        )

        self.assertEqual(
            orders[-1]["order_id"],
            "ORG_001_ORD_0065"
        )

    def test_reject_customers_from_another_org(self):
        other_customers = generate_customers("ORG_002", 5)

        with self.assertRaises(ValueError):
            generate_orders(
                self.org_id, 5, other_customers, self.processing_date
            )

    def test_reject_empty_customers(self):
        with self.assertRaises(ValueError):
            generate_orders(
                self.org_id, 5, [], self.processing_date
            )

    def test_reject_invalid_processing_date(self):
        with self.assertRaises(ValueError):
            generate_orders(
                self.org_id, 5, self.customers, "2026-11-10"
            )


if __name__ == "__main__":
    unittest.main()