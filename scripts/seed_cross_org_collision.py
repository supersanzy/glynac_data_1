import io
from datetime import datetime, timezone

import pyarrow as pa
import pyarrow.orc as orc

import storage.minio_connection as storage


# --------------------------------------------------
# Configuration
# --------------------------------------------------

BUCKET = "glynac-data"
PROCESSING_DATE = "2026-11-10"

CUSTOMER_ID = "CUST_COLLISION_001"

TEST_RECORDS = {
    "ORG_001": {
        "customer_id": CUSTOMER_ID,
        "org_id": "ORG_001",
        "first_name": "Alex",
        "last_name": "Johnson",
        "email": "alex.collision@urbanmart.test",
        "phone": "+2348000000001",
    },

    "ORG_002": {
        "customer_id": CUSTOMER_ID,
        "org_id": "ORG_002",
        "first_name": "Michael",
        "last_name": "Brown",
        "email": "michael.collision@techhaven.test",
        "phone": "+2348000000002",
    },
}


def get_object_bytes(object_name):
    response = storage.client.get_object(
        BUCKET,
        object_name
    )

    try:
        return response.read()
    finally:
        response.close()
        response.release_conn()


def upload_bytes(object_name, data):

    storage.client.put_object(
        BUCKET,
        object_name,
        io.BytesIO(data),
        length=len(data),
        content_type="application/octet-stream"
    )


def seed_collision():

    timestamp = datetime.now(
        timezone.utc
    ).strftime("%Y%m%d_%H%M%S")

    for org_id, record in TEST_RECORDS.items():

        object_name = (
            f"source/customers/{org_id}/"
            f"{PROCESSING_DATE}/data.orc"
        )

        backup_name = (
            f"_collision_backups/{timestamp}/"
            f"{org_id}/customers.orc"
        )

        print(f"\nProcessing {org_id}...")

        # Download the existing customer ORC file.
        original_bytes = get_object_bytes(object_name)

        existing_table = orc.ORCFile(
            pa.BufferReader(original_bytes)
        ).read()

        # Prevent accidentally inserting the same test record twice.
        if CUSTOMER_ID in existing_table.column(
            "customer_id"
        ).to_pylist():

            raise ValueError(
                f"{CUSTOMER_ID} already exists in {org_id}. "
                "No changes made to this organisation."
            )

        # Preserve the original file before modifying it.
        upload_bytes(backup_name, original_bytes)

        # Build a new Arrow table using the existing ORC schema.
        new_record = pa.Table.from_pylist(
            [record],
            schema=existing_table.schema
        )

        # Append the test record to existing customer data.
        combined_table = pa.concat_tables(
            [existing_table, new_record]
        )

        # Write the combined data back to ORC.
        output_buffer = pa.BufferOutputStream()

        orc.write_table(
            combined_table,
            output_buffer
        )

        updated_bytes = output_buffer.getvalue().to_pybytes()

        # Replace the original object with the updated file.
        upload_bytes(object_name, updated_bytes)

        print(f"Added collision record for {org_id}")
        print(f"Previous records: {existing_table.num_rows}")
        print(f"Updated records: {combined_table.num_rows}")
        print(f"Backup: {backup_name}")

    print("\nCollision seeding completed.")


if __name__ == "__main__":
    seed_collision()