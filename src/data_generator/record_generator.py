import random

from data_generator.id_generator import generate_id
from datetime import date, datetime, time, timezone
from decimal import Decimal

PAYMENT_METHODS = [
    "CARD",
    "BANK_TRANSFER",
    "USSD",
    "MOBILE_MONEY"
]

PAYMENT_STATUSES = [
    "PENDING",
    "SUCCESSFUL",
    "FAILED"
]

CATEGORY_NAMES = [
    "Electronics",
    "Clothing",
    "Groceries",
    "Home Appliances",
    "Books",
    "Beauty",
    "Sports",
    "Furniture"
]


SUPPLIER_NAMES = [
    "Prime Distributors",
    "Global Supplies",
    "Reliable Traders",
    "Elite Wholesale",
    "Universal Merchants"
]

PRODUCT_NAMES = [
    "Wireless Headphones",
    "Bluetooth Speaker",
    "Smartphone",
    "Laptop",
    "Tablet",
    "Smart Watch",
    "USB Flash Drive",
    "Power Bank",
    "Wireless Mouse",
    "Mechanical Keyboard",
    "Men's T-Shirt",
    "Women's Jeans",
    "Running Shoes",
    "Leather Wallet",
    "Backpack",
    "Rice Cooker",
    "Electric Kettle",
    "Blender",
    "Microwave Oven",
    "Vacuum Cleaner",
    "Office Chair",
    "Study Desk",
    "LED Desk Lamp",
    "Bookshelf",
    "Water Bottle",
    "External Hard Drive",
    "Gaming Controller",
    "Digital Camera",
    "Air Fryer"
]

SHIPPING_PROVIDERS = [
    "DHL",
    "FedEx",
    "UPS",
    "Aramex",
    "GIG Logistics"
]

RETURN_REASONS = [
    "Damaged item",
    "Wrong item received",
    "Item not as described",
    "Defective product",
    "Changed mind",
    "Incorrect size or fit"
]

REVIEW_COMMENTS = [
    "Excellent product. I am very satisfied.",
    "Good quality and worth the price.",
    "The product works as expected.",
    "Very happy with this purchase.",
    "The product could be better.",
    "Delivery was good and the product met my expectations.",
    "I would recommend this product.",
    "Average experience. There is room for improvement.",
    "Great value for money.",
    "Not completely satisfied with the product."
]

# Fixed random seed for reproducible data generation
_rng = random.Random(42)


FIRST_NAMES = [
    "James", "John", "Michael", "David", "Daniel",
    "Mary", "Sarah", "Grace", "Jennifer", "Elizabeth",
    "Samuel", "Joseph", "Peter", "Esther", "Rebecca"
]


LAST_NAMES = [
    "Smith", "Johnson", "Williams", "Brown", "Jones",
    "Miller", "Davis", "Wilson", "Anderson", "Thomas",
    "Okafor", "Eze", "Obi", "Nwankwo", "Adeyemi"
]


def generate_customers(org_id, number_of_records, start_number=1):
    """Generate fictional customer records for an organisation."""

    if not isinstance(number_of_records, int) or isinstance(number_of_records, bool) or number_of_records < 0:
        raise ValueError("Number of records must be a non-negative integer.")

    if not isinstance(start_number, int) or isinstance(start_number, bool) or start_number <= 0:
        raise ValueError("Starting number must be a positive integer.")

    customers = []

    for number in range(start_number, start_number + number_of_records):

        customer_id = generate_id(org_id, "customers", number)

        first_name = _rng.choice(FIRST_NAMES)
        last_name = _rng.choice(LAST_NAMES)

        customer = {
            "customer_id": customer_id,
            "org_id": org_id.upper(),
            "first_name": first_name,
            "last_name": last_name,
            "email": f"{customer_id.lower()}@example.com",
            "phone": f"080{number:08d}"
        }

        customers.append(customer)

    return customers


# generate supploers and product categories

