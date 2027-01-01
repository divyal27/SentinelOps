from prometheus_client import Counter, Gauge, Histogram

HTTP_REQUESTS_TOTAL = Counter(
    "sentinelops_http_requests_total",
    "Total HTTP requests handled by SentinelOps API",
    ["method", "path", "status_code"],
)

HTTP_REQUEST_DURATION_SECONDS = Histogram(
    "sentinelops_http_request_duration_seconds",
    "HTTP request latency in seconds",
    ["method", "path"],
    buckets=(0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5, 5.0),
)

INCIDENTS_CREATED_TOTAL = Counter(
    "sentinelops_incidents_created_total",
    "Total number of service incidents created",
    ["severity", "service"],
)

INCIDENTS_OPEN_GAUGE = Gauge(
    "sentinelops_incidents_open",
    "Current count of non-resolved service incidents",
)
