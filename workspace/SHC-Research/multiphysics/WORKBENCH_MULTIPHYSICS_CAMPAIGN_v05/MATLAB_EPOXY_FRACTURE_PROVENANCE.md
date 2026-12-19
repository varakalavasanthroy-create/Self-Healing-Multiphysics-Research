# G01 epoxy crack-growth resistance

**Physical Stage 7 initiation and propagation remain blocked by target material identification and fracture calibration.** The G01 L0_A03 native input declares epoxy E = 3.4 GPa and ν = 0.35 as conditional elastic values. The parameter evidence register explicitly labels `matrixKIc = 550000 Pa√m` and `virginGIc = 78.0716911765 J/m²` as `ASSUMED` and `UNKNOWN_OR_UNCALIBRATED`. The Phase 11 register records no transferable target range. The Python check reproduces the historical fixture from (G_{Ic}=K_{Ic}^2(1-\nu^2)/E) under homogeneous isotropic LEFM and plane-strain assumptions. G01's computed window-weighted elastic energy release and the fixture resistance have different evidentiary scopes.

The archived experimental text in D21 and the author manuscript for D22 establish a literature comparator. Brown, White and Sottos give neat-matrix Mode I toughness of 0.55 ± 0.04 MPa√m and tensile modulus of 3.4 ± 0.1 GPa in Table 1 of D22. Their TDCB specimens use EPON 828 with 12 pph DETA, cured 24 h at room temperature and 24 h at 30 °C, and tested using a 5 µm/s crosshead rate. This is a defensible candidate for a separately labelled EPON 828/DETA sensitivity baseline. Adopting it as a G01 target value would require evidence of matched epoxy formulation, cure history, test temperature, loading rate and applicable crack-tip constraint. [Brown, White and Sottos, Journal of Materials Science (2004), author manuscript](https://www.ideals.illinois.edu/items/306/bitstreams/2135/data.pdf) · [Published article](https://doi.org/10.1023/B%3AJMSC.0000016173.73733.dc) · [Brown, Sottos and White, Experimental Mechanics (2002)](https://experts.illinois.edu/en/publications/fracture-testing-of-a-self-healing-polymer-composite/)

The D22 capsules near 180 µm diameter used urea-formaldehyde walls of 190 ± 30 nm, while G01 models PMMA walls of 1.8 µm. Their capsule-modified bulk toughness results depend on concentration and diameter. They cannot calibrate the PMMA wall failure or epoxy–PMMA debonding in G01. The local engineering register leaves the shell–matrix cohesive law and core initial absolute pressure open. G01 matrix initiation, shell rupture and hydraulic admission require distinct evidence.

For physical initiation, establish the actual resin/hardener ratio, cure, temperature and loading rate, then obtain matched precracked Mode I resistance with geometry and small-scale yielding validity checks. A cohesive propagation calculation additionally needs a specified path or a method that independently supports path evolution, peak traction and a calibrated traction–separation law, with independent verification of the resulting process-zone resolution and structural response. Capsule breach requires shell and interface data and a connected path in the structural result. [ASTM D5045-14(2022) scope](https://store.astm.org/d5045-14r22.html)

## Local source identity

| File relative to the project root | SHA-256 |
| --- | --- |
| `research/engineering/v20261106_01/PARAMETER_EVIDENCE_REGISTER.csv` | `e45166a740190255413fd89919d00c624fd370b35ac4ee3c7e9be567afe9f48c` |
| `research/engineering/v20261106_01/ANSYS_STRUCTURAL_MATERIAL_REGISTER.csv` | `cc1975818daccd497990463568be7525f84c40ccaef0c18d103b8b037525da3b` |
| `research/phase11/v20261106_desktop_02/PARAMETER_REGISTER.csv` | `d35c26af561cb2e095c2b83fcac32cd25ce0acb5390158b64091a6885021fd7a` |
| `imports/analytical-9e20085dd0f6/research/PAPER_BY_PAPER_EXTRACTION/F21_BF02412141.pdf.md` | `5e78eeeb78b5e35f9051f403307803435227607297f6e6b1023a02c0f79db415` |
| `imports/analytical-9e20085dd0f6/research/PAPER_BY_PAPER_EXTRACTION/F22_B_JMSC.0000016173.73733.dc.pdf.md` | `00a419664404004fd19573e75cc70a980fe2ace89de535e0e91fa6fb7ceebdf4` |
| `multiphysics/v20261115_02/runs/G01_C01_M1/L0_A03/input.json` | `697485c5ebda61a164a1232bfdd63573af372bedd4515650d7dbc7fe5df25d44` |
