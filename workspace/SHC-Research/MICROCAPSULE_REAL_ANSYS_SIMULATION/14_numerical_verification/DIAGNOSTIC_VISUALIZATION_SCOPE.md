# Inspection movie versus numerical acceptance

Execution family: MICROCAPSULE_REAL_ANSYS_SIMULATION; date2026-11-10. Fluent2026R1/PyFluent0.43.0. Inputs: the case geometry/setup JSON; parameterized finite liquid and prescribed openings.

The original prospective screen remains in PROSPECTIVE_ACCEPTANCE.md and each *_acceptance.json. **No failed original gate is changed to pass. No dependent crack cases are admitted by an evidence-only movie.**

The original screen includes a minimum volume-equivalent occupied length of two nominal wall cells. That is an observability/resolution screen, not a derivation of spatial accuracy. Volume-equivalent length differs from the local meniscus position when the interface is curved or only partly fills a cross-section. It cannot by itself establish mesh convergence. A physically or numerically pinned interface must not be forced to travel farther just to make an animation impressive.

An explicitly labelled **diagnostic native-result movie** may be exported separately if every requested truthfulness check is verified: completed/converged native time steps,10 nonidentical nonzero VOF states, matching DAT and native PNG files, confined core initial liquid, actual capsule depletion/crack inventory gain, finite supply, no liquid inlet, retained0.1% global conservation budget, and no fatal solver markers. Two distinct nonzero DAT states are independently reopened in Fluent with zero iterations before export. Frames are original cell fields; only CAD context and annotations are added.

The original minimum-depletion and crack-gain thresholds remain unchanged, as do residual criteria and conservation tolerance. The diagnostic decision is stored separately as *_evidence_animation.json and never writes the scientific admission alias CFD01_release_acceptance.json. Video filenames and on-frame labels include DIAGNOSTIC. MATLAB verifies inventory arithmetic and encoded video readback; it does not certify the physical model.

Diagnostic-video status means actual fields are traceable and suitable for inspection. It does **not** mean the numerical prediction passed the original resolution screen, mesh/time independence, physical calibration, shell rupture, curing or mechanical recovery. A stalled front, small filling fraction and other negative results remain visible. Further work must resolve whether geometry, wetting, gas replacement or numerical resolution controls the limited release.
