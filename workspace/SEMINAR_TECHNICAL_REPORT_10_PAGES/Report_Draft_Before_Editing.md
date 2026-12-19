<!-- page: 1 -->
# MATLAB-Based Multiphysics Analysis and Optimization of Self-Healing Microcapsule Composites

## Abstract

A crack approaching a microcapsule in a polymer composite changes the stress in its shell. If the shell ruptures, released monomer may reach a catalyst and cure within the crack. This report examines these stages with a MATLAB model that combines a leading Mode I crack-tip field and a spherical core–shell–matrix elasticity solution. The shell solution matches displacement and traction at the interfaces, and a volumetric Weibull law converts the tensile principal stress field into a conditional rupture probability. Correlated capsule populations, Monte Carlo convergence, and Morris and Sobol analyses quantify variability and identify influential model inputs. The sampled maximum principal shell stress is 16.8009 MPa for the local near-tip fixture and 5.5829 MPa for the separate remote fixture. The archived sensitivity results identify Weibull shape and strength scale as dominant inputs. Six of 27 candidates are nondominated in the desktop design screen. Synthetic data test Weibull parameter estimation and a reduced ring-opening metathesis polymerization model. The held-out curing residuals quantify agreement with the synthetic generating law. Limiting cases, interface residuals and archived benchmarks verify the elastic calculation under its stated assumptions. Shell-strength measurements, independent rupture and curing observations, and fracture-toughness recovery tests are needed to assess the material system.

**Keywords** Self-healing composites, microcapsules, fracture mechanics, Weibull distribution, MATLAB, uncertainty quantification, design optimization.

## 1 Introduction

Internal cracks in polymer composites are difficult to detect and access. Embedded capsules offer a means of delivering repair chemistry at the crack plane. In the system demonstrated by White et al. [1], a propagating crack ruptured capsules containing dicyclopentadiene (DCPD), and released monomer contacted a dispersed catalyst. The resulting polymerization allowed the cracked specimen to carry load again. Brown et al. [2] used fracture tests to assess recovery relative to the virgin specimen. A model of shell rupture addresses one step in that sequence. Recovery also depends on delivery, catalyst activity, curing conditions and load transfer across the crack.

The present study computes how the matrix transmits crack-induced loading to a spherical shell and how an assigned strength distribution affects rupture [3]. The model then estimates uncertainty in capsule dimensions, checks which inputs dominate the conditional response, and compares candidate designs. Its chemical calculation addresses conversion and network growth. This sequence separates quantities obtained with elastic or statistical models from recovery quantities that require a fracture test. It also establishes a traceable connection between each governing expression, the function that implements it, and the result used for evaluation.

The evidence comprises an archived analytical study and an accepted MATLAB desktop execution [4], [5]. The archive supplies the larger population and sensitivity studies. The desktop record documents the elastic fields, finite design grid and controlled synthetic checks. The report identifies the applicable run where a numerical result is quoted. This distinction matters because the desktop driver used different sampling budgets and design eligibility rules. Figure citations refer to the project atlas [6], which includes original plots and report figures assembled from saved MATLAB arrays.

<!-- page: 2 -->
## 2 Literature and computational methodology

### 2.1 Experimental and theoretical basis

Capsule systems can change fracture behaviour before any repair chemistry is activated. Brown et al. [7] reported capsule-induced toughening and examined its dependence on capsule concentration and size. Rule et al. [8] related capsule size to the amount of healing liquid delivered to a crack at fixed capsule mass fraction. Together these results establish a balance between delivery and the mechanical effects of adding capsules. The trends are specific to the respective formulations and test conditions. A model of conditional coverage can help screen designs within that balance.

The shell supplies a different design constraint. Keller and Sottos [9] used compression tests to characterize individual capsule mechanics. That experiment illustrates how stiffness and rupture can be measured for a specific capsule construction. The elastic moduli in Table 1 are configuration inputs for the present model. Their correspondence to the materials tested in the published study has not been established.

Williams’ crack-tip expansion [10] provides an incident stress field for small-scale linear elastic loading. Goodier’s inclusion solution [11] provides a cavity limit for the spherical solver. Neither theory prescribes the strength of a manufactured shell. Weibull’s statistical strength law [12] and the volumetric size-effect treatment discussed by Danzer [13] provide a way to model the effect of a spatially varying tensile stress and an assigned flaw population. The empirical parameters remain specific to the strength dataset and the reference volume.

