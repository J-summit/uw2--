"""Pull UWealth pending orders through the public OpenAPI endpoint.

Set secrets in environment variables; never place them in this source file.
"""

import base64
import hashlib
import hmac
import json
import os
import ssl
import sys
import time
import uuid
from typing import Any, Dict
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen


PUBLIC_URL = os.getenv(
    "UWEALTH_OPENAPI_URL",
    "https://uwealth-web.nonprod.uobkayhian.com/api/openapi/fund/op/commands",
)


def create_signature(
    secret: str,
    timestamp: str,
    method: str,
    sign_path: str,
    query_string: str,
    body: str,
) -> str:
    sign_content = f"{timestamp}{method.upper()}{sign_path}{query_string}{body}"
    digest = hmac.new(secret.encode("utf-8"), sign_content.encode("utf-8"), hashlib.sha256).digest()
    return base64.b64encode(digest).decode("ascii")


def gateway_sign_path(public_url: str) -> str:
    """Return the path seen by Gateway after the public /api proxy strips its prefix."""
    path = urlsplit(public_url).path
    if path.startswith("/api/openapi/"):
        return path[len("/api"):]
    return path


def require_environment(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise RuntimeError(f"Missing required environment variable: {name}")
    return value


def main() -> int:
    try:
        app_id = require_environment("UWEALTH_APP_ID")
        app_secret = require_environment("UWEALTH_APP_SECRET")
    except RuntimeError as error:
        print(error, file=sys.stderr)
        return 2

    timestamp = str(int(time.time() * 1000))
    payload: Dict[str, Any] = {
        "type": "ORDER_PENDING_QUERY",
        "version": "1.0",
        "requestId": str(uuid.uuid4()),
        "timestamp": int(timestamp),
        "request": {
            "orderTypes": ["B"],
            "pageSize": 1,
        },
    }
    body = json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
    sign_path = os.getenv("UWEALTH_SIGN_PATH", gateway_sign_path(PUBLIC_URL))
    signature = create_signature(app_secret, timestamp, "POST", sign_path, "", body)

    headers = {
        "Accept": "application/json",
        "Content-Type": "application/json",
        "X-App-Id": app_id,
        "X-Timestamp": timestamp,
        "X-Sign": signature,
        "x-tongyu-bct-token-flag": os.getenv("UWEALTH_BCT_TOKEN_FLAG", "true"),
    }
    bearer_token = os.getenv("UWEALTH_BEARER_TOKEN")
    if bearer_token:
        headers["Authorization"] = f"Bearer {bearer_token}"

    print(f"POST {PUBLIC_URL}")
    print(f"Signing path: {sign_path}")
    print(f"Request ID: {payload['requestId']}")
    request = Request(PUBLIC_URL, data=body.encode("utf-8"), headers=headers, method="POST")
    try:
        response = urlopen(request, timeout=30)
    except ssl.SSLError as error:
        print(f"TLS/SSL connection failed: {error}", file=sys.stderr)
        print("Run tls_probe.py on this same machine to inspect its TLS and certificate trust.", file=sys.stderr)
        return 1
    except HTTPError as error:
        response = error
    except URLError as error:
        print(f"HTTP request failed: {error}", file=sys.stderr)
        return 1

    with response:
        status = response.status
        body_text = response.read().decode("utf-8", errors="replace")
    print(f"HTTP {status}")
    print(body_text)
    return 0 if 200 <= status < 300 else 1


if __name__ == "__main__":
    sys.exit(main())
