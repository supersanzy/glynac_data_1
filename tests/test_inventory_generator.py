import unittest

from datetime import date, datetime, timezone

from data_generator.record_generator import generate_inventory


class TestGenerateInventory(unittest.TestCase):

    def setUp(self):
        self.org_id = "ORG_001"
        self.processing_date = date(2026, 11, 10)

        self.products = [
            {
                "product_id": "ORG_001_PROD_0001",
                "org_id": "ORG_001"
            },
            {
                "product_id": "ORG_001_PROD_0002",
                "org_id": "ORG_001"
            },
            {
                "product_id": "ORG_001_PROD_0003",
                "org_id": "ORG_001"
            }
        ]

    def test_generate_correct_number_of_inventory_records(self):
        inventory = generate_inventory(
            self.org_id, 3, self.products, self.processing_date
        )

        self.assertEqual(len(inventory), 3)

    def test_inventory_ids_are_unique(self):
        inventory = generate_inventory(
            self.org_id, 3, self.products, self.processing_date
        )

        inventory_ids = [
            record["inventory_id"] for record in inventory
        ]

        self.assertEqual(len(inventory_ids), len(set(inventory_ids)))

    def test_inventory_ids_follow_expected_format(self):
        inventory = generate_inventory(
            self.org_id, 3, self.products, self.processing_date
        )

        for record in inventory:
            self.assertRegex(
                record["inventory_id"],
                r"^ORG_001_INV_\d{4}$"
            )

    def test_organisation_ids_are_correct(self):
        inventory = generate_inventory(
            self.org_id, 3, self.products, self.processing_date
        )

        for record in inventory:
            self.assertEqual(record["org_id"], self.org_id)

    def test_inventory_references_valid_products(self):
        inventory = generate_inventory(
            self.org_id, 3, self.products, self.processing_date
        )

        product_ids = {
            product["product_id"] for product in self.products
        }

        for record in inventory:
            self.assertIn(record["product_id"], product_ids)

    def test_each_product_has_one_inventory_record(self):
        inventory = generate_inventory(
            self.org_id, 3, self.products, self.processing_date
        )

        product_ids = [
            record["product_id"] for record in inventory
        ]

        self.assertEqual(len(product_ids), len(set(product_ids)))

    def test_stock_quantities_are_non_negative(self):
        inventory = generate_inventory(
            self.org_id, 3, self.products, self.processing_date
        )

        for record in inventory:
            self.assertGreaterEqual(record["quantity_available"], 0)

    def test_stock_quantities_are_integers(self):
        inventory = generate_inventory(
            self.org_id, 3, self.products, self.processing_date
        )

        for record in inventory:
            self.assertIsInstance(record["quantity_available"], int)

    def test_processing_date_timestamps_are_correct(self):
        inventory = generate_inventory(
            self.org_id, 3, self.products, self.processing_date
        )

        expected_datetime = datetime.combine(
            self.processing_date,
            datetime.min.time(),
            tzinfo=timezone.utc
        )

        for record in inventory:
            self.assertEqual(record["created_at"], expected_datetime)
            self.assertEqual(record["updated_at"], expected_datetime)

    def test_reject_products_from_another_organisation(self):
        invalid_products = [
            {
                "product_id": "ORG_002_PROD_0001",
                "org_id": "ORG_002"
            }
        ]

        with self.assertRaises(ValueError):
            generate_inventory(
                self.org_id, 1, invalid_products, self.processing_date
            )

    def test_reject_duplicate_product_ids(self):
        duplicate_products = [
            self.products[0],
            self.products[0]
        ]

        with self.assertRaises(ValueError):
            generate_inventory(
                self.org_id, 2, duplicate_products, self.processing_date
            )

    def test_reject_more_inventory_records_than_products(self):
        with self.assertRaises(ValueError):
            generate_inventory(
                self.org_id, 4, self.products, self.processing_date
            )

    def test_reject_invalid_processing_date(self):
        with self.assertRaises(ValueError):
            generate_inventory(
                self.org_id, 1, self.products, "2026-11-10"
            )

    def test_generate_zero_inventory_records(self):
        inventory = generate_inventory(
            self.org_id, 0, self.products, self.processing_date
        )

        self.assertEqual(inventory, [])


if __name__ == "__main__":
    unittest.main()