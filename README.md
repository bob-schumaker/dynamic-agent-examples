# Dynamic Agent Examples

Task-specific workflows and experiments built on Dynamic Agent Runner. Examples
may use the optional `dynamic-agent-adapters` extra for reusable model/provider
integrations. DAR owns execution policy, material verification, limits, and
lifecycle controls.

## Development

Use Python `>=3.13,<3.14.1 || >3.14.1,<3.15` and Poetry 2.5.2.

```sh
poetry install --with dev --with docs
poetry build
poetry run pytest -q
poetry run ruff check src tests
make -C docs html
poetry run python scripts/check_repo_scaffold.py
```

The default scaffold check requires `poetry.lock`, as CI does. In an
unpublished local staging checkout before dependencies resolve from configured
indexes, run `poetry run python scripts/check_repo_scaffold.py --staging`.

Author documentation in `docs/files/`. The docs build regenerates
`docs/source/*.rst` with Python's standard library and builds HTML with the
declared Sphinx dependency.

## Compatibility and releases

Version 0.1.0 targets DAR `>=0.1.21,<0.2.0`; the optional adapters extra
targets `dynamic-agent-adapters >=0.1.0,<0.2.0`. CI checks Python 3.13 and
3.14. Ordinary tests use fake model/provider boundaries and never call live
services.

This package follows semantic versioning. Adapter integrations are an optional
extra and examples declare their supported DAR/adapter ranges.

CI checks the wheel against the active DAR `develop` and adapters `main`
branches while those APIs are in flux. Package metadata retains version
ranges. To attach a release wheel, push a `v<version>` tag matching
`pyproject.toml` after the CI matrix passes.

## Fastmail inbox triage

The accepted v4 workflow package is preserved byte-for-byte under
`examples/fastmail-inbox-triage-qwen-v4/`. Fastmail-specific host binding,
model binding, support-probe logic, and report validation live in
`src/dynamic_agent_examples/fastmail/`. The offline support command is
`fastmail-support-probe`; ordinary tests use fakes and never set its explicit
`DAR_RUN_FASTMAIL_SUPPORT_PROBE=1` opt-in.

`examples/fastmail/normalize_report` is the examples-owned terminal processor
for a future distinct package revision. It removes only the known projection
fields and returns the bounded processor envelope required by DAR. The
accepted v4 package does not declare this processor. A new revision must be
finalized through DAR's package authoring path and pass runtime acceptance
before its Fastmail-specific DAR dispatch is removed. The accepted package
requires DAR 0.2.1, which the current declared range `>=0.1.21,<0.2.0`
excludes. Align the range and build a compatible local DAR wheel before that
runtime gate.

## Floorplan SVG workflow

The floorplan package and its renderer, material lock, converter, and task tools
live in `examples/floorplan-svg/`. Offline fixture, converter, and redacted
completion-probe checks are in `tests/test_floorplan_*.py` and
`tests/test_qwen25_vl_3b_grpo_converter.py`. Run them with:

```sh
poetry run pytest tests/test_floorplan_probe.py tests/test_floorplan_probe_script.py tests/test_floorplan_workflow.py tests/test_qwen25_vl_3b_grpo_converter.py -q
```

The operator-gated MPS probe is an opt-in manual command. It requires an
explicit authorization environment variable and never runs during ordinary
CI. See the floorplan documentation for its receipt and safety boundaries.