### 2.2 Model sequence and run provenance

The objectives are to calculate crack-induced shell stresses, estimate rupture probability, characterize a simulated capsule population, identify influential inputs, screen feasible designs, model curing and check the numerical solution. Fig. 1 shows the dependencies. Geometry enters the interface problem through the core and shell radii. The calculated stress field becomes the input to the conditional failure law. Population and sensitivity analyses quantify how the resulting predictions change with assigned inputs. Curing and verification use their own phase-specific fixtures.

<!-- figure: 1 -->
Fig. 1. Computational sequence linking the physical models and the numerical checks. Workflow diagram based on the present MATLAB study [3], [5].

The desktop launcher, runDesktop18Phases, resolves the portable implementation and records the ProjectConfig inputs, MATLAB version and source snapshots [5]. It executes setup and 18 software phases. The phase numbering follows the implementation and differs from the report-stage numbering. The saved output includes MAT structures, JSON summaries, design and verification CSVs, and test receipts. The archived computation is kept as a separate source. For example, the desktop driver set the population budget to 20,000 and used a reduced uncertainty study, so the 100,000-sample archive and its Sobol indices keep their original attribution.

<!-- page: 3 -->
## 3 Capsule geometry and crack-tip mechanics

### 3.1 Spherical geometry and elastic inputs

A liquid-like core occupies the sphere of radius \(a\). The shell extends to \(b\), and the surrounding matrix transfers the applied load. For outer diameter \(D\), thickness \(h\) and number density \(n\), capsuleGeometry computes the radii, volumes and monodisperse capsule fraction in Eq. (1). For varying diameters the mean capsule fraction is \(n\pi\mathrm{E}[D^3]/6\). Cubing the mean diameter would omit the contribution of the size distribution. elasticToBulkShear uses the isotropic conversions \(K=E/[3(1-2\nu)]\) and \(G=E/[2(1+\nu)]\) for the elastic solids [3].

$$ b=\frac{D}{2},\quad a=b-h,\quad V_{\mathrm{core}}=\frac{4\pi a^3}{3},\quad V_{\mathrm{shell}}=\frac{4\pi(b^3-a^3)}{3},\quad \phi=\frac{n\pi D^3}{6}. $$

Table 1. Configured dimensions and elastic inputs [3].

| Geometric quantity | Value | Elastic quantity | Value |
| --- | --- | --- | --- |
| Outer diameter \(D\) | 40.28 μm | Matrix \(E,\nu\) | 3.40 GPa, 0.35 |
| Shell thickness \(h\) | 2.38 μm | Shell \(E,\nu\) | 3.12 GPa, 0.37 |
| Outer radius \(b\) | 20.14 μm | Core bulk modulus \(K_c\) | 1.50 GPa |
| Inner radius \(a\) | 17.76 μm | Core deviatoric law | Shear-free |

### 3.2 Incident Mode I field

Small strains and isotropic linear elasticity give Eq. (2), with displacement \(\mathbf{u}\), shear modulus \(G\), Lamé constant \(\lambda\) and identity \(I\). The traction-free crack admits a leading displacement proportional to \(R^{1/2}\) [10]. Its gradient supplies the \(R^{-1/2}\) stress dependence in Eq. (3). Here \(R,\vartheta\) refer to the crack tip. The spherical coordinates used inside the shell are \(r,\theta\).

$$ \boldsymbol{\varepsilon}=\frac{\nabla\mathbf{u}+(\nabla\mathbf{u})^{T}}{2},\qquad \boldsymbol{\sigma}=\lambda\operatorname{tr}(\boldsymbol{\varepsilon})I+2G\boldsymbol{\varepsilon}. $$

$$ p=\frac{K_I}{\sqrt{2\pi R}},\quad \sigma_{xx}=pc(1-sS),\quad \sigma_{yy}=pc(1+sS),\quad \sigma_{xy}=pcsC. $$