def generate_categories(org_id, number_of_records, start_number=1):
    """Generate fictional product categories for an organisation."""

    if not isinstance(number_of_records, int) or isinstance(number_of_records, bool) or number_of_records < 0:
        raise ValueError("Number of records must be a non-negative integer.")

    if not isinstance(start_number, int) or isinstance(start_number, bool) or start_number <= 0:
        raise ValueError("Starting number must be a positive integer.")

    if number_of_records > len(CATEGORY_NAMES):
        raise ValueError("Requested categories exceed available category names.")

    categories = []

    for number in range(start_number, start_number + number_of_records):

        category_id = generate_id(org_id, "categories", number)

        category = {
            "category_id": category_id,
            "org_id": org_id.strip().upper(),
            "category_name": CATEGORY_NAMES[number - 1]
        }

        categories.append(category)

    return categories


def generate_suppliers(org_id, number_of_records, start_number=1):
    """Generate fictional suppliers for an organisation."""

    if not isinstance(number_of_records, int) or isinstance(number_of_records, bool) or number_of_records < 0:
        raise ValueError("Number of records must be a non-negative integer.")

    if not isinstance(start_number, int) or isinstance(start_number, bool) or start_number <= 0:
        raise ValueError("Starting number must be a positive integer.")

    if start_number + number_of_records - 1 > len(SUPPLIER_NAMES):
        raise ValueError("Requested suppliers exceed available supplier names.")

    suppliers = []

    for number in range(start_number, start_number + number_of_records):

        supplier_id = generate_id(org_id, "suppliers", number)

        supplier = {
            "supplier_id": supplier_id,
            "org_id": org_id.strip().upper(),
            "supplier_name": SUPPLIER_NAMES[number - 1]
        }

        suppliers.append(supplier)

    return suppliers


# generate products

def generate_products(
    org_id,
    number_of_records,
    categories,
    suppliers,
    processing_date,
    start_number=1
):
    """Generate products with valid organisation-specific references."""

    if not isinstance(number_of_records, int) or isinstance(number_of_records, bool) or number_of_records < 0:
        raise ValueError("Number of records must be a non-negative integer.")

    if not isinstance(start_number, int) or isinstance(start_number, bool) or start_number <= 0:
        raise ValueError("Starting number must be a positive integer.")

    if not isinstance(processing_date, date) or isinstance(processing_date, datetime):
        raise ValueError("Processing date must be a date object.")

    if start_number + number_of_records - 1 > len(PRODUCT_NAMES):
        raise ValueError("Requested products exceed available product names.")

    # Validate the organisation ID.
    org_id = org_id.strip().upper()

    generate_id(org_id, "products", 1)

    # Validate category and supplier references.
    for category in categories:
        if category.get("org_id") != org_id:
            raise ValueError("Category belongs to a different organisation.")

    for supplier in suppliers:
        if supplier.get("org_id") != org_id:
            raise ValueError("Supplier belongs to a different organisation.")

    if number_of_records > 0 and (not categories or not suppliers):
        raise ValueError("Categories and suppliers are required to generate products.")

    products = []

    created_at = datetime.combine(
        processing_date,
        time.min,
        tzinfo=timezone.utc
    )

    for number in range(start_number, start_number + number_of_records):

        product_id = generate_id(org_id, "products", number)

        product_name = PRODUCT_NAMES[number - 1]

        category = _rng.choice(categories)
        supplier = _rng.choice(suppliers)

        unit_price = Decimal(_rng.randint(50000, 25000000)) / Decimal("100")

        product = {
            "product_id": product_id,
            "org_id": org_id,
            "category_id": category["category_id"],
            "supplier_id": supplier["supplier_id"],
            "product_name": product_name,
            "sku": f"{org_id.replace('_', '')}-SKU-{number:04d}",
            "description": f"{product_name} supplied for retail sale.",
            "unit_price": unit_price,
            "is_active": True,
            "created_at": created_at,
            "updated_at": created_at
        }

        products.append(product)

    return products


