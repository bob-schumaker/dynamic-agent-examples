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
