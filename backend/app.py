"""GET /items?store=<storeId> -> that store's items, via a DynamoDB Query (no Scan)."""
import json
import os
import re
from decimal import Decimal

import boto3
from boto3.dynamodb.conditions import Key

TABLE = boto3.resource("dynamodb").Table(os.environ["TABLE_NAME"])
STORE_RE = re.compile(r"^[a-z0-9-]{1,40}$")
HEADERS = {"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"}


def _json_default(o):
    if isinstance(o, Decimal):
        return int(o) if o % 1 == 0 else float(o)
    raise TypeError


def _resp(status, body):
    return {"statusCode": status, "headers": HEADERS, "body": json.dumps(body, default=_json_default)}


def handler(event, context):
    store = ((event.get("queryStringParameters") or {}).get("store") or "").strip().lower()
    if not STORE_RE.match(store):
        return _resp(400, {"error": "Missing or invalid ?store= parameter"})

    items, kwargs = [], {"KeyConditionExpression": Key("storeId").eq(store)}
    while True:
        page = TABLE.query(**kwargs)
        items.extend(page["Items"])
        if "LastEvaluatedKey" not in page:
            break
        kwargs["ExclusiveStartKey"] = page["LastEvaluatedKey"]

    if not items:
        return _resp(404, {"error": f"No store named '{store}'"})
    return _resp(200, {"store": store, "count": len(items), "items": items})
