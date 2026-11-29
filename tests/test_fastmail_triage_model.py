"""Tests for the pinned local Qwen binding used by Fastmail triage."""

from __future__ import annotations

from pathlib import Path

import json
from datetime import UTC, datetime, timedelta

from dynamic_agent_examples.fastmail.binding import (
    default_fastmail_triage_query,
    project_fastmail_triage_result,
)


def test_fastmail_triage_defaults_to_bounded_unread_query_and_projection() -> None:
    now = datetime(2026, 9, 5, tzinfo=UTC)

    query = default_fastmail_triage_query(now)
    projection = project_fastmail_triage_result(
        {
            "structuredContent": {
                "results": [
                    {
                        "id": "opaque-1",
                        "subject": "Review this",
                        "from": "sender@example.test",
                        "receivedAt": "2026-09-05T10:00:00Z",
                        "preview": "Untrusted message content",
                        "attachments": [{"name": "never-visible.pdf"}],
                    }
                ]
            }
        }
    )

    assert query.unread is True
    assert query.received_after == now - timedelta(hours=24)
    assert query.max_results == 5
    assert query.arguments == {"query": "is:unread after:2026-09-04", "limit": 5}
    assert projection == {
        "items": [
            {
                "message_reference": "opaque-1",
                "subject": "Review this",
                "sender": "sender@example.test",
                "received_at": "2026-09-05T10:00:00Z",
                "preview": "Untrusted message content",
            }
        ]
    }


def test_fastmail_triage_qwen_binding_is_pinned_and_offline(tmp_path: Path) -> None:
    from dynamic_agent_examples.fastmail.model import (
        FASTMAIL_TRIAGE_MODEL_ALIAS,
        create_fastmail_triage_qwen_config,
    )

    config = create_fastmail_triage_qwen_config(
        model_path=tmp_path / "qwen.gguf",
        model_kwargs={"chat_format": "chatml-function-calling", "n_ctx": 8192},
    )

    assert config.model_aliases == (FASTMAIL_TRIAGE_MODEL_ALIAS,)
    assert config.allow_network is False
    assert config.expected_model_sha256 == (
        "626b4a6678b86442240e33df819e00132d3ba7dddfe1cdc4fbb18e0a9615c62d"
    )
    assert config.huggingface_file is not None
    assert config.huggingface_file.repo_id == "Qwen/Qwen2.5-3B-Instruct-GGUF"
    assert (
        config.huggingface_file.revision == "7dabda4d13d513e3e842b20f0d435c732f172cbe"
    )


def test_fastmail_live_shape_fixture_is_bounded_and_deidentified() -> None:
    fixture = json.loads(
        (
            Path(__file__).parent
            / "fixtures"
            / "fastmail-triage"
            / "live-shape-projection.json"
        ).read_text(encoding="utf-8")
    )

    assert list(fixture) == ["items"]
    assert len(fixture["items"]) == 5
    assert [set(item) for item in fixture["items"]] == [
        {"message_reference", "subject", "received_at", "preview"}
    ] * 5
    assert all(
        item["message_reference"].startswith("live-shape-message-")
        and all(
            character in "Aa" for character in item["subject"] if character.isalpha()
        )
        and all(
            character in "Aa" for character in item["preview"] if character.isalpha()
        )
        for item in fixture["items"]
    )


def test_control_plane_creates_pinned_fastmail_llama_cpp_profile(tmp_path: Path) -> None:
    from dynamic_agent_runner.workflow_host.profiles import (
        LocalModelProfileControlPlane,
        create_fastmail_triage_llama_cpp_adapter,
    )
    from dynamic_agent_runner.workflow_host.state import PrivateStateStore

    from dynamic_agent_examples.fastmail.model import (
        FASTMAIL_TRIAGE_LLAMA_CPP_ADAPTER_ID,
    )

    profile = LocalModelProfileControlPlane(
        store=PrivateStateStore(tmp_path / "state")
    ).create_fastmail_triage_llama_cpp()
    adapter = create_fastmail_triage_llama_cpp_adapter(profile)

    assert profile.adapter_id == FASTMAIL_TRIAGE_LLAMA_CPP_ADAPTER_ID
    assert profile.model_id == "Qwen/Qwen2.5-3B-Instruct-GGUF"
    assert profile.execution_model_id == "fastmail-triage-qwen2.5-3b"
    assert profile.base_url is None
    assert adapter.execution_profile_adapter_id == profile.adapter_id
    assert adapter.models == (profile.execution_model_id,)
    assert adapter.resolved_model_id(profile.execution_model_id) == profile.model_id
