#!/usr/bin/env python3

import os
import sys
import argparse
from pathlib import Path

import boto3
from botocore.exceptions import ClientError, BotoCoreError


def progress_callback(bytes_transferred):
    progress_callback.transferred += bytes_transferred

    if progress_callback.total > 0:
        percentage = (
            progress_callback.transferred / progress_callback.total
        ) * 100

        print(
            f"\rUploading: {percentage:.2f}% "
            f"({progress_callback.transferred}/{progress_callback.total} bytes)",
            end="",
            flush=True
        )


progress_callback.transferred = 0
progress_callback.total = 0


def main():
    parser = argparse.ArgumentParser(
        description="Upload a file to Cloudflare R2 using S3 API."
    )

    parser.add_argument(
        "file",
        help="Path to the file to upload"
    )

    parser.add_argument(
        "bucket",
        help="R2 bucket name"
    )

    parser.add_argument(
        "--key",
        help="Object key (defaults to filename)"
    )

    args = parser.parse_args()

    file_path = Path(args.file)

    if not file_path.is_file():
        print(f"Error: File does not exist: {file_path}", file=sys.stderr)
        sys.exit(1)

    # R2 configuration
    account_id = os.environ.get("R2_ACCOUNT_ID")
    access_key = os.environ.get("R2_ACCESS_KEY_ID")
    secret_key = os.environ.get("R2_SECRET_ACCESS_KEY")

    if not all([account_id, access_key, secret_key]):
        print("Error: Missing R2 credentials.", file=sys.stderr)
        print(
            "Set R2_ACCOUNT_ID, R2_ACCESS_KEY_ID and "
            "R2_SECRET_ACCESS_KEY environment variables.",
            file=sys.stderr
        )
        sys.exit(1)

    endpoint_url = (
        f"https://{account_id}.r2.cloudflarestorage.com"
    )

    object_key = args.key or file_path.name

    # Create S3 client
    s3 = boto3.client(
        service_name="s3",
        endpoint_url=endpoint_url,
        aws_access_key_id=access_key,
        aws_secret_access_key=secret_key,
        region_name="auto"
    )

    try:
        file_size = file_path.stat().st_size
        progress_callback.total = file_size

        print(f"File:   {file_path}")
        print(f"Bucket: {args.bucket}")
        print(f"Key:    {object_key}")
        print(f"Size:   {file_size} bytes")
        print()

        # Upload file
        s3.upload_file(
            str(file_path),
            args.bucket,
            object_key,
            Callback=progress_callback
        )

        print("\n\nUpload successful!")

    except (ClientError, BotoCoreError, OSError) as e:
        print(f"\nUpload failed: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
