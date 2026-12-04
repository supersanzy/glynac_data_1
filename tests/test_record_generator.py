import unittest

from data_generator.record_generator import generate_customers


class TestGenerateCustomers(unittest.TestCase):

    def test_generate_correct_number_of_customers(self):
        customers = generate_customers("ORG_001", 5)

        self.assertEqual(len(customers), 5)

    def test_generate_customer_ids(self):
        customers = generate_customers("ORG_001", 3)

        expected_ids = [
            "ORG_001_CUST_0001",
            "ORG_001_CUST_0002",
            "ORG_001_CUST_0003"
        ]

        actual_ids = [customer["customer_id"] for customer in customers]

        self.assertEqual(actual_ids, expected_ids)

    def test_customer_ids_are_unique(self):
        customers = generate_customers("ORG_001", 10)

        customer_ids = [
            customer["customer_id"] for customer in customers
        ]

        self.assertEqual(len(customer_ids), len(set(customer_ids)))

    def test_incremental_customer_generation(self):
        customers = generate_customers(
            "ORG_001",
            3,
            start_number=31
        )

        self.assertEqual(
            customers[0]["customer_id"],
            "ORG_001_CUST_0031"
        )

        self.assertEqual(
            customers[-1]["customer_id"],
            "ORG_001_CUST_0033"
        )

    def test_customer_belongs_to_correct_org(self):
        customers = generate_customers("ORG_002", 3)

        for customer in customers:
            self.assertEqual(customer["org_id"], "ORG_002")

    def test_customer_has_required_fields(self):
        customers = generate_customers("ORG_001", 1)

        expected_fields = {
            "customer_id",
            "org_id",
            "first_name",
            "last_name",
            "email",
            "phone"
        }

        self.assertEqual(set(customers[0].keys()), expected_fields)

    def test_zero_customers(self):
        customers = generate_customers("ORG_001", 0)

        self.assertEqual(customers, [])

    def test_negative_number_of_records(self):
        with self.assertRaises(ValueError):
            generate_customers("ORG_001", -5)

    def test_invalid_start_number(self):
        with self.assertRaises(ValueError):
            generate_customers("ORG_001", 5, start_number=0)


if __name__ == "__main__":
    unittest.main()