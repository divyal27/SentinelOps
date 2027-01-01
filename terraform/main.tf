# Terraform owns ONLY the cluster bootstrap layer (namespaces + platform tooling).
# Application workloads (SentinelOps API + DB) are owned exclusively by Argo CD.

locals {
  namespaces = toset([
    "sentinelops",
    "argocd",
    "observability",
  ])
}

resource "kubernetes_namespace" "platform" {
  for_each = local.namespaces

  metadata {
    name = each.value
    labels = {
      "app.kubernetes.io/part-of"    = "sentinelops-platform"
      "app.kubernetes.io/managed-by" = "terraform"
    }
  }
}

resource "helm_release" "argocd" {
  count = var.install_argocd ? 1 : 0

  name       = "argocd"
  repository = "https://argoproj.github.io/argo-helm"
  chart      = "argo-cd"
  version    = var.argocd_chart_version
  namespace  = kubernetes_namespace.platform["argocd"].metadata[0].name

  # Lightweight values tuned for local 8-16 GB RAM laptops
  values = [
    yamlencode({
      dex = {
        enabled = false
      }
      notifications = {
        enabled = false
      }
      applicationSet = {
        enabled = false
      }
      server = {
        extraArgs = ["--insecure"]
        resources = {
          requests = { cpu = "50m", memory = "128Mi" }
          limits   = { cpu = "250m", memory = "256Mi" }
        }
      }
      controller = {
        resources = {
          requests = { cpu = "100m", memory = "256Mi" }
          limits   = { cpu = "400m", memory = "512Mi" }
        }
      }
      repoServer = {
        resources = {
          requests = { cpu = "50m", memory = "128Mi" }
          limits   = { cpu = "250m", memory = "256Mi" }
        }
      }
    })
  ]

  depends_on = [kubernetes_namespace.platform]
}
