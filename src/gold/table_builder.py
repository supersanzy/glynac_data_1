import re
import os
import yaml

import clickhouse_connect

from dotenv import load_dotenv
from pathlib import Path


CONFIG_DIR = Path("config/gold")


def load_gold_config(config_path):

    with open(config_path, "r") as file:
        return yaml.safe_load(file)


def quote_identifier(identifier):

    if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", identifier):
        raise ValueError(f"Invalid SQL identifier: {identifier}")

    return f"`{identifier}`"


def generate_create_table_sql(config):

    database = quote_identifier(config["target"]["database"])
    table = quote_identifier(config["target"]["table"])

    columns = config["columns"]

    column_definitions = []

    for column_name, data_type in columns.items():

        column = quote_identifier(column_name)

        column_definitions.append(
            f"{column} {data_type}"
        )

    column_sql = ",\n    ".join(column_definitions)

    engine = config["storage"]["engine"]

    order_by = ", ".join(
        quote_identifier(column)
        for column in config["storage"]["order_by"]
    )

    partition_by = config["storage"]["partition_by"]

    return f"""
    CREATE TABLE IF NOT EXISTS {database}.{table}
    (
        {column_sql}
    )
    ENGINE = {engine}
    PARTITION BY {partition_by}
    ORDER BY ({order_by})
    """


def generate_transformation_sql(config):

    database = quote_identifier(config["target"]["database"])
    table = quote_identifier(config["target"]["table"])

    columns = ", ".join(
        quote_identifier(column)
        for column in config["columns"]
    )

    query = config["query"].strip().rstrip(";")

    return f"""
    INSERT INTO {database}.{table}
    ({columns})

    {query}
    """


def get_clickhouse_client():

    load_dotenv(".env")

    return clickhouse_connect.get_client(
        host=os.getenv("CLICKHOUSE_HOST", "localhost"),
        port=int(os.getenv("CLICKHOUSE_PORT", "8124")),
        username=os.getenv("CLICKHOUSE_USER"),
        password=os.getenv("CLICKHOUSE_PASSWORD")
    )


def run_gold_pipeline(config_path):

    config = load_gold_config(config_path)

    client = get_clickhouse_client()

    try:

        create_table_sql = generate_create_table_sql(config)

        print("Creating Gold table...")

        client.command(create_table_sql)

        strategy = config["load"]["strategy"]

        if strategy == "full_refresh":

            target = config["target"]

            database = quote_identifier(target["database"])
            table = quote_identifier(target["table"])

            print("Truncating existing Gold data...")

            client.command(
                f"TRUNCATE TABLE {database}.{table}"
            )

        else:
            raise ValueError(
                f"Unsupported Gold loading strategy: {strategy}"
            )

        transformation_sql = generate_transformation_sql(config)

        print("Transforming and loading Gold data...")

        client.command(transformation_sql)

        print("Gold pipeline completed successfully.")

    finally:
        client.close()


if __name__ == "__main__":

    config_files = sorted(CONFIG_DIR.glob("*.yaml"))

    for config_file in config_files:

        print(f"\nProcessing: {config_file.name}")

        run_gold_pipeline(config_file)