# SentinelOps

> **One end-to-end DevOps, SRE, and DevSecOps story:**  
> *A service is deployed, monitored, broken, and recovered—100% locally with zero paid cloud dependencies.*

SentinelOps is a FastAPI + PostgreSQL **Service Incidents API** wrapped in a complete modern platform engineering lifecycle: multi-stage non-root Docker images, GitHub Actions CI + DevSecOps security gates (Gitleaks, `pip-audit`, Checkov, Trivy), Kubernetes (`kind`) + Helm, Argo CD GitOps with `git revert` rollbacks, Terraform cluster bootstrap (strictly separated from Argo CD), full observability (Prometheus, Alertmanager, Loki, Promtail, Grafana), and SRE SLO/error-budget incident drills.

---

## Architecture

```mermaid
flowchart LR
    Dev[Developer Git Push] --> GHA[GitHub Actions CI + DevSecOps]
    GHA -->|Ruff + Pytest| Checks[Quality Gates]
    GHA -->|Gitleaks + pip-audit + Checkov + Trivy| Sec[Security Gates]
    GHA -->|Push sha-tag| GHCR[(GitHub Container Registry)]

    TF[Terraform Bootstrap] -->|Owns Namespaces + Argo CD| K8s[(Local kind Cluster)]
    Argo[Argo CD GitOps] -->|Owns Helm Release: helm/sentinelops| K8s
    GHCR -->|Pull Image| API[SentinelOps FastAPI]
    API --> DB[(PostgreSQL 16)]

    API -->|/metrics| Prom[Prometheus]
    Prom --> AM[Alertmanager]
    API -->|JSON stdout| Promtail[Promtail] --> Loki[Loki]
    Prom --> Graf[Grafana Dashboard]
    Loki --> Graf
```

---

## Tech Stack (Pinned Versions)
| Layer | Tool / Version | Why Chosen |
|---|---|---|
| Application | Python `3.12.10`, FastAPI `0.115.6`, SQLAlchemy `2.0.36`, `psycopg[binary] 3.2.3` | Stable, fast, pre-built Windows/Linux wheels, typed Pydantic v2 validation |
| Testing & Lint | `pytest 8.3.4`, `httpx 0.28.1`, `ruff 0.8.4` | Fast unit testing and single-tool linting |
| Containerization | `python:3.12.10-slim` (multi-stage, UID `10001`), `postgres:16.6-alpine` | Small attack surface, non-root runtime, persistent DB volume |
| CI/CD & DevSecOps | GitHub Actions, GHCR, Gitleaks, `pip-audit 2.7.3`, Checkov, Trivy `0.28.0` | Shift-left secret, dependency, IaC, and image CVE gates |
| Orchestration & GitOps | `kind` (`v1.31.4`), Helm v3, Argo CD (`7.7.16`), Terraform (`>= 1.8.0`) | Zero-overlap ownership: Terraform bootstraps platform, Argo CD deploys app |
| Observability | Prometheus `v3.1.0`, Alertmanager `v0.28.0`, Loki `3.3.2`, Promtail `3.3.2`, Grafana `11.4.0` | Metrics, alerting, structured JSON logs, and pre-provisioned Golden Signals dashboard |

---

## Repository Layout
```text
├── .github/workflows/   # CI (lint, test, GHCR build/push) & DevSecOps security scans
├── app/                 # FastAPI incidents API, /health, /ready, /metrics, JSON logs, pytest
├── docker/              # Multi-stage non-root Dockerfile & RAM-capped Docker Compose stack
├── k8s/                 # kind cluster config, base K8s manifests, Argo CD Application & rollback guide
├── helm/sentinelops/    # Reusable Helm chart with probes, securityContext, and resource limits
├── terraform/           # Local cluster bootstrap (namespaces + Argo CD) with ownership docs
├── observability/       # Prometheus, Alertmanager, Loki, Promtail, Grafana provisioning & Compose
├── security/            # Gitleaks, Checkov configs & safe demo finding walkthrough
├── incidents/           # SLIs/SLOs/Error Budget, runbooks, chaos drill script, postmortem template
└── docs/                # Progress tracker, interview Q&A, demo script, honest resume bullets
```

---

## Quickstart (Local Setup)

### 1. Run Unit Tests & Linter Locally
```powershell
cd app
python -m venv .venv
.\.venv\Scripts\pip.exe install -r requirements-dev.txt
.\.venv\Scripts\ruff.exe check src tests
.\.venv\Scripts\pytest.exe
```

### 2. Run App + PostgreSQL with Docker Compose
```powershell
Copy-Item .env.example .env
docker compose -f docker/docker-compose.yml up -d --build
# Verify health, readiness, and metrics:
Invoke-RestMethod http://localhost:8000/health
Invoke-RestMethod http://localhost:8000/ready
```

### 3. Add Observability Stack (Prometheus, Alertmanager, Loki, Grafana)
```powershell
docker compose -f observability/docker-compose.observability.yml up -d
# Grafana:      http://localhost:3000  (admin / local_admin_change_me)
# Prometheus:   http://localhost:9090
# Alertmanager: http://localhost:9093
```

### 4. Run Local SRE Incident Drills
```powershell
# Generate baseline traffic
.\incidents\scripts\simulate_incidents.ps1 -Scenario traffic
# (Set ENABLE_CHAOS_ENDPOINTS=true in .env to run high-latency and crash drills)
```

### 5. Stop Containers to Free RAM (Important on 8–16 GB Laptops)
> Never run Docker Compose and the `kind` cluster at the same time.
```powershell
docker compose -f observability/docker-compose.observability.yml down
docker compose -f docker/docker-compose.yml down
```

---

## Documentation & Interview Prep
- [docs/INTERVIEW_NOTES.md](docs/INTERVIEW_NOTES.md) — Concept-by-concept Q&A to explain every tool and design decision in interviews
- [docs/RESUME_BULLETS.md](docs/RESUME_BULLETS.md) — Honest, interview-defensible resume bullets
- [docs/DEMO_SCRIPT.md](docs/DEMO_SCRIPT.md) — 3-minute portfolio walkthrough script & screenshot checklist
- [terraform/OWNERSHIP.md](terraform/OWNERSHIP.md) — Terraform vs. Argo CD ownership boundary
- [incidents/SLO_AND_ERROR_BUDGET.md](incidents/SLO_AND_ERROR_BUDGET.md) — SLIs, SLOs, and error budget math
- [docs/PROGRESS.md](docs/PROGRESS.md) — Verified checks and project decision log

## License
MIT — see [LICENSE](LICENSE).
