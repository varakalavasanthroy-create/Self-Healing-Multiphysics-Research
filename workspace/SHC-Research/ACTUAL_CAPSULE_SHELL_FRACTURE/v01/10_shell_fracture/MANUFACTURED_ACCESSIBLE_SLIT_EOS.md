# Sealed cavity connected to a manufactured blind slit

The manufactured opening is confined to the prospective PMMA crack plane, where `x > −89.1 µm` and `|z| < 8 µm`. Its prescribed aperture is `w = 20 nm × (x + 89.1 µm)/(0.9 µm) × [1 − (z/8 µm)²]` within that footprint and zero outside. It is positive inside the slit and vanishes at the internal tip and both side edges. The aperture reaches the cavity arc and leaves closed material between the slit and the epoxy–PMMA seam. This test represents a finite liquid-accessible slit with no external outlet, under the stated manufactured filling assumption.

The calculation uses the actual three meshes in `../07_mesh`. It clips the planar PMMA facets at the manufactured aperture boundaries, assembles cavity-connected components only across shared edges with a positive aperture over a nonzero edge segment, and integrates the cubic aperture exactly on the clipped facet polygons. It independently integrates the same aperture over the exact circular inner arc. The fine mesh counts 1,826 connected PMMA facets, covers 16.337732 µm² (about 30% of the prospective PMMA sheet) and adds `1.12838835e−19 m³`. Its slit volume differs by 0.00435% from the exact circular-arc integral.

The pressure–volume law uses the historical V11 assumptions for a sealed uniform pressure, compressible liquid and isothermal gas. The original cavity wall is fixed in this calculation. For pressure `P`, the exact relative volume increment is

```text
ΔV(P)/V₀ = (1 − φ)[exp(−(P − P₀)/K) − 1] + φ(P₀/P − 1)
```

The historical reference is `P₀ = 101325 Pa`, `φ = 0.0001`, `K = 1.5 GPa`, and `V₀ = 2.86541156051938e−12 m³`. These inputs remain numerical assumptions. The fine manufactured slit lowers the conditional absolute pressure by 23.81225 Pa. Absolute fluid expansion work `∫P dV` equals `1.143205e−14 J`. The positive reference-pressure potential `−∫(P − P₀)dV` equals `1.343536e−18 J`. The two quantities differ by the reference pressure contribution according to `W_abs + U_ref = P₀ ΔV`. Pressure-space and volume-space work integrals agree within `6e−13` relative over all three meshes. A separate manufactured triangle integral verifies the aperture quadrature.

This calculation verifies a candidate volume and work accounting method. The actual G01 opening, pressure transmission, capillary entry, wetting, pressure redistribution and pressure–fracture coupling still require evidence. Selecting the correct pressure reference for structural force and work also requires the real exterior pressure boundary conditions. No actual cavity pressure, native crack state, rupture or CFD admission was obtained. Full evidence and source hashes are in `MANUFACTURED_ACCESSIBLE_SLIT_EOS.json`.
