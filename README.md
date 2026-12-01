# Dynamic Agent Examples

Source repository: [bob-schumaker/dynamic-agent-examples](https://github.com/bob-schumaker/dynamic-agent-examples).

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

Version 0.1.0 pins DAR 0.3.0 at commit
`5d262b61d9825965a79c0eaabf0d08cac00b35b4`. The optional `adapters` extra pins
`dynamic-agent-adapters` 0.1.0 at commit
`13b39739829f21c8169ba7033c82b3747c0f7398`. Both dependencies use their
canonical GitHub repositories, and `poetry.lock` records the same revisions.
CI checks Python 3.13 and 3.14. Ordinary tests use fake model/provider
boundaries and never call live services.

This package follows semantic versioning. Adapter integrations are optional and
use the pinned source in the `adapters` extra.

CI builds validation wheels from the same pinned commits used by package
metadata, installs them beside the examples wheel, and runs the suite against
those distributions. The GitHub-source lock and clean-install check is complete
under T005b-git. To attach a release wheel, push a `v<version>` tag matching
`pyproject.toml` after the CI matrix passes.

## Fastmail inbox triage

The accepted v4 workflow package is preserved byte-for-byte under
`examples/fastmail-inbox-triage-qwen-v4/`. Fastmail-specific semantic host
binding, support-probe logic, and report validation live in
`src/dynamic_agent_examples/fastmail/`. The offline support command is
`fastmail-support-probe`; ordinary tests use fakes and never set its explicit
`DAR_RUN_FASTMAIL_SUPPORT_PROBE=1` opt-in.

`examples/fastmail/normalize_report` is the examples-owned terminal processor
declared by the accepted v5 and v6 successor packages. Those successors use
DAR's generic model-pattern and semantic-MCP host bindings; the v6 accepted
runtime receipt and offline evidence are recorded in
`specs/fastmail-inbox-triage/validation.md`. The immutable v4 package retains
its original DAR 0.2.1 requirement.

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
