# Deployment runbook

## Purpose

This is a controlled procedure for an approved deployer. It does not deploy anything when
read, committed, or validated.

| Gate | Operator evidence | Stop condition |
|---|---|---|
| Change approval | Ticket/change ID, peer review, release tag, and rollback owner. | Missing approval or unclear rollback authority. |
| Artifact provenance | Signed/pinned image digest, SBOM/vulnerability result, and source release SHA. | Image is mutable, unsigned where policy requires a signature, or has unaccepted findings. |
| Secrets and identity | Secrets are injected from an approved store; OIDC and database roles are reviewed. | Secret literal appears in config, or least-privilege role review is incomplete. |
| Database readiness | Approved migration plan, backup/restore check, capacity assessment, and RLS role test. | No tested restore path or unreviewed destructive migration. |
| Network and telemetry | TLS, ingress/egress, CORS, collector exporter, and data-minimization review are recorded. | Raw evidence, tokens, log bodies, or unapproved endpoints can leave the environment. |
| Release verification | Tenant-isolation, health, synthetic read-only workflow, and monitoring checks are performed. | Any cross-tenant result, unavailable audit trail, or unexplained health failure. |

## Procedure

Create a change record, bind it to immutable source and image identifiers, and record the
operator and rollback owner. Configure secrets only through an approved secret delivery path.
Apply database and application changes using the organization’s reviewed workflow; do not
interpret the included Compose reference as a production deployment command. Validate a
bounded synthetic tenant workflow and capture only payload-blind evidence references. If a
stop condition occurs, execute the rollback runbook and preserve logs/metrics according to
the organization’s retention policy.
