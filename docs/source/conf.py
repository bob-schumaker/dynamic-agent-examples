"""Sphinx configuration using the package metadata."""

from pathlib import Path
import tomllib


metadata = tomllib.loads(
    (Path(__file__).resolve().parents[2] / "pyproject.toml").read_text()
)["project"]
project = metadata["name"]
release = metadata["version"]
extensions = []
html_theme = "alabaster"
