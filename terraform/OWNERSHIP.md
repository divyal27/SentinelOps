# Ownership Boundary: Terraform vs. Argo CD (Zero Overlap)

A common mistake in Kubernetes projects is letting Terraform and Argo CD fight over the same manifests ("reconciliation ping-pong"). SentinelOps enforces a strict boundary:

| Layer | Owner | Resources Managed | How Changes Happen |
|---|---|---|---|
| **Platform / Bootstrap** | **Terraform** (`terraform/`) | Namespaces (`sentinelops`, `argocd`, `observability`), Argo CD Helm release | `terraform plan` -> `terraform apply` |
| **Application Delivery** | **Argo CD** (`k8s/argocd/application.yaml`) | SentinelOps Helm chart (`helm/sentinelops/`): API Deployment, ConfigMap, Service, PostgreSQL | `git push` / `git revert` on `main` |

## Why This Separation Matters
1. **No state drift battles:** Notice `CreateNamespace=false` in `k8s/argocd/application.yaml` — Argo CD never modifies namespaces owned by Terraform, and Terraform never touches the `sentinelops` app pods.
2. **Right tool for the job:** Terraform excels at declarative infrastructure/bootstrap with explicit `plan`/`destroy` lifecycles; Argo CD excels at continuous reconciliation (`selfHeal: true`) and instant `git revert` rollbacks for app releases.
