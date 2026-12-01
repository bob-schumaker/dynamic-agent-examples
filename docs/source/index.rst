Dynamic Agent Examples
======================

Task-specific workflows and experiments use Dynamic Agent Runner's public
runtime and adapter packages. DAR remains responsible for execution policy, material
verification, generation limits, and host lifecycle.

Compatibility
-------------

Package version 0.1.0 currently declares DAR >=0.1.21,<0.2.0, but that lower
bound is unverified: the 0.1.21 source tag lacks host modules imported by
examples. Cross-repository version reconciliation must set the first released
DAR version containing those contracts. Python support is >=3.13,<3.14.1 or
>3.14.1,<3.15. Tests use fake model and provider boundaries.

Development
-----------

Run the standard install, build, pytest, Ruff, and documentation commands
documented in the repository README. Author documentation in ``docs/files/``;
``make -C docs html`` regenerates the Sphinx input before building HTML.

Floorplan SVG workflow
----------------------

The task-owned workflow, converter, and SVG validation tools are under
``examples/floorplan-svg/``. The operator-gated MPS completion probe uses the
generic DAR host APIs and writes a fixed redacted receipt. Offline tests use
fake dispatch and do not run the live probe.

The manual probe requires ``DAR_RUN_FLOORPLAN_MPS_COMPLETION_PROBE=1`` and a
separate operator authorization reference. Ordinary CI never sets that opt-in.

Fastmail inbox triage
---------------------

The accepted v4 workflow package is preserved under
``examples/fastmail-inbox-triage-qwen-v4/``. Its task-specific bindings,
support probe, and report processor live in the examples package. The
``fastmail-support-probe`` command is explicitly opt-in; fake-only tests do
not open a model or MCP connection. The accepted v4 package requires DAR 0.2.1.
The generic v5/v6 successors use DAR's declared model and semantic-MCP
bindings; the v6 host-runtime receipt and completion of DAR-specific dispatch
removal are recorded in the Fastmail validation corpus.
