variables {
  environment = "integration"
  component_versions = {
    ccm-core         = "v0.1.0"
    ccm-controls     = "v0.1.1"
    ccm-aws          = "v0.1.1"
    ccm-azure        = "v0.1.0"
    ccm-ledger       = "v0.1.1"
    ccm-assessor     = "v0.1.0"
    ccm-casework     = "v0.1.0"
    ccm-audit-export = "v0.1.0"
    ccm-console      = "v0.1.2"
    ccm-platform     = "v0.1.0"
  }
}

run "reference_contract_is_plan_only" {
  command = plan

  assert {
    condition     = output.test_environment_contract.provisioned == false
    error_message = "the platform test-environment module must never provision infrastructure."
  }

  assert {
    condition     = output.test_environment_contract.component_count == 10
    error_message = "the CCM component version inventory must be complete."
  }
}
