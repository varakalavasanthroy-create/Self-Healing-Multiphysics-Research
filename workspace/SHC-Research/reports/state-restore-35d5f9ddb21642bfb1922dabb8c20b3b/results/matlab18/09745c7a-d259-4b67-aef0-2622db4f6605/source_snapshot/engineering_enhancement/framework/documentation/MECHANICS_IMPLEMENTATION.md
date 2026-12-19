# Mechanics and damage implementation

This package generalizes the original three-region matrix–PMMA-shell–core solution. The original source tree is untouched. `corrected_model` supplies the preserved global `ProjectConfig`, `solveThreeRegionHydrostatic`, `solveThreeRegionDeviatoric`, and `threeRegionModeKernels` implementations. The new `shm` namespace prevents collisions with the original functions. These modules implement mathematical reference fields and candidate initiation measures; they do not propagate a crack, open a rupture neck, resolve crack-face contact, or establish experimental validation.

All inputs use SI units. Positions and radii are m, stress and elastic moduli Pa, stress intensities Pa√m, energies per new crack area J/m², displacement m, volume weights m³, and angles rad. All stress tensors use tensile-positive Cartesian components. `stress(:,:,j)` is the tensor at paired query point j; `displacement(:,j)` is a vector. This column/page convention is common to the fracture and capsule modules.

## Interfaces

| Function | Inputs | Main outputs |
| --- | --- | --- |
| `shm.mechanics.mixedModeField` | `K=[KI KII KIII], r, theta, E, nu, plane` | `stress`, `displacement`, constitutive `strain`, ordered `principals`, `principalDirections`, `tensileMax`, `tauMax`, `energyDensity`, elastic factors |
| `shm.mechanics.faceJumps` | `K, ell, E, nu, plane` | Upper-minus-lower `jump` with rows x sliding, y opening, z tearing; signed component fields; contact/access flags |
| `shm.mechanics.mixedModeFractureCriterion` | `K,E,nu,plane`, optional explicit `Gc`, `MTSCritical` | Three modal energies, total `G`, signed mixities, energy fractions, `Kenergy`, conditional original-plane energy decision, separate `MTS2D` candidate |
| `shm.mechanics.thickSpherePressure` | `a,b,r,piPressure,poPressure,E,nu` | Exact radial and hoop stresses and radial displacement; differential-pressure membrane estimate |
| `shm.mechanics.threeRegionCapsule` | Symmetric `Sigma`, relative `points` N×3, original-compatible `cfg`; name/value core/region/interface options | Full tensor/displacement/strain fields, principal stresses/directions, tensile and shear measures, radial tractions, core pressure and volumetric strain, sampled candidate location/orientation, optional full inner/outer interface fields |
| `shm.mechanics.shellQuadrature` | `a,b,nr,nmu,nphi` | `points` N×3, physical `weights` N×1, exact `volume`, quadrature order |
| `shm.mechanics.tensorMeasures` | Stress 3×3×N, optional E and ν | Ordered eigenvalues/directions and objective stress measures; optional 3-D isotropic strain |
| `shm.damage.volumetricWeibull` | Tensor pages or a vector of maximum principal stresses, volume weights, explicit `sigma0,m,V0` | `hazard`, `probability`, integrated volume, supplied parameters |
| `shm.damage.capsuleRupture` | Capsule field, optional explicit failure-parameter struct | Separate Rankine, principal-strain, maximum-shear, and Weibull candidate results; omitted criteria stay `NaN` |
| `shm.damage.moriTanaka` | Matrix E,ν; homogeneous equivalent inclusion K,G and volume fractions | Isotropic effective K,G,E,ν and dilute concentration factors; no local stress prediction |
| `shm.damage.anisotropicDamage` | Symmetric strain, E,ν, material directions and nonnegative added-compliance amplitudes | Stress, stored energy, Kelvin stiffness/compliance, minimum stiffness eigenvalue, nonnegative damage driving forces |

