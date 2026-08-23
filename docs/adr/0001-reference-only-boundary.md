# ADR 0001: Keep the platform repository reference-only

**Status:** Accepted

## Context

CCM needs a final repository that joins delivery artifacts and operating procedures without
creating a false impression that a cloud environment, database, collector, or application is
already operating. Mixing examples with live provisioning credentials would create both a
security hazard and an inaccurate portfolio claim.

## Decision

This repository contains deployment references, static validation, and runbooks only. It
prohibits provider configuration, resource declarations, remote Terraform backends,
credentials, cloud logins, `terraform apply`, automated deployment, background services, and
production endpoints. Any future implementation environment must be separately approved and
must document its credentials, scope, review gates, and rollback authority.

## Consequences

The repository is reproducible and reviewable without cloud access. It cannot by itself prove
that a deployment works, is secure, or meets an organization's operational requirements.
