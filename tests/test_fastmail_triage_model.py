"""Tests for the bounded Fastmail query projection and fixture shape."""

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
