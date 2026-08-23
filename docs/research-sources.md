# Research basis

This repository translates published guidance into **bounded reference artifacts**. The
sources below inform design choices; they do not confer certification, compliance status, or
authority to operate an environment.

| Source | Applied design decision | Boundary retained |
|---|---|---|
| NIST SP 800-190 | Treat the image, registry, orchestration context, and container runtime as distinct threat surfaces. | The repository does not operate any of those surfaces. |
| NIST SP 800-218 | Keep repeatable quality, review, and remediation evidence in CI. | Passing workflows are engineering evidence, not an assessment or authorization. |
| Terraform `validate` | Use backend-free internal-consistency checks in CI. | Validation does not evaluate a remote state or provider. |
| Terraform `test` | Use provider-free `plan` tests so module assertions do not create resources. | No `apply`, provider credentials, or cleanup workflow is supplied. |
| OpenTelemetry security guidance | Minimize signals, remove known sensitive attributes, and keep exporter configuration external. | The collector policy contains no endpoint or secret and is not deployed here. |

> OpenTelemetry states that implementers remain responsible for reviewing emitted data and
> protecting sensitive information. The included policy is therefore an allow-list-oriented
> starting point that must be independently reviewed for each environment.[1]

## References

[1]: https://opentelemetry.io/docs/security/handling-sensitive-data/ "OpenTelemetry: Handling sensitive data"
[2]: https://opentelemetry.io/docs/security/ "OpenTelemetry: Security"
[3]: https://csrc.nist.gov/pubs/sp/800/190/final "NIST SP 800-190"
[4]: https://csrc.nist.gov/pubs/sp/800/218/final "NIST SP 800-218"
[5]: https://developer.hashicorp.com/terraform/cli/commands/test "HashiCorp: terraform test"
[6]: https://developer.hashicorp.com/terraform/cli/commands/validate "HashiCorp: terraform validate"
