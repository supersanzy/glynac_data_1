import re
import yaml
import os
import clickhouse_connect
from pathlib import Path
from dotenv import load_dotenv

CONFIG_DIR = "config/bronze"
NAMED_COLLECTION = "glynac_silo"

load_dotenv()


def get_clickhouse_client():
    """Create a connection to ClickHouse."""

    return clickhouse_connect.get_client(
        host="localhost",
        port=8124,
        username=os.getenv("CLICKHOUSE_USER"),
        password=os.getenv("CLICKHOUSE_PASSWORD"),
    )


def load_bronze_config(config_path):
    """Load a Bronze table configuration from YAML."""

    with open(config_path, "r", encoding="utf-8") as file:
        config = yaml.safe_load(file)

    return config


def generate_create_table_sql(config):
    """Generate an external ClickHouse S3 table from YAML."""

    source = config["source"]
    target = config["target"]
    columns = config["columns"]

    database = target["database"]
    table = target["table"]

    # Build the complete S3 object path.
    url = (
        f"{source['endpoint']}/"
        f"{source['bucket']}/"
        f"{source['path']}"
    )

    # Define the ORC columns and their ClickHouse types.
    column_definitions = ",\n".join(
        f"    `{name}` {data_type}"
        for name, data_type in columns.items()
    )

    sql = f"""
CREATE TABLE IF NOT EXISTS `{database}`.`{table}_raw`
(
{column_definitions}
)
ENGINE = S3(
    {NAMED_COLLECTION},
    url = '{url}',
    format = '{source["format"]}'
);
"""

    return sql.strip()


def generate_create_view_sql(config):
    """Generate a Bronze view with processing_date derived from object path."""

    database = config["target"]["database"]
    table = config["target"]["table"]

    columns = list(config["columns"].keys())

    selected_columns = ",\n    ".join(
        f"`{column}`" for column in columns
    )

    sql = f"""
CREATE OR REPLACE VIEW `{database}`.`{table}` AS
SELECT
    {selected_columns},
    toDate(
        extract(_path, '/([0-9]{{4}}-[0-9]{{2}}-[0-9]{{2}})/data[.]orc$')
    ) AS processing_date
FROM `{database}`.`{table}_raw`;
"""

    return sql.strip()


if __name__ == "__main__":

    config_files = sorted(
        Path(CONFIG_DIR).glob("*.yaml")
    )

    client = get_clickhouse_client()

    try:
        for config_file in config_files:

            print(f"\nProcessing configuration: {config_file.name}")

            config = load_bronze_config(config_file)

            create_table_sql = generate_create_table_sql(config)
            create_view_sql = generate_create_view_sql(config)

            print(f"Creating external table: {config['target']['table']}_raw")
            client.command(create_table_sql)

            print(f"Creating Bronze view: {config['target']['table']}")
            client.command(create_view_sql)

            print(f"Successfully processed: {config_file.name}")

    finally:
        client.close()