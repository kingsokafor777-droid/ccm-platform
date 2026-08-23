# Rollback runbook

## Preconditions

The rollback owner, approved prior release identifier, database compatibility assessment, and
communication channel must be known before rollout. A rollback is a controlled change, not a
blind container restart.

## Procedure

| Step | Required action | Evidence to retain |
|---|---|---|
| Contain | Stop promotion and preserve the current immutable identifiers. | Change ID, timestamps, and affected tenant scope. |
| Assess | Determine whether the issue is application-only, configuration-only, migration-related, or security-related. | Bounded diagnostics without raw evidence or credentials. |
| Revert | Repoint to the approved prior image/configuration only when database compatibility is confirmed. | Reviewer approval and selected release/digest. |
| Verify | Re-run tenant isolation, payload-blind evidence-reference, and health checks. | Results, correlation IDs, and residual risk/exception record. |
| Learn | Open a follow-up for root cause, control improvement, and runbook/test updates. | Post-incident owner and due date. |

Never roll back a data migration without a reviewed recovery procedure. If confidentiality or
integrity may be affected, invoke the incident-response process first.
