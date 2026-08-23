"""Fail-closed static validation for reference-only CCM platform artifacts."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

import yaml


class PlatformValidationError(ValueError):
    """Raised when a platform reference exceeds its documented safety boundary."""


def _mapping(value: Any, name: str) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise PlatformValidationError(f"{name} must be a mapping")
    return value


def _load_yaml(path: Path) -> dict[str, Any]:
    parsed = yaml.safe_load(path.read_text(encoding="utf-8"))
    return _mapping(parsed, str(path))


def _load_policy(root: Path) -> dict[str, Any]:
    parsed = json.loads((root / "policies" / "platform-invariants.json").read_text())
    return _mapping(parsed, "platform invariants")


def _validate_compose(root: Path, policy: dict[str, Any]) -> list[str]:
    compose = _load_yaml(root / "examples" / "compose" / "compose.reference.yaml")
    services = _mapping(compose.get("services"), "compose services")
    allowed = set(policy["allowed_compose_services"])
    if set(services) != allowed:
        raise PlatformValidationError(
            "compose services must exactly match the approved reference set"
        )
    for name, service in services.items():
        config = _mapping(service, f"compose service {name}")
        image = config.get("image")
        if not isinstance(image, str) or ":" not in image or image.endswith(":latest"):
            raise PlatformValidationError(f"compose service {name} must use a non-latest image tag")
        if config.get("privileged") is True:
            raise PlatformValidationError(f"compose service {name} must not be privileged")
        if config.get("network_mode") == "host":
            raise PlatformValidationError(f"compose service {name} must not use host networking")
    if compose.get("name") != "ccm-platform-reference":
        raise PlatformValidationError("compose topology must retain its reference-only name")
    return sorted(services)


def _validate_dockerfile(root: Path, policy: dict[str, Any]) -> str:
    dockerfile = root / "examples" / "compose" / "Dockerfile.console"
    text = dockerfile.read_text(encoding="utf-8")
    required = tuple(policy["required_dockerfile_fragments"])
    missing = [fragment for fragment in required if fragment not in text]
    if missing:
        details = ", ".join(missing)
        raise PlatformValidationError(f"docker reference omits required fragment(s): {details}")
    forbidden = tuple(policy["forbidden_dockerfile_fragments"])
    matched = [fragment for fragment in forbidden if fragment in text]
    if matched:
        details = ", ".join(matched)
        raise PlatformValidationError(f"docker reference contains forbidden fragment(s): {details}")
    return dockerfile.relative_to(root).as_posix()


def _validate_otel(root: Path, policy: dict[str, Any]) -> list[str]:
    otel = _load_yaml(root / "examples" / "otel" / "collector.reference.yaml")
    service = _mapping(otel.get("service"), "collector service")
    pipelines = _mapping(service.get("pipelines"), "collector pipelines")
    if "logs" in pipelines:
        raise PlatformValidationError("collector reference must not enable a log pipeline")
    expected = set(policy["allowed_otel_pipelines"])
    if set(pipelines) != expected:
        raise PlatformValidationError("collector pipelines must exactly match the approved set")
    exporters = _mapping(otel.get("exporters"), "collector exporters")
    if set(exporters) != {"debug"}:
        raise PlatformValidationError("collector reference must use the local debug exporter only")
    processors = _mapping(otel.get("processors"), "collector processors")
    attributes = _mapping(processors.get("attributes/redact"), "redaction processor")
    actions = attributes.get("actions")
    if not isinstance(actions, list):
        raise PlatformValidationError("redaction processor must declare delete actions")
    deleted = {action.get("key") for action in actions if isinstance(action, dict)}
    required = set(policy["required_deleted_otel_attributes"])
    if not required.issubset(deleted):
        raise PlatformValidationError("collector policy omits required sensitive-attribute deletes")
    return sorted(pipelines)


def _validate_terraform(root: Path, policy: dict[str, Any]) -> list[str]:
    module = root / "examples" / "terraform" / "modules" / "ccm_test_environment"
    files = sorted(module.rglob("*.tf")) + sorted(module.rglob("*.tftest.hcl"))
    text = "\n".join(path.read_text(encoding="utf-8") for path in files)
    forbidden = tuple(policy["forbidden_terraform_tokens"])
    matched = [token for token in forbidden if token in text]
    if matched:
        details = ", ".join(matched)
        raise PlatformValidationError(f"terraform reference contains forbidden token(s): {details}")
    if "command = plan" not in text:
        raise PlatformValidationError("terraform tests must use plan-only runs")
    if "required_version" not in text:
        raise PlatformValidationError("terraform module must declare a version constraint")
    return [path.relative_to(root).as_posix() for path in files]


def _validate_documents(root: Path, policy: dict[str, Any]) -> list[str]:
    required = tuple(policy["required_documents"])
    missing = [path for path in required if not (root / path).is_file()]
    if missing:
        details = ", ".join(missing)
        raise PlatformValidationError(f"required platform documentation missing: {details}")
    return list(required)


def _validate_workflows(root: Path, policy: dict[str, Any]) -> list[str]:
    required = tuple(policy["required_workflow_paths"])
    paths = [root / path for path in required]
    missing = [path.relative_to(root).as_posix() for path in paths if not path.is_file()]
    if missing:
        details = ", ".join(missing)
        raise PlatformValidationError(f"required workflow missing: {details}")
    texts = [path.read_text(encoding="utf-8") for path in paths]
    uses = [
        reference for text in texts for reference in re.findall(r"^\s*- uses: (\S+)", text, re.M)
    ]
    if not uses:
        raise PlatformValidationError("workflows must declare at least one action reference")
    immutable_pattern = r"[^@]+@[0-9a-f]{40}"
    mutable = [reference for reference in uses if not re.fullmatch(immutable_pattern, reference)]
    if mutable:
        details = ", ".join(mutable)
        raise PlatformValidationError(f"workflow action is not immutable: {details}")
    required_actions = tuple(policy["required_action_references"])
    absent = [
        reference for reference in required_actions if not any(reference in text for text in texts)
    ]
    if absent:
        details = ", ".join(absent)
        raise PlatformValidationError(f"required workflow action missing: {details}")
    return list(required)


def validate_repository(root: Path) -> dict[str, object]:
    """Validate platform-reference boundaries and return a stable inventory summary."""

    policy = _load_policy(root)
    return {
        "platform_profile": policy["platform_profile"],
        "compose_services": _validate_compose(root, policy),
        "dockerfile": _validate_dockerfile(root, policy),
        "otel_pipelines": _validate_otel(root, policy),
        "terraform_files": _validate_terraform(root, policy),
        "required_documents": _validate_documents(root, policy),
        "workflows": _validate_workflows(root, policy),
    }
