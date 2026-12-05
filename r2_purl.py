#!/usr/bin/env python3

import os
import sys
import argparse

import boto3
from botocore.exceptions import ClientError, BotoCoreError


def main():
    parser = argparse.ArgumentParser(
        description="Generate a presigned download URL for Cloudflare R2."
    )

    parser.add_argument(
        "bucket",
        help="R2 bucket name"
    )

    parser.add_argument(
        "--key",
        help="Object key (path) inside the bucket"
    )

    parser.add_argument(
        "--expires",
        type=int,
        default=3600,
        help="URL expiration time in seconds (default: 3600)"
    )

    args = parser.parse_args()

    if not 1 <= args.expires <= 604800:
        parser.error("Expiration must be between 1 and 604800 seconds.")

    # R2 credentials
    account_id = os.environ.get("R2_ACCOUNT_ID")
    access_key = os.environ.get("R2_ACCESS_KEY_ID")
    secret_key = os.environ.get("R2_SECRET_ACCESS_KEY")

    if not all([account_id, access_key, secret_key]):
        print("Error: Missing R2 credentials.", file=sys.stderr)
        sys.exit(1)

    endpoint_url = (
        f"https://{account_id}.r2.cloudflarestorage.com"
    )

    # Initialize S3 client
    s3 = boto3.client(
        service_name="s3",
        endpoint_url=endpoint_url,
        aws_access_key_id=access_key,
        aws_secret_access_key=secret_key,
        region_name="auto"
    )

    try:
        # Generate presigned GET URL
        url = s3.generate_presigned_url(
            ClientMethod="get_object",
            Params={
                "Bucket": args.bucket,
                "Key": args.key
            },
            ExpiresIn=args.expires
        )

        print(url)

    except (ClientError, BotoCoreError) as e:
        print(f"Error generating URL: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
