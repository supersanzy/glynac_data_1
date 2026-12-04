import unittest

from data_generator.record_generator import (
    generate_categories,
    generate_suppliers
)


class TestGenerateCategories(unittest.TestCase):

    def test_generate_correct_number_of_categories(self):
        categories = generate_categories("ORG_001", 8)

        self.assertEqual(len(categories), 8)

    def test_category_ids(self):
        categories = generate_categories("ORG_001", 3)

        expected_ids = [
            "ORG_001_CAT_0001",
            "ORG_001_CAT_0002",
            "ORG_001_CAT_0003"
        ]

        actual_ids = [category["category_id"] for category in categories]

        self.assertEqual(actual_ids, expected_ids)

    def test_category_names_are_unique(self):
        categories = generate_categories("ORG_001", 8)

        names = [category["category_name"] for category in categories]

        self.assertEqual(len(names), len(set(names)))

    def test_incremental_category_generation(self):
        categories = generate_categories("ORG_001", 2, start_number=3)

        self.assertEqual(
            categories[0]["category_id"],
            "ORG_001_CAT_0003"
        )

        self.assertEqual(
            categories[0]["category_name"],
            "Groceries"
        )

    def test_exceeding_available_categories(self):
        with self.assertRaises(ValueError):
            generate_categories("ORG_001", 9)


class TestGenerateSuppliers(unittest.TestCase):

    def test_generate_correct_number_of_suppliers(self):
        suppliers = generate_suppliers("ORG_001", 5)

        self.assertEqual(len(suppliers), 5)

    def test_supplier_ids(self):
        suppliers = generate_suppliers("ORG_001", 3)

        expected_ids = [
            "ORG_001_SUP_0001",
            "ORG_001_SUP_0002",
            "ORG_001_SUP_0003"
        ]

        actual_ids = [supplier["supplier_id"] for supplier in suppliers]

        self.assertEqual(actual_ids, expected_ids)

    def test_supplier_names_are_unique(self):
        suppliers = generate_suppliers("ORG_001", 5)

        names = [supplier["supplier_name"] for supplier in suppliers]

        self.assertEqual(len(names), len(set(names)))

    def test_incremental_supplier_generation(self):
        suppliers = generate_suppliers("ORG_001", 2, start_number=2)

        self.assertEqual(
            suppliers[0]["supplier_id"],
            "ORG_001_SUP_0002"
        )

        self.assertEqual(
            suppliers[0]["supplier_name"],
            "Global Supplies"
        )

    def test_exceeding_available_suppliers(self):
        with self.assertRaises(ValueError):
            generate_suppliers("ORG_001", 6)


if __name__ == "__main__":
    unittest.main()