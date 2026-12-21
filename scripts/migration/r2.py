"""Read and write the project's R2 bucket.

The bucket is ``brf2-assets``.  Credentials come from the vault through the
``secret`` wrapper on this host (``secret --profile psalter run -- ...``);
the R2 key pair lives in the ``psalter`` project of the vault and carries
object read/write on every bucket of the account.

The Cloudflare API token in the shared vault cannot list the bucket - it is
scoped for the Pages and Workers APIs, not for R2 - so every object is
addressed by name.
"""

from __future__ import annotations

import os
from typing import Iterable

import boto3
from botocore.client import Config

BUCKET = os.environ.get("R2_BUCKET", "brf2-assets")
PUBLIC_BASE = os.environ.get(
    "R2_PUBLIC_BASE", "https://pub-011dc1a7faab4dbbafd9b3954e64f5f8.r2.dev"
)


def client():
    endpoint = os.environ.get("R2_S3_ENDPOINT") or (
        "https://" + os.environ["CLOUDFLARE_ACCOUNT_ID"] + ".r2.cloudflarestorage.com"
    )
    return boto3.client(
        "s3",
        endpoint_url=endpoint,
        aws_access_key_id=os.environ["R2_ACCESS_KEY_ID"],
        aws_secret_access_key=os.environ["R2_SECRET_ACCESS_KEY"],
        config=Config(signature_version="s3v4", retries={"max_attempts": 5}),
    )


def public_url(key: str) -> str:
    return f"{PUBLIC_BASE}/{key}"


def head(c, key: str) -> int | None:
    """The size of an object, or None when it is not there."""
    try:
        return c.head_object(Bucket=BUCKET, Key=key)["ContentLength"]
    except Exception:
        return None


def exists(c, key: str) -> bool:
    return head(c, key) is not None


def upload(c, local_path: str, key: str) -> int:
    c.upload_file(local_path, BUCKET, key, ExtraArgs={"ContentType": _content_type(key)})
    return head(c, key) or 0


def upload_bytes(c, data: bytes, key: str) -> int:
    c.put_object(Bucket=BUCKET, Key=key, Body=data, ContentType=_content_type(key))
    return head(c, key) or 0


def _content_type(key: str) -> str:
    if key.endswith(".pdf"):
        return "application/pdf"
    if key.endswith(".mp3"):
        return "audio/mpeg"
    if key.endswith(".jpg") or key.endswith(".jpeg"):
        return "image/jpeg"
    if key.endswith(".png"):
        return "image/png"
    if key.endswith(".webp"):
        return "image/webp"
    if key.endswith(".gif"):
        return "image/gif"
    return "application/octet-stream"


def list_keys(c, prefix: str = "") -> list[str]:
    paginator = c.get_paginator("list_objects_v2")
    keys: list[str] = []
    for page in paginator.paginate(Bucket=BUCKET, Prefix=prefix):
        for obj in page.get("Contents", []):
            keys.append(obj["Key"])
    return keys


def check_all(c, keys: Iterable[str]) -> list[str]:
    """The keys that are not in the bucket."""
    missing = []
    for key in keys:
        if not exists(c, key):
            missing.append(key)
    return missing
