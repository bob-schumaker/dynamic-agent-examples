"""Verify the accepted Fastmail workflow package fixture identity."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from pathlib import PurePosixPath

import yaml


_PACKAGE = Path(__file__).parents[1] / "examples" / "fastmail-inbox-triage-qwen-v4"
_DIGEST = "ce7f3d349745ee113ed6d11584cb58e87bdc896a2b1625babcbc9f7ed46a54ec"
_SUCCESSOR_PACKAGE = (
    Path(__file__).parents[1] / "examples" / "fastmail-inbox-triage-qwen-v5"
)
_GENERIC_SUCCESSOR_PACKAGE = (
    Path(__file__).parents[1] / "examples" / "fastmail-inbox-triage-qwen-v6"
)
_SUCCESSOR_DIGEST = "6e354a21a3feb385fdcc8ae91a1b6604c0075fd94adbd4235e2c71dadd53491e"
_FILES = {
    "agent-design.md",
    "agent-graph.mmd",
    "agent-runtime.yaml",
    "workflow-descriptor.yaml",
}


def test_fastmail_v4_package_matches_accepted_content_digest() -> None:
    manifest = json.loads((_PACKAGE / "package-manifest.json").read_text())
    assert manifest["package_id"] == "fastmail-inbox-triage-qwen"
    assert manifest["content_digest"] == _DIGEST
    entries = manifest["files"]
    assert {entry["path"] for entry in entries} == _FILES

    digest = hashlib.sha256()
    for entry in sorted(entries, key=lambda item: item["path"]):
        path = PurePosixPath(entry["path"])
        assert not path.is_absolute() and ".." not in path.parts
        content = (_PACKAGE / path).read_bytes()
        file_digest = hashlib.sha256(content).hexdigest()
        assert entry["byte_count"] == len(content)
        assert entry["sha256"] == file_digest
        digest.update(
            f"{entry['path']}\0{file_digest}\0{len(content)}\n".encode("utf-8")
        )

    assert digest.hexdigest() == _DIGEST
    assert {
        path.relative_to(_PACKAGE).as_posix()
        for path in _PACKAGE.rglob("*")
        if path.is_file()
    } == _FILES | {"package-manifest.json"}


def test_fastmail_qwen_v5_package_matches_manifest_and_runtime_contract() -> None:
    manifest = json.loads(
        (_SUCCESSOR_PACKAGE / "package-manifest.json").read_text()
    )
    entries = manifest["files"]
    paths = {entry["path"] for entry in entries}
    assert manifest["package_id"] == "fastmail-inbox-triage-qwen-v5"
    assert manifest["content_digest"] == _SUCCESSOR_DIGEST
    assert paths == _FILES | {"tools/normalize_report"}

    digest = hashlib.sha256()
    for entry in sorted(entries, key=lambda item: item["path"]):
        path = PurePosixPath(entry["path"])
        assert not path.is_absolute() and ".." not in path.parts
        content = (_SUCCESSOR_PACKAGE / path).read_bytes()
        file_digest = hashlib.sha256(content).hexdigest()
        assert entry["byte_count"] == len(content)
        assert entry["sha256"] == file_digest
        digest.update(
            f"{entry['path']}\0{file_digest}\0{len(content)}\n".encode("utf-8")
        )

    assert digest.hexdigest() == manifest["content_digest"]
    descriptor = yaml.safe_load(
        (_SUCCESSOR_PACKAGE / "workflow-descriptor.yaml").read_text()
    )
    runtime = yaml.safe_load((_SUCCESSOR_PACKAGE / "agent-runtime.yaml").read_text())
    assert descriptor["dar_runtime"]["required_version"] == "0.1.21"
    assert descriptor["task_invocation"]["max_total_tool_calls"] == 1
    processor = descriptor["output"]["processors"][0]
    assert processor["asset_path"] == "tools/normalize_report"
    assert processor["asset_digest"] == next(
        entry["sha256"] for entry in entries if entry["path"] == processor["asset_path"]
    )
    assert (_SUCCESSOR_PACKAGE / processor["asset_path"]).stat().st_mode & 0o100
    assert runtime["package_id"] == manifest["package_id"]
    assert {
        path.relative_to(_SUCCESSOR_PACKAGE).as_posix()
        for path in _SUCCESSOR_PACKAGE.rglob("*")
        if path.is_file()
    } == paths | {"package-manifest.json"}


def test_fastmail_qwen_v6_binds_the_generic_gguf_pattern() -> None:
    manifest = json.loads(
        (_GENERIC_SUCCESSOR_PACKAGE / "package-manifest.json").read_text()
    )
    descriptor = yaml.safe_load(
        (_GENERIC_SUCCESSOR_PACKAGE / "workflow-descriptor.yaml").read_text()
    )
    runtime = yaml.safe_load(
        (_GENERIC_SUCCESSOR_PACKAGE / "agent-runtime.yaml").read_text()
    )
    lock = json.loads(
        (_GENERIC_SUCCESSOR_PACKAGE / "model-materials.json").read_text()
    )

    assert manifest["package_id"] == "fastmail-inbox-triage-qwen-v6"
    assert manifest["content_digest"] != _SUCCESSOR_DIGEST
    assert manifest["capability_requirements_digest"] == descriptor[
        "capability_requirements"
    ]["capability_requirements_digest"]
    entries = manifest["files"]
    paths = {entry["path"] for entry in entries}
    assert paths == _FILES | {"tools/normalize_report", "model-materials.json"}
    digest = hashlib.sha256()
    for entry in sorted(entries, key=lambda item: item["path"]):
        path = PurePosixPath(entry["path"])
        assert not path.is_absolute() and ".." not in path.parts
        content = (_GENERIC_SUCCESSOR_PACKAGE / path).read_bytes()
        file_digest = hashlib.sha256(content).hexdigest()
        assert entry["byte_count"] == len(content)
        assert entry["sha256"] == file_digest
        digest.update(
            f"{entry['path']}\0{file_digest}\0{len(content)}\n".encode("utf-8")
        )
    assert digest.hexdigest() == manifest["content_digest"]
    assert descriptor["dar_runtime"]["required_version"] == "0.1.21"
    assert descriptor["task_invocation"]["max_total_tool_calls"] == 1
    assert descriptor["capability_requirements"]["bindings"] == {
        "runner": {"capability_id": "model.execution.llama-cpp.v1"}
    }
    assert lock["format_version"] == 1
    assert lock["logical_model_id"] == "fastmail-triage-qwen2.5-3b"
    assert lock["runner_contract"] == {"id": "llama-cpp-v1", "version": "1"}
    assert lock["loader_profile_contract"] == {
        "id": "llama-cpp-single-gguf-v1",
        "version": "1",
    }
    assert lock["sources"] == [
        {
            "filename": "qwen2.5-3b-instruct-q4_k_m.gguf",
            "group": "model",
            "repository": "Qwen/Qwen2.5-3B-Instruct-GGUF",
            "revision": "7dabda4d13d513e3e842b20f0d435c732f172cbe",
            "role": "model_gguf",
            "sha256": "626b4a6678b86442240e33df819e00132d3ba7dddfe1cdc4fbb18e0a9615c62d",
            "source_type": "huggingface_file",
        }
    ]
    assert runtime["runtime"]["execution_policy"]["model"] == lock["logical_model_id"]
    assert runtime["nodes"][0]["model"] == lock["logical_model_id"]
    processor = descriptor["output"]["processors"][0]
    assert processor["asset_digest"] == next(
        entry["sha256"] for entry in entries if entry["path"] == processor["asset_path"]
    )
    assert (_GENERIC_SUCCESSOR_PACKAGE / processor["asset_path"]).stat().st_mode & 0o100
    assert {
        path.relative_to(_GENERIC_SUCCESSOR_PACKAGE).as_posix()
        for path in _GENERIC_SUCCESSOR_PACKAGE.rglob("*")
        if path.is_file()
    } == paths | {"package-manifest.json"}
