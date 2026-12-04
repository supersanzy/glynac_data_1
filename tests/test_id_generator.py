import unittest
from data_generator.id_generator import generate_id

class TestGenerateID(unittest.TestCase):
    def test_generate_customer_id(self):
        generate_id("org_001", "customers", 7)
        self.assertEqual(
            generate_id("org_001", "customers", 7),
            "ORG_001_CUST_0007"
            )

    def test_invalid_entity_name(self):
        with self.assertRaises(ValueError):
            generate_id("org_001", "customer", 7)

    def test_invalid_org_id(self):
        with self.assertRaises(ValueError):
            generate_id("ORG_01", "customers", 7)

    def test_invalid_number(self):
        with self.assertRaises(ValueError):
            generate_id("ORG_001", "customers", 0)

    def test_negative_number(self):
        with self.assertRaises(ValueError):
            generate_id("ORG_001", "customers", -5)


    def test_string_number(self):
        with self.assertRaises(ValueError):
            generate_id("ORG_001", "customers", "7")


    def test_boolean_number(self):
        with self.assertRaises(ValueError):
            generate_id("ORG_001", "customers", True)

    def test_entity_name_case_insensitivity(self):
        self.assertEqual(
            generate_id("org_001", "CUSTOMERS", 7),
            "ORG_001_CUST_0007"
        )