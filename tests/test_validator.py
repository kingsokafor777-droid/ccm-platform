from __future__ import annotations

import json
import shutil
from pathlib import Path
from typing import Any

import pytest
import yaml

from ccm_platform import PlatformValidationError, validate_repository


@pytest.fixture()
def reference_copy(tmp_path: Path) -> Path:
    root = Path(__file__).resolve().parents[1]
    destination = tmp_path / "reference"
    for source in ("examples", "policies", "docs", ".github"):
        shutil.copytree(root / source, destination / source)
    return destination


def _load_yaml(path: Path) -> dict[str, Any]:
    document = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert isinstance(document, dict)
    return document


def _write_yaml(path: Path, document: dict[str, Any]) -> None:
    path.write_text(yaml.safe_dump(document, sort_keys=False), encoding="utf-8")


def test_reference_inventory_is_stable(reference_copy: Path) -> None:
    inventory = validate_repository(reference_copy)
    assert inventory["platform_profile"] == "ccm-platform/reference-only/v1"
    assert inventory["compose_services"] == ["ccm-console", "otel-collector", "postgres"]
    assert inventory["dockerfile"] == "examples/compose/Dockerfile.console"
    assert inventory["otel_pipelines"] == ["metrics", "traces"]
    assert len(inventory["terraform_files"]) == 2
    assert inventory["workflows"] == [".github/workflows/ci.yml", ".github/workflows/codeql.yml"]


@pytest.mark.parametrize(
    ("addition", "message"),
    [
        ("\nUSER root\n", "forbidden fragment"),
        ("\nCOPY .env .env\n", "forbidden fragment"),
    ],
)
def test_docker_reference_rejects_secret_or_root_runtime(
    reference_copy: Path, addition: str, message: str
) -> None:
    path = reference_copy / "examples" / "compose" / "Dockerfile.console"
    path.write_text(path.read_text(encoding="utf-8") + addition, encoding="utf-8")
    with pytest.raises(PlatformValidationError, match=message):
        validate_repository(reference_copy)


def test_docker_reference_requires_verified_console_entrypoint(reference_copy: Path) -> None:
    path = reference_copy / "examples" / "compose" / "Dockerfile.console"
    path.write_text(
        path.read_text(encoding="utf-8").replace('CMD ["ccm-console-api"]', ""),
        encoding="utf-8",
    )
    with pytest.raises(PlatformValidationError, match="omits required fragment"):
        validate_repository(reference_copy)


@pytest.mark.parametrize(
    ("mutation", "message"),
    [
        (lambda document: document.update({"services": []}), "compose services must be a mapping"),
        (lambda document: document["services"].pop("postgres"), "exactly match"),
        (
            lambda document: document["services"]["postgres"].update({"image": None}),
            "non-latest image",
        ),
        (
            lambda document: document["services"]["ccm-console"].update({"privileged": True}),
            "must not be privileged",
        ),
        (
            lambda document: document["services"]["ccm-console"].update({"network_mode": "host"}),
            "must not use host networking",
        ),
        (lambda document: document.update({"name": "unbounded"}), "reference-only name"),
    ],
)
def test_compose_rejects_unsafe_or_unbounded_configuration(
    reference_copy: Path, mutation: Any, message: str
) -> None:
    path = reference_copy / "examples" / "compose" / "compose.reference.yaml"
    document = _load_yaml(path)
    mutation(document)
    _write_yaml(path, document)
    with pytest.raises(PlatformValidationError, match=message):
        validate_repository(reference_copy)