# generate discounts
DISCOUNT_DEFINITIONS = [
    {
        "discount_name": "Welcome Discount",
        "discount_percentage": Decimal("10.00"),
        "valid_from": date(2026, 11, 10),
        "valid_until": date(2026, 11, 16)
    },
    {
        "discount_name": "Seasonal Discount",
        "discount_percentage": Decimal("15.00"),
        "valid_from": date(2026, 11, 10),
        "valid_until": date(2026, 11, 12)
    },
    {
        "discount_name": "Weekend Discount",
        "discount_percentage": Decimal("20.00"),
        "valid_from": date(2026, 11, 13),
        "valid_until": date(2026, 11, 15)
    },
    {
        "discount_name": "Loyalty Discount",
        "discount_percentage": Decimal("5.00"),
        "valid_from": date(2026, 11, 10),
        "valid_until": date(2026, 11, 16)
    },
    {
        "discount_name": "Clearance Discount",
        "discount_percentage": Decimal("25.00"),
        "valid_from": date(2026, 11, 10),
        "valid_until": date(2026, 11, 14)
    },
    {
        "discount_name": "Flash Sale Discount",
        "discount_percentage": Decimal("30.00"),
        "valid_from": date(2026, 11, 15),
        "valid_until": date(2026, 11, 16)
    },
    {
        "discount_name": "Member Discount",
        "discount_percentage": Decimal("12.50"),
        "valid_from": date(2026, 11, 11),
        "valid_until": date(2026, 11, 16)
    }
]


def generate_discounts(org_id, number_of_records, processing_date, start_number=1):
    """Generate organisation-specific percentage discounts."""

    if not isinstance(number_of_records, int) or isinstance(number_of_records, bool) or number_of_records < 0:
        raise ValueError("Number of records must be a non-negative integer.")

    if not isinstance(start_number, int) or isinstance(start_number, bool) or start_number <= 0:
        raise ValueError("Starting number must be a positive integer.")

    if not isinstance(processing_date, date) or isinstance(processing_date, datetime):
        raise ValueError("Processing date must be a date object.")

    if not isinstance(org_id, str) or not org_id.strip():
        raise ValueError("Organisation ID must be a non-empty string.")

    org_id = org_id.strip().upper()

    # Validate the organisation ID format.
    generate_id(org_id, "discounts", 1)

    if start_number + number_of_records - 1 > len(DISCOUNT_DEFINITIONS):
        raise ValueError("Requested discounts exceed available discount definitions.")

    discounts = []

    created_at = datetime.combine(
        processing_date,
        time.min,
        tzinfo=timezone.utc
    )

    for number in range(start_number, start_number + number_of_records):

        definition = DISCOUNT_DEFINITIONS[number - 1]

        discount_id = generate_id(org_id, "discounts", number)

        discount = {
            "discount_id": discount_id,
            "org_id": org_id,
            "discount_name": definition["discount_name"],
            "discount_type": "PERCENTAGE",
            "discount_percentage": definition["discount_percentage"],
            "valid_from": definition["valid_from"],
            "valid_until": definition["valid_until"],
            "is_active": (
                definition["valid_from"]
                <= processing_date
                <= definition["valid_until"]
            ),
            "created_at": created_at,
            "updated_at": created_at
        }

        discounts.append(discount)

    return discounts


