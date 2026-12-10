import unittest
from datetime import date
from decimal import Decimal

from data_generator.record_generator import (
    generate_customers,
    generate_categories,
    generate_suppliers,
    generate_products,
    generate_orders,
    generate_order_items
)


class TestGenerateOrderItems(unittest.TestCase):

    def setUp(self):
        self.org_id = "ORG_001"
        self.processing_date = date(2026, 11, 10)

        self.customers = generate_customers(
            self.org_id, 30
        )

        self.categories = generate_categories(
            self.org_id, 8
        )

        self.suppliers = generate_suppliers(
            self.org_id, 5
        )

        self.products = generate_products(
            self.org_id,
            25,
            self.categories,
            self.suppliers,
            self.processing_date
        )

        self.orders = generate_orders(
            self.org_id,
            10,
            self.customers,
            self.processing_date,
            status_distribution={
                "DELIVERED": 5,
                "SHIPPED": 1,
                "PROCESSING": 1,
                "CONFIRMED": 1,
                "PENDING": 1,
                "CANCELLED": 1
            }
        )

    def test_generate_correct_number_of_items(self):
        items = generate_order_items(
            self.org_id,
            20,
            self.orders,
            self.products,
            self.processing_date
        )

        self.assertEqual(len(items), 20)

    def test_order_item_ids(self):
        items = generate_order_items(
            self.org_id,
            10,
            self.orders,
            self.products,
            self.processing_date
        )

        expected_ids = [
            f"ORG_001_ITEM_{number:04d}"
            for number in range(1, 11)
        ]

        actual_ids = [
            item["order_item_id"] for item in items
        ]

        self.assertEqual(actual_ids, expected_ids)

    def test_order_item_ids_are_unique(self):
        items = generate_order_items(
            self.org_id,
            20,
            self.orders,
            self.products,
            self.processing_date
        )

        item_ids = [
            item["order_item_id"] for item in items
        ]

        self.assertEqual(
            len(item_ids),
            len(set(item_ids))
        )

    def test_order_references_are_valid(self):
        items = generate_order_items(
            self.org_id,
            20,
            self.orders,
            self.products,
            self.processing_date
        )

        order_ids = {
            order["order_id"] for order in self.orders
        }

        for item in items:
            self.assertIn(item["order_id"], order_ids)

    def test_product_references_are_valid(self):
        items = generate_order_items(
            self.org_id,
            20,
            self.orders,
            self.products,
            self.processing_date
        )

        product_ids = {
            product["product_id"] for product in self.products
        }

        for item in items:
            self.assertIn(item["product_id"], product_ids)

    def test_order_item_belongs_to_correct_org(self):
        items = generate_order_items(
            self.org_id,
            10,
            self.orders,
            self.products,
            self.processing_date
        )

        for item in items:
            self.assertEqual(item["org_id"], self.org_id)

    def test_quantity_is_valid(self):
        items = generate_order_items(
            self.org_id,
            20,
            self.orders,
            self.products,
            self.processing_date
        )

        for item in items:
            self.assertGreaterEqual(item["quantity"], 1)
            self.assertLessEqual(item["quantity"], 5)

    def test_subtotal_calculation(self):
        items = generate_order_items(
            self.org_id,
            20,
            self.orders,
            self.products,
            self.processing_date
        )

        for item in items:
            expected_subtotal = (
                item["unit_price"] * item["quantity"]
            )

            self.assertEqual(
                item["subtotal"],
                expected_subtotal
            )

    def test_order_totals_are_updated(self):
        items = generate_order_items(
            self.org_id,
            20,
            self.orders,
            self.products,
            self.processing_date
        )

        for order in self.orders:
            expected_total = sum(
                (
                    item["subtotal"]
                    for item in items
                    if item["order_id"] == order["order_id"]
                ),
                Decimal("0.00")
            )

            self.assertEqual(
                order["total_amount"],
                expected_total
            )

    def test_every_order_receives_at_least_one_item(self):
        items = generate_order_items(
            self.org_id,
            20,
            self.orders,
            self.products,
            self.processing_date
        )

        orders_with_items = {
            item["order_id"] for item in items
        }

        for order in self.orders:
            self.assertIn(
                order["order_id"],
                orders_with_items
            )

    def test_incremental_item_generation(self):
        items = generate_order_items(
            self.org_id,
            10,
            self.orders,
            self.products,
            self.processing_date,
            start_number=121
        )

        self.assertEqual(
            items[0]["order_item_id"],
            "ORG_001_ITEM_0121"
        )

        self.assertEqual(
            items[-1]["order_item_id"],
            "ORG_001_ITEM_0130"
        )

    def test_reject_orders_from_another_org(self):
        other_customers = generate_customers(
            "ORG_002", 5
        )

        other_orders = generate_orders(
            "ORG_002",
            5,
            other_customers,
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

        with self.assertRaises(ValueError):
            generate_order_items(
                self.org_id,
                5,
                other_orders,
                self.products,
                self.processing_date
            )

    def test_reject_products_from_another_org(self):
        other_categories = generate_categories(
            "ORG_002", 8
        )

        other_suppliers = generate_suppliers(
            "ORG_002", 5
        )

        other_products = generate_products(
            "ORG_002",
            5,
            other_categories,
            other_suppliers,
            self.processing_date
        )

        with self.assertRaises(ValueError):
            generate_order_items(
                self.org_id,
                5,
                self.orders,
                other_products,
                self.processing_date
            )

    def test_reject_empty_orders(self):
        with self.assertRaises(ValueError):
            generate_order_items(
                self.org_id,
                5,
                [],
                self.products,
                self.processing_date
            )

    def test_reject_empty_products(self):
        with self.assertRaises(ValueError):
            generate_order_items(
                self.org_id,
                5,
                self.orders,
                [],
                self.processing_date
            )


if __name__ == "__main__":
    unittest.main()
