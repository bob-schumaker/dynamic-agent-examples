"""Tests for the package-declared Fastmail terminal report processor."""

from __future__ import annotations

import base64
import json
import subprocess
import sys
from pathlib import Path


_PROCESSOR = Path(__file__).parents[1] / "examples" / "fastmail" / "normalize_report"


def test_fastmail_terminal_output_normalizes_a_classified_report() -> None:
    report = {
        "status": "complete",
        "window": "previous_24_hours",
        "matched_count": 1,
        "truncated": False,
        "items": [
            {
                "message_reference": "opaque-1",
                "subject": "Synthetic message",
                "classification": "needs_reply",
                "rationale": "A response is requested.",
                "sender": "synthetic@example.invalid",
                "received_at": "2026-09-05T00:00:00Z",
                "preview": "Synthetic preview",
            }
        ],
        "warnings": [],
    }

    result = subprocess.run(
        [sys.executable, str(_PROCESSOR)],
        input=json.dumps(report),
        capture_output=True,
        check=False,
        text=True,
    )

    assert result.returncode == 0, result.stderr
    envelope = json.loads(result.stdout)
    assert set(envelope) == {"status", "output_base64", "repair_report"}
    assert envelope["status"] == "accepted"
    assert envelope["repair_report"] == {"category": "projection_fields_removed"}
    output = json.loads(base64.b64decode(envelope["output_base64"], validate=True))
    assert output["items"] == [
        {
            "message_reference": "opaque-1",
            "subject": "Synthetic message",
            "classification": "needs_reply",
            "rationale": "A response is requested.",
        }
    ]


def test_fastmail_terminal_output_rejects_raw_projected_messages() -> None:
    report = {
        "status": "complete",
        "window": "previous_24_hours",
        "matched_count": 1,
        "truncated": False,
        "items": [
            {
                "message_reference": "opaque-1",
                "subject": "Synthetic message",
                "sender": "synthetic@example.invalid",
                "received_at": "2026-09-05T00:00:00Z",
                "preview": "Synthetic preview",
            }
        ],
        "warnings": [],
    }

    result = subprocess.run(
        [sys.executable, str(_PROCESSOR)],
        input=json.dumps(report),
        capture_output=True,
        check=False,
        text=True,
    )

    assert result.returncode != 0
    assert result.stdout == ""