# Generate orders
def generate_orders(
    org_id,
    number_of_records,
    customers,
    processing_date,
    start_number=1,
    status_distribution=None
):
    """Generate orders linked to existing customers."""

    if not isinstance(number_of_records, int) or isinstance(number_of_records, bool) or number_of_records < 0:
        raise ValueError("Number of records must be a non-negative integer.")

    if not isinstance(start_number, int) or isinstance(start_number, bool) or start_number <= 0:
        raise ValueError("Starting number must be a positive integer.")

    if not isinstance(processing_date, date) or isinstance(processing_date, datetime):
        raise ValueError("Processing date must be a date object.")

    if not isinstance(org_id, str) or not org_id.strip():
        raise ValueError("Organisation ID must be a non-empty string.")

    org_id = org_id.strip().upper()

    # Validate the organisation ID format.
    generate_id(org_id, "orders", 1)

    # Validate customer records and organisation ownership.
    customer_ids = []

    for customer in customers:
        if not isinstance(customer, dict):
            raise ValueError("Each customer must be a dictionary.")

        if customer.get("org_id") != org_id:
            raise ValueError("Customer belongs to a different organisation.")

        customer_id = customer.get("customer_id")

        if not isinstance(customer_id, str) or not customer_id:
            raise ValueError("Customer record has an invalid customer ID.")

        if customer_id not in customer_ids:
            customer_ids.append(customer_id)

    if number_of_records > 0 and not customer_ids:
        raise ValueError("Customers are required to generate orders.")

    # Validate and prepare order statuses.
    if not isinstance(status_distribution, dict):
        raise ValueError("Order status distribution must be a dictionary.")

    allowed_statuses = {
        "DELIVERED",
        "SHIPPED",
        "PROCESSING",
        "CONFIRMED",
        "PENDING",
        "CANCELLED"
    }

    if set(status_distribution) != allowed_statuses:
        raise ValueError("Invalid order statuses in status distribution.")

    for status, count in status_distribution.items():
        if not isinstance(count, int) or isinstance(count, bool) or count < 0:
            raise ValueError(
                f"Invalid count for order status '{status}'."
            )

    order_statuses = []

    for status, count in status_distribution.items():
        order_statuses.extend([status] * count)

    if len(order_statuses) != number_of_records:
        raise ValueError(
            "Order status distribution must equal the number of records."
        )

    # Shuffle statuses to distribute them across orders.
    _rng.shuffle(order_statuses)

    orders = []

    created_at = datetime.combine(
        processing_date,
        time.min,
        tzinfo=timezone.utc
    )

    for number in range(start_number, start_number + number_of_records):

        order_id = generate_id(org_id, "orders", number)

        customer_id = _rng.choice(tuple(customer_ids))

        order = {
            "order_id": order_id,
            "org_id": org_id,
            "customer_id": customer_id,
            "order_date": processing_date,
            "order_status": order_statuses[number - start_number],
            "total_amount": Decimal("0.00"),
            "created_at": created_at,
            "updated_at": created_at
        }

        orders.append(order)

    return orders



def generate_order_items(
    org_id,
    number_of_records,
    orders,
    products,
    processing_date,
    start_number=1
):
    """Generate order items linked to existing orders and products."""

    if not isinstance(number_of_records, int) or isinstance(number_of_records, bool) or number_of_records < 0:
        raise ValueError("Number of records must be a non-negative integer.")

    if not isinstance(start_number, int) or isinstance(start_number, bool) or start_number <= 0:
        raise ValueError("Starting number must be a positive integer.")

    if not isinstance(processing_date, date) or isinstance(processing_date, datetime):
        raise ValueError("Processing date must be a date object.")

    if not isinstance(org_id, str) or not org_id.strip():
        raise ValueError("Organisation ID must be a non-empty string.")

    org_id = org_id.strip().upper()

    # Validate organisation ID format.
    generate_id(org_id, "order_items", 1)

    # Validate orders.
    for order in orders:
        if not isinstance(order, dict):
            raise ValueError("Each order must be a dictionary.")

        if order.get("org_id") != org_id:
            raise ValueError("Order belongs to a different organisation.")

        if not isinstance(order.get("order_id"), str):
            raise ValueError("Order has an invalid order ID.")

        if not isinstance(order.get("total_amount"), Decimal):
            raise ValueError("Order total must use Decimal.")

    # Validate products.
    for product in products:
        if not isinstance(product, dict):
            raise ValueError("Each product must be a dictionary.")

        if product.get("org_id") != org_id:
            raise ValueError("Product belongs to a different organisation.")

        if not isinstance(product.get("product_id"), str):
            raise ValueError("Product has an invalid product ID.")

        if not isinstance(product.get("unit_price"), Decimal):
            raise ValueError("Product price must use Decimal.")

        if product["unit_price"] <= 0:
            raise ValueError("Product price must be greater than zero.")

    if number_of_records > 0 and not orders:
        raise ValueError("Orders are required to generate order items.")

    if number_of_records > 0 and not products:
        raise ValueError("Products are required to generate order items.")

    order_items = []

    # Ensure every order receives at least one order item.
    if number_of_records > 0 and number_of_records < len(orders):
        raise ValueError(
            "Number of order items must be at least the number of orders."
        )

    # Assign one item to every order.
    order_assignments = list(orders)

    # Distribute the remaining items randomly.
    for _ in range(number_of_records - len(orders)):
        order_assignments.append(_rng.choice(orders))

    # Shuffle the order assignments.
    _rng.shuffle(order_assignments)

    order_items = []

    created_at = datetime.combine(
        processing_date,
        time.min,
        tzinfo=timezone.utc
    )

    for index, number in enumerate(
        range(start_number, start_number + number_of_records)
    ):

        order = order_assignments[index]
        product = _rng.choice(products)

        quantity = _rng.randint(1, 5)

        unit_price = product["unit_price"]
        subtotal = unit_price * quantity

        order_item = {
            "order_item_id": generate_id(
                org_id,
                "order_items",
                number
            ),
            "org_id": org_id,
            "order_id": order["order_id"],
            "product_id": product["product_id"],
            "quantity": quantity,
            "unit_price": unit_price,
            "subtotal": subtotal,
            "created_at": created_at
        }

        order["total_amount"] += subtotal

        order_items.append(order_item)

    return order_items


