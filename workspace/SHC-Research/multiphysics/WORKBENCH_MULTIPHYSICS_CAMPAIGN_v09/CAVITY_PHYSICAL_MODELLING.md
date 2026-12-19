
# G01 liquid-core modelling and validity

## Physical closure and reference

The model retains the archived G01 crack and intact ligament, the 180 µm spherical capsule, the 1.8 µm shell, and the 1.5 GPa conditional bulk modulus. The exact L0 cavity volume is 2.8654115605e-12 m³ from the archived oriented surface. A native RST cross-check recovered 2.8654114671e-12 m³, with float32 storage precision. The two native solid response fields supply the independent linearized cavity-volume response

\[
V_c/V_0=1+Au+B(p-p_0),
\]

where \(A=4.00538\times10^3\ \mathrm{m^{-1}}\) and \(B=6.75935\times10^{-10}\ \mathrm{Pa^{-1}}\). The second term includes shell and matrix mechanical compliance. The pressure input to that response is the traction increment relative to the assumed stress-free starting configuration. The actual initial liquid pressure is unknown. [Native input traceability](CAVITY_INPUTS.json)

| Model | Status | Physical meaning |
|---|---|---|
| A. Fully filled liquid | Prior V08 retained | Sealed, small-volume-change pressure increment. For an illustrative 101.325 kPa start, the linear continuation reaches arithmetic zero at 33.96 nm. This is outside any established cavitation calibration. |
| B. Fixed gas pocket in liquid | Conditional EOS and native Workbench candidate | Common mean pressure and fixed liquid and gas masses. For gas fraction \(\phi\), the fluid volume ratio is \((1-\phi)\exp[-(p-p_0)/K]+\phi(p_0/p)^{1/n}\). Actual fill, pressure and thermal exponent remain sensitivity inputs. |
| C. Cavitating or capillary interface | Conditional curvature sensitivity calculated. Cavitation uncalibrated. | A seeded bubble can have a distinct gas pressure and a Young–Laplace jump. Phase-change prediction needs target vapor pressure, nuclei or dissolved gas, temperature and a time-dependent mass-transfer law. |
| D. Two-way FSI | Capability reviewed. Execution scientifically deferred. | ANSYS supports a Fluent-wall force and Mechanical-displacement transfer. A release case needs a qualified structural breach, mapped moving boundaries, coupling convergence and an appropriate multiphase law. System Coupling is present in the local v261 installation. Joint license capacity and this configuration remain unchecked. |

Model B is solved in absolute pressure in MATLAB. The Workbench candidate uses a native total-volume pressure table and a specified mechanical reference pressure. Direct HDSP and fluid volume and mass exports distinguish numerical pressure increment, conditional absolute pressure and conservation. A zero-opening reference state precedes the four ramped substeps. The 100 ppm gas void fraction and 22 °C isothermal condition are illustrative. A curvilinear microscale vapor–gas interface is not resolved by HSFLD242. [Native plan](MECHANICAL_V09_PLAN.json) · [ANSYS structural hydrostatic fluid documentation](https://ansyshelp.ansys.com/public/Views/Secured/corp/v261/en/ans_str/strhydromatload.html) · [ANSYS System Coupling](https://ansyshelp.ansys.com/public/Views/Secured/corp/v261/en/sysc_ug/sysc_overview.html)

## Phase-state interpretation

The MATLAB sweep compares 0–10,000 ppm initial gas by volume, three assumed initial absolute pressures and polytropic exponents 1 and 1.4. The 100 ppm isothermal case at 50 nm gives 45.082 kPa absolute. At that same load an independent ideal spherical-pocket calculation gives 41.230 kPa liquid pressure at an illustrative 32 mN/m. The initial pocket radius is 4.090 µm, the expanded radius is 5.316 µm, and the final Laplace jump is 12.040 kPa. The 3.852 kPa liquid-pressure shift shows that surface energy can affect quantitative inference even in this small volume-fraction range. Neither surface tension nor bubble geometry is calibrated for G01. [MATLAB sweep](MATLAB_CAVITY_MODEL_COMPARISON.csv) · [Spherical-pocket sensitivity](CAVITY_SPHERICAL_POCKET_SENSITIVITY.csv)

A gauge increment may be negative while the absolute pressure stays positive. Equilibrium vapor pressure is a material- and temperature-dependent coexistence reference. Actual cavitation onset also depends on nuclei, gas content, wetted walls, pressure history and observation time. Metastable liquid tension is possible, and the numerical model applies no zero-pressure clip. A Shell DCPD 94% commercial reference lists 186 Pa at 20 °C for that grade. G01 has no verified core identity, grade, dissolved-gas concentration or nucleation measurement to transfer the value. [Material record](MATERIAL_FRACTURE/MATERIAL_REFERENCE_V09.json) · [Shell DCPD 94% data sheet](https://www.shell.com/content/dam/shell/assets/en/business-functions/product/chemical/documents/v1/chs-dicyclopentadiene-94-pct-rev-7.pdf)