In Eq. (3), \(c,s\) are cosine and sine of \(\vartheta/2\), and \(C,S\) are cosine and sine of \(3\vartheta/2\). williamsCrackField sets \(\sigma_{zz}=\nu(\sigma_{xx}+\sigma_{yy})\) for the plotted plane-strain case. Plane stress sets \(\sigma_{zz}=0\). The accepted loading uses \(K_I\) = 0.4213 MPa√m and \(R\) = 201.4 μm, giving \(p\approx11.84\) MPa [3], [5]. Fig. 2 shows the normalized angular stresses and the crack–capsule configuration. The asymptotic field applies outside the nonlinear process zone and within a region where the leading term dominates. The capsule calculation prescribes a local field, so finiteFieldValidity and specimen geometry govern where this approximation is credible.

<!-- figure: 2 -->
Fig. 2. Archived (a) crack–capsule section and (b) normalized Williams stress components for plane strain. Original panels from atlas pp. 2–3 [6].

<!-- page: 4 -->
## 4 Three-region elasticity and spherical modes

### 4.1 Hydrostatic displacement and traction

The mean incident stress drives a spherically symmetric displacement. Radial equilibrium gives \(u_r=Ar+B/r^2\), where \(A\) is dimensionless and \(B\) has units m³. The radial strain is \(A-2B/r^3\). Each tangential strain is \(A+B/r^3\), so their sum with the radial strain is \(3A\). Equation (4) follows by substitution in Eq. (2), using the bulk and shear moduli \(K,G\) of each region [3].

$$ u_r=Ar+\frac{B}{r^2},\qquad \sigma_{rr}=3KA-\frac{4GB}{r^3},\qquad \sigma_{\theta\theta}=\sigma_{\phi\phi}=3KA+\frac{2GB}{r^3}. $$

At \(r=a\), solveThreeRegionHydrostatic matches radial displacement to the compressible core and enforces \(\sigma_{rr}(a)=-p_c\) with tension positive. The fluid-like core can therefore exert hydrostatic pressure. At \(r=b\), it matches shell and matrix displacement and normal traction. The pressure follows a linear compressibility law and material admissibility at tensile pressure needs separate assessment.

### 4.2 Deviatoric modes and shell integration

