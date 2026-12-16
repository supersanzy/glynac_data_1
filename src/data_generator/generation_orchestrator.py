from math import floor
from data_generator.config_validator import load_and_validate_configs
from data_generator.record_generator import (
    generate_customers,
    generate_categories,
    generate_suppliers,
    generate_discounts,
    generate_products,
    generate_orders,
    generate_order_items,
    generate_payments,
    generate_inventory,
    generate_shipments,
    generate_returns,
    generate_reviews
)
from storage.orc_exporter import write_orc_file


def allocate_daily_records(new_records, daily_targets):
    """Distribute entity record totals across processing days."""

    total_records = sum(new_records.values())
    total_daily_targets = sum(daily_targets)

    if total_records != total_daily_targets:
        raise ValueError(
            "Entity totals must equal the sum of daily targets."
        )

    remaining_records = new_records.copy()
    daily_allocations = []

    for daily_target in daily_targets:

        remaining_total = sum(remaining_records.values())

        allocation = {}
        remainders = {}

        # Calculate proportional allocations.
        for entity, remaining_count in remaining_records.items():

            exact_allocation = (
                remaining_count * daily_target / remaining_total
            )

            allocated = floor(exact_allocation)

            allocation[entity] = allocated
            remainders[entity] = exact_allocation - allocated

        # Calculate records still unallocated for this day.
        unallocated = daily_target - sum(allocation.values())

        # Distribute remaining records using the largest remainders.
        sorted_entities = sorted(
            remainders,
            key=remainders.get,
            reverse=True
        )

        for entity in sorted_entities:

            if unallocated == 0:
                break

            if allocation[entity] < remaining_records[entity]:
                allocation[entity] += 1
                unallocated -= 1

        # Update remaining entity totals.
        for entity, count in allocation.items():
            remaining_records[entity] -= count

        daily_allocations.append(allocation)

    # Ensure all configured records have been allocated.
    if any(count != 0 for count in remaining_records.values()):
        raise ValueError(
            f"Some records were not allocated: {remaining_records}"
        )

    return daily_allocations


