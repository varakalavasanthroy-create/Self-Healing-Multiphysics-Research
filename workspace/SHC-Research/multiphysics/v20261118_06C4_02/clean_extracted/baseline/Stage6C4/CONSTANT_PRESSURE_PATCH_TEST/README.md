Execution v20261118_06C4; 2026-11-18T06:20:43.944124+00:00. Software/environment: ENVIRONMENT.json. Inputs/criteria: FROZEN_PLAN.json; source hashes: SOURCE_MANIFEST.json. All new native mesh/field records are scoped benchmarks. Experimental validation: NONE.

New benchmark: two separately meshed cubes1mm per side, interface y0, total height2mm. E3.4GPa,nu.35 are explicit reused numerical fixture properties, not calibrated PMMA. All interface normal DOFs are free and interface nodes are duplicated. Lower bottom UY0; two compatible in-plane anchors per body remove three in-plane rigid modes per body. Upper top consistent nodal normal forces integrate1N. Frictionless sides contract/expand freely.

Analytical reference: sigma_yy=-1MPa,sigma_xx=sigma_zz=0; u_y=-(p/E)(y+1mm),u_x=nu*p*x/E,u_z=nu*p*z/E. Bottom UY0 and all lateral anchors satisfy this exact state. Thus undeformed reference p=F/A=1MPa is justified. Top compression588.235294nm. No fitted field enters the solve.

Native decks,models,logs,RST/DB/FULL hashes and unsmoothed fields: ../NATIVE_CONTACT_ATTEMPTS. OPERATOR_ONLY_N2,N3,N4 folders contain independent algebraic models and were never native solves. FROZEN_PLAN.json precedes results. PATCH_QUALIFICATION.json and FULL_PATCH_PRESSURE_CONVERGENCE.csv carry limited-scope decisions; no inherited original or capsule pass.
