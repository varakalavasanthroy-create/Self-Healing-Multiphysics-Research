---
name: shc-solver-qa
description: Audit Mechanical and Fluent runs before publishing figures, animations or self-healing conclusions.
---

A Fluent `.cas.h5`, `.dat.h5`, or `.cxa` file proves file presence, not moving liquid. Inspect at least two distinct physical-time VOF fields; integrate mass in capsule and crack, check backflow and mass balance, and perform mesh/time-step checks. A pre-ruptured capsule is a prescribed geometry, not a mechanically predicted rupture. Mechanical shell failure needs appropriate fracture calibration and loading. Never claim curing or mechanical recovery without executed chemistry/structural recovery models and appropriate data. Preserve all solver files; report FAILED numerical gates honestly.