def run_generation():
    """Coordinate the data generation process."""

    configs = load_and_validate_configs()

    # Extract organisation configuration.
    organisations = configs["organisations"]["organisations"]

    # Extract generation rules.
    generation_rules = configs["generation_rules"]

    status_distribution = generation_rules[
        "initial_order_status_distribution"
    ]

    initial_records = generation_rules["initial_records"]
    new_records = generation_rules["new_records"]
    updates = generation_rules["updates"]
    business_rules = generation_rules["business_rules"]
    data_integrity = generation_rules["data_integrity"]

    # Extract processing configuration.
    processing_rules = configs["pipeline_schedule"]["processing_rules"]

    processing_days = processing_rules["processing_days"]

    # Identify incremental processing days.
    incremental_days = [
        processing_day
        for processing_day in processing_days
        if processing_day["generation_type"] == "incremental"
    ]

    # Extract daily targets from the processing schedule.
    daily_targets = [
        processing_day["new_records_per_org"]
        for processing_day in incremental_days
    ]

    # Allocate entity records across the incremental days.
    daily_allocations = allocate_daily_records(
        new_records,
        daily_targets
    )

    # Associate each allocation with its processing day.
    allocations_by_day = {
        processing_day["day"]: allocation
        for processing_day, allocation in zip(
            incremental_days,
            daily_allocations
        )
    }

    print("\nIncremental allocation successfully calculated.")

    # Process each organisation.
    for organisation in organisations:

        org_id = organisation["org_id"]
        org_name = organisation["name"]

        print(f"\nProcessing organisation: {org_name} ({org_id})")

        organisation_data = {}

        # Process each day for the current organisation.
        for processing_day in processing_days:

            day = processing_day["day"]
            processing_date = processing_day["date"]
            generation_type = processing_day["generation_type"]

            if generation_type == "initial":

                # Generate customers.
                organisation_data["customers"] = generate_customers(
                    org_id,
                    initial_records["customers"]
                )

                # Generate categories.
                organisation_data["categories"] = generate_categories(
                    org_id,
                    initial_records["categories"]
                )

                # Generate suppliers.
                organisation_data["suppliers"] = generate_suppliers(
                    org_id,
                    initial_records["suppliers"]
                )

                # Generate discounts.
                organisation_data["discounts"] = generate_discounts(
                    org_id,
                    initial_records["discounts"],
                    processing_date
                )

                # Generate products.
                organisation_data["products"] = generate_products(
                    org_id,
                    initial_records["products"],
                    organisation_data["categories"],
                    organisation_data["suppliers"],
                    processing_date
                )

                # Generate orders.
                organisation_data["orders"] = generate_orders(
                    org_id,
                    initial_records["orders"],
                    organisation_data["customers"],
                    processing_date,
                    status_distribution=status_distribution
                )

                # Generate order items.
                organisation_data["order_items"] = generate_order_items(
                    org_id,
                    initial_records["order_items"],
                    organisation_data["orders"],
                    organisation_data["products"],
                    processing_date
                )

                # Generate payments.
                organisation_data["payments"] = generate_payments(
                    org_id=org_id,
                    number_of_records=initial_records["payments"],
                    orders=organisation_data["orders"],
                    processing_date=processing_date,
                    start_number=1
                )

                # Generate inventory.
                organisation_data["inventory"] = generate_inventory(
                    org_id,
                    initial_records["inventory"],
                    organisation_data["products"],
                    processing_date
                )

                # Generate shipments.
                organisation_data["shipments"] = generate_shipments(
                    org_id,
                    initial_records["shipments"],
                    organisation_data["orders"],
                    organisation_data["payments"],
                    processing_date
                )

                # Generate returns.
                organisation_data["returns"] = generate_returns(
                    org_id,
                    initial_records["returns"],
                    organisation_data["orders"],
                    processing_date
                )

                # Generate reviews.
                organisation_data["reviews"] = generate_reviews(
                    org_id,
                    initial_records["reviews"],
                    organisation_data["customers"],
                    organisation_data["orders"],
                    organisation_data["order_items"],
                    processing_date
                )

                # Display initial generation results.
                print(f"  Day {day}: Initial generation")

                for entity, records in organisation_data.items():
                    print(f"    {entity}: {len(records)}")

                for status in status_distribution:
                    count = sum(
                        1
                        for order in organisation_data["orders"]
                        if order["order_status"] == status
                    )

                    print(f"    {status}: {count}")

            elif generation_type == "incremental":

                # Retrieve the allocation for this processing day.
                daily_allocation = allocations_by_day[day]
    
                # Generate new customers.
                customer_count = daily_allocation["customers"]

                if customer_count > 0:

                    existing_count = len(organisation_data["customers"])

                    new_customers = generate_customers(
                        org_id,
                        customer_count,
                        start_number=existing_count + 1
                    )

                    organisation_data["customers"].extend(new_customers)

                    print(
                        f"    New customers: {len(new_customers)} "
                        f"| Total customers: {len(organisation_data['customers'])}"
                    )

                # Generate incremental products
                product_count = daily_allocation["products"]

                if product_count > 0:
                    existing_product_count = len(organisation_data["products"])

                    new_products = generate_products(
                        org_id,
                        product_count,
                        organisation_data["categories"],
                        organisation_data["suppliers"],
                        processing_date,
                        start_number=existing_product_count + 1
                    )

                    organisation_data["products"].extend(new_products)

                    print(
                        f"    New products: {len(new_products)} "
                        f"| Total products: {len(organisation_data['products'])}"
                    )

                # Generate incremental discounts
                discount_count = daily_allocation["discounts"]

                if discount_count > 0:
                    existing_discount_count = len(organisation_data["discounts"])

                    new_discounts = generate_discounts(
                        org_id,
                        discount_count,
                        processing_date,
                        start_number=existing_discount_count + 1
                    )

                    organisation_data["discounts"].extend(new_discounts)

                    print(
                        f"    New discounts: {len(new_discounts)} "
                        f"| Total discounts: {len(organisation_data['discounts'])}"
                    )

                # Generate incremental orders
                order_count = daily_allocation["orders"]

                new_orders = []

                if order_count > 0:
                    existing_order_count = len(organisation_data["orders"])

                    incremental_status_distribution = {
                        "DELIVERED": 0,
                        "SHIPPED": 0,
                        "PROCESSING": 1,
                        "CONFIRMED": 0,
                        "PENDING": order_count - 1,
                        "CANCELLED": 0
                    }

                    new_orders = generate_orders(
                        org_id,
                        order_count,
                        organisation_data["customers"],
                        processing_date,
                        start_number=existing_order_count + 1,
                        status_distribution=incremental_status_distribution
                    )

                    organisation_data["orders"].extend(new_orders)

                    print(
                        f"    New orders: {len(new_orders)} "
                        f"| Total orders: {len(organisation_data['orders'])}"
                    )


                # Generate incremental order items
                order_item_count = daily_allocation["order_items"]

                if order_item_count > 0:
                    existing_item_count = len(organisation_data["order_items"])

                    new_order_items = generate_order_items(
                        org_id,
                        order_item_count,
                        new_orders,
                        organisation_data["products"],
                        processing_date,
                        start_number=existing_item_count + 1
                    )

                    organisation_data["order_items"].extend(new_order_items)

                    print(
                        f"    New order items: {len(new_order_items)} "
                        f"| Total order items: {len(organisation_data['order_items'])}"
                    )


                # Generate incremental payments

                payment_count = daily_allocation["payments"]

                if payment_count > 0:

                    # Identify orders that already have payments.
                    paid_order_ids = {
                        payment["order_id"]
                        for payment in organisation_data["payments"]
                    }

                    # Find orders that have not received payments.
                    unpaid_orders = [
                        order
                        for order in organisation_data["orders"]
                        if order["order_id"] not in paid_order_ids
                    ]

                    # Prioritise orders that are not PENDING.
                    unpaid_orders.sort(
                        key=lambda order: order["order_status"] == "PENDING"
                    )

                    if payment_count > len(unpaid_orders):
                        raise ValueError(
                            f"Not enough unpaid orders for {payment_count} payments."
                        )

                    # Select the orders to receive payments today.
                    payment_orders = unpaid_orders[:payment_count]

                    existing_payment_count = len(organisation_data["payments"])

                    new_payments = generate_payments(
                        org_id,
                        payment_count,
                        payment_orders,
                        processing_date,
                        start_number=existing_payment_count + 1
                    )

                    organisation_data["payments"].extend(new_payments)

                    print(
                        f"    New payments: {len(new_payments)} "
                        f"| Total payments: {len(organisation_data['payments'])}"
                    )


                # Generate incremental shipments

                shipment_count = daily_allocation["shipments"]

                if shipment_count > 0:

                    # Identify orders that already have shipments.
                    existing_shipment_order_ids = {
                        shipment["order_id"]
                        for shipment in organisation_data["shipments"]
                    }

                    # Find orders that have not been shipped yet.
                    unshipped_orders = [
                        order
                        for order in organisation_data["orders"]
                        if order["order_id"] not in existing_shipment_order_ids
                    ]

                    existing_shipment_count = len(organisation_data["shipments"])

                    new_shipments = generate_shipments(
                        org_id,
                        shipment_count,
                        unshipped_orders,
                        organisation_data["payments"],
                        processing_date,
                        start_number=existing_shipment_count + 1
                    )

                    organisation_data["shipments"].extend(new_shipments)

                    print(
                        f"    New shipments: {len(new_shipments)} "
                        f"| Total shipments: {len(organisation_data['shipments'])}"
                    )

