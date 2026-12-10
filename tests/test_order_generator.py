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
        self.customers = generate_customers(
            self.org_id, 30
        )
        self.processing_date = date(2026, 11, 10)

    def test_generate_correct_number_of_orders(self):
        orders = generate_orders(
            self.org_id,
            20,
            self.customers,
            self.processing_date,
            status_distribution={
                "DELIVERED": 5,
                "SHIPPED": 3,
                "PROCESSING": 2,
                "CONFIRMED": 2,
                "PENDING": 5,
                "CANCELLED": 3
            }
        )

        self.assertEqual(len(orders), 20)

    def test_order_ids(self):
        orders = generate_orders(
            self.org_id,
            3,
            self.customers,
            self.processing_date,
            status_distribution={
                "DELIVERED": 0,
                "SHIPPED": 0,
                "PROCESSING": 0,
                "CONFIRMED": 0,
                "PENDING": 3,
                "CANCELLED": 0
            }
        )

        expected_ids = [
            "ORG_001_ORD_0001",
            "ORG_001_ORD_0002",
            "ORG_001_ORD_0003"
        ]

        actual_ids = [
            order["order_id"] for order in orders
        ]

        self.assertEqual(actual_ids, expected_ids)

    def test_order_ids_are_unique(self):
        orders = generate_orders(
            self.org_id,
            20,
            self.customers,
            self.processing_date,
            status_distribution={
                "DELIVERED": 5,
                "SHIPPED": 3,
                "PROCESSING": 2,
                "CONFIRMED": 2,
                "PENDING": 5,
                "CANCELLED": 3
            }
        )

        order_ids = [
            order["order_id"] for order in orders
        ]

        self.assertEqual(
            len(order_ids),
            len(set(order_ids))
        )

    def test_customer_references_are_valid(self):
        orders = generate_orders(
            self.org_id,
            20,
            self.customers,
            self.processing_date,
            status_distribution={
                "DELIVERED": 5,
                "SHIPPED": 3,
                "PROCESSING": 2,
                "CONFIRMED": 2,
                "PENDING": 5,
                "CANCELLED": 3
            }
        )

        customer_ids = {
            customer["customer_id"]
            for customer in self.customers
        }

        for order in orders:
            self.assertIn(
                order["customer_id"],
                customer_ids
            )

    def test_order_belongs_to_correct_org(self):
        orders = generate_orders(
            self.org_id,
            5,
            self.customers,
            self.processing_date,
            status_distribution={
                "DELIVERED": 2,
                "SHIPPED": 1,
                "PROCESSING": 1,
                "CONFIRMED": 1,
                "PENDING": 0,
                "CANCELLED": 0
            }
        )

        for order in orders:
            self.assertEqual(order["org_id"], self.org_id)

    def test_initial_order_status_distribution(self):
        status_distribution = {
            "DELIVERED": 5,
            "SHIPPED": 3,
            "PROCESSING": 2,
            "CONFIRMED": 2,
            "PENDING": 5,
            "CANCELLED": 3
        }

        orders = generate_orders(
            self.org_id,
            20,
            self.customers,
            self.processing_date,
            status_distribution=status_distribution
        )

        actual_distribution = {}

        for order in orders:
            status = order["order_status"]

            actual_distribution[status] = (
                actual_distribution.get(status, 0) + 1
            )

        self.assertEqual(
            actual_distribution,
            status_distribution
        )

    def test_initial_order_total_is_zero(self):
        orders = generate_orders(
            self.org_id,
            10,
            self.customers,
            self.processing_date,
            status_distribution={
                "DELIVERED": 3,
                "SHIPPED": 2,
                "PROCESSING": 1,
                "CONFIRMED": 1,
                "PENDING": 2,
                "CANCELLED": 1
            }
        )

        for order in orders:
            self.assertEqual(
                order["total_amount"],
                Decimal("0.00")
            )

    def test_order_date_matches_processing_date(self):
        orders = generate_orders(
            self.org_id,
            5,
            self.customers,
            self.processing_date,
            status_distribution={
                "DELIVERED": 1,
                "SHIPPED": 1,
                "PROCESSING": 1,
                "CONFIRMED": 1,
                "PENDING": 1,
                "CANCELLED": 0
            }
        )

        for order in orders:
            self.assertEqual(
                order["order_date"],
                self.processing_date
            )

    def test_incremental_order_generation(self):
        orders = generate_orders(
            self.org_id,
            5,
            self.customers,
            self.processing_date,
            start_number=61,
            status_distribution={
                "DELIVERED": 1,
                "SHIPPED": 1,
                "PROCESSING": 1,
                "CONFIRMED": 1,
                "PENDING": 1,
                "CANCELLED": 0
            }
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
        other_customers = generate_customers(
            "ORG_002", 5
        )

        with self.assertRaises(ValueError):
            generate_orders(
                self.org_id,
                5,
                other_customers,
                self.processing_date,
                status_distribution={
                    "DELIVERED": 1,
                    "SHIPPED": 1,
                    "PROCESSING": 1,
                    "CONFIRMED": 1,
                    "PENDING": 1,
                    "CANCELLED": 0
                }
            )

    def test_reject_empty_customers(self):
        with self.assertRaises(ValueError):
            generate_orders(
                self.org_id,
                5,
                [],
                self.processing_date,
                status_distribution={
                    "DELIVERED": 1,
                    "SHIPPED": 1,
                    "PROCESSING": 1,
                    "CONFIRMED": 1,
                    "PENDING": 1,
                    "CANCELLED": 0
                }
            )

    def test_reject_invalid_processing_date(self):
        with self.assertRaises(ValueError):
            generate_orders(
                self.org_id,
                5,
                self.customers,
                "2026-11-10",
                status_distribution={
                    "DELIVERED": 1,
                    "SHIPPED": 1,
                    "PROCESSING": 1,
                    "CONFIRMED": 1,
                    "PENDING": 1,
                    "CANCELLED": 0
                }
            )


if __name__ == "__main__":
    unittest.main()