# Generate payments
def generate_payments(
    org_id,
    number_of_records,
    orders,
    processing_date,
    start_number=1
):
    """Generate one payment for each valid organisation-specific order."""

    if not isinstance(number_of_records, int) or isinstance(number_of_records, bool) or number_of_records < 0:
        raise ValueError("Number of records must be a non-negative integer.")

    if not isinstance(start_number, int) or isinstance(start_number, bool) or start_number <= 0:
        raise ValueError("Starting number must be a positive integer.")

    if not isinstance(processing_date, date) or isinstance(processing_date, datetime):
        raise ValueError("Processing date must be a date object.")

    if not isinstance(org_id, str) or not org_id.strip():
        raise ValueError("Organisation ID must be a non-empty string.")

    org_id = org_id.strip().upper()
    generate_id(org_id, "payments", 1)

    order_records = []
    order_ids = set()

    for order in orders:
        if not isinstance(order, dict):
            raise ValueError("Each order must be a dictionary.")

        if order.get("org_id") != org_id:
            raise ValueError("Order belongs to a different organisation.")

        order_id = order.get("order_id")
        order_status = order.get("order_status")
        total_amount = order.get("total_amount")

        if not isinstance(order_id, str) or not order_id:
            raise ValueError("Order record has an invalid order ID.")

        if order_id in order_ids:
            raise ValueError("Duplicate order found.")

        if order_status not in [
            "PENDING", "CONFIRMED", "PROCESSING",
            "SHIPPED", "DELIVERED", "CANCELLED"
        ]:
            raise ValueError("Order has an invalid status.")

        if not isinstance(total_amount, Decimal) or total_amount < Decimal("0.00"):
            raise ValueError("Order has an invalid total amount.")

        order_ids.add(order_id)
        order_records.append(order)


    if number_of_records > len(order_records):
        raise ValueError("Not enough unique orders to generate the requested payments.")

    # Define permitted payment statuses for each order status.
    payment_status_rules = {
        "DELIVERED": ["SUCCESSFUL"],
        "SHIPPED": ["SUCCESSFUL"],
        "PROCESSING": ["SUCCESSFUL"],
        "CONFIRMED": ["SUCCESSFUL"],
        "PENDING": ["PENDING", "SUCCESSFUL", "FAILED"],
        "CANCELLED": ["SUCCESSFUL", "FAILED"]
    }

    payments = []

    created_at = datetime.combine(
        processing_date,
        time.min,
        tzinfo=timezone.utc
    )

    selected_orders = _rng.sample(
    order_records,
    number_of_records
)

    for number, order in enumerate(selected_orders, start=start_number):

        payment_id = generate_id(
            org_id,
            "payments",
            number
        )

        allowed_statuses = payment_status_rules[
            order["order_status"]
        ]

        payment_status = _rng.choice(allowed_statuses)

        payment = {
            "payment_id": payment_id,
            "org_id": org_id,
            "order_id": order["order_id"],
            "payment_method": _rng.choice(PAYMENT_METHODS),
            "payment_status": payment_status,
            "amount": order["total_amount"],
            "transaction_reference": f"TXN-{payment_id}",
            "created_at": created_at,
            "updated_at": created_at
        }

        payments.append(payment)

    return payments


