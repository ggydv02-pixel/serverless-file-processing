import csv
import json
import os
from datetime import datetime, timezone
from urllib.parse import unquote_plus

import boto3

s3 = boto3.client("s3")
table = boto3.resource("dynamodb").Table(os.environ["TABLE_NAME"])


def process(bucket, key):
    body = s3.get_object(Bucket=bucket, Key=key)["Body"].read()
    rows = list(csv.reader(body.decode("utf-8").splitlines()))
    table.put_item(Item={
        "file_key": key,
        "bucket": bucket,
        "data_rows": max(len(rows) - 1, 0),  # minus the header
        "size_bytes": len(body),
        "processed_at": datetime.now(timezone.utc).isoformat(),
    })
    print(json.dumps({"status": "processed", "key": key}))


def lambda_handler(event, context):
    failures = []
    for message in event["Records"]:
        try:
            payload = json.loads(message["body"])
            # S3 test events have no "Records", so they are skipped
            for record in payload.get("Records", []):
                process(
                    record["s3"]["bucket"]["name"],
                    unquote_plus(record["s3"]["object"]["key"]),
                )
        except Exception as error:
            print(json.dumps({"status": "failed", "error": str(error)}))
            failures.append({"itemIdentifier": message["messageId"]})
    return {"batchItemFailures": failures}
