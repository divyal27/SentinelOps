variable "kubeconfig_path" {
  description = "Path to local kubeconfig file for the kind cluster"
  type        = string
  default     = "~/.kube/config"
}

variable "kube_context" {
  description = "Kubernetes context name created by kind"
  type        = string
  default     = "kind-sentinelops"
}

variable "argocd_chart_version" {
  description = "Pinned Argo CD Helm chart version"
  type        = string
  default     = "7.7.16"
}

variable "install_argocd" {
  description = "Whether Terraform should install the Argo CD platform release"
  type        = bool
  default     = true
}
