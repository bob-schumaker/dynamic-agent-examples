Dynamic Agent Examples
======================

Task-specific workflows and experiments use Dynamic Agent Runner's public
runtime and adapter packages. DAR remains responsible for execution policy, material
verification, generation limits, and host lifecycle.

Compatibility
-------------

Package version 0.1.0 supports DAR >=0.1.21,<0.2.0 and Python
>=3.13,<3.14.1 or >3.14.1,<3.15. Tests use fake model and provider boundaries.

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
