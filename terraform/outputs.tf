output "managed_namespaces" {
  description = "Namespaces provisioned and owned by Terraform"
  value       = sort([for ns in kubernetes_namespace.platform : ns.metadata[0].name])
}

output "argocd_release_status" {
  description = "Status of the Argo CD platform Helm release"
  value       = var.install_argocd ? helm_release.argocd[0].status : "disabled"
}
