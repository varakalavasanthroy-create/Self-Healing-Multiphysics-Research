# Actual execution artifacts

Latest conditional study: [run_5b2b2ae1-a27b-4625-8775-665e5a0a4b31](results/run_5b2b2ae1-a27b-4625-8775-665e5a0a4b31/run_report.json).

- [New MATLAB test record](results/run_5b2b2ae1-a27b-4625-8775-665e5a0a4b31/framework_21e1485d-b96a-4168-9e60-60e42f948138.json): 51/51 passed.
- [Original regression](results/regression/original29_corrected_620ad7cd-7344-47b7-befb-9cdea3ecfe0a.csv): 29/29 passed.
- [Physical-release Simulink fixtures](results/simulink_causality_0437f805-587e-43a2-80a1-51cc5578bed2/run_20261030_190212_117_e603abc1/summary.json): 46/46 checks.
- [Seven-mode case table](results/run_5b2b2ae1-a27b-4625-8775-665e5a0a4b31/seven_mode_cases.csv) and [raw tensor/flow fields](results/run_5b2b2ae1-a27b-4625-8775-665e5a0a4b31/seven_mode_fields.mat).
- [Profile refinement](results/run_5b2b2ae1-a27b-4625-8775-665e5a0a4b31/aperture_discretization_convergence.csv) and [ODE tolerance refinement](results/run_5b2b2ae1-a27b-4625-8775-665e5a0a4b31/ode_tolerance_convergence.csv).
- [Actual PDE comparison](results/pde_f5859199-3666-4e13-a351-5bc3d3b2d78d/corrected_observable_comparison.csv), [mesh data](results/pde_f5859199-3666-4e13-a351-5bc3d3b2d78d/corrected_observable_mesh_convergence.csv), [domain data](results/pde_f5859199-3666-4e13-a351-5bc3d3b2d78d/corrected_observable_domain_convergence.csv).
- [20-input conditional sensitivities](results/run_5b2b2ae1-a27b-4625-8775-665e5a0a4b31/conditional_sensitivity_elasticities.csv) and [assumptions](results/run_5b2b2ae1-a27b-4625-8775-665e5a0a4b31/sensitivity_assumptions.json).
- [Population seed/sample convergence](results/run_5b2b2ae1-a27b-4625-8775-665e5a0a4b31/population_sample_seed_convergence.csv), [precision report](results/run_5b2b2ae1-a27b-4625-8775-665e5a0a4b31/population_precision_report.json), [hard gel-deadline sensitivity](results/run_5b2b2ae1-a27b-4625-8775-665e5a0a4b31/gel_deadline_sensitivity.csv).
- [Feasible design grid](results/run_5b2b2ae1-a27b-4625-8775-665e5a0a4b31/feasible_design_grid.csv), [returned Pareto designs](results/run_5b2b2ae1-a27b-4625-8775-665e5a0a4b31/feasible_pareto_designs.csv), [raw optimization diagnostics](results/run_5b2b2ae1-a27b-4625-8775-665e5a0a4b31/conditional_design.mat).
- [Synthetic cure/recovery](results/run_5b2b2ae1-a27b-4625-8775-665e5a0a4b31/synthetic_cure_recovery.csv).
- [Seven-mode figure](results/run_5b2b2ae1-a27b-4625-8775-665e5a0a4b31/figures/seven_mode_comparison.png), [convergence figure](results/run_5b2b2ae1-a27b-4625-8775-665e5a0a4b31/figures/numerical_convergence.png), [synthetic cure/recovery figure](results/run_5b2b2ae1-a27b-4625-8775-665e5a0a4b31/figures/synthetic_cure_recovery.png); SVG copies are alongside each PNG.
- [Generator checks](ansys/generator_verification.json): generated inputs checked; solver not executed.

Failed attempts remain under `results` and are listed in [EXECUTION_SUMMARY.json](EXECUTION_SUMMARY.json). The successful current source is recorded in [DELIVERY_MANIFEST.csv](DELIVERY_MANIFEST.csv). Formulation remains OPEN; the numerical curves are not target experimental predictions.
