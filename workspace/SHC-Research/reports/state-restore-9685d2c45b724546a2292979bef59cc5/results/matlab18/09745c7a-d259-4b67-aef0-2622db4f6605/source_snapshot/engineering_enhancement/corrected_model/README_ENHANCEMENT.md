# Corrected source working copy

This directory preserves the relative layout and three-region architecture of the 128 original MATLAB source files. The originals remain in the sibling production project and are not edited. Two narrowly scoped helpers were added for deterministic failure status and the all-sample population estimator. Changes, regression evidence and limitations are recorded in `../framework/documentation/BASELINE_CORRECTIONS.md`.

The historical `SOURCE_PROVENANCE.json` was created during the correction work. The final authoritative content comparison is `SOURCE_PROVENANCE_FINAL.json`, generated after all source changes; it retains original/corrected hashes and explicitly lists added files. Generated results/figures/models are not original source.

Use `../framework/setupFramework.m` and `runEnhancementStudy.m` as the reviewed entry point. The original `runAllPhases` remains available for research use, but its historical plotting/integration/export assumptions are not a substitute for the new framework's documented scientific scope. A legacy deck/JSON export does not establish solver readiness, numerical verification or experimental validation.

The default prescribed aperture remains an explicitly unvalidated historical regression boundary condition. For load-consistent development select `cfg.crackApertureMode="derived_plane_strain"`. DCPD grade/phase and deterministic shell strength are separate evidence inputs. An unknown deterministic strength is not inferred from Weibull sigma0.
