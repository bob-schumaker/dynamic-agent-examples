"""Regenerate Sphinx pages from the authored reStructuredText sources."""

from pathlib import Path
from shutil import copyfile


root = Path(__file__).resolve().parents[1]
for source in (root / "docs/files").rglob("*.rst"):
    destination = root / "docs/source" / source.relative_to(root / "docs/files")
    destination.parent.mkdir(parents=True, exist_ok=True)
    copyfile(source, destination)
