import pyarrow as pa
import pyarrow.orc as orc
from storage.minio_connection import upload_file
import os

def write_orc_file(records, file_path, object_name):
    table = pa.Table.from_pylist(records)

    os.makedirs(os.path.dirname(file_path), exist_ok=True)

    orc.write_table(table, file_path)

    upload_file(object_name, file_path)


# import pyarrow.orc as orc

# orc_file = orc.ORCFile("glynac-data/source/customers/ORG_001/2026-11-11/data.orc")

# print(orc_file.nrows)
# print(orc_file.schema)
   