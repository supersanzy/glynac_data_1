import unittest

from datetime import date, datetime, timezone

from data_generator.record_generator import generate_shipments


class TestGenerateShipments(unittest.TestCase):

    def setUp(self):
        self.org_id = "ORG_001"
        self.processing_date = date(2026, 11, 10)

        self.orders = [
            {
                "order_id": "ORG_001_ORD_0001",
                "org_id": "ORG_001",
                "order_status": "PROCESSING"
            },
            {
                "order_id": "ORG_001_ORD_0002",
                "org_id": "ORG_001",
                "order_status": "SHIPPED"
            },
            {
                "order_id": "ORG_001_ORD_0003",
                "org_id": "ORG_001",
                "order_status": "DELIVERED"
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

        self.payments = [
            {
                "payment_id": "ORG_001_PAY_0001",
                "org_id": "ORG_001",
                "order_id": "ORG_001_ORD_0001",
                "payment_status": "SUCCESSFUL"
            },
            {
                "payment_id": "ORG_001_PAY_0002",
                "org_id": "ORG_001",
                "order_id": "ORG_001_ORD_0002",
                "payment_status": "SUCCESSFUL"
            },
            {
                "payment_id": "ORG_001_PAY_0003",
                "org_id": "ORG_001",
                "order_id": "ORG_001_ORD_0003",
                "payment_status": "SUCCESSFUL"
            },
            {
                "payment_id": "ORG_001_PAY_0004",
                "org_id": "ORG_001",
                "order_id": "ORG_001_ORD_0004",
                "payment_status": "PENDING"
            },
            {
                "payment_id": "ORG_001_PAY_0005",
                "org_id": "ORG_001",
                "order_id": "ORG_001_ORD_0005",
                "payment_status": "FAILED"
            }
        ]

    def test_generate_correct_number_of_shipments(self):
        shipments = generate_shipments(
            self.org_id,
            3,
            self.orders,
            self.payments,
            self.processing_date
        )

        self.assertEqual(len(shipments), 3)

    def test_shipment_ids_are_unique(self):
        shipments = generate_shipments(
            self.org_id,
            3,
            self.orders,
            self.payments,
            self.processing_date
        )

        shipment_ids = [
            shipment["shipment_id"] for shipment in shipments
        ]

        self.assertEqual(
            len(shipment_ids),
            len(set(shipment_ids))
        )

    def test_shipment_ids_follow_expected_format(self):
        shipments = generate_shipments(
            self.org_id,
            3,
            self.orders,
            self.payments,
            self.processing_date
        )

        for shipment in shipments:
            self.assertRegex(
                shipment["shipment_id"],
                r"^ORG_001_SHIP_\d{4}$"
            )

    def test_organisation_ids_are_correct(self):
        shipments = generate_shipments(
            self.org_id,
            3,
            self.orders,
            self.payments,
            self.processing_date
        )

        for shipment in shipments:
            self.assertEqual(shipment["org_id"], self.org_id)

    def test_shipments_reference_valid_orders(self):
        shipments = generate_shipments(
            self.org_id,
            3,
            self.orders,
            self.payments,
            self.processing_date
        )

        order_ids = {
            order["order_id"] for order in self.orders
        }

        for shipment in shipments:
            self.assertIn(shipment["order_id"], order_ids)

    def test_only_orders_with_successful_payments_receive_shipments(self):
        shipments = generate_shipments(
            self.org_id,
            3,
            self.orders,
            self.payments,
            self.processing_date
        )

        for shipment in shipments:
            payment = next(
                payment for payment in self.payments
                if payment["order_id"] == shipment["order_id"]
            )

            self.assertEqual(
                payment["payment_status"],
                "SUCCESSFUL"
            )

    def test_shipment_status_matches_order_status(self):
        shipments = generate_shipments(
            self.org_id,
            3,
            self.orders,
            self.payments,
            self.processing_date
        )

        expected_statuses = {
            "ORG_001_ORD_0001": "PROCESSING",
            "ORG_001_ORD_0002": "IN_TRANSIT",
            "ORG_001_ORD_0003": "DELIVERED"
        }

        for shipment in shipments:
            self.assertEqual(
                shipment["shipment_status"],
                expected_statuses[shipment["order_id"]]
            )

    def test_shipping_providers_are_valid(self):
        shipments = generate_shipments(
            self.org_id,
            3,
            self.orders,
            self.payments,
            self.processing_date
        )

        valid_providers = {
            "DHL",
            "FedEx",
            "UPS",
            "Aramex",
            "GIG Logistics"
        }

        for shipment in shipments:
            self.assertIn(
                shipment["shipping_provider"],
                valid_providers
            )

    def test_tracking_numbers_are_unique(self):
        shipments = generate_shipments(
            self.org_id,
            3,
            self.orders,
            self.payments,
            self.processing_date
        )

        tracking_numbers = [
            shipment["tracking_number"] for shipment in shipments
        ]

        self.assertEqual(
            len(tracking_numbers),
            len(set(tracking_numbers))
        )

    def test_each_order_has_one_shipment(self):
        shipments = generate_shipments(
            self.org_id,
            3,
            self.orders,
            self.payments,
            self.processing_date
        )

        order_ids = [
            shipment["order_id"] for shipment in shipments
        ]

        self.assertEqual(
            len(order_ids),
            len(set(order_ids))
        )

    def test_processing_date_timestamps_are_correct(self):
        shipments = generate_shipments(
            self.org_id,
            3,
            self.orders,
            self.payments,
            self.processing_date
        )

        expected_datetime = datetime.combine(
            self.processing_date,
            datetime.min.time(),
            tzinfo=timezone.utc
        )

        for shipment in shipments:
            self.assertEqual(
                shipment["created_at"],
                expected_datetime
            )

            self.assertEqual(
                shipment["updated_at"],
                expected_datetime
            )

    def test_reject_orders_from_another_organisation(self):
        invalid_orders = [
            {
                "order_id": "ORG_002_ORD_0001",
                "org_id": "ORG_002",
                "order_status": "PROCESSING"
            }
        ]

        with self.assertRaises(ValueError):
            generate_shipments(
                self.org_id,
                1,
                invalid_orders,
                self.payments,
                self.processing_date
            )

    def test_reject_payments_from_another_organisation(self):
        invalid_payments = [
            {
                "payment_id": "ORG_002_PAY_0001",
                "org_id": "ORG_002",
                "order_id": "ORG_002_ORD_0001",
                "payment_status": "SUCCESSFUL"
            }
        ]

        with self.assertRaises(ValueError):
            generate_shipments(
                self.org_id,
                1,
                self.orders,
                invalid_payments,
                self.processing_date
            )

    def test_reject_duplicate_order_ids(self):
        duplicate_orders = [
            self.orders[0],
            self.orders[0]
        ]

        with self.assertRaises(ValueError):
            generate_shipments(
                self.org_id,
                1,
                duplicate_orders,
                self.payments,
                self.processing_date
            )

    def test_reject_more_shipments_than_eligible_orders(self):
        with self.assertRaises(ValueError):
            generate_shipments(
                self.org_id,
                4,
                self.orders,
                self.payments,
                self.processing_date
            )

    def test_reject_invalid_processing_date(self):
        with self.assertRaises(ValueError):
            generate_shipments(
                self.org_id,
                1,
                self.orders,
                self.payments,
                "2026-11-10"
            )

    def test_generate_zero_shipments(self):
        shipments = generate_shipments(
            self.org_id,
            0,
            self.orders,
            self.payments,
            self.processing_date
        )

        self.assertEqual(shipments, [])


if __name__ == "__main__":
    unittest.main()