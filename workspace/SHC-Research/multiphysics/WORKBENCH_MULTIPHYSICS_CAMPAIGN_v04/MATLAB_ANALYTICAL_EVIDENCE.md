# MATLAB V04 analytical evidence

The installed MATLAB MCP executed matlab_v04_reference under the existing shared solver lock using MATLAB R2026a Update 5. MATLAB_MCP_03.json contains the successful receipt. MATLAB_MCP_01.json preserves a scalar pressure-file parsing failure. MATLAB_MCP_02.json preserves a structure-array initialization failure. The incomplete data remained in separate failure directories. MATLAB_INPUTS.json records 19 checksummed artifacts. Python checked exact field equality between the L0/L1 MATLAB MAT meshes and the pinned NPZ meshes and verified the active solver deck material definitions.

## Actual G01 fixed-crack states

MATLAB recomputed each cavity volume from its oriented quadratic triangle surface using the divergence theorem and degree-four quadrature. Regression checks verified agreement with the undeformed discrete volume, rigid translation invariance, cubic uniform dilation, and equality with the recorded peak opening and pressure-file references. The first variation is evaluated separately as the existing consistent cavity-volume vector dotted with native nodal displacement.

| Quantity | L0 | L1 |
| --- | --- | --- |
| Native peak opening | 8.32006 nm | 8.33334 nm |
| Deformed cavity volume minus original | 5.70059 × 10⁻¹⁷ m³ | 5.70569 × 10⁻¹⁷ m³ |
| Equivalent radial change from cavity volume | 0.5843 nm | 0.5846 nm |
| Native pressure increment | −29.82073 kPa | −29.83173 kPa |
| First-variation pressure estimate | −29.84458 kPa | −29.85039 kPa |
| Difference magnitude from native | 0.0800% | 0.0626% |

The geometry-integrated pressure estimates using the constant-bulk logarithmic volume law are −29.84146 and −29.84727 kPa. The constitutive check uses the solved displacement. Absolute pressure and cavitation still require independent evidence. The angular mean displacements use the same saved native inner-surface node fields. The separate analytical shell stress table uses the G01 radii and material constants in an uncracked sphere under 1 MPa tensile mean stress. The regression compares the Lamé radial solution with the existing three-region solution for that boundary condition.

## Fracture and transport references

MATLAB reused the eight saved 3D homogeneous benchmark energies. The fine-mesh smaller-advance central secant reproduced **3.238530 J/m²** against **3.243232 J/m²** for the plane-strain analytical reference. The straight-front homogeneous opening reaches 2.06471 µm in its own 2 MPa remote-loading benchmark.

The independently prescribed A03 10 µm neck and 20 µm vent have ideal parallel-wall pressure scales of **3,200 Pa** and **1,600 Pa** at 60 degrees. At the same interfacial tension, the independent 2D round-droplet check with an 88.2 µm radius has a single-curvature pressure jump of **362.8118 Pa**. It is a static benchmark for a separate interface shape. At 15 ns, the conditional prewetted slit calculation gives a **19.96 nm** front and **2.3473 × 10⁻¹⁷ m³** filling. Its capillary pressure and fully liquid-wetted neck are idealized. The initially gas-filled A03 geometry and unbreached G01 cavity require their own interpretations.
