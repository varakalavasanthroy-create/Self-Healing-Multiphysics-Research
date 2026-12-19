# User-confirmed open formulation

The user confirmed that the target remains **epoxy matrix / PMMA shell / proposed DCPD core**, while DCPD grade and endo/exo ratio, catalyst identity/generation, loading and location have **not been experimentally finalized**. These are OPEN PARAMETERS. No Grubbs generation, concentration or stereoisomer blend is selected by this package.

The machine-readable record is `../formulation/open_formulation.json`. The ROMP parameter structure carries the same formulation metadata through its results. Unknown composition/loading is represented as NaN in MATLAB and null in JSON, never an invented experimental value. Endo/exo mole fractions, when known, are normalized within the DCPD stereoisomer fraction; impurities/solvent/core composition require their own formulation record.

The example's `active0`, precursor and kinetic coefficients remain **synthetic numerical states/coefficients**. They are not the target catalyst loading. Updating formulation metadata alone does not silently change rate coefficients: a new blend/catalyst requires matching fitted Arrhenius/reaction/viscosity/gel parameters and explicit SI initial active/precursor concentrations. There is no assumed linear endo/exo mixing law or automatic catalyst-generation conversion.

Required calibration evidence includes the exact grade/isomer/purity/inhibitor record; catalyst identity, concentration basis, active fraction and location; catalyst dissolution/induction/deactivation observations; multirate DSC with independent isothermal conversion curves; spectroscopy separating ROMP and network formation; rheometry versus temperature and conversion through a declared gel criterion; reaction heat/thermal data; wetting and rupture-neck release histories; and mode-specific healed adhesion/fracture measurements. See `EXPERIMENTAL_VALIDATION_PLAN.md` for specimen/control design and data contracts.

Current mathematical verification, MATLAB testing, fracture development and solver-input preparation are authorized. Target-material calibration and experimentally validated healing predictions remain explicitly unavailable until formulation and measurements are confirmed.