The deviatoric incident tensor generates a second-degree axisymmetric angular response. In Eq. (5), the amplitudes multiply the displayed unit modes. Substituting them into the radial and tangential Navier equations gives a homogeneous two-component system. Its characteristic condition admits the regular powers \(1,3\) and decaying powers \(-2,-4\). The ratio from the coupled equations gives \(c_k\) in Eq. (6). The identity \(P''+\cot\theta P'=-6P\) yields \(\operatorname{tr}(\varepsilon)=r^{k-1}(k+2-6c_k)P\), so \(r^{k-1}H\) is the isotropic part of the mode stress.

$$ P=P_2(\cos\theta)=\frac{3\cos^2\theta-1}{2},\qquad u_r=r^kP,\qquad u_\theta=c_k r^kP'. $$

$$ c_1=\frac12,\quad c_3=\frac{7-4\nu}{12\nu},\quad c_{-2}=\frac{2\nu-1}{4\nu-5},\quad c_{-4}=-\frac13,\qquad H=\lambda(k+2-6c_k)P. $$

solveThreeRegionDeviatoric assembles a \(6\times6\) system for four shell modes and two decaying matrix modes. At \(a\) the two deviatoric tractions vanish. At \(b\) two displacements and two tractions match. The elastic-core version adds two regular modes and replaces the inner conditions with four continuity rows, giving an \(8\times8\) system. The desktop threeRegionModeKernels evaluates explicit stress expressions. solveEquilibrated scales rows and columns before the linear solve. crackTipShellStress calls the shell-field solver, which superposes both stresses and compares the larger in-plane principal stress with the azimuthal stress. Fig. 3 shows the resulting radial and hoop profiles.

shellQuadrature applies Gauss–Legendre rules in \(r^3\) and \(\cos\theta\), with \(n_\varphi\) evenly spaced azimuthal midpoints. The substitution removes the spherical Jacobian from the product weights of Eq. (7). Hazard integration uses these interior points. Stress extrema require a separate grid that includes shell boundaries and poles.

$$ w_{ijk}=w_i^G w_j^G\,\frac{b^3-a^3}{6}\,\frac{2\pi}{n_\varphi}. $$

<!-- figure: 3 -->
Fig. 3. Archived radial and hoop stress profiles through the shell at selected angles, including directional loading. Horizontal coordinate \(r/b\) and stress in MPa. Atlas p. 7 [6].

<!-- page: 5 -->
## 5 Encounter, rupture and effective material response

### 5.1 From geometric encounters to failure probability

For a flat crack of area \(A\), capsule centres within distance \(R_a\) lie in a slab of volume \(2R_aA\), neglecting edge effects. The corresponding mean count is \(\mu=2nR_aA\). encounterProbability returns the expectation per area, \(2nR_a\), in m⁻². Equation (8) makes the additional Poisson assumption for the count in the slab [3]. Spatial exclusion or clustering can change the chance of at least one encounter at the same mean count.

$$ \mu=2nR_aA,\qquad P_{\mathrm{enc}}=1-\exp(-2nR_aA). $$

Rupture depends on shell stress and strength after an encounter. In Eq. (9), the local driving stress is the positive part of the largest principal stress. The Weibull scale \(\sigma_0\) has units of stress, and the dimensionless shape \(m\) controls how sharply the hazard rises. Summing independent weakest-link contributions leads to the volume integral and exponential survival law [12], [13]. \(V_{\mathrm{ref}}\) fixes the strength scale convention. The accepted volumetricWeibull applies physical quadrature weights from Eq. (7) and uses a stable sum in logarithmic coordinates. The uniform-stress limit gives the size adjustment in Eq. (10). Applying it to stresses already weighted by the loaded shell volume would count the volume effect twice.

$$ \sigma_+=\max(\sigma_1,0),\quad H=\frac{1}{V_{\mathrm{ref}}}\int_{\mathrm{shell}}\left(\frac{\sigma_+}{\sigma_0}\right)^m\,dV,\quad P_r=1-e^{-H}. $$

$$ \sigma_{0,\mathrm{eff}}=\sigma_0\left(\frac{V_{\mathrm{ref}}}{V_{\mathrm{loaded}}}\right)^{1/m}. $$

Figure 4 shows the archived weibullFailure point law for several shapes at the specified scale. The shell calculation integrates the nonuniform stress over a volume. The curve therefore illustrates sensitivity to the strength law, while the shell hazard requires the radial and angular stresses computed in Section 4. Agent release, sustained contact with the crack and reaction control the later repair stages.

<!-- figure: 4 -->
Fig. 4. Archived point rupture law versus maximum principal stress for three Weibull shape values at \(\sigma_0=120\) MPa. The vertical marker identifies the applied 16.80 MPa stress. Atlas p. 9 [6].

### 5.2 Homogenization and directional compliance

The Mori–Tanaka method estimates effective bulk and shear moduli from phase fractions and inclusion strain concentration [14], [15]. moriTanaka uses the spherical concentration factors. Representing a coated capsule by a single inclusion requires compatible effective inclusion moduli. Equation (11) converts the homogenized moduli to effective Young’s modulus and Poisson’s ratio. anisotropicDamage adds nonnegative directional dyads to the compliance in Kelvin coordinates, with a \(\sqrt2\) shear factor. The stiffness eigenvalues check positive elastic energy for that assigned response. Calibrated directional damage parameters would require measurements [3].

$$ E_{\mathrm{eff}}=\frac{9K_{\mathrm{eff}}G_{\mathrm{eff}}}{3K_{\mathrm{eff}}+G_{\mathrm{eff}}},\qquad \nu_{\mathrm{eff}}=\frac{3K_{\mathrm{eff}}-2G_{\mathrm{eff}}}{2(3K_{\mathrm{eff}}+G_{\mathrm{eff}})}. $$

<!-- page: 6 -->
## 6 Population simulation and sensitivity

CapsulePopulation generates correlated normal coordinates \(z,z_2\) from independent standard normals \(z,\xi\), then maps each to a positive lognormal dimension. In Eq. (12), \(CV_X\) is the input coefficient of variation and \(\mu_X=\ln(\mathrm{E}[X])-s_X^2/2\). The assigned copula correlation acts before the transformation. Clipping \(h\) to \(0.49D\) ensures a positive core radius and can alter the marginals and the final Pearson correlation. Spatial random sequential adsorption rejects overlaps using periodic minimum-image distances. Pair correlation counts neighbour pairs by distance relative to a reference intensity. Ripley’s \(K\) accumulates neighbours within a radius after intensity normalization [3], [4].

$$ z_2=\rho z+\sqrt{1-\rho^2}\xi,\quad X=e^{\mu_X+s_X z},\quad s_X^2=\ln(1+CV_X^2),\qquad \mathrm{SE}=\frac{s}{\sqrt N}. $$

For 100,000 archived samples, the mean diameter was 40.2036 μm and the nominal 95% half-width was 0.06205 μm. The achieved diameter–thickness correlation was about 0.589, and the log–log slope of the half-width was −0.464 [4], [3]. Figure 5(a) compares the observed decline with an \(N^{-1/2}\) reference. Increasing \(N\) improves precision of the mean estimate while individual sizes still vary.

uncertaintyQuantification stratifies each input coordinate by Latin hypercube sampling [16]. Morris screening perturbs one coordinate at a time and ranks the mean absolute elementary effect [17]. Sobol analysis replaces a column of sample matrix \(A\) with the corresponding column of independent matrix \(B\) [18]. For Eq. (13), \(y_A,y_B,y_{AB}\) are the respective model outputs and \(V\) is their pooled \(A,B\) variance. First-order indices measure input main effects. Total-order indices include interactions. The rankings depend on the retained factors and their assigned independent distributions.

$$ EE_j=\frac{f(z+\delta e_j)-f(z)}{\delta},\quad S_j=\frac{\operatorname{mean}[y_B(y_{AB}-y_A)]}{V},\quad ST_j=\frac{\operatorname{mean}[(y_A-y_{AB})^2]}{2V}. $$

Figure 5(b) shows the archived rupture response. Total-order indices for Weibull shape and scale were 0.8619875 and 0.5974154. Morris mean absolute effects ranked scale at 0.04443 and shape at 0.03307 [4], [3]. Local changes along trajectories and global variance attribution measure different features of the response. The archive ranks strength parameters highly under both methods.

<!-- figure: 5 -->
Fig. 5. Archived (a) population convergence and (b) rupture sensitivity. Morris whiskers show spread of elementary effects. Atlas pp. 133 and 135 [6].

<!-- page: 7 -->
## 7 Design screening and Weibull inference

### 7.1 Conditional design comparison

The design variables \(\mathbf{x}=[D,h,n]\) set the capsule volume fraction in Eq. (1). In Eq. (14), \(C\) is conditional coverage and \(P_r\) is conditional rupture. The volume penalty starts above 5%. The current continuous designOptimization separately limits \(\phi\) to 20% and enforces shell-thickness limits. A feasible grid incumbent can seed an fmincon refinement, while gamultiobj samples the two-objective trade-off. These toolbox optimizer tests were excluded from the accepted desktop run, which used shcConditionalGrid [3], [5].

$$ J=-(C+0.6P_r)+0.8\frac{\max(\phi-0.05,0)}{0.05}. $$

Table 2. Selected saved designs under their respective screening rules [4], [5].

| Run | \(D\) (μm) | \(h\) (μm) | \(n\) (m⁻³) | \(J\) |
| --- | --- | --- | --- | --- |
| Archived grid | 76.3636 | 6.0 | \(2\times10^{11}\) | −0.0007198022 |
| Desktop grid | 60 | 7.2 | \(10^{11}\) | −0.0006293867 |

A design is dominated when another eligible design achieves at least as much coverage with at most the same capsule fraction, with one strict improvement. Six of the 27 desktop candidates were nondominated. Fig. 6 shows archived and desktop trade-offs on distinct scales. The archive includes rows outside the later envelope. Each result applies to its own candidate grid and eligibility rules, and the analysis supplies a conditional design shortlist.

<!-- figure: 6 -->
Fig. 6. Archived trade-off rows and saved desktop grid. Each panel has its own axes. The vertical line marks the later 20% ceiling. Atlas p. 129 [6].

### 7.2 Inference from load-to-failure observations

WEIBULL_PARAMETER_ESTIMATION assumes proportional elastic stress before failure. For capsule \(i\), \(q_{ij}\) is tensile stress at reference load \(F_{i,\mathrm{ref}}\), \(F\) is the observation load and \(w_{ij}\) is a volume weight. The cumulative hazard is Eq. (15). The log likelihood in Eq. (16) uses the failure density \(H_i'S_i\) for an exact observation, survival \(S_i(F_L)\) for right censoring, and the difference in survivals for interval censoring. The censoring bounds mark the loads known to precede or contain failure [19]. The model minimizes the negative summed log likelihood in log-parameter coordinates.

$$ H_i(F)=\sum_j\frac{w_{ij}}{V_{\mathrm{ref}}}\left(\frac{q_{ij}F}{\sigma_0F_{i,\mathrm{ref}}}\right)^m,\qquad S_i(F)=e^{-H_i(F)}. $$

$$ \ell_{\mathrm{exact}}=\ln H_i'(F)-H_i(F),\quad \ell_{\mathrm{right}}=-H_i(F_L),\quad \ell_{\mathrm{interval}}=\ln[S_i(F_L)-S_i(F_U)]. $$

For 240 exact synthetic failures, the recovered scale was 119.9955024 MPa and the shape was 4.012323834 at \(V_{\mathrm{ref}}=10^{-15}\) m³ [5]. Separate checks exercise the censored likelihood terms. The fitted values establish synthetic recovery under a known strength law. The archived forward rupture curves give no direct evidence for this fit.

<!-- page: 8 -->
## 8 ROMP curing and numerical prediction checks

### 8.1 Chemical state and effective rates

In ring-opening metathesis polymerization (ROMP), a catalyst opens strained cyclic monomers and enables chain growth. DCPD cure measurements show that reaction kinetics depend on catalyst and thermal conditions [20]. The project tracks \(\mathbf{y}=[\alpha,\beta,c_p,c_a,T]^T\), with conversion \(\alpha\), network state \(\beta\), precursor \(c_p\), active catalyst \(c_a\) and temperature \(T\). In Eq. (17), \(k_p,k_x,k_a,k_d\) govern propagation, network evolution, activation and deactivation. Reaction order is \(n_R\). The temperature law is \(k(T)=A\exp[-E_a/(R_gT)]\), with \(R_g\) the gas constant and \(E_a\) the activation energy [3].

$$ \dot\alpha=k_pc_a(1-\alpha)^{n_R},\quad \dot\beta=k_xc_a\max(\alpha-\beta,0),\quad \dot c_p=-k_ac_p,\quad \dot c_a=k_ac_p-k_dc_a. $$

rompHistory integrates the candidate kinetic and thermal model with the stiff solver ode15s, segmenting at a prescribed activation delay. The desktop ROMP_PARAMETER_ESTIMATION uses the isothermal, constant-activity, first-order subcase with zero initial conversion and network state. Its effective rates \(a=k_pc_a\) and \(b=k_xc_a\) have units s⁻¹. Solving the first equation and the forced network equation gives Eq. (18) for \(a\ne b\). The synthetic fit recovers approximately 0.001 and 0.0005 s⁻¹ [5]. Fig. 7 shows network growth lagging conversion. Fracture resistance additionally depends on bonding to the crack faces and the mechanical properties of the cured material.

$$ \alpha(t)=1-e^{-at},\qquad \beta(t)=1-\frac{be^{-at}-ae^{-bt}}{b-a}. $$

<!-- figure: 7 -->
Fig. 7. Saved synthetic effective-rate states and held-out conversion residuals. Time is in seconds. The residual axis carries a \(10^{-11}\) multiplier. Atlas p. 139 [6].

### 8.2 Parameter propagation and held-out metrics

For parameter mean \(\boldsymbol{\mu}\) and covariance \(\Sigma=Q\Lambda Q^T\), propagateParameterUncertainty uses independent standard normal coordinates \(\mathbf z\) in Eq. (19). A symmetric positive semidefinite covariance supplies nonnegative eigenvalues. The assigned covariance example exercises the sampling procedure. A calibrated parameter posterior needs data and an identifiable model.

$$ \mathbf{x}=\boldsymbol{\mu}+Q\Lambda^{1/2}\mathbf{z},\qquad \mathrm{RMSE}=\sqrt{\operatorname{mean}(e_i^2)},\quad \mathrm{MAE}=\operatorname{mean}(|e_i|). $$

shcHeldOutMetrics checks batch identity, role and units before forming \(e_i=\hat y_i-y_i\), and computes MARE over nonzero observed values. For 40 held-out synthetic times, RMSE, MAE and MARE were 1.41607 × 10⁻¹¹, 1.29594 × 10⁻¹¹ and 2.21358 × 10⁻¹¹, respectively [5]. The evaluation times are offset from the fit times and share the same generating law. The residual panel demonstrates numerical self-consistency. Independent target batches were unavailable.

<!-- page: 9 -->
## 9 Shell stresses, verification and conclusions

### 9.1 Saved principal stress fields

The near-tip fixture combines the local Williams field with the elastic transfer from matrix to shell. Its mean incident stress is \(0.90p\), and the deviatoric amplitude along the crack front is \(-0.20p\). The separate remote fixture applies a nominal 3 MPa uniaxial load, with mean 1 MPa and deviatoric amplitude 2 MPa along its loading axis [3], [5]. This change in the deviatoric contribution and reference axis changes the angular stress pattern. Fig. 8 shows the sampled peaks in Eq. (20). Both occur at \(r/b\approx0.8818272\) for these fixtures. The opposite pole in the local axisymmetric field is symmetry-equivalent.

$$ \sigma_{1,\max}^{\mathrm{near}}=16.8008718\,\mathrm{MPa}\quad(\theta=0^\circ),\qquad \sigma_{1,\max}^{\mathrm{remote}}=5.5828891\,\mathrm{MPa}\quad(\theta=90^\circ). $$

<!-- figure: 8 -->
Fig. 8. Desktop Phase 4 principal shell stress for local near-tip and uniform remote loading. Colour bars give independent MPa scales. Crosses denote sampled peaks. Archived rendering of saved MATLAB arrays, atlas p. 137 [5], [6].

### 9.2 Analytical and software verification

verifyThreeRegionLimits compares the cavity response with Goodier [11], checks the homogeneous material limit and approaches the shear-free core response from the elastic-core variant. The accepted run gives a maximum interface residual of 5.95784 × 10⁻¹⁶ and a Legendre reconstruction residual of 2.10044 × 10⁻¹⁶. Row and column equilibration reduces the remote matrix condition number from approximately 4.43 × 10¹⁰ to 27.24. All four frozen stress and traction comparisons satisfy the prescribed relative tolerance of 5 × 10⁻⁴ [5]. Grid refinement checks resolution of the sampled peak. Where successive values coincide to printed precision, the sequence supplies no convergence order.

The accepted MATLAB R2026a desktop execution passed 92 required software checks across the driver. Two optional optimizer tests were excluded. Simulink and PDE comparisons were unexecuted because the required toolboxes were unavailable. The saved evidence covers analytical limits, implementation and synthetic tests. A source-matched external-solver comparison and independent experimental validation remain open [3], [5].

### 9.3 Conclusions and experimental priorities

The spherical solver resolves the polar and equatorial stress peaks for the two specified loading states. Archived sensitivity results place the greatest emphasis on Weibull shape and scale, which makes material-specific strength testing a priority. The desktop screen identifies six nondominated candidates in its finite set. The synthetic inference and cure checks exercise parameter recovery and time prediction against known constructions. Capsule rupture tests, measurements of delivery and cure, and matched virgin and healed fracture-toughness tests are required to translate these calculations into a measured recovery claim. A separate solver comparison should reproduce the same geometry, material model and loading before comparing shell stresses.

<!-- page: 10 -->
## References

[1] S. R. White et al., “Autonomic healing of polymer composites,” Nature, vol. 409, no. 6822, pp. 794–797, 2001, doi: 10.1038/35057232.
[2] E. N. Brown, N. R. Sottos, and S. R. White, “Fracture testing of a self-healing polymer composite,” Exp. Mech., vol. 42, no. 4, pp. 372–379, 2002, doi: 10.1007/BF02412141.
[3] MATLAB Engineering Analysis of Self Healing Microcapsule Composites, internal engineering report, Nov. 2026.
[4] SHC-Research, Archived MATLAB Analytical Results, snapshot analytical-9e20085dd0f6, internal project archive.
[5] SHC-Research, Accepted 18-Phase MATLAB Desktop Execution, MATLAB R2026a Update 5, run 09745c7a-d259-4b67-aef0-2622db4f6605, internal output and verification record.
[6] MATLAB Results Image Atlas, ti.pdf, Claude archive and local MATLAB workspace, internal figure atlas.
[7] E. N. Brown, S. R. White, and N. R. Sottos, “Microcapsule induced toughening in a self-healing polymer composite,” J. Mater. Sci., vol. 39, no. 5, pp. 1703–1710, 2004, doi: 10.1023/B:JMSC.0000016173.73733.dc.
[8] J. D. Rule, N. R. Sottos, and S. R. White, “Effect of microcapsule size on the performance of self-healing polymers,” Polymer, vol. 48, no. 12, pp. 3520–3529, 2007, doi: 10.1016/j.polymer.2007.04.008.
[9] M. W. Keller and N. R. Sottos, “Mechanical properties of microcapsules used in a self-healing polymer,” Exp. Mech., vol. 46, no. 6, pp. 725–733, 2006, doi: 10.1007/s11340-006-9659-3.
[10] M. L. Williams, “On the stress distribution at the base of a stationary crack,” J. Appl. Mech., vol. 24, no. 1, pp. 109–114, 1957, doi: 10.1115/1.4011454.
[11] J. N. Goodier, “Concentration of stress around spherical and cylindrical inclusions and flaws,” J. Appl. Mech., vol. 1, no. 2, pp. 39–44, 1933, doi: 10.1115/1.4012173.
[12] W. Weibull, “A statistical distribution function of wide applicability,” J. Appl. Mech., vol. 18, no. 3, pp. 293–297, 1951, doi: 10.1115/1.4010337.
[13] R. Danzer, “Some notes on the correlation between fracture and defect statistics: Are Weibull statistics valid for very small specimens?” J. Eur. Ceram. Soc., vol. 26, no. 15, pp. 3043–3049, 2006, doi: 10.1016/j.jeurceramsoc.2005.08.021.
[14] T. Mori and K. Tanaka, “Average stress in matrix and average elastic energy of materials with misfitting inclusions,” Acta Metall., vol. 21, no. 5, pp. 571–574, 1973, doi: 10.1016/0001-6160(73)90064-3.
[15] G. J. Weng, “Some elastic properties of reinforced solids, with special reference to isotropic ones containing spherical inclusions,” Int. J. Eng. Sci., vol. 22, no. 7, pp. 845–856, 1984, doi: 10.1016/0020-7225(84)90033-8.
[16] M. D. McKay, R. J. Beckman, and W. J. Conover, “A comparison of three methods for selecting values of input variables in the analysis of output from a computer code,” Technometrics, vol. 21, no. 2, pp. 239–245, 1979, doi: 10.1080/00401706.1979.10489755.
[17] M. D. Morris, “Factorial sampling plans for preliminary computational experiments,” Technometrics, vol. 33, no. 2, pp. 161–174, 1991, doi: 10.1080/00401706.1991.10484804.
[18] A. Saltelli, P. Annoni, I. Azzini, F. Campolongo, M. Ratto, and S. Tarantola, “Variance based sensitivity analysis of model output. Design and estimator for the total sensitivity index,” Comput. Phys. Commun., vol. 181, no. 2, pp. 259–270, 2010, doi: 10.1016/j.cpc.2009.09.018.
[19] B. W. Turnbull, “The empirical distribution function with arbitrarily grouped, censored and truncated data,” J. Roy. Stat. Soc. B, vol. 38, no. 3, pp. 290–295, 1976, doi: 10.1111/j.2517-6161.1976.tb01597.x.
[20] M. R. Kessler and S. R. White, “Cure kinetics of the ring-opening metathesis polymerization of dicyclopentadiene,” J. Polym. Sci. A Polym. Chem., vol. 40, no. 14, pp. 2373–2383, 2002, doi: 10.1002/pola.10317.
