# Capsule mechanics: derivations and corrections for the current MATLAB model

Engineering review, 30 October 2026. SI units and tensile-positive solid stress are used throughout. (a) and (b) are capsule inner and outer radii, (h=b-a), (D=2b). Fluid pressure is compressive-positive. The independent variable (r) in the crack field is distance from the crack tip; (s) below is radial distance from the capsule centre. Confusing these two radii gives an incorrect coupling.

This review reads the actual external MATLAB modules and the relevant supplied paper extracts. It builds on the folder-wide inventory; it does not claim a new equation-by-equation verification of all 39 original PDFs. The supplied 2016 cohesive damage/healing paper, 2018 cohesive crack-healing paper, 2019 tomography paper, and 2020 PMMA microcompression paper are directly relevant. The supplied 2022 CNT self-sensing/XFEM paper demonstrates a numerical technique, rather than measured PMMA-capsule rupture properties. Recent 2024–2026 work is used to identify mechanisms, with material-system differences stated explicitly.

## 1. Retain the existing three-region elastic solution

The model already combines the liquid core, elastic shell, and surrounding matrix through hydrostatic and deviatoric solutions. This is substantially better than replacing the shell with an empty hole and multiplying a crack-tip stress by a universal stress-concentration factor. `threeRegionShellField.m` explicitly rejects the old route of applying a Lamé pressure formula to a previously calculated, angularly varying interface pressure. Retain that correction.

### Reconstructing its governing boundary-value problem

In each isotropic elastic region, small-strain equilibrium is

\[
\nabla\cdot\boldsymbol\sigma=0,\qquad
\boldsymbol\sigma=2G\boldsymbol\epsilon+\lambda\operatorname{tr}(\boldsymbol\epsilon)\boldsymbol I,
\quad \boldsymbol\epsilon=\tfrac12(\nabla\boldsymbol u+\nabla\boldsymbol u^T),
\]
\[
G\nabla^2\boldsymbol u+(\lambda+G)\nabla(\nabla\cdot\boldsymbol u)=0.
\]

For hydrostatic remote stress `sigmaH`, write

\[
u_s=A_s s+B_s/s^2,\quad
u_m=\sigma_Hs/(3K_m)+D_m/s^2,\quad
u_c=-p_c s/(3K_c).
\]

The liquid bulk modulus supplies its volume-pressure relation while its shear modulus is zero. The four unknowns `pc, As, Bs, Dm` follow from

\[
A_sa+B_s/a^2=-p_ca/(3K_c),\qquad
3K_sA_s-4G_sB_s/a^3=-p_c,
\]
\[
A_sb+B_s/b^2=\sigma_Hb/(3K_m)+D_m/b^2,
\]
\[
3K_sA_s-4G_sB_s/b^3=\sigma_H-4G_mD_m/b^3.
\]

For the axisymmetric deviator, let `P=P2(cos vartheta)`. Substituting

\[
u_s^{(k)}=A_k s^kP,\qquad
u_\vartheta^{(k)}=A_k c_k s^kP'
\]

into Navier equilibrium gives the four admissible modes used in the source:

\[
(k,c_k)=\left(1,\tfrac12\right),\quad
\left(3,\frac{7-4\nu}{12\nu}\right),\quad
\left(-2,\frac{2\nu-1}{4\nu-5}\right),\quad
\left(-4,-\tfrac13\right).
\]

This representation is suitable for the current nonzero Poisson ratios; singular parameter limits require a rescaled basis, not substitution into a singular coefficient. The strain trace and traction amplitudes of a unit mode are

\[
\operatorname{tr}\epsilon=(k+2-6c_k)s^{k-1}P,
\]
\[
\sigma_{ss}=[\lambda(k+2-6c_k)+2Gk]s^{k-1}P,
\quad
\sigma_{s\vartheta}=G[1+c_k(k-1)]s^{k-1}P'.
\]

The other two normal components follow directly:

