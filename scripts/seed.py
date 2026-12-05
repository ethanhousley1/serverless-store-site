"""Upload item images to S3 and write items to DynamoDB (idempotent).

Usage: python scripts/seed.py <stack-name> [region]
Reads data/stores.json; images come from frontend/images/<file>.
"""
import json
import mimetypes
import sys
from decimal import Decimal
from pathlib import Path

import boto3

ROOT = Path(__file__).resolve().parent.parent
stack = sys.argv[1]
region = sys.argv[2] if len(sys.argv) > 2 else None

cfn = boto3.client("cloudformation", region_name=region)
outputs = {o["OutputKey"]: o["OutputValue"] for o in cfn.describe_stacks(StackName=stack)["Stacks"][0]["Outputs"]}
bucket, table_name, site = outputs["WebBucketName"], outputs["TableName"], outputs["SiteUrl"]

s3 = boto3.client("s3", region_name=region)
table = boto3.resource("dynamodb", region_name=region).Table(table_name)
data = json.loads((ROOT / "data" / "stores.json").read_text(), parse_float=Decimal)

uploaded = set()
with table.batch_writer() as batch:
    for store_id, store in data.items():
        if store_id.startswith("_"):
            continue
        for item in store["items"]:
            img = item.pop("image")
            if img not in uploaded:
                path = ROOT / "frontend" / "images" / img
                ctype = mimetypes.guess_type(path.name)[0] or "image/jpeg"
                s3.upload_file(str(path), bucket, f"images/{img}", ExtraArgs={"ContentType": ctype})
                uploaded.add(img)
            batch.put_item(Item={
                "storeId": store_id,
                "storeName": store["name"],
                "imageUrl": f"{site}/images/{img}",
                **item,
            })
print(f"Seeded {sum(len(s['items']) for s in data.values())} items across {len(data)} stores into {table_name}")
