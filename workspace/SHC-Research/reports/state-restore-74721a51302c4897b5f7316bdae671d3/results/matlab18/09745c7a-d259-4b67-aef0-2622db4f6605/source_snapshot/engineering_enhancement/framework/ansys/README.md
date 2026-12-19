# ANSYS handover

Start with [the Mechanical/Fluent workflow](../documentation/ANSYS_ALL_MODES.md).

* `generate_cases.py`: standard-library Python generator, no solver launcher.
* `verification_parameters.json`: existing **uncalibrated verification inputs**.
* `generated_examples/`: one capsule case and all seven 3D capsule-free mode families, generated and **not solved**.
* `verify_generator.py` / `generator_verification.json`: genuinely executed input geometry/load/topology checks, excluding MAPDL runtime/FEA validation.
* `review_results.py`: reviews actual solver exports; missing/empty/nonfinite outputs fail, and no validation approval is granted from CSV presence.
* `fluent_nonreacting_spec.json`: physical specification with missing measurements explicit; no speculative version-specific TUI.
* `measurement_templates/`: **header-only**, external measurement contracts.

Generate a full convergence study with `generate_cases.py --output <study-directory>`; generate the eight small review examples with `--examples`. Each case directory contains its own MAPDL input and geometry/loading manifest. Execute each later in its own directory using an actual installed, licensed MAPDL solver after inspecting materials, mesh and crack directions. No solver binary was found in the inspected typical installation directory; only `Shared Files` was present. No Mechanical/Fluent output or experimental observation is fabricated here.

Known scope limits: capsule deck is axisymmetric and represents the uniform Mode I ahead-tip tensor, pressure-only core and linear closure; cavitation unresolved. 3D crack decks contain no capsule and use prescribed leading-field end/cylinder displacements. Shell fracture, debond, rough contact, coupled rupture, reactive flow and mode-specific recovered properties require later verified models and target-system measurements.
