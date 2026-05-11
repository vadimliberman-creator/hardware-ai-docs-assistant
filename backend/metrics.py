"""Prometheus metrics definitions and ASGI mount."""
from prometheus_client import Counter, Histogram, make_asgi_app

REQUEST_COUNT = Counter(
    "api_requests_total",
    "Total number of API requests",
    ["method", "endpoint", "http_status"],
)

REQUEST_TIME = Histogram(
    "api_request_duration_seconds",
    "Time spent processing a request",
    ["method", "endpoint"],
)

metrics_app = make_asgi_app()
