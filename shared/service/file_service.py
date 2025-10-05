import mimetypes
import os
from urllib.parse import quote

import aioboto3
from botocore.client import Config


DO_REGION = os.getenv("DO_REGION")
DO_ENDPOINT = os.getenv("DO_ENDPOINT")
DO_ACCESS_KEY = os.getenv("DO_ACCESS_KEY")
DO_SECRET_KEY = os.getenv("DO_SECRET_KEY")
DO_SPACE_NAME = os.getenv("DO_SPACE_NAME")

session = aioboto3.Session()


async def upload_file_to_space(file_obj, filename: str, folder: str = "uploads") -> str:
    key = f"{folder}/{filename}"
    mime_type, _ = mimetypes.guess_type(filename)
    content_type = mime_type or 'application/octet-stream'

    async with session.client(
        's3',
        region_name=DO_REGION,
        endpoint_url=DO_ENDPOINT,
        aws_access_key_id=DO_ACCESS_KEY,
        aws_secret_access_key=DO_SECRET_KEY,
        config=Config(signature_version='s3v4')
    ) as client:
        await client.upload_fileobj(
            Fileobj=file_obj,
            Bucket=DO_SPACE_NAME,
            Key=key,
            ExtraArgs={'ACL': 'public-read', 'ContentType': content_type}
        )

    encoded_key = quote(key)
    return f"{DO_ENDPOINT}/{DO_SPACE_NAME}/{encoded_key}"


async def delete_file_from_space(file_url: str):
    base_url = f"{DO_ENDPOINT}/{DO_SPACE_NAME}/"
    if not file_url.startswith(base_url):
        raise ValueError("Invalid file URL")

    object_key = file_url[len(base_url):]

    async with session.client(
        's3',
        region_name=DO_REGION,
        endpoint_url=DO_ENDPOINT,
        aws_access_key_id=DO_ACCESS_KEY,
        aws_secret_access_key=DO_SECRET_KEY,
        config=Config(signature_version='s3v4')
    ) as client:
        try:
            await client.delete_object(Bucket=DO_SPACE_NAME, Key=object_key)
        except Exception as e:
            raise RuntimeError(f"Failed to delete file from space: {str(e)}")
