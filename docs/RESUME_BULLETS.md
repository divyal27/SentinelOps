# SentinelOps — Honest, Interview-Defensible Resume Bullets

> **Tip:** Only include bullets for components you have personally run and can explain if asked follow-up questions.

## Project Title
**SentinelOps — End-to-End DevOps, DevSecOps & SRE Platform** *(Python, FastAPI, PostgreSQL, Docker, GitHub Actions, Kubernetes, Helm, Argo CD, Terraform, Prometheus, Grafana, Loki)*

## Resume Bullet Points (Pick 3–4)
- **Built and containerized** a FastAPI + PostgreSQL incident-tracking service with `/health` (liveness), `/ready` (DB readiness), Prometheus `/metrics`, structured JSON logging, and automated `pytest` unit tests packaged in a multi-stage, non-root (`UID 10001`) Docker image.
- **Engineered CI/CD and DevSecOps pipelines** in GitHub Actions enforcing `ruff` linting, unit tests, secret scanning (Gitleaks), Python dependency auditing (`pip-audit`), IaC security checks (Checkov), and container CVE scanning (Trivy) before publishing immutable commit-SHA images to GHCR.
- **Architected zero-overlap Kubernetes delivery** using Terraform to bootstrap cluster namespaces and Argo CD, while Argo CD continuously reconciles the application Helm chart with automated `git revert` rollbacks, health probes, and strict CPU/memory resource limits.
- **Implemented full-stack observability and SRE practices** with Prometheus, Alertmanager, Loki, Promtail, and pre-provisioned Grafana Golden Signals dashboards, defining 99.5% availability and <500ms p95 latency SLOs, error budgets, incident runbooks, and chaos drill scripts.
