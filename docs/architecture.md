# Platform reference architecture

## Scope and trust boundaries

The reference topology separates the application boundary, database boundary, and telemetry
boundary. It is deliberately incomplete until a deployer supplies an identity integration,
secrets manager, TLS termination, network policy, backup/recovery process, and approved
change path.

```text
Operator-approved deployment
        |
        +-- ccm-console API reference ----> PostgreSQL reference
        |           |                             |
        |           +---- metrics/traces ---------+-- no raw evidence bodies
        |
        +-- OpenTelemetry Collector policy ----> deployer-chosen backend

Terraform test module validates local naming/tagging invariants only.
```

| Boundary | Allowed input | Explicitly excluded |
|---|---|---|
| Console API | Tenant-scoped assessment, casework, and payload-blind evidence-reference projections. | Raw evidence bodies, cloud credentials, automatic approvals, remediation execution. |
| PostgreSQL | Deployer-provisioned database URL and least-privilege role separation. | Shared superuser credentials, implicit migration execution, backup claims. |
| Telemetry | Minimum traces and metrics after attribute deletion. | Log pipeline, `db.statement`, authorization headers, bearer tokens, payload bodies. |
| Terraform | Provider-free variables, locals, and plan-only assertions. | Provider configuration, remote backend, resource application, cloud access keys. |

## Deployment decision

This repository does not choose a hosting service. A deployer should select an execution
environment only after identifying required runtime, network, availability, compliance, and
data-residency properties. Container files and Compose configuration are **non-production
integration references**; they neither start automatically nor persist after validation.

## Validation model

`scripts/validate_platform.py` parses the platform artifacts and enforces invariant policies.
It checks that the Compose topology stays local/reference-only, the Collector stays
log-free and sensitive-attribute-aware, Terraform contains no providers/backends/resources,
and documents retain required boundaries. This static validation is intentionally not a
substitute for image scanning, a real Terraform plan, or a deployment security review.
