# Runbook: High API Latency (`SentinelOpsHighLatencyP95`)

## Trigger
- Alert: `SentinelOpsHighLatencyP95` (p95 latency on `/api/*` > 500 ms for 1 minute)

## 1. Triage
1. Open Grafana dashboard **SentinelOps — SRE Golden Signals & Incidents**.
2. Check Loki logs for high `duration_ms` entries:
   `{service="sentinelops"} | json | duration_ms > 500`
3. Check container CPU/RAM saturation:
   ```powershell
   docker stats --no-stream sentinelops-api sentinelops-db
   ```

## 2. Mitigation
- If chaos latency drill is active (`ENABLE_CHAOS_ENDPOINTS=true`), reset artificial latency to `0`:
  ```powershell
  Invoke-RestMethod -Method Post "http://localhost:8000/api/v1/chaos/latency?ms=0"
  ```
- If caused by DB contention, inspect active PostgreSQL queries (`pg_stat_activity`).
- If caused by a recent code release, roll back via `git revert` and push to `main`.

## 3. Verification
- Confirm p95 latency drops below `0.5s` in Prometheus/Grafana and the alert transitions to **Resolved**.
