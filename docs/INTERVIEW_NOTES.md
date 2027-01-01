# SentinelOps — DevOps / SRE / DevSecOps Interview Notes

Use this cheat sheet to explain every design decision in SentinelOps clearly and honestly in interviews.

---

## 1. Application & Observability Endpoints (Phase 1)
- **Q: What is the difference between `/health` and `/ready`?**
  - `/health` is the **liveness probe**: it checks if the Python process is alive and not deadlocked. If it fails, Kubernetes restarts the container.
  - `/ready` is the **readiness probe**: it runs `SELECT 1` against PostgreSQL. If the DB is unreachable, Kubernetes stops sending traffic to that pod without endlessly restarting it.
- **Q: Why structured JSON logs instead of plain text?**
  - Log aggregators like **Promtail + Loki** parse JSON fields (`level`, `service`, `request_id`, `status_code`, `duration_ms`) cleanly so you can query `{service="sentinelops"} | json | duration_ms > 500` during an outage.
- **Q: Why expose `/metrics` in Prometheus format?**
  - Prometheus pulls (scrapes) counters (`sentinelops_http_requests_total`), histograms (`sentinelops_http_request_duration_seconds`), and gauges (`sentinelops_incidents_open`) to compute Golden Signals and SLO burn rates.

---

## 2. Docker & Container Security (Phase 2)
- **Q: Why use a multi-stage Dockerfile?**
  - Stage 1 (`builder`) installs Python dependencies cleanly; Stage 2 (`runtime`) copies only installed packages and app source—keeping the final image smaller and excluding build artifacts/test tools (`pytest`, `ruff`).
- **Q: Why run as non-root (`USER sentinel`, UID `10001`)?**
  - Principle of least privilege. If an attacker exploits the app, they do not get `root` inside the container. Security scanners like **Checkov (`CKV_DOCKER_3`)** explicitly fail builds that run as root.
- **Q: How does data survive container restarts?**
  - PostgreSQL mounts a named Docker volume (`sentinelops_pgdata`) or Kubernetes `PersistentVolumeClaim` (`sentinelops-pgdata`). Stopping/recreating containers leaves the database files intact.

---

## 3. CI/CD & DevSecOps (Phases 3 & 4)
- **Q: Why tag Docker images with the Git commit SHA (`sha-<short>`) instead of only `:latest`?**
  - `:latest` is mutable—you can't tell which commit is running in production and rollbacks are unreliable. Immutable commit SHA tags give 1-to-1 traceability from running pod to exact Git commit.
- **Q: Explain your 4 DevSecOps security gates.**
  1. **Gitleaks:** Scans full Git history for accidentally committed API keys/passwords.
  2. **`pip-audit`:** Audits pinned Python dependencies against known CVE databases.
  3. **Checkov:** Static analysis of Dockerfile, Kubernetes, Helm, and Terraform for misconfigurations (root users, missing limits, privilege escalation).
  4. **Trivy:** Scans the built container image OS & Python layers and fails CI on `HIGH`/`CRITICAL` fixable CVEs.

---

## 4. Kubernetes, Helm, Argo CD & Terraform (Phases 5–7)
- **Q: Why use Helm on top of raw Kubernetes manifests?**
  - Raw manifests duplicate YAML across environments. Helm templates (`helm/sentinelops/`) parameterize replicas, image tags, and resource limits via `values.yaml`.
- **Q: What does Terraform own vs. what does Argo CD own?**
  - **Zero overlap:** Terraform owns the **cluster bootstrap layer** (namespaces `sentinelops`, `argocd`, `observability` and the Argo CD Helm release). Argo CD owns the **application delivery layer** (`helm/sentinelops/`). Notice `CreateNamespace=false` in `k8s/argocd/application.yaml` so they never fight over the same resource.
- **Q: How do you roll back a bad release in GitOps?**
  - Never `kubectl edit` in production—run `git revert <bad-sha> && git push`. Argo CD detects the revert commit and reconciles the cluster back to the last known good image automatically.

---

## 5. SRE: SLIs, SLOs, Error Budgets & Postmortems (Phases 8 & 9)
- **Q: Explain your SLI, SLO, and Error Budget in SentinelOps.**
  - **SLI:** Ratio of non-5xx requests (availability) and p95 latency on `/api/*`.
  - **SLO:** 99.5% availability and p95 < 500 ms over a 30-day rolling window.
  - **Error Budget:** `0.5% × 43,200 minutes = 216 minutes` of allowable downtime per month. When the budget is exhausted, feature releases freeze until reliability is restored.
- **Q: Why are postmortems blameless?**
  - Humans make mistakes; resilient systems should catch them (via CI gates, readiness probes, alerts, and easy rollbacks). Blaming individuals hides root causes; blameless postmortems produce concrete engineering action items.
