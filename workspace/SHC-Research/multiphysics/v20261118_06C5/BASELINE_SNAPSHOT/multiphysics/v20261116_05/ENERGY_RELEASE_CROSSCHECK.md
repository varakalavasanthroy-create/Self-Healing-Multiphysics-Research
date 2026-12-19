# Independent potential-energy perturbation

Execution stage5_20261116_05;2026-11-16. Python3.12.14; NumPy2.5.4; native MAPDL2026R1 Build26.1 Academic Research. Inputs: criteria.json, per-export manifest.json, native decks and source SHA256. All reported fracture results are numerical, not experimental.

Eleven actual new3D native MAPDL solves: three meshes each at crack-tip shifts0,+2um,-2um, plus fine+1um,-1um. The outer cylindrical coordinates and prescribed displacements are identical between perturbations. The crack advances by a smooth interior mesh mapping that is zero before the outer boundary; no physical shell/capsule growth is asserted. UZ=0 throughout supplies a controlled plane-strain problem following the documented VM2563D strategy, without claiming the full VM2563D deck was run.

Control: fixed displacements, no applied-force/traction work. Pi=U. Therefore G=-(U_plus-U_minus)/(2 delta_a B), B=40um. Reaction work is not subtracted from prescribed-displacement Pi. The separate linear identity0.5 R.u=U is verified against native SENE. Native ETABLE SENE values agree exactly with the reader's stored ENG energy values. Mesh coordinates, input decks, native RST/DB, energies, displacements and warnings remain preserved. No stress/reference values substitute for the solved perturbations.

{
  "controls": "DISPLACEMENT; Pi=U because no applied-force work. Reactions do not enter prescribed-displacement Pi. Half reaction work=U is a separate linear equilibrium identity.",
  "checks": [
    {
      "level": 0,
      "energy_release_G_N_m": 47.77575357897557,
      "independent_J_mean_N_m": 47.8898715096897,
      "G_vs_J_error": 0.0023829241364959897
    },
    {
      "level": 1,
      "energy_release_G_N_m": 46.58584201450707,
      "independent_J_mean_N_m": 46.84421609475392,
      "G_vs_J_error": 0.005515602603408332
    },
    {
      "level": 2,
      "energy_release_G_N_m": 46.28205517399947,
      "independent_J_mean_N_m": 46.49341594028141,
      "G_vs_J_error": 0.004546036508769835,
      "half_step_G_N_m": 46.28198680420915,
      "half_step_change": 1.4772418827080358e-06,
      "fine_middle_G_change": 0.0065210121223741035
    }
  ]
}

Fine energy-release G=46.2820552 N/m; independently integrated J=46.4934159 N/m; difference=0.454604%. Half-step change=0.000147724%. The coverage is ModeI; no energy-perturbation validation is claimed for ModeII/III or a heterogeneous capsule.
