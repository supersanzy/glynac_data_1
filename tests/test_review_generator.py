import unittest

from datetime import date, datetime, timezone

from data_generator.record_generator import generate_reviews


class TestGenerateReviews(unittest.TestCase):

    def setUp(self):
        self.org_id = "ORG_001"
        self.processing_date = date(2026, 11, 10)

        self.customers = [
            {
                "customer_id": "ORG_001_CUST_0001",
                "org_id": "ORG_001"
            },
            {
                "customer_id": "ORG_001_CUST_0002",
                "org_id": "ORG_001"
            }
        ]

        self.orders = [
            {
                "order_id": "ORG_001_ORD_0001",
                "org_id": "ORG_001",
                "customer_id": "ORG_001_CUST_0001",
                "order_status": "DELIVERED"
            },
            {
                "order_id": "ORG_001_ORD_0002",
                "org_id": "ORG_001",
                "customer_id": "ORG_001_CUST_0002",
                "order_status": "PENDING"
            },
            {
                "order_id": "ORG_001_ORD_0003",
                "org_id": "ORG_001",
                "customer_id": "ORG_001_CUST_0002",
                "order_status": "DELIVERED"
            }
        ]

        self.order_items = [
            {
                "order_item_id": "ORG_001_ITEM_0001",
                "org_id": "ORG_001",
                "order_id": "ORG_001_ORD_0001"
            },
            {
                "order_item_id": "ORG_001_ITEM_0002",
                "org_id": "ORG_001",
                "order_id": "ORG_001_ORD_0001"
            },
            {
                "order_item_id": "ORG_001_ITEM_0003",
                "org_id": "ORG_001",
                "order_id": "ORG_001_ORD_0002"
            },
            {
                "order_item_id": "ORG_001_ITEM_0004",
                "org_id": "ORG_001",
                "order_id": "ORG_001_ORD_0003"
            }
        ]

    def test_generate_correct_number_of_reviews(self):
        reviews = generate_reviews(
            self.org_id,
            3,
            self.customers,
            self.orders,
            self.order_items,
            self.processing_date
        )

        self.assertEqual(len(reviews), 3)

    def test_review_ids_are_unique(self):
        reviews = generate_reviews(
            self.org_id,
            3,
            self.customers,
            self.orders,
            self.order_items,
            self.processing_date
        )

        review_ids = [
            review["review_id"] for review in reviews
        ]

        self.assertEqual(len(review_ids), len(set(review_ids)))

    def test_review_ids_follow_expected_format(self):
        reviews = generate_reviews(
            self.org_id,
            3,
            self.customers,
            self.orders,
            self.order_items,
            self.processing_date
        )

        for review in reviews:
            self.assertRegex(
                review["review_id"],
                r"^ORG_001_REV_\d{4}$"
            )

    def test_organisation_ids_are_correct(self):
        reviews = generate_reviews(
            self.org_id,
            3,
            self.customers,
            self.orders,
            self.order_items,
            self.processing_date
        )

        for review in reviews:
            self.assertEqual(review["org_id"], self.org_id)

    def test_reviews_reference_valid_customers(self):
        reviews = generate_reviews(
            self.org_id,
            3,
            self.customers,
            self.orders,
            self.order_items,
            self.processing_date
        )

        customer_ids = {
            customer["customer_id"] for customer in self.customers
        }

        for review in reviews:
            self.assertIn(review["customer_id"], customer_ids)

    def test_reviews_reference_valid_order_items(self):
        reviews = generate_reviews(
            self.org_id,
            3,
            self.customers,
            self.orders,
            self.order_items,
            self.processing_date
        )

        order_item_ids = {
            item["order_item_id"] for item in self.order_items
        }

        for review in reviews:
            self.assertIn(review["order_item_id"], order_item_ids)

    def test_only_delivered_order_items_receive_reviews(self):
        reviews = generate_reviews(
            self.org_id,
            3,
            self.customers,
            self.orders,
            self.order_items,
            self.processing_date
        )

        delivered_order_ids = {
            order["order_id"]
            for order in self.orders
            if order["order_status"] == "DELIVERED"
        }

        item_to_order = {
            item["order_item_id"]: item["order_id"]
            for item in self.order_items
        }

        for review in reviews:
            self.assertIn(
                item_to_order[review["order_item_id"]],
                delivered_order_ids
            )

    def test_customer_matches_order_owner(self):
        reviews = generate_reviews(
            self.org_id,
            3,
            self.customers,
            self.orders,
            self.order_items,
            self.processing_date
        )

        item_to_order = {
            item["order_item_id"]: item["order_id"]
            for item in self.order_items
        }

        order_to_customer = {
            order["order_id"]: order["customer_id"]
            for order in self.orders
        }

        for review in reviews:
            order_id = item_to_order[review["order_item_id"]]

            self.assertEqual(
                review["customer_id"],
                order_to_customer[order_id]
            )

    def test_no_duplicate_customer_order_item_combinations(self):
        reviews = generate_reviews(
            self.org_id,
            3,
            self.customers,
            self.orders,
            self.order_items,
            self.processing_date
        )

        combinations = [
            (
                review["customer_id"],
                review["order_item_id"]
            )
            for review in reviews
        ]

        self.assertEqual(
            len(combinations),
            len(set(combinations))
        )

    def test_ratings_are_between_one_and_five(self):
        reviews = generate_reviews(
            self.org_id,
            3,
            self.customers,
            self.orders,
            self.order_items,
            self.processing_date
        )

        for review in reviews:
            self.assertGreaterEqual(review["rating"], 1)
            self.assertLessEqual(review["rating"], 5)

    def test_ratings_are_integers(self):
        reviews = generate_reviews(
            self.org_id,
            3,
            self.customers,
            self.orders,
            self.order_items,
            self.processing_date
        )

        for review in reviews:
            self.assertIsInstance(review["rating"], int)

    def test_review_comments_are_valid(self):
        reviews = generate_reviews(
            self.org_id,
            3,
            self.customers,
            self.orders,
            self.order_items,
            self.processing_date
        )

        for review in reviews:
            self.assertIsInstance(review["review_text"], str)
            self.assertTrue(review["review_text"].strip())

    def test_processing_date_timestamps_are_correct(self):
        reviews = generate_reviews(
            self.org_id,
            3,
            self.customers,
            self.orders,
            self.order_items,
            self.processing_date
        )

        expected_datetime = datetime.combine(
            self.processing_date,
            datetime.min.time(),
            tzinfo=timezone.utc
        )

        for review in reviews:
            self.assertEqual(review["created_at"], expected_datetime)
            self.assertEqual(review["updated_at"], expected_datetime)

    def test_reject_customer_from_another_organisation(self):
        invalid_customers = [
            {
                "customer_id": "ORG_002_CUST_0001",
                "org_id": "ORG_002"
            }
        ]

        with self.assertRaises(ValueError):
            generate_reviews(
                self.org_id,
                1,
                invalid_customers,
                self.orders,
                self.order_items,
                self.processing_date
            )

    def test_reject_order_with_invalid_customer(self):
        invalid_orders = [
            {
                "order_id": "ORG_001_ORD_0001",
                "org_id": "ORG_001",
                "customer_id": "ORG_001_CUST_9999",
                "order_status": "DELIVERED"
            }
        ]

        with self.assertRaises(ValueError):
            generate_reviews(
                self.org_id,
                1,
                self.customers,
                invalid_orders,
                self.order_items,
                self.processing_date
            )

    def test_reject_order_item_from_another_organisation(self):
        invalid_items = [
            {
                "order_item_id": "ORG_002_ITEM_0001",
                "org_id": "ORG_002",
                "order_id": "ORG_002_ORD_0001"
            }
        ]

        with self.assertRaises(ValueError):
            generate_reviews(
                self.org_id,
                1,
                self.customers,
                self.orders,
                invalid_items,
                self.processing_date
            )

    def test_reject_order_item_with_invalid_order(self):
        invalid_items = [
            {
                "order_item_id": "ORG_001_ITEM_9999",
                "org_id": "ORG_001",
                "order_id": "ORG_001_ORD_9999"
            }
        ]

        with self.assertRaises(ValueError):
            generate_reviews(
                self.org_id,
                1,
                self.customers,
                self.orders,
                invalid_items,
                self.processing_date
            )

    def test_reject_duplicate_order_item_ids(self):
        duplicate_items = [
            self.order_items[0],
            self.order_items[0]
        ]

        with self.assertRaises(ValueError):
            generate_reviews(
                self.org_id,
                1,
                self.customers,
                self.orders,
                duplicate_items,
                self.processing_date
            )

    def test_reject_more_reviews_than_eligible_order_items(self):
        with self.assertRaises(ValueError):
            generate_reviews(
                self.org_id,
                4,
                self.customers,
                self.orders,
                self.order_items,
                self.processing_date
            )

    def test_reject_invalid_processing_date(self):
        with self.assertRaises(ValueError):
            generate_reviews(
                self.org_id,
                1,
                self.customers,
                self.orders,
                self.order_items,
                "2026-11-10"
            )

    def test_generate_zero_reviews(self):
        reviews = generate_reviews(
            self.org_id,
            0,
            self.customers,
            self.orders,
            self.order_items,
            self.processing_date
        )

        self.assertEqual(reviews, [])


if __name__ == "__main__":
    unittest.main()