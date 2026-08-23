terraform {
  required_version = ">= 1.6.0, < 2.0.0"
}

variable "environment" {
  description = "Logical environment label for a future deployer-owned test account."
  type        = string

  validation {
    condition     = can(regex("^[a-z][a-z0-9-]{2,19}$", var.environment))
    error_message = "environment must be 3-20 lowercase alphanumeric or hyphen characters."
  }
}

variable "component_versions" {
  description = "Version inventory for the CCM components tested by a future deployer."
  type        = map(string)

  validation {
    condition     = alltrue([for version in values(var.component_versions) : can(regex("^v[0-9]+\\.[0-9]+\\.[0-9]+$", version))])
    error_message = "component_versions values must be semantic-version tags beginning with v."
  }
}

locals {
  environment_id = "ccm-${var.environment}"
  required_components = toset([
    "ccm-core",
    "ccm-controls",
    "ccm-aws",
    "ccm-azure",
    "ccm-ledger",
    "ccm-assessor",
    "ccm-casework",
    "ccm-audit-export",
    "ccm-console",
    "ccm-platform"
  ])
  missing_components = setsubtract(local.required_components, toset(keys(var.component_versions)))
}

check "complete_component_inventory" {
  assert {
    condition     = length(local.missing_components) == 0
    error_message = "component_versions must list every CCM component."
  }
}

output "test_environment_contract" {
  value = {
    environment_id     = local.environment_id
    component_count    = length(var.component_versions)
    provisioned        = false
    execution_boundary = "provider-free and plan-only"
  }
}
