# ADR 0002: Default telemetry to minimized metrics and traces

**Status:** Accepted

## Context

Observability data may accidentally include identifiers, credentials, query statements, or
application payloads. OpenTelemetry places responsibility for reviewing and protecting such
data with implementers.[1]

## Decision

The reference Collector exposes metrics and traces only. It has no log pipeline, no remote
exporter, and no configured credential. A required redaction processor deletes authorization,
database-statement, and selected identity attributes before the local debug exporter. The
policy is machine-checked.

## Consequences

The included configuration is intentionally not a complete production observability setup. A
deployer must select a backend, TLS/mTLS, authentication, retention, sampling, and a
context-specific data classification review.

## References

[1]: https://opentelemetry.io/docs/security/handling-sensitive-data/ "OpenTelemetry: Handling sensitive data"