def generate_inventory(
    org_id,
    number_of_records,
    products,
    processing_date,
    start_number=1
):
    """Generate inventory records linked to valid organisation-specific products."""

    if not isinstance(number_of_records, int) or isinstance(number_of_records, bool) or number_of_records < 0:
        raise ValueError("Number of records must be a non-negative integer.")

    if not isinstance(start_number, int) or isinstance(start_number, bool) or start_number <= 0:
        raise ValueError("Starting number must be a positive integer.")

    if not isinstance(processing_date, date) or isinstance(processing_date, datetime):
        raise ValueError("Processing date must be a date object.")

    if not isinstance(org_id, str) or not org_id.strip():
        raise ValueError("Organisation ID must be a non-empty string.")

    org_id = org_id.strip().upper()
    generate_id(org_id, "inventory", 1)

    product_records = []

    for product in products:
        if not isinstance(product, dict):
            raise ValueError("Each product must be a dictionary.")

        if product.get("org_id") != org_id:
            raise ValueError("Product belongs to a different organisation.")

        product_id = product.get("product_id")

        if not isinstance(product_id, str) or not product_id:
            raise ValueError("Product record has an invalid product ID.")

        if product_id in [record["product_id"] for record in product_records]:
            raise ValueError("Duplicate product IDs are not allowed.")

        product_records.append(product)

    if number_of_records > len(product_records):
        raise ValueError("Inventory records cannot exceed the available products.")

    if number_of_records > 0 and not product_records:
        raise ValueError("Products are required to generate inventory.")

    inventory_records = []

    created_at = datetime.combine(
        processing_date,
        time.min,
        tzinfo=timezone.utc
    )

    selected_products = product_records[:number_of_records]

    for number, product in enumerate(
        selected_products,
        start=start_number
    ):
        inventory_id = generate_id(org_id, "inventory", number)

        inventory = {
            "inventory_id": inventory_id,
            "org_id": org_id,
            "product_id": product["product_id"],
            "quantity_available": _rng.randint(10, 500),
            "created_at": created_at,
            "updated_at": created_at
        }

        inventory_records.append(inventory)

    return inventory_records


