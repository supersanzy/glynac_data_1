import os
from dotenv import load_dotenv
from minio import Minio

load_dotenv()

access_key = os.getenv("MINIO_ROOT_USER")
secret_key = os.getenv("MINIO_ROOT_PASSWORD")
bucket_name = os.getenv("BUCKET_NAME")

client = Minio('localhost:9000',
               access_key=access_key,
               secret_key=secret_key,
               secure=False)

bucket_found = client.bucket_exists(bucket_name)
if not bucket_found:
    print(f"Bucket name: {bucket_name} not found")
else:
    print(f"Bucket name: {bucket_name} exists")


def upload_file(object_name, file_path):
    result = client.fput_object(
        bucket_name, object_name, file_path
    )

    print(f"Upload successfully: {result.object_name}")

