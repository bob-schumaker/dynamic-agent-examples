"""Fastmail-specific synthetic support-matrix acceptance cases."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from dynamic_agent_runner import HostToolBinding, create_host_tool_registry
from dynamic_agent_runner.workflow_host.workflow_support_matrix import (
    MaterialIdentity,
    WorkflowSupportCandidate,
    WorkflowSupportProfile,
    WorkflowSupportReceipt,
    WorkflowSupportStatus,
    classify_workflow_support,
    validate_workflow_support_receipt,
)

from dynamic_agent_examples.fastmail.report import parse_fastmail_triage_report


_FIXTURE_PATH = (
    Path(__file__).parent
    / "fixtures"
    / "workflow-model-support-matrix"
    / "fastmail-triage-synthetic-v1.json"
)


def _fastmail_fixture() -> dict[str, object]:
    fixture = json.loads(_FIXTURE_PATH.read_text(encoding="utf-8"))
    surface = fixture["reviewed_search_email_surface"]
    assert isinstance(surface, dict)
    canonical_surface = [{"name": surface["name"], "input_schema": surface["input_schema"]}]
    surface_digest = hashlib.sha256(
        json.dumps(canonical_surface, sort_keys=True, separators=(",", ":")).encode(
            "utf-8"
        )
    ).hexdigest()
    assert surface["digest"] == surface_digest
    material = fixture["material"]
    assert isinstance(material, dict)
    artifact_digests = material["artifact_digests"]
    assert isinstance(artifact_digests, dict)
    assert artifact_digests["reviewed_search_email_surface"] == surface_digest
    return fixture


def _fastmail_material_identity(fixture: dict[str, object]) -> MaterialIdentity:
    material = fixture["material"]
    assert isinstance(material, dict)
    artifact_digests = material["artifact_digests"]
    assert isinstance(artifact_digests, dict)
    material_roles = material["material_roles"]
    assert isinstance(material_roles, list)
    lock_bytes = json.dumps(
        {
            "package_id": fixture["package_id"],
            "package_digest": fixture["package_digest"],
            "artifact_digests": artifact_digests,
        },
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")
    return MaterialIdentity(
        package_id=str(fixture["package_id"]),
        material_lock_digest=hashlib.sha256(lock_bytes).hexdigest(),
        material_roles=tuple(str(role) for role in material_roles),
        artifact_digests={
            str(name): str(digest) for name, digest in artifact_digests.items()
        },
    )


def _fastmail_profile(fixture: dict[str, object]) -> WorkflowSupportProfile:
    return WorkflowSupportProfile(
        profile_id="fastmail-triage-synthetic-v1",
        workflow_family="fastmail-triage",
        required_adapter_capabilities=("search_email", "tool_use"),
        required_abi_capabilities=("llama-cpp-function-calling-v1",),
        required_provider_capabilities=("fastmail.search_email.read.v1",),
        required_host_capabilities=(),
        material_identity=_fastmail_material_identity(fixture),
        execution_mode="synthetic",
        authorization_required=False,
        implemented=True,
    )


def _fastmail_candidate(
    *,
    adapter_capabilities: frozenset[str] = frozenset({"search_email", "tool_use"}),
    material_identity: MaterialIdentity | None = None,
) -> WorkflowSupportCandidate:
    return WorkflowSupportCandidate(
        adapter_id="llama-cpp-fastmail-fixture",
        adapter_capabilities=adapter_capabilities,
        available_abi_capabilities=frozenset({"llama-cpp-function-calling-v1"}),
        provider_capabilities=frozenset({"fastmail.search_email.read.v1"}),
        host_capabilities=frozenset(),
        material_identity=material_identity,
        authorization_granted=False,
    )


def test_fastmail_synthetic_profile_requires_fixture_bound_tool_material() -> None:
    fixture = _fastmail_fixture()
    profile = _fastmail_profile(fixture)
    matching_material = _fastmail_material_identity(fixture)

    missing_tool_cell = classify_workflow_support(
        profile,
        _fastmail_candidate(
            adapter_capabilities=frozenset({"tool_use"}),
            material_identity=matching_material,
        ),
    )
    assert missing_tool_cell.status is WorkflowSupportStatus.NOT_APPLICABLE
    assert missing_tool_cell.reason_codes == ("adapter_capability_missing",)

    stale_artifacts = dict(matching_material.artifact_digests)
    stale_artifacts["reviewed_search_email_surface"] = "f" * 64
    stale_material = MaterialIdentity(
        package_id=matching_material.package_id,
        material_lock_digest=matching_material.material_lock_digest,
        material_roles=matching_material.material_roles,
        artifact_digests=stale_artifacts,
    )
    stale_cell = classify_workflow_support(
        profile, _fastmail_candidate(material_identity=stale_material)
    )
    assert stale_cell.status is WorkflowSupportStatus.BLOCKED
    assert stale_cell.reason_codes == ("material_identity_mismatch",)

    for cell in (missing_tool_cell, stale_cell):
        receipt = WorkflowSupportReceipt(
            profile_digest=cell.profile_digest,
            adapter_id=cell.adapter_id,
            material_identity=cell.material_identity,
            test_mode="synthetic",
            status=cell.status,
            reason_codes=cell.reason_codes,
            dispatch_count=0,
        )
        validate_workflow_support_receipt(
            profile,
            _fastmail_candidate(
                adapter_capabilities=(
                    frozenset({"tool_use"})
                    if cell is missing_tool_cell
                    else frozenset({"search_email", "tool_use"})
                ),
                material_identity=cell.material_identity,
            ),
            cell,
            receipt,
        )

    assert fixture["synthetic_search_email_result"] == {"items": []}


def test_fastmail_synthetic_profile_dispatches_one_read_only_tool_call() -> None:
    fixture = _fastmail_fixture()
    profile = _fastmail_profile(fixture)
    candidate = _fastmail_candidate(
        material_identity=_fastmail_material_identity(fixture)
    )
    cell = classify_workflow_support(profile, candidate)
    dispatches: list[dict[str, object]] = []
    registry = create_host_tool_registry(
        (
            HostToolBinding(
                canonical_id="fastmail-triage-synthetic-v1:search_email",
                model_id="search_email",
                handler=lambda arguments: (
                    dispatches.append(dict(arguments))
                    or fixture["synthetic_search_email_result"]
                ),
                input_schema={
                    "type": "object",
                    "properties": {},
                    "additionalProperties": False,
                },
                side_effect="read",
            ),
        )
    )

    assert cell.status is WorkflowSupportStatus.SUPPORTED
    tool_result = registry.invoke_tool("search_email", {})
    report = parse_fastmail_triage_report(
        json.dumps(
            {
                "status": "complete",
                "window": "previous_24_hours",
                "matched_count": 0,
                "truncated": False,
                "items": [],
                "warnings": [],
            }
        )
    )
    receipt = WorkflowSupportReceipt(
        profile_digest=cell.profile_digest,
        adapter_id=cell.adapter_id,
        material_identity=cell.material_identity,
        test_mode="synthetic",
        status=cell.status,
        reason_codes=cell.reason_codes,
        dispatch_count=len(dispatches),
    )

    assert tool_result.success is True
    assert tool_result.output == {"items": []}
    assert dispatches == [{}]
    assert report["status"] == "complete"
    validate_workflow_support_receipt(profile, candidate, cell, receipt)