`plane` accepts `"strain"`/`"plane strain"` or `"stress"`/`"plane stress"`. Scalar r or θ broadcasts against its partner; non-scalar arguments are paired vectors, not a tensor product. r=0 is rejected. The signed crack face limits θ=±π are accepted. `ell` measures distance **behind** the tip, whereas r at θ=0 measures distance **ahead** of the tip.

The core defaults to `Core="liquid"`. An elastic benchmark requires explicit `Core="elastic",CoreE=...,CoreNu=...`; the wrapper does not inherit the original solver's generic elastic-core defaults. Its hydrostatic core modulus is then consistently Ecore/[3(1−2νcore)]. `Region="shell"` is the default; matrix and elastic-core regions can also be queried for continuity and homogeneous-limit checks. The liquid has a unique pressure and core volume change but no unique interior deviatoric displacement, so a liquid interior field query is rejected. `Interfaces=false` suppresses the extra boundary evaluations for large volume quadratures.

## Signed I–II–III fields and constitutive check

The right-handed crack frame has x ahead, y the crack-plane normal, and z along the front. The initial crack occupies x<0,y=0. Positive KII and KIII give positive σxy and σyz at θ=0. Define q=1/√(2πr), c=cos(θ/2), s=sin(θ/2), c3=cos(3θ/2), s3=sin(3θ/2), μ=E/[2(1+ν)], and A=√[r/(2π)]/(2μ). The implementation adds the independent fields:

```
σxx/q = KI c(1−s s3) − KII s(2+c c3)
σyy/q = KI c(1+s s3) + KII s c c3
σxy/q = KI c s c3 + KII c(1−s s3)
σxz/q = −KIII s;      σyz/q = KIII c
σzz   = ν(σxx+σyy) [plane strain]; 0 [plane stress]

ux/A = KI c(κ−1+2s²) + KII s(κ+1+2c²)
uy/A = KI s(κ+1−2c²) − KII c(κ−1−2s²)
uz/A = 4 KIII s
```

κ=3−4ν and E′=E/(1−ν²) in plane strain; κ=(3−ν)/(1+ν) and E′=E in generalized plane stress. The negative sign on the KII contribution to uy and the factor four in uz/A are required by the selected shear signs. At θ=0 the tensor is q[[KI,KII,0],[KII,KI,KIII],[0,KIII,2νKI]] in plane strain. The derivative of uz gives μ∂xuz=σxz and μ∂yuz=σyz.

`strain` applies the 3-D compliance `ε=[(1+ν)σ−ν tr(σ)I]/E` to the supplied tensor. For plane strain, the displacement gradients reproduce the full tensor, including anti-plane shears. In generalized plane stress, εzz describes local thickness contraction; the supplied 2-D displacement field does not include its z dependence. Combining those I/II auxiliary fields with anti-plane III is a mathematical benchmark, not a resolved thin plate or a free-surface crack-front solution.

The upper-minus-lower face jump is

```
Δux = (8 KII/E′) √(ell/(2π))
Δuy = (8 KI/E′) √(ell/(2π))
Δuz = (4 KIII/μ) √(ell/(2π)).
```

Only Δuy is normal aperture. Pure II and III therefore produce exactly zero smooth-face opening. Negative KI requires a contact solution; this open-face asymptote must not supply a negative hydraulic gap. Even positive opening does not establish capsule connectivity or a finite-specimen open crack.

For an infinitesimal straight coplanar advance, crack-closure work with these same traction/jump normalizations gives `G=(KI²+KII²)/E′+KIII²/(2μ)`. The test suite independently integrates closure work after x=Δa sin²t removes the integrable endpoint singularity. `psiII=atan2(KII,KI)`, `psiIII=atan2(sqrt(E′/(2μ))*KIII,hypot(KI,KII))`; undefined zero-vector angles/fractions stay `NaN`. Energy fractions cannot retain shear signs, so signed K values are also stored.

