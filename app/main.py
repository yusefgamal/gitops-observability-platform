import logging
import os
import random
import time
from typing import Any

from fastapi import FastAPI, HTTPException, Request
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Histogram, generate_latest
from starlette.responses import Response

APP_NAME = os.getenv("APP_NAME", "orders-api")
APP_ENV = os.getenv("APP_ENV", "local")
SIMULATED_LATENCY_SECONDS = float(os.getenv("SIMULATED_LATENCY_SECONDS", "1.25"))

logging.basicConfig(
    level=os.getenv("LOG_LEVEL", "INFO"),
    format="%(asctime)s %(levelname)s app=%(name)s message=%(message)s",
)
logger = logging.getLogger(APP_NAME)

REQUEST_COUNT = Counter(
    "orders_api_requests_total",
    "Total API requests",
    ["method", "path", "status"],
)
REQUEST_LATENCY = Histogram(
    "orders_api_request_duration_seconds",
    "API request latency in seconds",
    ["method", "path"],
    buckets=(0.01, 0.05, 0.1, 0.25, 0.5, 1, 2, 5),
)

app = FastAPI(title="GitOps Observability Platform", version="1.0.0")


@app.middleware("http")
async def metrics_middleware(request: Request, call_next: Any) -> Response:
    start = time.perf_counter()
    status_code = 500
    path = request.url.path

    try:
        response = await call_next(request)
        status_code = response.status_code
        return response
    finally:
        duration = time.perf_counter() - start
        REQUEST_COUNT.labels(request.method, path, str(status_code)).inc()
        REQUEST_LATENCY.labels(request.method, path).observe(duration)
        logger.info(
            "request_complete method=%s path=%s status=%s duration=%.4f",
            request.method,
            path,
            status_code,
            duration,
        )


@app.get("/")
def root() -> dict[str, str]:
    return {"service": APP_NAME, "environment": APP_ENV, "status": "running"}


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "healthy"}


@app.get("/ready")
def ready() -> dict[str, str]:
    return {"status": "ready"}


@app.get("/orders")
def list_orders() -> dict[str, list[dict[str, Any]]]:
    orders = [
        {"id": "ord-1001", "status": "paid", "total": 49.99},
        {"id": "ord-1002", "status": "packed", "total": 129.50},
        {"id": "ord-1003", "status": "shipped", "total": 18.75},
    ]
    return {"orders": orders}


@app.get("/simulate-error")
def simulate_error() -> None:
    logger.error("simulated_error triggered=true")
    raise HTTPException(status_code=503, detail="Simulated upstream dependency failure")


@app.get("/simulate-latency")
def simulate_latency() -> dict[str, float | str]:
    jitter = random.uniform(0, 0.3)
    delay = SIMULATED_LATENCY_SECONDS + jitter
    time.sleep(delay)
    logger.warning("simulated_latency delay=%.2f", delay)
    return {"status": "slow_response", "delay_seconds": round(delay, 3)}


@app.get("/metrics")
def metrics() -> Response:
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)
