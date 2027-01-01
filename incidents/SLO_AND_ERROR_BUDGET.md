# SentinelOps SLIs, SLOs & Error Budget Policy

## 1. Service Level Indicators (SLIs)
| SLI | Measurement | PromQL |
|---|---|---|
| **Availability** | Ratio of non-5xx HTTP responses to total HTTP responses | `1 - (sum(rate(sentinelops_http_requests_total{status_code=~"5.."}[5m])) / clamp_min(sum(rate(sentinelops_http_requests_total[5m])), 0.001))` |
| **Latency** | 95th percentile (p95) response time for `/api/*` endpoints | `histogram_quantile(0.95, sum(rate(sentinelops_http_request_duration_seconds_bucket{path=~"/api/.*"}[5m])) by (le))` |

## 2. Service Level Objectives (SLOs) — Rolling 30-Day Window
- **Availability SLO:** **99.5%** of HTTP requests return non-5xx responses.
- **Latency SLO:** **95%** of `/api/*` requests complete in **< 500 ms**.

## 3. Error Budget Math
- Total minutes in 30 days: `30 × 24 × 60 = 43,200 minutes`
- Allowed unreliability (`100% - 99.5% = 0.5%`):
  - **`43,200 × 0.005 = 216 minutes` (3 hours 36 minutes) of allowable downtime per 30 days.**

## 4. Error Budget Policy
- **> 50% budget remaining:** Normal feature releases proceed.
- **20%–50% budget remaining:** Prioritize reliability fixes; extra review on risky deploys.
- **0% budget remaining:** Freeze non-critical feature releases until reliability improvements and postmortem action items are completed.