`Kenergy=sqrt(E′G)` is an energy measure, not a universal critical intensity. A user-supplied `Gc` may be a function of the returned state (and external orientation/history carried by its closure). A positive scalar is an explicit mode-independent assumption by that caller. Without Gc the initiation decision stays `NaN`; with negative KI it also remains undefined because contact invalidates this energy test. This criterion evaluates the original-plane virtual advance only. Evaluating a 3-D kink/twist requires new-front intensities/energy, a resistance surface, and an actual front evolution solution.

The separate planar MTS measure maximizes `KI cos³(θ/2)−3 KII sin(θ/2)cos²(θ/2)` over all stationary candidates and endpoints. Its stationary condition reduces to `2 KII t²−KI t−KII=0`, t=tan(θ/2). Positive pure KII gives θ=−acos(1/3). It is marked applicable only for KIII=0 with the open-face KI restriction. It does not absorb III into a 2-D kink rule.

## Arbitrary uniform tensor loading of the preserved capsule

Let qh=trΣ/3 and S=Σ−qhI. Spectral decomposition gives S=Σj sj nj⊗nj, Σj sj=0. For D=diag(−1/2,−1/2,1) and proper rotations Qj ez=nj,

```
S = sum_j (2 sj/3) Qj D Qjᵀ.
```

The implementation solves one hydrostatic problem at qh and one original deviatoric problem at scale ||S||F. It then multiplies the three rotated fields by `(2sj/3)/||S||F`. At each actual relative position ξ, each reference field is queried at Qjᵀξ; its full Cartesian stress and vector displacement are rotated back before addition. This is an exact linearity/covariance construction for the **uniform remote-loading, concentric isotropic** boundary-value problem.

The reference spherical stress retains rr,rθ,θθ,φφ. The conversion is `B σspherical Bᵀ`, B=[er,eθ,eφ]. Displacement is ur er+uθ eθ. A regular transverse basis is selected at a pole; the analytic φφ kernel already removes `cot θ` using dP2 cotθ=−3cos²θ. Therefore the pole value does not depend on the arbitrary transverse basis. Summing separate principal maxima would be wrong; eigenanalysis occurs only after the tensors have been added at common physical points. Choosing different eigenvectors within a repeated eigenspace gives the same full response by linearity, although principal direction labels at repeated stress eigenvalues are not unique.

The preserved mode basis has powers [1,3,−2,−4] and angular ratios [1/2,(7−4ν)/(12ν),(2ν−1)/(4ν−5),−1/3]. Its parameterization is singular at ν=0. The wrapper rejects near-zero shell/matrix or elastic-core ν explicitly; this is an implementation limitation of the retained basis, not a physical singularity. A nonsingular reparameterization would be required to support that special material. The target ν values are away from this limit. Stable material parameters additionally require E>0 and −1<ν<1/2.

The liquid core has uniform incremental pressure and zero shear traction. Its hydrostatic law is `ΔVc/Vc=−pc/Kc`. The n=2 contribution changes shape but has zero spherical volume average and zero incremental liquid pressure. Returned inner and outer tractions use +er on both sides to compare interface continuity; the actual outward normal of the shell on its inner surface is −er, and `inner.shellOutwardTraction` carries that sign. At the outer interface, full vector displacement and traction are compared with the matrix side. Hydrostatic volume and liquid-pressure residuals are exposed. Tensile incremental liquid pressure may imply cavitation; the elasticity solution does not solve it.

No applied-load/geometry/material stress cache is used. The original symbolic kernels cache only the material-independent expressions/handles. Changing a grid or load cannot reuse an old stress field. The `peakTensile` and failure point are maxima among the supplied points. Volume Gauss points omit the surfaces, so a volume hazard grid is insufficient to certify the global peak. Independently sample both surfaces and refine angular/radial sampling for peak observables.

