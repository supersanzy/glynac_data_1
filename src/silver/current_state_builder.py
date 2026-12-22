import os
import re
import yaml
import clickhouse_connect

from dotenv import load_dotenv
from pathlib import Path


CONFIG_DIR = Path("config/silver")


def quote_identifier(identifier):
    """Validate and quote SQL identifiers."""

    if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", identifier):
        raise ValueError(f"Invalid SQL identifier: {identifier}")

    return f"`{identifier}`"


def load_config(config_path):
    with open(config_path, "r", encoding="utf-8") as file:
        return yaml.safe_load(file)


def generate_current_view_sql(config):
    """Generate a view containing the latest snapshot per entity."""

    source_database = quote_identifier(
        config["target"]["database"]
    )

    source_table = quote_identifier(
        config["target"]["table"]
    )

    view_name = quote_identifier(
        config["target"]["table"] + "_current"
    )

    columns = list(config["columns"].keys())

    business_key = config["business_key"]

    # Validate the business key configuration.
    if "org_id" not in business_key:
        raise ValueError(
            f"{config['table_name']} must include org_id."
        )

    if "processing_date" not in business_key:
        raise ValueError(
            f"{config['table_name']} must include processing_date."
        )

    # Remove processing_date to identify the actual entity.
    partition_keys = [
        column
        for column in business_key
        if column != "processing_date"
    ]

    partition_sql = ", ".join(
        quote_identifier(column)
        for column in partition_keys
    )

    column_sql = ", ".join(
        quote_identifier(column)
        for column in columns
    )

    return f"""
    CREATE OR REPLACE VIEW {source_database}.{view_name} AS

    SELECT
        {column_sql}

    FROM
    (
        SELECT
            {column_sql},

            row_number() OVER
            (
                PARTITION BY {partition_sql}
                ORDER BY processing_date DESC
            ) AS row_num

        FROM {source_database}.{source_table}
    )

    WHERE row_num = 1
    """


def get_clickhouse_client():

    load_dotenv(".env")

    return clickhouse_connect.get_client(
        host=os.getenv("CLICKHOUSE_HOST", "localhost"),
        port=int(os.getenv("CLICKHOUSE_PORT", "8124")),
        username=os.getenv("CLICKHOUSE_USER"),
        password=os.getenv("CLICKHOUSE_PASSWORD")
    )


def run_current_state_pipeline(config_path, client):

    config = load_config(config_path)

    view_sql = generate_current_view_sql(config)

    view_name = config["target"]["table"] + "_current"

    print(f"Creating current-state view: {view_name}")

    client.command(view_sql)

    print(f"Successfully created: {view_name}")


def main():

    client = get_clickhouse_client()

    try:
        config_files = sorted(CONFIG_DIR.glob("*.yaml"))

        for config_file in config_files:

            print(f"\nProcessing: {config_file.name}")

            run_current_state_pipeline(config_file, client)

        print("\nAll current-state views created successfully.")

    finally:
        client.close()


if __name__ == "__main__":
    main()