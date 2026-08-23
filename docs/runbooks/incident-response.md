# Incident-response runbook

## Trigger categories

Treat suspected cross-tenant access, exposed credential, raw-evidence disclosure, unexpected
telemetry attribute, unsigned artifact, unreviewed production change, or data-integrity
failure as a security-relevant event requiring human triage.

## Initial response

Contain access using approved identity/network controls, preserve bounded diagnostic metadata,
and notify the designated incident owner. Do not copy raw evidence, secrets, or customer data
into tickets or public issues. Record the incident timeline, affected scope, containment
decision, and evidence locations under the organization’s policy.

## Escalation and recovery

The incident owner determines legal, contractual, and notification obligations. Restore only
through an approved rollback or recovery path. Before closure, obtain documented review of
tenant isolation, secret rotation where relevant, telemetry policy, data integrity, and the
corrective action plan. This repository cannot authorize incident closure or risk acceptance.