A crack-to-capsule coupling must evaluate the **undisturbed matrix** stress at the capsule center. Applying that value uniformly neglects its gradient. Report `b ||grad sigma||F/||sigma||F` (gradient norm defined over all tensor/spatial components), b/d, process-zone exclusion and the specimen's K-dominant range. These are applicability diagnostics; b/d is not a proven stress-error percentage. Evaluating a different remote stress independently at each shell quadrature point is not an exact nonuniform-loading solution. Crack interaction, intersection, debonding, deflection, pinning and branching require an explicit coupled geometry/front solver.

## Pressure shell and quadrature

Spherical equilibrium gives `σrr=A−B/r³`, `σθθ=σφφ=A+B/(2r³)`. Imposing σrr(a)=−pi and σrr(b)=−po yields

```
A = (pi a³−po b³)/(b³−a³)
B = (pi−po) a³ b³/(b³−a³).
u = [(1−2ν) A r + (1+ν) B/(2r²)]/E.
```

There is no extra standalone −po term in the hoop stress. If pi=po=p all stresses equal −p. For differential pressure with a thin shell, the leading membrane stress is `(pi−po)R/(2h)`; the O(p) hydrostatic part remains in the exact total stress. The implementation evaluates `b³−a³` as `(b−a)(b²+ab+a²)` for thin-shell numerical stability.

`shellQuadrature` uses Gauss–Legendre in v=r³ and μ=cosθ, and a midpoint periodic azimuth rule. Since dV=dv dμ dφ/3, the volume weight sum equals `4π(b³−a³)/3` to roundoff. This is exact geometry and constant integration, **not** exact quadrature of every stress hazard. Stress/eigenvalue nonlinearities require order refinement. Rotating the same physical quadrature set with a pure shear field gives identical isotropic hazards to roundoff; separate fixed-axis sets may exhibit finite quadrature errors.

## Shell initiation and statistical meaning

The tensile flaw hazard is `H=sum_j wj [max(σ1j,0)/σ0]^m / V0`, with `Pf=−expm1(−H)`. Physical volume weights include the shell geometry once. No further size correction or encounter probability is multiplied into H. Log-sum-exp avoids avoidable underflow/overflow during hazard accumulation; an infinite hazard correctly gives Pf=1. σ0 is the characteristic tensile strength for reference volume V0, not an independently measured deterministic threshold. All three quantities σ0,m,V0 must be supplied explicitly. The code does not invent calibration or a second shear-flaw population.

`capsuleRupture` reports each threshold hypothesis separately. Rankine uses positive maximum principal stress, strain uses the maximum principal strain, and maximum shear uses `(σ1−σ3)/2`. A supplied `calibrationEvidence` string records caller provenance; it does not verify that evidence. Missing thresholds/Weibull inputs return undefined decisions. A candidate tensile eigenvector is an opening normal, not a proven shell crack trajectory. A mesh-independent brittle-flaw or mixed-mode cohesive shell prediction requires flaw geometry, toughness/energy, interface properties, regularization and independent material tests; these are not inferred from the tensile criterion.

## Effective stiffness and anisotropic damage candidate

The spherical isotropic Mori–Tanaka estimate uses dilute bulk and shear concentration factors

```
AKi=(Km+4Gm/3)/(Ki+4Gm/3)
AGi=(Gm+beta)/(Gi+beta), beta=Gm(9Km+8Gm)/[6(Km+2Gm)]
Keff=Km+sum ci(Ki−Km)AKi/[cm+sum ci AKi]
Geff=Gm+sum ci(Gi−Gm)AGi/[cm+sum ci AGi].
```

Each supplied inclusion is homogeneous and isotropic. A coated liquid capsule's equivalent inclusion K/G must first be established independently; shell stiffness cannot simply be assigned to the whole particle. The model assumes the inclusion/dispersion conditions of mean-field homogenization and does not resolve particle spacing, percolation or a propagating crack. Its effective modulus is never substituted for local shell stress in `threeRegionCapsule`.

