import unittest
from datetime import date
from decimal import Decimal

from data_generator.record_generator import (
    generate_categories,
    generate_suppliers,
    generate_products
)


class TestGenerateProducts(unittest.TestCase):

    def setUp(self):
        self.org_id = "ORG_001"

        self.categories = generate_categories(self.org_id, 8)
        self.suppliers = generate_suppliers(self.org_id, 5)

        self.processing_date = date(2026, 11, 10)

    def test_generate_correct_number_of_products(self):
        products = generate_products(
            self.org_id, 25, self.categories,
            self.suppliers, self.processing_date
        )

        self.assertEqual(len(products), 25)

    def test_product_ids(self):
        products = generate_products(
            self.org_id, 3, self.categories,
            self.suppliers, self.processing_date
        )

        expected_ids = [
            "ORG_001_PROD_0001",
            "ORG_001_PROD_0002",
            "ORG_001_PROD_0003"
        ]

        actual_ids = [product["product_id"] for product in products]

        self.assertEqual(actual_ids, expected_ids)

    def test_product_ids_are_unique(self):
        products = generate_products(
            self.org_id, 25, self.categories,
            self.suppliers, self.processing_date
        )

        product_ids = [product["product_id"] for product in products]

        self.assertEqual(len(product_ids), len(set(product_ids)))

    def test_product_category_references_are_valid(self):
        products = generate_products(
            self.org_id, 25, self.categories,
            self.suppliers, self.processing_date
        )

        category_ids = {
            category["category_id"] for category in self.categories
        }

        for product in products:
            self.assertIn(product["category_id"], category_ids)

    def test_product_supplier_references_are_valid(self):
        products = generate_products(
            self.org_id, 25, self.categories,
            self.suppliers, self.processing_date
        )

        supplier_ids = {
            supplier["supplier_id"] for supplier in self.suppliers
        }

        for product in products:
            self.assertIn(product["supplier_id"], supplier_ids)

    def test_product_belongs_to_correct_org(self):
        products = generate_products(
            self.org_id, 5, self.categories,
            self.suppliers, self.processing_date
        )

        for product in products:
            self.assertEqual(product["org_id"], self.org_id)

    def test_product_price_uses_decimal(self):
        products = generate_products(
            self.org_id, 5, self.categories,
            self.suppliers, self.processing_date
        )

        for product in products:
            self.assertIsInstance(product["unit_price"], Decimal)

    def test_product_timestamps_match_processing_date(self):
        products = generate_products(
            self.org_id, 5, self.categories,
            self.suppliers, self.processing_date
        )

        for product in products:
            self.assertEqual(
                product["created_at"].date(),
                self.processing_date
            )

            self.assertEqual(
                product["updated_at"].date(),
                self.processing_date
            )

    def test_incremental_product_generation(self):
        products = generate_products(
            self.org_id,
            4,
            self.categories,
            self.suppliers,
            self.processing_date,
            start_number=26
        )

        self.assertEqual(
            products[0]["product_id"],
            "ORG_001_PROD_0026"
        )

        self.assertEqual(
            products[-1]["product_id"],
            "ORG_001_PROD_0029"
        )

    def test_reject_different_organisation_category(self):
        other_org_categories = generate_categories("ORG_002", 8)

        with self.assertRaises(ValueError):
            generate_products(
                self.org_id, 2, other_org_categories,
                self.suppliers, self.processing_date
            )

    def test_reject_different_organisation_supplier(self):
        other_org_suppliers = generate_suppliers("ORG_002", 5)

        with self.assertRaises(ValueError):
            generate_products(
                self.org_id, 2, self.categories,
                other_org_suppliers, self.processing_date
            )

    def test_reject_missing_categories(self):
        with self.assertRaises(ValueError):
            generate_products(
                self.org_id, 2, [],
                self.suppliers, self.processing_date
            )

    def test_reject_missing_suppliers(self):
        with self.assertRaises(ValueError):
            generate_products(
                self.org_id, 2, self.categories,
                [], self.processing_date
            )


if __name__ == "__main__":
    unittest.main()