# Generate incremental inventory

                inventory_count = daily_allocation["inventory"]

                if inventory_count > 0:

                    # Identify products that already have inventory records.
                    existing_inventory_product_ids = {
                        inventory["product_id"]
                        for inventory in organisation_data["inventory"]
                    }

                    # Find products without inventory records.
                    products_without_inventory = [
                        product
                        for product in organisation_data["products"]
                        if product["product_id"] not in existing_inventory_product_ids
                    ]

                    existing_inventory_count = len(organisation_data["inventory"])

                    new_inventory = generate_inventory(
                        org_id,
                        inventory_count,
                        products_without_inventory,
                        processing_date,
                        start_number=existing_inventory_count + 1
                    )

                    organisation_data["inventory"].extend(new_inventory)

                    print(
                        f"    New inventory: {len(new_inventory)} "
                        f"| Total inventory: {len(organisation_data['inventory'])}"
                    )


                # Generate incremental returns

                return_count = daily_allocation["returns"]

                if return_count > 0:

                    # Identify orders that already have return records.
                    existing_return_order_ids = {
                        return_record["order_id"]
                        for return_record in organisation_data["returns"]
                    }

                    # Find delivered orders without existing returns.
                    eligible_orders = [
                        order
                        for order in organisation_data["orders"]
                        if (
                            order["order_status"] == "DELIVERED"
                            and order["order_id"] not in existing_return_order_ids
                        )
                    ]

                    existing_return_count = len(organisation_data["returns"])

                    new_returns = generate_returns(
                        org_id,
                        return_count,
                        eligible_orders,
                        processing_date,
                        start_number=existing_return_count + 1
                    )

                    organisation_data["returns"].extend(new_returns)

                    print(
                        f"    New returns: {len(new_returns)} "
                        f"| Total returns: {len(organisation_data['returns'])}"
                    )


                # Generate incremental reviews

                review_count = daily_allocation["reviews"]

                if review_count > 0:

                    # Identify order items that already have reviews.
                    existing_reviewed_item_ids = {
                        review["order_item_id"]
                        for review in organisation_data["reviews"]
                    }

                    # Keep only order items that have not been reviewed.
                    unreviewed_order_items = [
                        order_item
                        for order_item in organisation_data["order_items"]
                        if order_item["order_item_id"] not in existing_reviewed_item_ids
                    ]

                    existing_review_count = len(organisation_data["reviews"])

                    new_reviews = generate_reviews(
                        org_id,
                        review_count,
                        organisation_data["customers"],
                        organisation_data["orders"],
                        unreviewed_order_items,
                        processing_date,
                        start_number=existing_review_count + 1
                    )

                    organisation_data["reviews"].extend(new_reviews)

                    print(
                        f"    New reviews: {len(new_reviews)} "
                        f"| Total reviews: {len(organisation_data['reviews'])}"
                    )

            # Export daily organisation data to ORC and upload to MinIO.

            tables = {
                "customers": organisation_data["customers"],
                "categories": organisation_data["categories"],
                "suppliers": organisation_data["suppliers"],
                "products": organisation_data["products"],
                "discounts": organisation_data["discounts"],
                "orders": organisation_data["orders"],
                "order_items": organisation_data["order_items"],
                "payments": organisation_data["payments"],
                "inventory": organisation_data["inventory"],
                "shipments": organisation_data["shipments"],
                "returns": organisation_data["returns"],
                "reviews": organisation_data["reviews"]
            }

            for table_name, records in tables.items():

                file_path = (
                    f"data/orc/{table_name}/"
                    f"{org_id}/{processing_date}.orc"
                )

                object_name = (
                    f"source/{table_name}/"
                    f"{org_id}/{processing_date}/data.orc"
                )

                write_orc_file(
                    records,
                    file_path,
                    object_name
                )


if __name__ == "__main__":
    run_generation()
