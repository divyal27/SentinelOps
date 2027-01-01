# Blameless Postmortem: INC-XXXX — <Short Incident Title>

> **Rule:** Only fill this in from a real incident drill you executed locally. Never invent timestamps, metrics, or screenshots.

## Metadata
- **Date:** YYYY-MM-DD
- **Severity:** SEV1 / SEV2
- **Duration:** XX minutes (Detected: HH:MM -> Mitigated: HH:MM -> Resolved: HH:MM)
- **SLO Impact:** e.g., X minutes of 216-minute monthly error budget consumed
- **Runbook Used:** `incidents/runbooks/<runbook>.md`

## 1. Summary
Brief, factual description of what broke, what users saw, and how it was restored.

## 2. Timeline (Local Drill Evidence)
| Time | Event |
|---|---|
| HH:MM | Failure triggered / bad change deployed |
| HH:MM | Prometheus alert fired (`<AlertName>`) |
| HH:MM | Root cause confirmed via Grafana / Loki logs |
| HH:MM | Mitigation applied (`git revert` / latency reset / restart) |
| HH:MM | `/ready` returned 200 OK and alert resolved |

## 3. Root Cause
Explain the exact technical cause without blaming individuals.

## 4. What Went Well / What Can Improve
- **Went well:**
- **To improve:**

## 5. Action Items
| Action | Owner | Status |
|---|---|---|
| Example: Add automated check or tune alert threshold | Engineer | Open |
