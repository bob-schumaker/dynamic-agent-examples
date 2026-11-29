"""Distribution smoke checks."""

from importlib.metadata import version

import dynamic_agent_examples


def test_installed_distribution_is_importable():
    assert dynamic_agent_examples.__doc__
    assert version("dynamic-agent-examples") == "0.1.0"
