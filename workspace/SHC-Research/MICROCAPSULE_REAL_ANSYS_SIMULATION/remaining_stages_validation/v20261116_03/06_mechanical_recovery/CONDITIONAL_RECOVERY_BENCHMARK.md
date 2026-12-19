# Normalized structural trio benchmark; target recovery BLOCKED
Eighteen genuine MATLAB three-element axial-bar solves use identical unit-displacement end conditions. L,A,E_matrix are normalized; the central length fraction is0.01,0.05 or0.1 and E_segment/E_matrix is a free dimensionless sensitivity coordinate0,0.01,0.1,0.5,1 or2. These are mathematical geometry/property ratios, not measured material values.

The zero-stiffness central segment represents a prescribed disconnected damaged benchmark, ratio1 a virgin benchmark, and positive ratios conditional replacement segments. It is not crack propagation,3D fracture or physical healed-material calibration. The exact normalized stiffness is1/(1-f+f/r) for r>0 and zero for r=0. MATLAB element reactions agree with independent series compliance within9.99e-16; equilibrium checks passed.

The exported lost-stiffness metric uses100(S_healed-S_damaged)/(S_virgin-S_damaged). It is NOT etaG. The existing original etaG=Gc_healed/Gc_virgin remains unchanged and is not calculated from axial stiffness. No real recovered strength, fracture energy or adhesion is assigned. Ratios above1 may produce normalized stiffness above100% in this hypothetical model; no values are clipped to create a healing-efficiency claim.

Required next measurements are healed-region E/strength/fracture resistance, healed-interface traction/separation energy, and matched virgin/damaged/healed specimens under identical mode/loading/healing conditions, with uncertainty and an explicitly approved recovery criterion.
