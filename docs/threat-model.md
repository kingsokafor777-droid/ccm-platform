# Threat model

## System under review

The threat model covers the **reference artifacts** in this repository and the foreseeable
deployment topology they describe. It does not assume that the reference has been applied,
that a cloud account exists, or that any CCM repository is executing in production.

| Asset or boundary | Principal threat | Reference mitigation | Residual deployer obligation |
|---|---|---|---|
| Image supply chain | A substituted or stale base image introduces code outside review. | Explicit image tags, non-root runtime pattern, CI policy checks, and documented provenance gate. | Pin digests, verify signatures/SBOMs, scan the final image, and approve promotion. |
| Container runtime | Excess Linux capabilities, writable filesystem, or host networking broaden compromise impact. | `cap_drop: ALL`, `no-new-privileges`, read-only root filesystems, tmpfs, and internal Compose network. | Apply equivalent orchestrator policy, set resource limits, and validate runtime admission controls. |
| API and database | Cross-tenant access or over-privileged database users expose projections or coordination data. | Existing ccm-console tenant/RBAC contracts plus private topology reference. | Provision RLS roles, OIDC identity integration, TLS, network policy, backups, and access review. |
| Telemetry | Attributes, query text, authorization headers, or identities leak to an observability backend. | Metrics/traces only; deleted sensitive attributes; local debug exporter only; no endpoint/token. | Review instrumentation, configure authenticated TLS exporter, verify sampling/retention, and audit collector config. |
| Terraform test module | Testing creates resources or is mistaken for a production environment. | No provider, backend, resource, credentials, or apply command; tests use `command = plan`. | Use dedicated accounts and explicit cleanup for any future provider-backed integration test. |
| CI/CD | Mutable actions or secret-bearing deployment automation changes an environment unexpectedly. | Immutable action SHAs; validation-only workflows; no cloud login, deploy, or publish step. | Add protected environments, provenance, approval gates, scoped federation, and rollback authority. |
| Runbooks | An operator treats a reference procedure as an automatic recovery guarantee. | Preconditions, stop conditions, approvals, and evidence-recording steps are explicit. | Train responders, exercise procedures, define on-call ownership, and obtain independent review. |

## Non-goals and failure posture

The platform is fail-closed at the repository boundary: static validation rejects provider
configuration, resource declarations, remote backends, Terraform apply text, log pipelines,
unapproved Compose services, host networking, privileged containers, and missing mandatory
documents. A passing gate only means the reference artifacts match this narrow policy. It
does not demonstrate production availability, security, resiliency, legal sufficiency, or
control effectiveness.

NIST identifies application container technologies as reusable software packaging with
security concerns requiring specific countermeasures.[1] The SSDF similarly supports
integrating secure-development practices into existing lifecycle models rather than replacing
organizational accountability.[2]

## References

[1]: https://csrc.nist.gov/pubs/sp/800/190/final "NIST SP 800-190"
[2]: https://csrc.nist.gov/pubs/sp/800/218/final "NIST SP 800-218"
