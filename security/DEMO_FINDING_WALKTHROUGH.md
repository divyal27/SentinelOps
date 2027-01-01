# Phase 4 DevSecOps Demo Finding & Remediation Walkthrough

This document records the safe, reproducible security gate demonstration for SentinelOps.

## 1. Safe Demo Finding (IaC / Dockerfile)
To verify the DevSecOps pipeline actually blocks insecure changes:

1. Create a feature branch:
   ```powershell
   git checkout -b demo/security-gate-test
   ```
2. Temporarily remove `USER sentinel` in `docker/Dockerfile` (so the container runs as `root`).
3. Push the branch and open a Pull Request against `main`.

### Expected Pipeline Failure
- **Checkov (`iac-checkov` job):** Fails with `CKV_DOCKER_3: Ensure that a user for the container has been created`.
- The PR merge check turns **red**, blocking deployment of a root container.

## 2. Remediation
1. Restore `USER sentinel` in `docker/Dockerfile`.
2. Commit and push the fix to the same PR branch.
3. All four security jobs (`gitleaks`, `dependency-scan`, `iac-checkov`, `container-trivy`) pass **green**.

## Why This Matters in Interviews
- **Shift-left security:** Catches misconfigurations, leaked secrets, and vulnerable packages *at PR time* before an image ever reaches Kubernetes.
- **Defense in depth:** Four independent scanners cover four distinct layers:
  1. **Gitleaks** → Git history & secrets
  2. **pip-audit** → Python application dependencies (CVEs)
  3. **Checkov** → Dockerfile, Kubernetes, Helm, and Terraform IaC misconfigurations
  4. **Trivy** → OS & library CVEs inside the built container image
