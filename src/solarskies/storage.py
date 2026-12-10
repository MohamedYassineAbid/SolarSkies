"""S3 helpers for SeaweedFS."""

from __future__ import annotations

import boto3
from botocore.exceptions import ClientError

from solarskies.config import S3Settings, s3_settings


def s3_client(settings: S3Settings | None = None):
    s = settings or s3_settings()
    return boto3.client(
        "s3",
        endpoint_url=s.endpoint,
        aws_access_key_id=s.access_key,
        aws_secret_access_key=s.secret_key,
        region_name="us-east-1",
    )


def ensure_bucket(name: str | None = None, settings: S3Settings | None = None) -> str:
    s = settings or s3_settings()
    bucket = name or s.bucket
    client = s3_client(s)
    try:
        client.head_bucket(Bucket=bucket)
    except ClientError:
        client.create_bucket(Bucket=bucket)
    return bucket
