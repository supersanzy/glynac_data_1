import unittest

from datetime import date, datetime, timezone

from data_generator.record_generator import generate_returns


class TestGenerateReturns(unittest.TestCase):

    def setUp(self):
        self.org_id = "ORG_001"
        self.processing_date = date(2026, 11, 10)

        self.orders = [
            {
                "order_id": "ORG_001_ORD_0001",
                "org_id": "ORG_001",
                "order_status": "DELIVERED"
            },
            {
                "order_id": "ORG_001_ORD_0002",
                "org_id": "ORG_001",
                "order_status": "DELIVERED"
            },
            {
                "order_id": "ORG_001_ORD_0003",
                "org_id": "ORG_001",
                "order_status": "PROCESSING"
            },
            {
                "order_id": "ORG_001_ORD_0004",
                "org_id": "ORG_001",
                "order_status": "PENDING"
            },
            {
                "order_id": "ORG_001_ORD_0005",
                "org_id": "ORG_001",
                "order_status": "CANCELLED"
            }
        ]

    def test_generate_correct_number_of_returns(self):
        returns = generate_returns(
            self.org_id, 2, self.orders, self.processing_date
        )

        self.assertEqual(len(returns), 2)

    def test_return_ids_are_unique(self):
        returns = generate_returns(
            self.org_id, 2, self.orders, self.processing_date
        )

        return_ids = [
            record["return_id"] for record in returns
        ]

        self.assertEqual(len(return_ids), len(set(return_ids)))

    def test_return_ids_follow_expected_format(self):
        returns = generate_returns(
            self.org_id, 2, self.orders, self.processing_date
        )

        for record in returns:
            self.assertRegex(
                record["return_id"],
                r"^ORG_001_RET_\d{4}$"
            )

    def test_organisation_ids_are_correct(self):
        returns = generate_returns(
            self.org_id, 2, self.orders, self.processing_date
        )

        for record in returns:
            self.assertEqual(record["org_id"], self.org_id)

    def test_returns_reference_valid_orders(self):
        returns = generate_returns(
            self.org_id, 2, self.orders, self.processing_date
        )

        order_ids = {
            order["order_id"] for order in self.orders
        }

        for record in returns:
            self.assertIn(record["order_id"], order_ids)

    def test_only_delivered_orders_receive_returns(self):
        returns = generate_returns(
            self.org_id, 2, self.orders, self.processing_date
        )

        delivered_order_ids = {
            order["order_id"]
            for order in self.orders
            if order["order_status"] == "DELIVERED"
        }

        for record in returns:
            self.assertIn(record["order_id"], delivered_order_ids)

    def test_new_returns_have_pending_status(self):
        returns = generate_returns(
            self.org_id, 2, self.orders, self.processing_date
        )

        for record in returns:
            self.assertEqual(record["return_status"], "PENDING")

    def test_return_reasons_are_valid(self):
        returns = generate_returns(
            self.org_id, 2, self.orders, self.processing_date
        )

        valid_reasons = {
            "Damaged item",
            "Wrong item received",
            "Item not as described",
            "Defective product",
            "Changed mind",
            "Incorrect size or fit"
        }

        for record in returns:
            self.assertIn(record["return_reason"], valid_reasons)

    def test_each_order_has_one_return(self):
        returns = generate_returns(
            self.org_id, 2, self.orders, self.processing_date
        )

        order_ids = [
            record["order_id"] for record in returns
        ]

        self.assertEqual(len(order_ids), len(set(order_ids)))

    def test_processing_date_timestamps_are_correct(self):
        returns = generate_returns(
            self.org_id, 2, self.orders, self.processing_date
        )

        expected_datetime = datetime.combine(
            self.processing_date,
            datetime.min.time(),
            tzinfo=timezone.utc
        )

        for record in returns:
            self.assertEqual(record["created_at"], expected_datetime)
            self.assertEqual(record["updated_at"], expected_datetime)

    def test_reject_orders_from_another_organisation(self):
        invalid_orders = [
            {
                "order_id": "ORG_002_ORD_0001",
                "org_id": "ORG_002",
                "order_status": "DELIVERED"
            }
        ]

        with self.assertRaises(ValueError):
            generate_returns(
                self.org_id, 1, invalid_orders, self.processing_date
            )

    def test_reject_duplicate_order_ids(self):
        duplicate_orders = [
            self.orders[0],
            self.orders[0]
        ]

        with self.assertRaises(ValueError):
            generate_returns(
                self.org_id, 1, duplicate_orders, self.processing_date
            )

    def test_reject_more_returns_than_delivered_orders(self):
        with self.assertRaises(ValueError):
            generate_returns(
                self.org_id, 3, self.orders, self.processing_date
            )

    def test_reject_invalid_processing_date(self):
        with self.assertRaises(ValueError):
            generate_returns(
                self.org_id, 1, self.orders, "2026-11-10"
            )

    def test_generate_zero_returns(self):
        returns = generate_returns(
            self.org_id, 0, self.orders, self.processing_date
        )

        self.assertEqual(returns, [])


if __name__ == "__main__":
    unittest.main()