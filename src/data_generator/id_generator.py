import re

ENTITY_CODES = {
        "customers": "CUST",
        "categories": "CAT",
        "suppliers": "SUP",
        "products": "PROD",
        "discounts": "DISC",
        "orders": "ORD",
        "order_items": "ITEM",
        "payments": "PAY",
        "inventory": "INV",
        "shipments": "SHIP",
        "returns": "RET",
        "reviews": "REV"
    }

def generate_id(org_id, entity_name, number):
    """Generate a unique, organisation-specific entity ID."""

    if not isinstance(number, int) or isinstance(number, bool) or number <= 0:
        raise ValueError("Number must be a positive integer.")

    if not isinstance(org_id, str) or not org_id.strip():
        raise ValueError("Organisation ID must be a non-empty string.")

    org_id = org_id.strip().upper()

    if not re.fullmatch(r"ORG_\d{3}", org_id):
        raise ValueError("Invalid organisation ID format.")

    if not isinstance(entity_name, str) or not entity_name.strip():
        raise ValueError("Entity name must be a non-empty string.")
    entity_name = entity_name.lower()

    entity_code = ENTITY_CODES.get(entity_name)

    if entity_code is None:
        raise ValueError(f"Entity name '{entity_name}' is not valid.")

    # print(f"{org_id}_{entity_code}_{number:04d}")
    



# generate_id("abc_0034", "prODUcts", 12)







    return f"{org_id}_{entity_code}_{number:04d}"


