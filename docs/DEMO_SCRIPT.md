# SentinelOps — Portfolio Demo Script & Screenshot Checklist

## 3-Minute Demo Video / Interview Walkthrough Script

1. **0:00 – 0:30 | The Story & Architecture**
   - Show the Mermaid architecture diagram in `README.md`.
   - Say: *"SentinelOps is a local-first DevOps/SRE project built around one lifecycle: deploying a service, monitoring it, breaking it, and recovering it."*
2. **0:30 – 1:10 | Code, Container & CI/DevSecOps**
   - Show `app/src/main.py` (`/health`, `/ready`, `/metrics`, JSON logs) and `pytest` passing.
   - Show `docker/Dockerfile` (multi-stage + non-root `USER sentinel`).
   - Show `.github/workflows/ci.yml` and `security.yml` (Ruff, Pytest, Gitleaks, `pip-audit`, Checkov, Trivy, GHCR SHA push).
3. **1:10 – 1:55 | Platform Ownership (Terraform + Helm + Argo CD)**
   - Explain `terraform/OWNERSHIP.md`: Terraform bootstraps namespaces + Argo CD; Argo CD owns `helm/sentinelops/` with `selfHeal: true` and `git revert` rollbacks.
4. **1:55 – 2:45 | Live Observability & Incident Drill**
   - Run `.\incidents\scripts\simulate_incidents.ps1 -Scenario traffic` and show live metrics + JSON logs in Grafana (`http://localhost:3000`).
   - Trigger high latency (`-Scenario high-latency`), show `SentinelOpsHighLatencyP95` firing in Prometheus/Alertmanager, then reset (`-Scenario reset-latency`) and show recovery.
5. **2:45 – 3:00 | Wrap-Up**
   - Mention SLIs/SLOs/Error Budget (`216 min/month`) and blameless postmortems in `incidents/`.

---

## Real Screenshots to Capture (Never Fake!)
Save real screenshots in `docs/screenshots/` after running each component locally:
1. `01-pytest-ruff-pass.png` — Terminal output of `ruff check` and `pytest` passing (7/7).
2. `02-docker-compose-healthy.png` — `docker ps` showing `sentinelops-api` and `sentinelops-db` `(healthy)`.
3. `03-github-actions-green.png` — Green CI & DevSecOps workflow runs on GitHub.
4. `04-grafana-dashboard.png` — Grafana Golden Signals dashboard with live traffic & Loki JSON logs.
5. `05-prometheus-alert-firing.png` — `SentinelOpsHighLatencyP95` or `SentinelOpsDown` firing during a drill.
6. `06-argocd-git-revert.png` — Argo CD UI showing `Synced / Healthy` after a `git revert` rollback (optional when `kind` is running).