def generate_shipments(
    org_id,
    number_of_records,
    orders,
    payments,
    processing_date,
    start_number=1
):
    """Generate shipments for eligible organisation-specific orders."""

    if not isinstance(number_of_records, int) or isinstance(number_of_records, bool) or number_of_records < 0:
        raise ValueError("Number of records must be a non-negative integer.")

    if not isinstance(start_number, int) or isinstance(start_number, bool) or start_number <= 0:
        raise ValueError("Starting number must be a positive integer.")

    if not isinstance(processing_date, date) or isinstance(processing_date, datetime):
        raise ValueError("Processing date must be a date object.")

    if not isinstance(org_id, str) or not org_id.strip():
        raise ValueError("Organisation ID must be a non-empty string.")

    org_id = org_id.strip().upper()
    generate_id(org_id, "shipments", 1)

    successful_order_ids = set()

    for payment in payments:

        if not isinstance(payment, dict):
            raise ValueError("Each payment must be a dictionary.")

        if payment.get("org_id") != org_id:
            raise ValueError("Payment belongs to a different organisation.")

        order_id = payment.get("order_id")

        if not isinstance(order_id, str) or not order_id:
            raise ValueError("Payment has an invalid order ID.")

        if payment.get("payment_status") not in [
            "PENDING", "SUCCESSFUL", "FAILED"
        ]:
            raise ValueError("Payment has an invalid status.")

        if payment["payment_status"] == "SUCCESSFUL":
            successful_order_ids.add(order_id)

    eligible_orders = []
    seen_order_ids = set()

    shipment_status_mapping = {
        "PROCESSING": "PROCESSING",
        "SHIPPED": "IN_TRANSIT",
        "DELIVERED": "DELIVERED"
    }

    valid_order_statuses = {
        "PENDING",
        "CONFIRMED",
        "PROCESSING",
        "SHIPPED",
        "DELIVERED",
        "CANCELLED"
    }

    for order in orders:

        if not isinstance(order, dict):
            raise ValueError("Each order must be a dictionary.")

        if order.get("org_id") != org_id:
            raise ValueError("Order belongs to a different organisation.")

        order_id = order.get("order_id")

        if not isinstance(order_id, str) or not order_id:
            raise ValueError("Order has an invalid order ID.")

        if order_id in seen_order_ids:
            raise ValueError("Duplicate order IDs are not allowed.")

        seen_order_ids.add(order_id)

        order_status = order.get("order_status")

        if order_status not in valid_order_statuses:
            raise ValueError("Order has an invalid status.")

        if order_status in shipment_status_mapping:
            if order_id in successful_order_ids:
                eligible_orders.append(order)

    if number_of_records > len(eligible_orders):
        raise ValueError(
            "Requested shipments exceed the number of eligible orders."
        )

    shipments = []

    created_at = datetime.combine(
        processing_date,
        time.min,
        tzinfo=timezone.utc
    )

    selected_orders = eligible_orders[:number_of_records]

    for number, order in enumerate(
        selected_orders,
        start=start_number
    ):

        shipment_id = generate_id(org_id, "shipments", number)

        shipment = {
            "shipment_id": shipment_id,
            "org_id": org_id,
            "order_id": order["order_id"],
            "shipping_provider": _rng.choice(SHIPPING_PROVIDERS),
            "tracking_number": f"TRK-{shipment_id}",
            "shipment_status": shipment_status_mapping[
                order["order_status"]
            ],
            "created_at": created_at,
            "updated_at": created_at
        }

        shipments.append(shipment)

    return shipments


def generate_returns(
    org_id,
    number_of_records,
    orders,
    processing_date,
    start_number=1
):
    """Generate returns linked to delivered organisation-specific orders."""

    if not isinstance(number_of_records, int) or isinstance(number_of_records, bool) or number_of_records < 0:
        raise ValueError("Number of records must be a non-negative integer.")

    if not isinstance(start_number, int) or isinstance(start_number, bool) or start_number <= 0:
        raise ValueError("Starting number must be a positive integer.")

    if not isinstance(processing_date, date) or isinstance(processing_date, datetime):
        raise ValueError("Processing date must be a date object.")

    if not isinstance(org_id, str) or not org_id.strip():
        raise ValueError("Organisation ID must be a non-empty string.")

    org_id = org_id.strip().upper()
    generate_id(org_id, "returns", 1)

    eligible_orders = []
    seen_order_ids = set()

    for order in orders:

        if not isinstance(order, dict):
            raise ValueError("Each order must be a dictionary.")

        if order.get("org_id") != org_id:
            raise ValueError("Order belongs to a different organisation.")

        order_id = order.get("order_id")

        if not isinstance(order_id, str) or not order_id:
            raise ValueError("Order has an invalid order ID.")

        if order_id in seen_order_ids:
            raise ValueError("Duplicate order IDs are not allowed.")

        seen_order_ids.add(order_id)

        if order.get("order_status") == "DELIVERED":
            eligible_orders.append(order)

    if number_of_records > len(eligible_orders):
        raise ValueError(
            "Requested returns exceed the number of delivered orders."
        )

    returns = []

    created_at = datetime.combine(
        processing_date,
        time.min,
        tzinfo=timezone.utc
    )

    selected_orders = eligible_orders[:number_of_records]

    for number, order in enumerate(
        selected_orders,
        start=start_number
    ):

        return_id = generate_id(org_id, "returns", number)

        return_record = {
            "return_id": return_id,
            "org_id": org_id,
            "order_id": order["order_id"],
            "return_reason": _rng.choice(RETURN_REASONS),
            "return_status": "PENDING",
            "created_at": created_at,
            "updated_at": created_at
        }

        returns.append(return_record)

    return returns


