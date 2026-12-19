# Targeted axial-edge diagnostic

{
  "before_native_solve": true,
  "diagnosis": "END band20%area carries49.87%middle-fine squared error; measured shared-node force cancellation is separately reconciled",
  "only_numerical_change": "Axial z planes from uniform12cells to cosine-graded12cells. Radial24 and angular72 cells unchanged; same20736solid elements.",
  "physical_geometry": "Cylinder radius1mm,depth2mm; same crack/ligament/node pairing; endpoints fixed +/-1mm",
  "loads": "Same physical affine uy=-0.001y; uX=uZ0 on original boundary surfaces; node groups unchanged",
  "materials": "E3400MN/m2,nu.35; force unitMN, lengthm",
  "contact": "FKN1,FTOLN absolute0.5nm,AugmentedLagrangian,Gauss detection,NLGEOM OFF unchanged",
  "expected_edge_dz_m": 3.4074173710931686e-05,
  "original_dz_m": 0.00016666666666666666,
  "expected_max_center_dz_m": 0.00025881904510252076,
  "quality_tradeoff": "End layer axial resolution improves4.89x; center layers lengthen1.55x and aspect warnings may worsen. No claim of global quality improvement; positive Jacobians/native solve required.",
  "resources": "2CPU,1024MBstartup,8GBfreeRAM,shared lock,noexistingheavyprocess,180s own-child deadline without termination",
  "comparisons": "Original full patch 81/161 grids and both means/bilinear methods. L1/L2/Linf<=0.05 unchanged; no claim one revised mesh proves convergence.",
  "stop_rule": "Invalid Jacobian or nativeerror/deadline ->stop. A nonconverged full-patch field remains REJECTED; no unplanned follow-on sweep.",
  "frozen_criteria_sha256": "c04c87376970b54177997c4741074af354b6e9bbffffe1f7be2c41873de4d95e"
}

All radial/contact-patch boundaries remain in the comparison. The crack-front shared nodes are retained. This trial tests end-layer resolution, not a contact singularity or different geometry.