\[
\sigma_{\vartheta\vartheta}=s^{k-1}\{\lambda(k+2-6c_k)P+2G(P+c_kP'')\},
\]
\[
\sigma_{\phi\phi}=s^{k-1}\{\lambda(k+2-6c_k)P+2G(P+c_k\cot\vartheta P')\}.
\]

The identity `cot(vartheta) P'=-3 cos(vartheta)^2` removes the apparent pole singularity. Use all four modes in the shell, the two decaying modes in the matrix, and the imposed regular `k=1` remote matrix mode. For `S= sigmaZZ_deviatoric`, its displacement amplitude is `S/(2Gm)`.

The inviscid core exerts no `n=2` normal or tangential traction: set those two shell traction amplitudes to zero at `s=a`. At `s=b`, match radial displacement, tangential displacement, normal traction and shear traction. These six conditions form a six-by-six linear system for four shell and two decaying-matrix amplitudes. An elastic core instead adds its two regular modes and four inner continuity conditions, producing the source's eight-by-eight system.

Superpose the solved `n=0` and `n=2` stress tensors and then compute principal stresses. Normalize radius by `b` before assembly and equilibrate displacement/traction rows; raw powers from `s^3` to `s^-4` at micrometre dimensions produce poor numerical conditioning. These equations reconstruct the actual `solveThreeRegionHydrostatic.m`, `threeRegionModeKernels.m`, and `solveThreeRegionDeviatoric.m` implementations rather than proposing an unrelated shell-pressure model.

The next improvements concern field nonuniformity, shell/interface competition, probabilistic calibration, exact volume weighting, and population bookkeeping. They do not require discarding a verified elastic solver.

Sources: [threeRegionShellField.m](<C:/Users/vasan/OneDrive/Desktop/self healinh/matlab/SelfHealingMicrocapsule_PHASE0_PHASE10_v2/phase4/threeRegionShellField.m:1>), [shellStressCoefficient.m](<C:/Users/vasan/OneDrive/Desktop/self healinh/matlab/SelfHealingMicrocapsule_PHASE0_PHASE10_v2/phase4/shellStressCoefficient.m:1>).

## 2. Crack loading and the limits of a locally uniform capsule field

### 2.1 Full Mode-I tensor

For an isotropic, small-strain, homogeneous matrix under small-scale yielding, the leading Williams field is

\[
p(r)=\frac{K_I}{\sqrt{2\pi r}},\quad c=\cos(\theta/2),\quad q=\sin(\theta/2),
\]
\[
\sigma_{xx}=pc[1-q\sin(3\theta/2)],\quad
\sigma_{yy}=pc[1+q\sin(3\theta/2)],\quad
\sigma_{xy}=pcq\cos(3\theta/2).
\]

Plane strain gives \(\sigma_{zz}=\nu_m(\sigma_{xx}+\sigma_{yy})\); plane stress gives \(\sigma_{zz}=0\). This is already implemented in `williamsCrackField.m`. Ahead of the tip, \(\theta=0\):

\[
\boldsymbol\sigma^\infty=p\,\operatorname{diag}(1,1,2\nu_m),\qquad
\sigma_H=\tfrac13\operatorname{tr}\boldsymbol\sigma^\infty
=\frac{2+2\nu_m}{3}p.
\]
\[
\boldsymbol S=\boldsymbol\sigma^\infty-\sigma_H\boldsymbol I
=p\,\operatorname{diag}\left(\frac{1-2\nu_m}{3},\frac{1-2\nu_m}{3},\frac{4\nu_m-2}{3}\right).
\]

At \(\nu_m=0.35\), \(\sigma_H=0.9p\) and \(S_{zz}=-0.2p\), not \(-0.1p\). Do not restore the retired deviatoric coefficient. On an artificial outer boundary of the capsule model, apply **traction vector** \(\boldsymbol t=\boldsymbol\sigma^\infty\boldsymbol n\). Uniform normal pressure reproduces only hydrostatic loading and omits the deviatoric/shear tractions.

The expansion can be extended as

\[
\boldsymbol\sigma=\frac{K_I}{\sqrt{2\pi r}}\boldsymbol f^{I}(\theta)
+T\,\boldsymbol e_x\otimes\boldsymbol e_x+O(\sqrt r),
\]

where \(T\) must come from the specimen solution. If global loading already determines \(K_I\) and \(T\), adding the same remote tensile load again double counts it. Source: [actual Williams implementation](<C:/Users/vasan/OneDrive/Desktop/self healinh/matlab/SelfHealingMicrocapsule_PHASE0_PHASE10_v2/phase3/williamsCrackField.m:1>).

### 2.2 Couple the crack opening to the same mechanical load

On the upper crack face, \(\theta=\pi\), the displacement solution gives
\(u_y^+=K_I(\kappa+1)\sqrt{r/(2\pi)}/(2G_m)\); the lower-face displacement has the opposite sign. Their difference is the **full** opening:

\[
w(r)=u_y^+-u_y^-\;=\;\frac{8K_I}{E_m'}\sqrt{\frac{r}{2\pi}}
=k_{\rm LEFM}\sqrt r,\qquad
k_{\rm LEFM}=\frac{8K_I}{E_m'\sqrt{2\pi}}.
\]

Here \(r>0\) is distance **behind** the crack tip along its faces. This face coordinate is distinct from the ahead-of-tip capsule-centre coordinate. The factor 8 refers to the full opening, rather than one face's displacement. Under plane strain \(E_m'=E_m/(1-\nu_m^2)\), and under plane stress \(E_m'=E_m\).

Current defaults \(K_I=0.766(0.55\times10^6)=421300\;\mathrm{Pa\sqrt m}\), \(E_m=3.4\) GPa, \(\nu_m=0.35\) give \(k_{\rm LEFM}\approx3.470\times10^{-4}\;\mathrm{m^{1/2}}\), whereas the independently set aperture scale is \(26\times10^{-6}/\sqrt{0.005}=3.6770\times10^{-4}\;\mathrm{m^{1/2}}\), about 6% larger. The implied LEFM opening at 5 mm is approximately 24.5 µm. The small-scale near-tip approximation need not remain accurate out to an entire 5-mm crack mouth, so use the actual specimen compliance or measured aperture when that position lies outside its asymptotic range.

Both approaches are defensible if labeled: (a) prescribe a measured/fixed opening as a transport boundary condition, independently of a mechanics sensitivity experiment; or (b) derive opening from the same load and specimen solution. Varying \(K_I\) while holding an assumed LEFM aperture unchanged is not a coupled mechanical prediction. The 26-µm/5-mm setting must not silently be promoted to a material constant or a PMMA/DCPD measurement.

### 2.3 A defensible finite-capsule correction

For capsule-centre position \(\boldsymbol x_c\) and shell coordinate \(\boldsymbol\xi\),

\[
\sigma^{\rm crack}_{ij}(\boldsymbol x_c+\boldsymbol\xi)
=\sigma^{\rm crack}_{ij}(\boldsymbol x_c)
+\xi_k\partial_k\sigma^{\rm crack}_{ij}(\boldsymbol x_c)+\cdots.
\]

The uniform-field approximation neglects the gradient term. Since the singular field varies as \(r^{-1/2}\), a local estimate is \(|\Delta\sigma|/|\sigma|\sim b/(2r)\), together with angular gradients of comparable order. This is an asymptotic error indicator, not a calibrated multiplier. Current defaults give \(r=5D\), \(b/r=0.1\), and about 5% radial variation at leading order. Compare the actual nonuniform field across the whole capsule in a separate crack-containing model before accepting that error. Near encounter, \(r\sim b\), the expansion is not controlled and a resolved crack–capsule calculation is needed.

Check simultaneously \(r\ll a_c\) (specimen crack-length scale) and \(r\gg r_p\), where an Irwin estimate is \(r_p=(K_I/\sigma_{y,m})^2/(2\pi)\) in plane stress or approximately one third of that in plane strain. These are screening approximations, not universal validity boundaries.

### 2.4 Off-axis loading requires more than a scalar coefficient

The current \(\theta=0\) load has two equal principal stresses and is axisymmetric after choosing its symmetry axis. The off-axis Williams tensor generally does not. Evaluate a complete linear response operator

\[
\sigma^{s}_{ij}(\boldsymbol\xi)=\mathcal A_{ijkl}(\boldsymbol\xi;a/b,E_s/E_m,\nu_s,\nu_m,K_c/E_m)\,
\sigma^{\rm crack}_{kl}(\boldsymbol x_c),
\]

or construct equivalent rotated independent deviatoric basis solutions. Add the **stress tensors**, then calculate their principal stresses. Adding maxima of different basis fields is incorrect. A single `shellStressCoefficient` table can be retained for its existing axisymmetric load family; arbitrary off-axis loading needs additional basis calculations or 3D FEA.

## 3. Exact thick-sphere pressure benchmark and shell-theory limits

For spherical symmetry, force balance is

\[
\frac{d\sigma_{ss}}{ds}+\frac{2}{s}(\sigma_{ss}-\sigma_{\theta\theta})=0.
\]

Radial displacement \(u=C s+D/s^2\) satisfies isotropic elastic compatibility. Substitution into Hooke's law gives

\[
\sigma_{ss}=A-\frac B{s^3},\qquad
\sigma_{\theta\theta}=\sigma_{\phi\phi}=A+\frac B{2s^3}.
\]

Using \(\sigma_{ss}(a)=-p_i\), \(\sigma_{ss}(b)=-p_o\),

\[
A=\frac{p_i a^3-p_o b^3}{b^3-a^3},\qquad
B=\frac{(p_i-p_o)a^3b^3}{b^3-a^3}.
\]

These expressions satisfy both boundary tractions exactly. With \(p_o=0\), the maximum hoop stress is at the inner surface:

\[
\sigma_{\theta\theta}(a)=p_i\frac{a^3+b^3/2}{b^3-a^3}.
\]

Let \(b-a=h\ll R\). Since \(b^3-a^3\simeq3R^2h\),

\[
\sigma_{\theta\theta}\simeq\frac{(p_i-p_o)R}{2h}-p_o
\]

to leading membrane order, with consistent choice of representative radius. The \(\Delta pR/(2h)\) term is excess membrane tension; uniform surrounding pressure also contributes hydrostatic compression.

This benchmark is **not** the complete embedded-capsule solution. In an embedded system, interface displacement and traction must be continuous, core pressure is an unknown determined by compatibility and bulk modulus, and crack loading is not generally radial. Do not apply the pressure solution to only the peak interface pressure and call the resulting hoop stress exact.

For a thin shell, in-plane stress resultants \(N_\alpha=\int_{-h/2}^{h/2}\sigma_\alpha dz\) and bending moments \(M_\alpha=\int z\sigma_\alpha dz\) lead, for a linear through-thickness distribution, to

\[
\sigma_\alpha(z=\pm h/2)=\frac{N_\alpha}{h}\pm\frac{6M_\alpha}{h^2},\qquad
D_s=\frac{E_s h^3}{12(1-\nu_s^2)}.
\]

Both shell faces must be checked under local indentation or bending. Current geometry gives \(h/b=2.38/20.14=0.11817\): it warrants a solid-shell comparison rather than assuming a negligibly thin shell. The existing solid three-region stress field remains the appropriate baseline.

The perfect, unsupported, thin elastic spherical shell's uniform external-pressure buckling expression,

\[
p_{\rm cr}=\frac{2E_s}{\sqrt{3(1-\nu_s^2)}}(h/R)^2,
\]

is only a separate limiting benchmark. Matrix support, internal liquid pressure, imperfections, contacts and nonuniform loading invalidate its direct use as a capsule rupture threshold. An imperfection knock-down factor requires evidence for the actual geometry and constraint.

## 4. Rupture initiation, fracture propagation, and interface competition

### 4.1 A deterministic initiation model

If a tensile strength \(\sigma_{t,s}\) is measured for the actual shell, a Rankine initiation check is \(\max_\Omega\langle\sigma_1\rangle\ge\sigma_{t,s}\), where brackets keep tension only. It identifies initiation, not an open fluid outlet.

If shell flaw size \(c\) and geometry factor \(Y\) are known, an LEFM estimate is

\[
K_{I,s}=Y\sigma_{\rm loc}\sqrt{\pi c},\qquad
G_s=\frac{K_{I,s}^2}{E_s'},\qquad
E_s'=\begin{cases}E_s,&\text{plane stress},\\E_s/(1-\nu_s^2),&\text{plane strain}.\end{cases}
\]

Set \(K_{I,s}=K_{Ic,s}\), or \(G_s=G_{c,s}\), for propagation. A local flat-plate \(Y\) is not automatically applicable to a curved shell or to a flaw comparable to its thickness. Resolve that geometry when \(c/h\) is appreciable. Shell toughness and matrix toughness are distinct inputs.

For the existing fixed load family, \(\sigma_{1,\max}=C_s K_I/\sqrt{2\pi r}\). Therefore,

\[
K_{I,\rm init}^{\rm strength}=\frac{\sigma_{t,s}\sqrt{2\pi r}}{C_s},\qquad
K_{I,\rm init}^{\rm flaw}=\frac{K_{Ic,s}\sqrt{2\pi r}}{Y C_s\sqrt{\pi c}}.
\]

These relations are conditional on the elastic field and reference criterion remaining valid until initiation; they do not justify inventing \(\sigma_{t,s},K_{Ic,s},c,Y\).

### 4.2 Cohesive fracture and crack path selection

For an interface with separations \(\delta_n,\delta_s,\delta_t\), initial tractions are \(t_i=K_i\delta_i\), with \(K_i\) in Pa/m for a zero-thickness traction–separation law. A common mixed-mode initiation choice is

\[
\left(\frac{\langle t_n\rangle}{t_n^0}\right)^2+
\left(\frac{t_s}{t_s^0}\right)^2+
\left(\frac{t_t}{t_t^0}\right)^2=1.
\]

For a pure-mode triangular bilinear law, \(\delta_0=t^0/K\), \(G_c=\tfrac12t^0\delta_f\), so \(\delta_f=2G_c/t^0>\delta_0\). In monotonic loading the damage variable satisfying the linear descending branch is

\[
d=\frac{\delta_f(\delta_{\max}-\delta_0)}{\delta_{\max}(\delta_f-\delta_0)},\quad
\delta_0<\delta_{\max}<\delta_f,
\]

with irreversible history \(\delta_{\max}\). Unloading uses degraded stiffness; compression/contact needs its own nonpenetration response. A Benzeggagh–Kenane mixed-mode energy law can be written

\[
G_c=G_{Ic}+(G_{IIc}-G_{Ic})\left(\frac{G_{II}+G_{III}}{G_I+G_{II}+G_{III}}\right)^{\eta_{BK}},
\]

when treating modes II and III with the same shear toughness is justified. Penalty stiffness, strengths, toughnesses, and \(\eta_{BK}\) need independent characterization and mesh sensitivity checks. A shell–matrix cohesive interface predicts **debonding**. To predict shell rupture as a competing path, the shell itself must also have a fracture/damage mechanism. The governing initiation load is not necessarily the load that creates a connected core-to-crack opening.

The mixed-mode energy relation is an adoption of the [Benzeggagh–Kenane formulation](https://doi.org/10.1016/0266-3538(96)00005-X), rather than a universal PMMA interface law. Check the selected software formulation against the [ANSYS cohesive material law documentation](https://ansyshelp.ansys.com/public/Views/Secured/corp/v252/en/ans_mat/cozonemats.html); contact-based debonding and cohesive-element options need not expose identical inputs or mixed-mode choices.

This mechanism is directly motivated by 2024 XFEM/cohesive work on resin-mineral/epoxy systems: offset and interface defects influence whether the advancing crack penetrates the capsule. Recent work on acrylate capsules in cementitious matrices and 2026 peridynamics likewise distinguishes rupture from debonding. These support adding path competition, not importing their material constants into PMMA/epoxy. [Li et al., 2024](https://www.mater-rep.com/EN/10.11896/cldb.22100029), [Ricketts et al., 2024](https://doi.org/10.3390/ma17030764), [Huang et al., 2026](https://doi.org/10.1016/j.ijsolstr.2025.113782).

## 5. A consistent probabilistic shell fracture model

For independent weakest-link defects distributed through shell volume,

\[
H=\frac1{V_0}\int_{\Omega_s}\left(\frac{\langle\sigma_1(\boldsymbol x)\rangle}{\sigma_0}\right)^m dV,
\qquad P_f=1-e^{-H}.
\]

For axisymmetric stress, integrate \(dV=2\pi s^2\sin\vartheta\,ds\,d\vartheta\). For surface-dominated defects, use a calibrated surface integral and reference area instead; multiplying surface and volume size factors without identifying two distinct failure populations is unjustified.

Define

\[
V_{\rm eff}=\int_{\Omega_s}\left(\frac{\langle\sigma_1\rangle}{\sigma_{1,\max}}\right)^m dV,
\quad H=\frac{V_{\rm eff}}{V_0}\left(\frac{\sigma_{1,\max}}{\sigma_0}\right)^m.
\]

Uniform-stress size scaling \(\sigma_{0,V}=\sigma_0(V_0/V)^{1/m}\) is algebraically equivalent to setting \(V_{\rm eff}=V\). Use either that strength scaling or a volume factor in the hazard, not both. With the known stress-shape field \(\sigma_1=C_+(\boldsymbol x)K_I/\sqrt{2\pi r}\), a requested failure quantile \(q\) gives

\[
K_{I,q}=\sigma_0\sqrt{2\pi r}\left[
\frac{-\ln(1-q)V_0}{\int_{\Omega_s}C_+(\boldsymbol x)^m dV}\right]^{1/m}.
\]

The characteristic scale \(\sigma_0\) is **not a deterministic strength threshold**: for uniform stress and \(V=V_0\), \(P_f(\sigma_0)=1-e^{-1}\). The boolean `deterministicRupture` in `ruptureProbability.m` compares applied stress to the lower bound of the assumed \(\sigma_0\) interval; it should not be interpreted as deterministic fracture. A separate measured strength or fracture criterion is required for that label.

Use exact shell volume,

\[
V_s=\frac{4\pi}{3}[b^3-(b-h)^3]
=4\pi b^2h\left[1-\frac hb+\frac{h^2}{3b^2}\right].
\]

`monteCarloHealingChain.m:55–56` instead uses \(4\pi b^2h\) for reference and sampled volumes. At the default geometry that overestimates absolute volume by **12.805%**. Some error cancels when sample and reference thickness ratios are identical; polydisperse thickness ratios do not guarantee cancellation. The stress-weighted integral further improves on assigning the entire shell its maximum stress.

For time-dependent loading with a static random strength distribution, sample a single threshold per capsule, or use its maximum historical tensile hazard. Re-drawing an independent rupture event at every time step creates an artificial time-step dependence. A genuine time-dependent fatigue/stress-corrosion hazard requires separately calibrated kinetics.

Sources: [current Weibull law](<C:/Users/vasan/OneDrive/Desktop/self healinh/matlab/SelfHealingMicrocapsule_PHASE0_PHASE10_v2/phase5/weibullFailure.m:1>), [current band and threshold label](<C:/Users/vasan/OneDrive/Desktop/self healinh/matlab/SelfHealingMicrocapsule_PHASE0_PHASE10_v2/phase5/ruptureProbability.m:1>).

## 6. Correct the population-level volume estimator before optimization

For stationary capsule centres of number density \(n\), a planar crack intersects a monodisperse outer sphere when its centre lies in a slab of thickness \(D\). Thus

\[
\mathbb E[N_{\rm enc}]/A=nD.
\]

This first-moment stereological result requires homogeneous intensity and appropriate boundary treatment; Poisson statistics additionally specify count fluctuations and independence. Hard-core packing changes spatial correlations and may change boundary-conditioned sampling, but does not by itself supply a universal multiplicative correction to the infinite stationary first moment.

If every intersected capsule releases its full core volume and \(h/D=\tau\) is fixed,

\[
\phi=n\frac\pi6D^3,\quad V_c=\frac\pi6D^3(1-2\tau)^3,
\quad \frac{V_{\rm del}}A=nDV_c=\phi D(1-2\tau)^3.
\]

Hence delivery is linear in diameter at fixed volume fraction under these idealizations. Holding weight fraction instead requires conversion using phase densities and shell/core fractions. A size-dependent rupture probability, progressive release law, or size-dependent aperture changes the scaling. This is a mechanistic explanation for the difference between the project's fixed-aperture scaling diagnostic and Rule et al.'s size study, not evidence that either result must be forced to match. [Rule et al., 2007](https://doi.org/10.1016/j.polymer.2007.04.008).

**A concrete current-code error:** the Monte Carlo routine draws centres throughout RVE thickness \(H\), sets `evacuated(~ruptured)=0`, and forms `releasedVolume` for **all** sampled capsules. It then multiplies `mean(releasedVolume)` by `activatedPerArea = n*mean(D)`. Encounter has already been included in that unconditional mean.

The joint estimator is instead

\[
\boxed{\frac{V_{\rm del}}A=nH\,\frac1N\sum_{i=1}^N
I_{{\rm encounter},i}I_{{\rm breach},i}I_{{\rm rupture},i}\eta_iV_{c,i}}
\]

when the sampled marked population is uniform through thickness \(H\). In the current code the summand is already `releasedVolume(i)`, so the expression is `cfg.numberDensity*cfg.rveSize*mean(releasedVolume)`. It must not be multiplied by a second encounter density. At nominal \(H=400\,\mu m\), \(D=40.28\,\mu m\), the current estimator is smaller by roughly \(D/H=0.1007\), or a correction ratio about **9.93**. The exact run ratio uses the sampled mean diameter. This is a bookkeeping correction, not an empirical correction factor. Preserve the original baseline and rerun coverage, uncertainty, and optimization after reviewing the change.

Source: [monteCarloHealingChain.m](<C:/Users/vasan/OneDrive/Desktop/self healinh/matlab/SelfHealingMicrocapsule_PHASE0_PHASE10_v2/phase7/monteCarloHealingChain.m:38>), specifically lines 59, 69–70 and 100–103.

The same routine uses nominal \(D\) in the common tip distance and release-aperture normalization while sampling different capsule sizes. Retain this only as an explicit common-distance/common-aperture idealization. A position-resolved extension uses capsule coordinates relative to the evolving crack tip, local angular stress, and local crack aperture, with stress evaluation restricted to its valid regime.

The hard masks `encountered = abs(offset)<b` and `coreBreached = abs(offset)<a` describe a plane geometrically cutting a sphere. They do not resolve remote shell cracking, tortuous connecting cracks, or subsequent communication between an opened capsule and the main crack. The supplied tomography study observes progressive release and activation over a region wider than the geometrical sphere–plane intersection band for its own capsule system. Use those observations to design a connectivity/activation experiment; do not replace the target activation radius with that paper's numerical distance. A ruptured but hydraulically disconnected capsule cannot automatically supply the main crack. [McDonald et al., 2019](https://doi.org/10.1038/s41598-019-54242-7), [supplied tomography extract](<C:/Users/vasan/OneDrive/Desktop/self healinh/claude_code project/research/PAPER_BY_PAPER_EXTRACTION/F17_s41598-019-54242-7.pdf.md:13>).

## 7. Parameters that may be used, and parameters that must be measured

| Quantity | Supplied evidence | Use in this project |
|---|---|---|
| PMMA shell modulus \(3.12\pm0.32\) GPa | Peng et al., 2020, average over all tested n-octadecane@PMMA microcapsules | Prior for elastic analysis; not proof of identical DCPD-filled-shell chemistry or a diameter-independent modulus |
| Diameters \(20.19\pm0.84\), \(30.37\pm0.67\), \(40.28\pm0.59\) µm | Three measured microcompression groups | Use matched specimen/group geometry; do not combine unrelated group statistics |
| Shell thickness 2.38 µm | Representative crushed-capsule SEM cross-section, Fig.3c | Demonstration geometry; not a thickness population distribution or a demonstrated paired measurement with the 40.28-µm group |
| \(\nu_s=0.37\), yield input 70 MPa | Cited simulation assumptions in the PMMA study | Poisson-ratio prior and yield-sensitivity case only; 70 MPa is not measured Weibull scale or shell fracture toughness |
| UF shell modulus 3.7 GPa | Keller and Sottos, 2006, UF/DCPD capsules | Comparison/benchmark for that system, not a replacement for PMMA modulus |
| Shell \(\sigma_0,m,V_0\), tensile strength, \(G_{c,s}\), flaw distribution | Not measured for the target shell in supplied records | Obtain single-capsule failure distributions with dimensions and loading rate; fit with confidence intervals |
| Interface \(t_n^0,t_s^0,G_{Ic},G_{IIc},\eta_{BK}\) | Not calibrated for target PMMA–epoxy interface | Microbond/interface tests or inverse fitting against measured crack paths; identify nonuniqueness |
| \(E_s(D,h,T,\dot\varepsilon)\) | PMMA study reports size dependence; corpus includes bulk PMMA rate-sensitivity study | Fit relationships to the matching manufacturing process; do not digitize unreadable OCR into invented coefficients |

Sources: [Peng extracted source, morphology/group results](<C:/Users/vasan/OneDrive/Desktop/self healinh/claude_code project/research/PAPER_BY_PAPER_EXTRACTION/F26_la0c00399.pdf.md:236>), [Peng modulus and FE assumptions](<C:/Users/vasan/OneDrive/Desktop/self healinh/claude_code project/research/PAPER_BY_PAPER_EXTRACTION/F26_la0c00399.pdf.md:259>), [Peng DOI](https://doi.org/10.1021/acs.langmuir.0c00399), [Keller–Sottos DOI](https://doi.org/10.1007/s11340-006-9659-3).

## 8. Residual stress, liquid-core pressure and model extensions

For thermal/cure mismatch, replace the purely mechanical strain with

\[
\boldsymbol\sigma_j=\mathbb C_j:\left(\boldsymbol\varepsilon_j
-\alpha_j\Delta T\boldsymbol I-\boldsymbol\varepsilon_j^{\rm cure}\right).
\]

Solve the same interface compatibility problem with these eigenstrains. A useful isolated-capsule estimate illustrates the required coupling. Define shell volume compliance \(C_V=(1/V_c)dV_c/dp_i\) and liquid bulk modulus \(K_l\). Volume compatibility gives

\[
\Delta p_i\simeq\frac{(\beta_l-3\alpha_s)\Delta T-\varepsilon_{v,\rm shrink}}
{1/K_l+C_V},
\]

where positive \(\varepsilon_{v,\rm shrink}\) means a decrease in the liquid's stress-free volume. An embedded capsule needs its **embedded** compliance, rather than a free-shell formula. Residual pressure is an initial condition, not an additional arbitrary external load.

The hydrostatic solver can return negative gauge core pressure under matrix tension. Convert to absolute pressure and assess cavitation, dissolved gas, and wall nucleation; metastable liquids can sustain some tension, so a zero-gauge-pressure clamp is not a general law. Cavitation changes core compliance and requires resolving equilibrium, rather than clipping pressure after the elastic calculation. [Actual hydrostatic pressure compatibility](<C:/Users/vasan/OneDrive/Desktop/self healinh/matlab/SelfHealingMicrocapsule_PHASE0_PHASE10_v2/phase4/solveThreeRegionHydrostatic.m:9>).

Finally, couple crack filling and cure to recovered interface properties. Ponnusami et al.'s supplied 2018 cohesive framework explicitly allows the healing material to have different properties from the virgin matrix and takes healing outcome as an input. It does not supply the missing cure kinetics by itself. Use measured \(t_h^0(\alpha)\), \(G_{c,h}(\alpha)\), wetted area and cure history in a new cohesive contribution, then predict specimen load recovery through a fracture analysis. [Ponnusami et al., 2018](https://doi.org/10.1016/j.ijsolstr.2017.11.004); [supplied source introduction](<C:/Users/vasan/OneDrive/Desktop/self healinh/claude_code project/research/PAPER_BY_PAPER_EXTRACTION/F24_1-s2.0-S0020768317305024-main.pdf.md:62>).

## 9. Implementation order and acceptance evidence

1. Correct/review the joint volume estimator and exact shell-volume factors; verify algebra with controlled synthetic populations before recomputing optimization.
2. Add stress-field volume quadrature and a declared reference volume; check that uniform stress recovers the simple Weibull expression.
3. Keep the current elastic field as a frozen benchmark. Add full boundary traction and domain/mesh comparisons in Mechanical.
4. Calibrate shell failure and interface failure separately, then test crack-path competition under several offsets.
5. Introduce actual capsule positions and tip trajectory. Use a consistent fixed random threshold/history, not fresh rupture draws at each time step.
6. Add cure-dependent healing traction only after the transport/cure parameters have evidence. Compare recovered specimen properties with experiments.

Mathematical benchmark agreement and independent FEA agreement are verification. Material-parameter fitting is calibration. Prediction of independent physical rupture, discharge, and recovered fracture properties is validation. None of those evidence levels can be substituted for another.
