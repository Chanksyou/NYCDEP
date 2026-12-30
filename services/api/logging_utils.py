"""Zero-PII structured JSON logging middleware for services/api."""

from __future__ import annotations

import json
import logging
import time
import uuid
from collections.abc import Awaitable, Callable
from datetime import UTC, datetime

from fastapi import Request, Response


class ZeroPIIJsonFormatter(logging.Formatter):
    """Render structured JSON logs without ever emitting query strings or request bodies."""

    def format(self, record: logging.LogRecord) -> str:
        payload: dict[str, object] = {
            "timestamp": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        extra = getattr(record, "structured", None)
        if isinstance(extra, dict):
            payload.update(extra)
        return json.dumps(payload, ensure_ascii=True)


def get_api_logger() -> logging.Logger:
    logger = logging.getLogger("myblock_dep.api")
    if not logger.handlers:
        handler = logging.StreamHandler()
        handler.setFormatter(ZeroPIIJsonFormatter())
        logger.addHandler(handler)
        logger.setLevel(logging.INFO)
        logger.propagate = False
    return logger


async def zero_pii_request_middleware(
    request: Request,
    call_next: Callable[[Request], Awaitable[Response]],
) -> Response:
    """Log method, route path, status, and latency ONLY — zero query params, bodies, or IPs."""
    start = time.perf_counter()
    req_id = uuid.uuid4().hex[:12]
    response = await call_next(request)
    duration_ms = round((time.perf_counter() - start) * 1000.0, 2)
    response.headers["X-Request-Id"] = req_id

    get_api_logger().info(
        "http_request",
        extra={
            "structured": {
                "event": "http_request",
                "request_id": req_id,
                "method": request.method,
                "path": request.url.path,
                "status_code": response.status_code,
                "duration_ms": duration_ms,
            }
        },
    )
    return response
