# PMMA capsule compression comparators

**Applicability.** G01 has a 180 µm outer diameter, a 1.8 µm wall and $h/r=0.020$. It is embedded in epoxy under Mode I crack loading. The published capsule compression experiments support specimen-matched comparisons. The G01 thin-shell damage law, the curved epoxy–PMMA bond and the cavity boundary during crack growth still require calibration. [G01 mesh and cavity record](../../v01/06_geometry/CAVITY_AND_THROUGH_SHELL_TOPOLOGY.md)

## Pan et al. 2013

Single perfume-oil PMMA capsules were compressed against a glass slide with a 160 µm diameter probe moving at 2 µm/s. Figure 6-16 gives a representative 1 h capsule with diameter 62 µm and $h/r=0.076$, equivalent to a 2.36 µm wall. The fitted elastic modulus for that specimen is 950 MPa. For 1 h capsules, the population means were 0.12 ± 0.04 fractional compression at the elastic limit and 0.62 ± 0.09 at bursting, with a mean force of 0.9 ± 0.6 mN at the elastic limit. Use dimensionless displacement divided by diameter for fractional compression. The mN annotation in Fig. S8 conflicts with its caption and the thesis definition. [Paper](https://doi.org/10.1021/ie303451s) [ACS supporting figures S8 and S12](https://pstorage-acs-6854636.s3.amazonaws.com/4024153/ie303451s_si_001.pdf) [Pan thesis §6.2.4, Fig. 6-16 and §6.3.5.3](https://etheses.bham.ac.uk/id/eprint/4555/1/Pan13PhD.pdf#page=235)

| PMMA test population | FE tensile principal stress at elastic limit (MPa) | FE compressive principal stress magnitude at elastic limit (MPa) |
| --- | ---: | ---: |
| 1 h thin shell, 52 capsules | 51 ± 44 | 122 ± 76 |
| 4 h, diameter >40 µm, 47 capsules | 11 ± 5 | 87 ± 44 |
| 4 h, diameter <30 µm and $h/r>0.8$, 5 capsules | 9 ± 3 | 147 ± 93 |

The thesis reports the population spread as SD. The authors infer local stresses from fitted elasticity, thickness and the limit of the elastic force fit. They suggest a compression-driven failure mechanism for this test. The inner-wall tensile estimate is model-derived and provides no directly measured tensile rupture criterion or fracture energy. [Pan thesis §6.3.5.4, printed pp. 224–226](https://etheses.bham.ac.uk/id/eprint/4555/1/Pan13PhD.pdf#page=265)

## Hu et al. 2025

Solvent-evaporated PMMA capsules with a weight-average molecular weight of 15,000 g/mol held fluorescent dyes in lauryl acetate. Flat-tip compression on silicon was performed at room temperature at 0.5 µm/s and 100 Hz force sampling. Individual capsules ruptured at 50–600 µN. The separately described optical characterization specimen had radius 4.53 ± 0.07 µm and wall 635 ± 12 nm. SEM located rupture at the indenter contact. [Hu et al. §§2.2 and 4, Fig. 2](https://doi.org/10.1002/adma.202410945)

The axisymmetric COMSOL model used an incompressible liquid and silicon contact plates. Figure S5 shows local von Mises stress at measured breaking loads of 110, 331 and 548 µN for $h^2/r^2$ of 0.006, 0.020 and 0.038, respectively. The contact region approaches the top of the shared MPa color scale, whose highest labeled tick is 140. That tick supplies neither an exact local maximum nor a tensile strength measurement. Figure S6 reports the single-capsule nominal stress $F/(πr^2)$. The three selected group means read from the plot are approximately 1.9, 5.1 and 7.6 MPa. The paper's 3.24, 4.86 and 8.10 MPa array levels instead use the 0.605 mm² Vickers indentation area on the PDMS composite. [Hu et al. Fig. 3 and experimental methods](https://doi.org/10.1002/adma.202410945) [Supporting figures S5 and S6](https://pmc.ncbi.nlm.nih.gov/articles/PMC11758236/#suppl1)

G01 has $h^2/r^2=0.0004$ and different support, loading and core conditions. Treat these reported breaking forces and nominal stresses as specimen-level comparisons. The local stress estimates alone cannot specify G01 cohesive traction or resistance to crack extension.

## Source pins

| Download | Bytes | SHA-256 |
| --- | ---: | --- |
| Pan thesis repository PDF | 14,839,614 | `c3f199d4a482928eaf6878c772e8bae98cceb027508c692bb18062ab9d6bb85e` |
| Pan publisher supporting PDF | 1,132,500 | `c68e8b66ee7f65dcc686da95da6266ae034beade75a7ef78af18e5d98c117151` |
| Hu publisher supporting PDF from Europe PMC | 1,721,849 | `d777475283a0e3197264d09cd2d6a07e44e85b2b59eb9e07f57fd81af9e57396` |

