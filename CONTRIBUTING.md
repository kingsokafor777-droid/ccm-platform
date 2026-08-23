# Contributing

Contributions must preserve the platform-reference boundary. Do not add cloud credentials,
remote Terraform backends, provider resources, `terraform apply`, production endpoints,
automatic deployment, background schedulers, raw evidence payloads, opaque telemetry
exporters, or claims that this repository operates a service.

Every change must update tests or policy assertions where applicable and pass `make quality`
and `make package-check`. Use immutable action references in workflows. Any deployment
reference must make required deployer-controlled inputs and rollback conditions explicit.