`anisotropicDamage` is a separately labelled constitutive **hypothesis**, not a calibrated PMMA/epoxy law or a numerical reproduction of Desrumaux. In orthonormal Kelvin coordinates [xx,yy,zz,√2yz,√2xz,√2xy], define material projectors Pi=ni⊗ni and their vectors vi. Added-compliance amplitudes αi≥0 give

```
S = S0 + sum_i (αi/E) vi viᵀ;   C=S^-1
σ=C ε;   ψ=1/2 εᵀ C ε
Yi=−∂ψ/∂αi=(ni·σ·ni)^2/(2E) >= 0.
```

Because S0 is positive definite and the additions are positive semidefinite, S and C retain positive elastic energy. Simultaneously rotating strain, stress and material axes preserves ψ and rotates the stress tensor. At fixed material directions, irreversible αdot_i≥0 gives dissipation Σ Yi αdot_i≥0. Rotating axes during evolution or converting crack density into α requires a new evolution law and dissipation proof. No time evolution, calibration, crack localization or fracture path is asserted.

## Verification coverage and present evidence level

`tests/testMechanics.m` defines preselected mathematical verification tolerances for the following independent checks:

1. Signed ahead-of-tip intensities, stress-radius scaling and original Mode I stress/displacement parity.
2. Finite-difference displacement-to-stress recovery and full equilibrium for I, II, III and mixed fields; traction-free faces, analytical jumps and independently integrated crack-closure energy.
3. MTS pure-II angle, three-dimensional Gc conditionality and negative-KI inadmissibility.
4. Thick-pressure shell boundary stresses, equal-pressure hydrostatic limit, and convergence toward the thin membrane limit.
5. Exact shell-volume weights and constant-stress Weibull normalization, compression cutoff, and changed-geometry grid behavior.
6. Original axisymmetric Mode I capsule parity, arbitrary rotation covariance, equal-II/III rotated pure shear hazards, full liquid/elastic interface conditions, liquid volume consistency, and homogeneous elastic limit under all six independent tensor loads.
7. Capsule displacement differentiation and equilibrium, 3-D hazard quadrature refinement, and absence of fabricated failure parameters.
8. Mori–Tanaka zero-volume/homogeneous limits, anisotropic candidate objectivity, stiffness positivity and decreasing stored energy for irreversible compliance increments.

This document specifies the tests and equations. Execution status and observed numerical errors belong in the parent verification report; no test pass is claimed here without its recorded MATLAB result. Agreement with these mathematical references is verification, not an independent FE result or experimental validation. Mechanical and experimental comparisons remain separate gates. Interface bonding, liquid cavitation, nonuniform crack coupling, physical failure parameters and front evolution remain independent research requirements.

## Formulation provenance

The equations, sign convention and original source inspection are established in [`MODE_EXTENSION_PLAN.md`](../../phase1_audit/MODE_EXTENSION_PLAN.md). Primary references used there include [Williams' original crack eigenfields](https://authors.library.caltech.edu/records/ty906-me279), [Rice's path-independent-integral report](https://esag.harvard.edu/rice/015B_Rice_PathIndepInt_BrownUnivRept67.pdf), [Rice's anti-plane energy normalization](https://esag.harvard.edu/rice/014.1_Rice_DiscKnaussStressInfiniteStrip_JAM67.pdf), and [Erdogan–Sih's planar MTS criterion](https://doi.org/10.1115/1.3656897). Original three-region source contracts were inspected directly in `phase3/williamsCrackField.m` and the original `phase4` hydrostatic/deviatoric/kernel/stress-field files before implementation. The objective compliance-damage candidate is derived above as a new uncalibrated closure. The uploaded Desrumaux paper supports investigating anisotropic mean-field damage; its different material calibration is not transferred to the target system.