def generate_reviews(
    org_id,
    number_of_records,
    customers,
    orders,
    order_items,
    processing_date,
    start_number=1
):
    """Generate reviews for delivered order items purchased by valid customers."""

    if not isinstance(number_of_records, int) or isinstance(number_of_records, bool) or number_of_records < 0:
        raise ValueError("Number of records must be a non-negative integer.")

    if not isinstance(start_number, int) or isinstance(start_number, bool) or start_number <= 0:
        raise ValueError("Starting number must be a positive integer.")

    if not isinstance(processing_date, date) or isinstance(processing_date, datetime):
        raise ValueError("Processing date must be a date object.")

    if not isinstance(org_id, str) or not org_id.strip():
        raise ValueError("Organisation ID must be a non-empty string.")

    org_id = org_id.strip().upper()
    generate_id(org_id, "reviews", 1)

    customer_records = {}

    for customer in customers:

        if not isinstance(customer, dict):
            raise ValueError("Each customer must be a dictionary.")

        if customer.get("org_id") != org_id:
            raise ValueError("Customer belongs to a different organisation.")

        customer_id = customer.get("customer_id")

        if not isinstance(customer_id, str) or not customer_id:
            raise ValueError("Customer has an invalid customer ID.")

        if customer_id in customer_records:
            raise ValueError("Duplicate customer IDs are not allowed.")

        customer_records[customer_id] = customer

    order_records = {}

    for order in orders:

        if not isinstance(order, dict):
            raise ValueError("Each order must be a dictionary.")

        if order.get("org_id") != org_id:
            raise ValueError("Order belongs to a different organisation.")

        order_id = order.get("order_id")
        customer_id = order.get("customer_id")
        order_status = order.get("order_status")

        if not isinstance(order_id, str) or not order_id:
            raise ValueError("Order has an invalid order ID.")

        if order_id in order_records:
            raise ValueError("Duplicate order IDs are not allowed.")

        if customer_id not in customer_records:
            raise ValueError("Order references an invalid customer.")

        if order_status not in [
            "PENDING",
            "CONFIRMED",
            "PROCESSING",
            "SHIPPED",
            "DELIVERED",
            "CANCELLED"
        ]:
            raise ValueError("Order has an invalid status.")

        order_records[order_id] = order

    eligible_reviews = []
    seen_order_item_ids = set()

    for order_item in order_items:

        if not isinstance(order_item, dict):
            raise ValueError("Each order item must be a dictionary.")

        if order_item.get("org_id") != org_id:
            raise ValueError("Order item belongs to a different organisation.")

        order_item_id = order_item.get("order_item_id")
        order_id = order_item.get("order_id")

        if not isinstance(order_item_id, str) or not order_item_id:
            raise ValueError("Order item has an invalid ID.")

        if order_item_id in seen_order_item_ids:
            raise ValueError("Duplicate order item IDs are not allowed.")

        seen_order_item_ids.add(order_item_id)

        order = order_records.get(order_id)

        if order is None:
            raise ValueError("Order item references an invalid order.")

        if order["order_status"] == "DELIVERED":
            eligible_reviews.append({
                "order_item_id": order_item_id,
                "order_id": order_id,
                "customer_id": order["customer_id"]
            })

    if number_of_records > len(eligible_reviews):
        raise ValueError(
            "Requested reviews exceed the number of eligible delivered order items."
        )

    selected_reviews = _rng.sample(
        eligible_reviews,
        number_of_records
    )

    reviews = []

    created_at = datetime.combine(
        processing_date,
        time.min,
        tzinfo=timezone.utc
    )

    for number, eligible_review in enumerate(
        selected_reviews,
        start=start_number
    ):

        review_id = generate_id(org_id, "reviews", number)

        review = {
            "review_id": review_id,
            "org_id": org_id,
            "customer_id": eligible_review["customer_id"],
            "order_item_id": eligible_review["order_item_id"],
            "rating": _rng.randint(1, 5),
            "review_text": _rng.choice(REVIEW_COMMENTS),
            "created_at": created_at,
            "updated_at": created_at
        }

        reviews.append(review)

    return reviews