@pytest.mark.parametrize(
    ("mutation", "message"),
    [
        (
            lambda document: document["service"]["pipelines"].update(
                {"logs": {"receivers": ["otlp"]}}
            ),
            "log pipeline",
        ),
        (lambda document: document["service"]["pipelines"].pop("metrics"), "exactly match"),
        (
            lambda document: document.update({"exporters": {"otlp": {}}}),
            "local debug exporter",
        ),
        (
            lambda document: document["processors"]["attributes/redact"].update({"actions": {}}),
            "declare delete actions",
        ),
        (
            lambda document: document["processors"]["attributes/redact"].update({"actions": []}),
            "omits required",
        ),
    ],
)
def test_otel_rejects_data_expansion_or_missing_redaction(
    reference_copy: Path, mutation: Any, message: str
) -> None:
    path = reference_copy / "examples" / "otel" / "collector.reference.yaml"
    document = _load_yaml(path)
    mutation(document)
    _write_yaml(path, document)
    with pytest.raises(PlatformValidationError, match=message):
        validate_repository(reference_copy)


def test_terraform_rejects_provider_reference(reference_copy: Path) -> None:
    path = (
        reference_copy / "examples" / "terraform" / "modules" / "ccm_test_environment" / "main.tf"
    )
    path.write_text(path.read_text(encoding="utf-8") + '\nprovider "aws" {}\n', encoding="utf-8")
    with pytest.raises(PlatformValidationError, match="forbidden token"):
        validate_repository(reference_copy)


@pytest.mark.parametrize(
    ("old", "new", "message"),
    [
        ("command = plan", "command = no-op", "plan-only"),
        ("required_version", "version_requirement", "version constraint"),
    ],
)
def test_terraform_rejects_missing_safety_contract(
    reference_copy: Path, old: str, new: str, message: str
) -> None:
    module = (
        reference_copy / "examples" / "terraform" / "modules" / "ccm_test_environment" / "main.tf"
    )
    for path in module.parent.rglob("*.tf"):
        path.write_text(path.read_text(encoding="utf-8").replace(old, new), encoding="utf-8")
    for path in module.parent.rglob("*.tftest.hcl"):
        path.write_text(path.read_text(encoding="utf-8").replace(old, new), encoding="utf-8")
    with pytest.raises(PlatformValidationError, match=message):
        validate_repository(reference_copy)


def test_policy_rejects_missing_required_document(reference_copy: Path) -> None:
    policy_path = reference_copy / "policies" / "platform-invariants.json"
    policy = json.loads(policy_path.read_text(encoding="utf-8"))
    policy["required_documents"].append("docs/runbooks/nonexistent.md")
    policy_path.write_text(json.dumps(policy), encoding="utf-8")
    with pytest.raises(PlatformValidationError, match="documentation missing"):
        validate_repository(reference_copy)


def test_workflow_rejects_mutable_action_reference(reference_copy: Path) -> None:
    path = reference_copy / ".github" / "workflows" / "ci.yml"
    path.write_text(
        path.read_text(encoding="utf-8").replace(
            "actions/checkout@fbc6f3992d24b796d5a048ff273f7fcc4a7b6c09", "actions/checkout@v5"
        ),
        encoding="utf-8",
    )
    with pytest.raises(PlatformValidationError, match="not immutable"):
        validate_repository(reference_copy)


def test_workflow_rejects_missing_required_file(reference_copy: Path) -> None:
    (reference_copy / ".github" / "workflows" / "codeql.yml").unlink()
    with pytest.raises(PlatformValidationError, match="required workflow missing"):
        validate_repository(reference_copy)


def test_workflow_requires_action_declarations(reference_copy: Path) -> None:
    for filename in ("ci.yml", "codeql.yml"):
        path = reference_copy / ".github" / "workflows" / filename
        path.write_text("name: deliberately-empty\n", encoding="utf-8")
    with pytest.raises(PlatformValidationError, match="at least one action"):
        validate_repository(reference_copy)


def test_workflow_requires_every_approved_action(reference_copy: Path) -> None:
    path = reference_copy / ".github" / "workflows" / "ci.yml"
    path.write_text(
        path.read_text(encoding="utf-8").replace(
            "hashicorp/setup-terraform@b9cd54a3c349d3f38e8881555d616ced269862dd",
            "hashicorp/setup-terraform@1111111111111111111111111111111111111111",
        ),
        encoding="utf-8",
    )
    with pytest.raises(PlatformValidationError, match="required workflow action missing"):
        validate_repository(reference_copy)
