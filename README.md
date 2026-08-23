# ccm-platform

`ccm-platform` is the **deployment-reference and operator-governance** repository for the
Continuous Control Monitoring (CCM) program. It supplies versioned Docker, Terraform
test-environment, OpenTelemetry, CI/CD, threat-model, ADR, and operator-runbook artifacts
that a deployer can adopt and adapt.

> This repository is intentionally **not** an operated platform. It does not provision a
> cloud account, publish an image, run a database, collect telemetry, receive evidence,
> execute remediation, or certify a deployment. A deployer owns credentials, infrastructure,
> identity, network policy, change approval, incident response, backup/recovery, and the
> decision to apply any referenced Terraform plan.

## What is included

| Area | Delivered reference | Deliberate boundary |
|---|---|---|
| Docker | Multi-stage API image example and non-production Compose topology. | No image is built or published by this repository. |
| Terraform | A provider-free test-environment module with plan-only tests. | No provider credentials, backend, `apply`, or cloud resource is included. |
| Telemetry | Minimal OpenTelemetry Collector policy that drops logs and sensitive attributes. | No exporter endpoint, token, raw evidence, or deployed collector is included. |
| CI/CD | Immutable-pinned quality, policy, artifact, and documentation gates. | No automated cloud deployment, release promotion, or production credential is included. |
| Operations | Threat model, ADRs, deploy/rollback/incident runbooks, and readiness checklist. | The runbooks are procedures for qualified operators, not an automated response system. |

## Local validation

The default validation path is static and offline after development dependencies are
installed. It does not invoke Docker, Terraform, a cloud provider, a network service, a
database, or a scheduler.

```bash
python -m pip install -r requirements-dev.txt
python -m pip install -e .
make quality
make package-check
```

The optional Terraform guidance deliberately uses `terraform init -backend=false`,
`terraform validate`, and provider-free `terraform test` plan assertions. Do not run
`terraform apply` from this repository. HashiCorp documents that `terraform validate` does
not validate remote services, while ordinary Terraform tests can create real infrastructure;
this reference therefore avoids providers and uses `command = plan` only.[1][2]

## Repository map

```text
docs/                 architecture, threat model, ADRs, operator runbooks
examples/compose/     non-production local topology and Dockerfile reference
examples/otel/        allow-listed, log-free collector policy
examples/terraform/   provider-free test-environment module and plan-only tests
policies/             machine-checked platform invariants
scripts/              deterministic artifact and policy validators
tests/                validator and artifact-contract tests
```

## Security posture

The references prefer a non-root container user, immutable image references, environment
configuration without committed secret values, a private Compose network, explicit health
checks, and a telemetry pipeline that emits metrics/traces only after sensitive attributes
are deleted. NIST notes that containers introduce security concerns that require dedicated
countermeasures, while the SSDF provides practices that can be integrated into an SDLC.[3][4]
OpenTelemetry likewise places responsibility for sensitive-data review on the implementer and
recommends data minimization and processors that remove or modify attributes.[5]

## License

Apache-2.0. See [LICENSE](LICENSE).

## References

[1]: https://developer.hashicorp.com/terraform/cli/commands/validate "HashiCorp: terraform validate"
[2]: https://developer.hashicorp.com/terraform/cli/commands/test "HashiCorp: terraform test"
[3]: https://csrc.nist.gov/pubs/sp/800/190/final "NIST SP 800-190: Application Container Security Guide"
[4]: https://csrc.nist.gov/pubs/sp/800/218/final "NIST SP 800-218: Secure Software Development Framework"
[5]: https://opentelemetry.io/docs/security/handling-sensitive-data/ "OpenTelemetry: Handling sensitive data"
