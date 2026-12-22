import argparse
from pathlib import Path

import pyarrow as pa
import pyarrow.orc as orc
import yaml


def arrow_to_clickhouse(data_type):
    """Convert a PyArrow data type to a ClickHouse data type."""

    if pa.types.is_string(data_type) or pa.types.is_large_string(data_type):
        return "String"

    if pa.types.is_boolean(data_type):
        return "Bool"

    if pa.types.is_int8(data_type):
        return "Int8"

    if pa.types.is_int16(data_type):
        return "Int16"

    if pa.types.is_int32(data_type):
        return "Int32"

    if pa.types.is_int64(data_type):
        return "Int64"

    if pa.types.is_uint8(data_type):
        return "UInt8"

    if pa.types.is_uint16(data_type):
        return "UInt16"

    if pa.types.is_uint32(data_type):
        return "UInt32"

    if pa.types.is_uint64(data_type):
        return "UInt64"

    if pa.types.is_float32(data_type):
        return "Float32"

    if pa.types.is_float64(data_type):
        return "Float64"

    if pa.types.is_decimal(data_type):
        return f"Decimal({data_type.precision}, {data_type.scale})"

    if pa.types.is_date32(data_type) or pa.types.is_date64(data_type):
        return "Date"

    if pa.types.is_timestamp(data_type):
        return "DateTime64(3)"

    if pa.types.is_binary(data_type) or pa.types.is_large_binary(data_type):
        return "String"

    if pa.types.is_list(data_type) or pa.types.is_large_list(data_type):
        inner_type = arrow_to_clickhouse(data_type.value_type)
        return f"Array({inner_type})"

    raise TypeError(
        f"Unsupported ORC data type: {data_type}"
    )


def inspect_orc_schema(file_path):
    """Read an ORC file and return its discovered columns."""

    path = Path(file_path)

    if not path.is_file():
        raise FileNotFoundError(f"ORC file not found: {path}")

    orc_file = orc.ORCFile(path)

    schema = orc_file.schema

    columns = {}

    for field in schema:
        columns[field.name] = arrow_to_clickhouse(field.type)

    return columns


def generate_bronze_config(
    table_name,
    columns,
    endpoint,
    bucket
):
    """Build a draft Bronze YAML configuration."""

    config = {
        "table_name": table_name,

        "source": {
            "type": "s3",
            "endpoint": endpoint,
            "bucket": bucket,
            "path": f"source/{table_name}/*/*/data.orc",
            "format": "ORC",
        },

        "target": {
            "database": "bronze",
            "table": table_name,
        },

        "columns": columns,

        "partitions": {
            "processing_date": {
                "column": "processing_date",
                "source": "object_path",
                "data_type": "Date",
            }
        },
    }

    # Add organisation partitioning only if org_id exists.
    if "org_id" in columns:
        config["partitions"]["organisation"] = {
            "column": "org_id",
            "source": "orc",
        }

    return config


def main():

    parser = argparse.ArgumentParser(
        description="Inspect an ORC file and generate a draft Bronze YAML configuration."
    )

    parser.add_argument(
        "--file",
        required=True,
        help="Path to the local ORC file."
    )

    parser.add_argument(
        "--table",
        required=True,
        help="Target table name."
    )

    parser.add_argument(
        "--output",
        required=True,
        help="Output YAML file path."
    )

    parser.add_argument(
        "--endpoint",
        default="http://minio:9000",
        help="S3-compatible storage endpoint."
    )

    parser.add_argument(
        "--bucket",
        default="glynac-data",
        help="Object storage bucket."
    )

    args = parser.parse_args()

    columns = inspect_orc_schema(args.file)

    config = generate_bronze_config(
        table_name=args.table,
        columns=columns,
        endpoint=args.endpoint,
        bucket=args.bucket,
    )

    output_path = Path(args.output)

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with output_path.open("w") as file:
        yaml.safe_dump(
            config,
            file,
            sort_keys=False
        )

    print("\nORC schema discovered successfully.")

    print("\nDiscovered columns:")

    for column, data_type in columns.items():
        print(f"  {column}: {data_type}")

    print(f"\nDraft Bronze configuration saved to: {output_path}")


if __name__ == "__main__":
    main()