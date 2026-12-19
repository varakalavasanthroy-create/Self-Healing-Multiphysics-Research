# A Multiphysics Computational Framework for Microcapsule-Based Self-Healing Polymer Composites

Elasticity verification, historical fracture benchmarks and preliminary capillary transport

## Abstract and scope

Microcapsule-based self-healing requires compatible descriptions of stress transfer, capsule activation and liquid delivery, yet numerical agreement within one subsystem does not establish recovery of a damaged composite. This study consolidates an existing MATLAB, ANSYS Structural and ANSYS Fluent project into a traceable computational framework for a proposed PMMA-shell, liquid-core and epoxy-matrix system. Concentric spherical elasticity is assessed using historical analytical and axisymmetric finite-element records; capsule-free crack-tip calculations provide conditional Mode I, II, III and mixed-mode benchmarks. Native Fluent exports describe transient liquid release through a prescribed opening into a crack channel. The historical analytical peak shell principal stress is 16.8009 MPa, compared with 16.7209 MPa in the finest recorded MATLAB PDE discretization, a 0.476% difference. Thirteen structural benchmark records were associated with existing native result files. Independent integration of saved CFD fields confirms liquid inventories, while matched-time comparisons reveal substantial L0/L1 transport sensitivity. The L0 volume-equivalent penetration of 1.7554 μm at 30 μs remains below its original 4 μm resolution screen. Stage 1 reports eight new, five capillary and 86 regression tests, but its 240 registered candidates include zero newly completed production Mechanical or Fluent cases. The work demonstrates selected verification components and exposes unresolved coupling, spatial-resolution and material-calibration requirements. Prescribed openings are not mechanically predicted rupture, numerical conservation is not grid independence, and neither crack filling nor software tests establish experimentally validated healing or recovered toughness.

Keywords: microcapsule-based self-healing; polymer composites; spherical elasticity; mixed-mode fracture; capillary transport; volume of fluid; numerical verification.

Professor-review draft • 16 November 2026. Author and affiliation details await confirmation. This article reports a computational verification study with historical and preliminary evidence; experimental validation is unavailable.

![](RESEARCH_FIGURES\figure01_graphical_abstract.png)
Figure 1. Conceptual schematic; not a simulation result. Later stages are physically necessary but are not demonstrated as a complete sequence in this project.

## 1 Introduction and research gap

Microcracks can interrupt matrix load transfer and provide pathways for damage accumulation in polymer composites. Encapsulated repair systems seek to intercept these cracks, release a reactive liquid and restore continuity after a suitable chemical reaction. White et al. demonstrated autonomic healing with microencapsulated monomer and a catalyst [1], while encapsulation methods and structural-composite demonstrations established practical routes to distributing healing agents [2,4]. These precedents motivate the present investigation but do not supply calibration for an arbitrary shell, liquid grade or epoxy formulation.

The mechanical and hydraulic requirements can compete. A capsule should survive manufacture and ordinary service yet activate under relevant damage; an interface that debonds too readily may divert a crack without breaking the shell. Release then depends on liquid availability, hydraulic aperture, wetting, neck resistance and gas displacement. Curing and recovery additionally require compatible chemistry, time and temperature. Reviews [3,5,14] emphasize this broader range of mechanisms. Treating any one of these stages as a proxy for complete healing obscures the conditions that control performance.

The research gap addressed here is the absence of a verified connection between the project's existing mechanical models and its transport calculations. A software combination is not itself a novel physical model. The defensible objective is to identify what the available models actually demonstrate, quantify comparable numerical results and define the evidence needed to connect crack mechanics to agent delivery. Specifically, the study examines the concentric spherical elasticity benchmark, conditional crack-tip extraction, finite-supply and network transport kernels, and saved Fluent fields. It also tests whether apparently strong numerical indicators—small stress differences, conservation residuals or passing regression tests—justify broader predictive claims.

The workflow is MATLAB modelling → structural stress/fracture characterization → mechanical aperture transfer → Fluent transport → verification and validation assessment. Only portions have executed. The historical fluid geometry has an opening prescribed at initialization; no completed transfer of a production capsule-rupture surface into Fluent is demonstrated. Accordingly, the models are treated as independent or partially coupled. All reported quantitative comparisons identify their geometry, output definition and evidence scope.

## 2 Literature review and methodological context

The literature supports a sequence-based interpretation rather than a single “healing efficiency” variable. The epoxy/monomer/catalyst demonstration [1] and poly(urea-formaldehyde) encapsulation study [2] concern specific chemistries and processing routes. Structural-composite healing [4] shows that capsule systems can function in reinforced materials, but matrix-dominated crack repair cannot be transferred automatically to every laminate or shell population. Reviews [3,5,14] organize extrinsic capsule, vascular and intrinsic mechanisms; they support the conceptual framework while supplying no project-specific fracture law.

Gilabert et al. [6] use XFEM and cohesive-surface techniques to distinguish capsule breakage, interfacial failure and insufficient stress transfer. This distinction is important here because an intact elastic shell contour cannot certify rupture. Experimental tracking of capsule activation [15] and repair tests on microcapsule/epoxy insulating composites [16] provide examples of observable activation and recovery, but their shell chemistry and testing protocols must be matched before numerical parameters are transferred. Geometrical encounter probabilities [17] address whether cracks meet capsules; encounter is neither a calibrated failure criterion nor proof of fluid accessibility.

The mechanics foundations are complementary. Eshelby's inclusion analysis [12] motivates shape- and stiffness-dependent perturbations in elastic composites; it does not turn a concentric spherical solution into an exact irregular-capsule solution. Rice's path-independent integral [11] provides an energy-release measure under its governing assumptions, and Erdogan–Sih [13] addresses crack extension under combined loading. These concepts motivate the conditional crack-tip benchmarks and the need for local mode definitions.

For transport, Washburn [8] supplies a viscous-capillary idealization. Gardner et al. [7] investigate discrete-crack capillary transport in cementitious specimens; that work is relevant to methodology rather than a direct calibration of PMMA/DCPD/epoxy. Hirt–Nichols [10] and Brackbill et al. [9] provide VOF and continuum-surface-force foundations. Their numerical methods do not guarantee contact-line accuracy on the present mesh. The comparison table below separates contributions from transferable evidence.

| References | Contribution / system | Restriction here |
| 1,2,4 | Capsule processing and polymer-composite healing | Different chemistry and loading protocols |
| 3,5,14 | Reviews of self-healing mechanisms | No target calibration |
| 6,15,16 | Fracture/activation or repair observations | Shell/interface laws remain system-specific |
| 7,8 | Crack transport and capillary theory | Idealized or different substrate |
| 9–13 | VOF, surface force, fracture and inclusion theory | Methods require independent solution verification |
| 17 | Crack/capsule encounter geometry | Intersection is not rupture |

## 3 Geometry, materials and case definitions

Two parameter sets are deliberately kept separate. The historical MATLAB benchmark uses an outer diameter of 40.28 μm and shell thickness of 2.38 μm, giving outer/inner radii 20.14/17.76 μm. The prescribed-opening CFD demonstration instead uses diameter 180 μm, thickness 1.8 μm and core radius 88.2 μm. Neither represents a measured target capsule population. The intended material system is PMMA shell/DCPD core/epoxy matrix; grade-specific wetting, shell strength and catalyst/curing data remain unestablished.

G01–G12 are twelve legacy composite configurations, not twelve independent capsule shapes. G01–G04 are spherical configurations with different crack/mode metadata; G05/G06 are prolate; G07 is oblate; G08 is irregular; G09 contains three spheres; G10 three prolates; G11 a mixed cluster/network; and G12 is prescribed-open CFD preparation. Nonspherical inner semiaxis subtraction is not generally a true-normal constant-thickness shell. These geometries therefore need topology and thickness qualification before applying a shell-failure law.

The candidate registry crosses twelve configurations, five path definitions and four loading modes, producing 240 candidate IDs. Straight, zigzag, curved, tortuous and branched paths differ in arc length, orientation and connectivity. Tortuosity is path length divided by end-to-end distance; branch networks require edge-specific lengths. Mode I opens crack faces, Mode II slides them in-plane, and Mode III tears them out-of-plane. Nominal loading metadata does not establish local mode purity or a positive connected hydraulic aperture. Zero new production Mechanical and Fluent completions are reported for Stage 1.

![](RESEARCH_FIGURES\figure02_capsule_geometry.png)
Figure 2. Conceptual section based on the specified CFD inputs; not a simulation result. Matrix context is 440 × 280 μm; the right crack extends 200 μm beyond the outer shell. An additional left gas-access opening is prescribed.

| Configuration | Diameter / shell | Crack / status |
| MATLAB sphere | 40.28 / 2.38 μm | Intact concentric elasticity benchmark |
| CFD01 circle | 180 / 1.8 μm | 10 μm aperture; prescribed open |
| G01–G12 campaign | Family-specific JSON definitions | 240 candidates; not executed dataset |

## 4 MATLAB mathematical modelling

In each linear elastic solid region, equilibrium, kinematics and the isotropic constitutive law are given by Eq. (1). Displacement u, infinitesimal strain ε and Cauchy stress σ depend on the region's Lamé constant λ and shear modulus G. The spherical core–shell–matrix solution separates hydrostatic and axisymmetric deviatoric loading into Legendre harmonics P₀ and P₂. Hydrostatic radial displacement has the form Ar + B/r² in a solid region; a bounded core excludes the singular term. The deviatoric radial basis is determined by the governing elasticity equations and interface continuity, not by applying a thick-sphere pressure formula to a reconstructed interface pressure.

At bonded shell–matrix interfaces, displacement and traction are continuous. For the assumed inviscid liquid core, shear traction vanishes and volumetric response is controlled by the core bulk modulus. The historical PDE cross-check superposes n = 0 and n = 2 solutions: it removes the core from the deviatoric problem and represents its bulk response separately in the hydrostatic problem. This avoids a nearly incompressible displacement-solid approximation that produced locking-sensitive stresses. The matrix boundary is truncated at forty outer radii; no nonspherical exactness is claimed.

An effective modulus depends on volume fraction, shell/core stiffness and geometry. Dilute or Mori–Tanaka-type reasoning may be appropriate under stated interaction assumptions, but this draft does not report a newly calculated effective-modulus dataset. Likewise, shell-strength sensitivity centres in configuration files are not independently calibrated failure parameters. No probability of rupture, manufacturing recommendation or healed stiffness is inferred from those settings.

∇·σ = 0;  ε = (∇u + ∇uᵀ)/2;  σ = 2Gε + λ tr(ε)I    (1)

G_release = (K_I² + K_II²)/E′ + K_III²/(2G)    (2)

| Parameter | MATLAB benchmark | CFD fixture |
| Matrix E / ν | 3.40 GPa / 0.35 | Fixed wall |
| PMMA shell E / ν | 3.12 GPa / 0.37 | Fixed wall |
| Core bulk modulus | 1.5 GPa | Incompressible fixture |
| Liquid ρ / μ | 980 kg/m³ / 0.008 Pa s | 970 kg/m³ / 0.004 Pa s |
| Surface tension / contact angle | 0.032 N/m / 25° | 0.032 N/m / 60° |
| Target strength / cure law | Not calibrated | Not implemented |

## 5 MATLAB verification and capillary kernels

The historical comparison CSV records peak shell principal stresses of 16.8008718 MPa analytically and 16.7209115 MPa using the finest PDE discretization. Recalculation from the CSV gives an absolute difference of 0.0799603 MPa and relative difference 0.475929%. Figure 5 shows four actual discretizations. Their peak stresses increase from 16.2553 to 16.7209 MPa; the final successive change is 1.0277%. Although this passes the historical 2% screen, the changes are not monotonically decreasing. An asymptotic order or grid-convergence uncertainty cannot be asserted from that screen alone.

The angle discrepancy must be qualified. In pdeIndependentCrossCheck.m, θ = atan2(r,z), measured from the axial direction; 0° is the pole and 90° the equator. The recorded maximum of the shell's largest principal stress is 0° analytically and about 3.29° in the finest PDE nodal sampling. Separate plotting code samples hoop/radial stresses at the equator, while solveGoodierCavity.m discusses a different traction-free cavity limit. Those 90° quantities are not interchangeable with the three-region global maximum. Without an identified original 90° global-peak record and identical load/quantity definitions, the discrepancy cannot honestly be dismissed as a simple coordinate conversion. A fresh reproduction attempt failed because Symbolic Math Toolbox was unavailable; the stress values remain historical evidence.

For a rigid vented slit, Eq. (3) integrates constant driving pressure against crack and neck resistance. Penetration is capped by domain length and finite supply. Every term in the integrated relation has units Pa s. A saturated network instead uses edge conductance C_e = wh³/(12μL_e), with pressure continuity, internal flux conservation and boundary-power/dissipation checks. This is not an advancing two-phase branch-front model. Stage 1 records eight new tests, five existing capillary tests and 86 regression tests; optimizer exclusions remain exclusions, and passing tests do not validate the complete multiphysics system experimentally.

Δp t = 6μx²/h² + whR_n x;  V_filled = whx ≤ V₀    (3)

![](RESEARCH_FIGURES\figure05_matlab_verification.png)
Figure 5. Historical MATLAB PDE mesh ladder and analytical reference from preserved CSV records. Stress and peak-location quantities must be distinguished. No fresh PDE solve is claimed.

## 6 ANSYS Structural methodology and results

The historical execution summary identifies thirteen conditional capsule-free leading-field cases: pure Modes I, II and III at three mesh levels, and four mixed-mode combinations at the intermediate level. For every record, this review located crack.rst and a case-specific independent_comparison.json matching the summary entry. These files establish case identity and preserve solver evidence; they do not turn the benchmark into a capsule-rupture specimen. The computational domain has radius 1 mm and depth 2 mm; mesh levels contain 768, 6144 and 20736 elements.

Stress-intensity and J-integral extraction uses contours 3–6 and reports signed component errors, contour spread and interior displacement errors. Under the appropriate elastic constraint, Eq. (2) relates stress-intensity components to energy release; E′ is E in plane stress or E/(1−ν²) in plane strain. A pure-mode reference component is 421300 Pa√m. At the finest Mode I level, K_I = 421766.3894 Pa√m and J = 45.9292 J/m², compared with 45.8090 J/m² reference energy release. These correspond to 0.1107% normalized SIF error and 0.2624% J error.

The Mode II and III finest-grid records have normalized SIF errors of approximately 0.1718% and 0.0694%, respectively. Reported warnings and high axial aspect-ratio restrictions must remain visible even when solver error count is zero. The native contour supplied separately as Figure 6 depicts nodal recovered principal stress on a mid-depth slice of crack_I_2. Its singular-tip peak is mesh-dependent and is not a shell strength or rupture measure. Intact capsule elasticity and these capsule-free benchmarks do not establish coupled shell failure, crack propagation or per-case aperture transfer.

![](RESEARCH_FIGURES\figure07_fracture_benchmarks.png)
Figure 7. Genuine recorded benchmark errors versus element count for pure Modes I–III. The separate Figure 6 native contour is provided in RESEARCH_FIGURES; it is not substituted for a target capsule-fracture result.

| Finest case | Elements | SIF error (%) | J error (%) |
| crack_I_2 | 20736 | 0.1107 | 0.2624 |
| crack_II_2 | 20736 | 0.1718 | 0.3223 |
| crack_III_2 | 20736 | 0.0694 | 0.0370 |

## 7 ANSYS Fluent model and computational mesh

CFD01 models a two-dimensional circular liquid core connected to a prescribed rupture neck, a straight crack and a second gas-access opening. A finite initial liquid supply is placed only in the core; the openings and crack initially contain gas. Fixed walls do not deform or fracture. Two pressure outlets use gas-only backflow, with no liquid pressure inlet. A 20 μm left opening supplies gas replacement, and gravity is disabled. The actual fluid geometry and mesh are preserved separately from the matrix/shell CAD context.

The transient VOF method transports liquid volume fraction α with mixture continuity and momentum equations, using phase-dependent properties. Surface tension enters through a continuum-surface-force representation and the specified wall contact angle [9,10]. In schematic continuum form, Eq. (4) states phase transport and momentum balance. Interface curvature, wall wetting and pressure–velocity coupling must be resolved numerically; writing these governing equations does not establish accuracy of the discrete contact line.

L0 contains 16519 triangular cells and 8533 nodes. Its nominal wall sizing is approximately 2 μm, while shell/opening length is 1.8 μm. The reported minimum scaled inverse-condition number is approximately 0.868. L0 advances with Δt = 2.5 × 10⁻⁸ s for 1200 steps to 30 μs. The L1 diagnostics refine nominal opening cells to 0.5 μm and also alter time step/partition settings; they therefore represent combined-discretization diagnostics rather than an isolated spatial-convergence study. Native saved case/data states and exported fields exist for L0_A07, L1_A01 and L1_A02.

∂α/∂t + ∇·(αv) = 0;  ∇·v = 0    (4a)

ρ Dv/Dt = −∇p + ∇·[μ(∇v + ∇vᵀ)] + f_surface    (4b)

![](RESEARCH_FIGURES\figure08_cfd_mesh.png)
Figure 8. Actual L0 mesh and throat zoom, from topology.npz. The opening and gas-access topology are prescribed; they are not mechanically predicted cracks.

## 8 Native Fluent field observations

Figure 9 displays actual saved cellwise VOF, pressure and speed at 30 μs for CFD01_L0_A07. The plot uses native triangular connectivity and piecewise-constant cell values without smoothing. The pressure and speed panels cover the two-phase domain; they are not liquid-only statistics. The local meniscus and contact-line structure must be interpreted with the stated mesh limitations.

The historical diagnostic reports initial inventory 2.874008575 nL. At 30 μs, liquid in the capsule, crack and other opening/vent regions is 2.869692809, 0.002064382 and 0.002251384 nL, respectively. Capsule depletion is about 0.1502%. Thus, limited crack filling cannot be attributed to exhaustion of the reservoir in this run. The reported crack void filled fraction is 0.877248%; it is a transport inventory, not a recovered toughness or healing-efficiency measurement.

The volume-equivalent occupied crack length is 1.755427 μm, while a saved-cell α ≥ 0.5 front metric reaches 3.061635 μm. Curvature and partially filled cells make these different quantities. The original acceptance screen requires at least 4 μm volume-equivalent penetration; 1.7554 μm fails that screen and must not be described as a validated success. All three-dimensional-equivalent inventories multiply actual two-dimensional areas by a fixed 117.6 μm reporting depth. This convention matches an ideal circular core's area to a spherical-core inventory but does not reproduce three-dimensional curvature, resistance or gas entry.

Historical readback records report that fresh Fluent sessions reopened 1 and 30 μs states without advancing iterations and found zero α differences. This supports saved-state traceability. It does not establish independent physical validation or spatial convergence. The diagnostic's small mass residual and low Courant screen similarly cannot resolve contact-line or neck-discretization errors.

![](RESEARCH_FIGURES\figure09_cfd_fields.png)
Figure 9. Native CFD01_L0_A07 cell fields at 30 μs. Opening zoom; coordinates in μm, pressure in Pa and speed in m/s. VOF is dimensionless. Preliminary diagnostic result; spatial accuracy unresolved.

## 9 Matched-time transport and mass conservation

A fixed-region comparison is used to avoid comparing different reporting partitions or physical times. At 9 μs, the preserved matched_regions.csv gives L0_A07 liquid volume 3.93809 × 10⁻¹⁶ m³ in the fixed crack region, compared with 1.38645 × 10⁻¹⁷ m³ for L1_A01 and 1.38899 × 10⁻¹⁷ m³ for L1_A02. L0 is therefore about 28.4 times L1_A01 at this matched time. The small A01/A02 difference does not erase the large L0/L1 discrepancy or isolate a spatial order of accuracy.

The present review independently reintegrated saved α_i A_i fields for total liquid inventories, using the level-specific reporting depth, and compared drift with the initial saved field. These checks are recorded in fluent_matched_9us.csv. They concern numerical inventory arithmetic on historical outputs. They do not repeat the Fluent solve. The original end-state crack-region volumes and the newer fixed-ROI volumes use distinct partitions and should not be merged into a single curve without reproducing the masks.

Figure 10–11 shows transport sensitivity and global inventory drift over the common time interval. The L0 historical report gives a maximum relative global mass residual of 1.2329 × 10⁻¹²; the combined refinement diagnostic gives approximately 2.2984 × 10⁻¹¹. Such conservation is compatible with inaccurate transport because conservative fluxes can redistribute liquid incorrectly while preserving the total. A separate fixed-L1 timestep comparison at 9 μs records legacy crack-region volumes 1.52370 × 10⁻¹⁷ and 1.52599 × 10⁻¹⁷ m³, a small change under that comparison protocol, but it supplies no additional spatial level or experimental check.

A defensible next study needs at least three consistently defined spatial levels, independently varied time steps, fixed geometry/reporting regions, and explicit interface/front metrics. An abrupt prescribed neck and static wetting model can produce contact-line sensitivity or pinning. These remain plausible mechanisms requiring investigation, not diagnosed physical conclusions.

![](RESEARCH_FIGURES\figure10_11_cfd_sensitivity_mass.png)
Figures 10–11. Actual fixed-ROI liquid volume and global inventory drift at matched times. Large L0/L1 differences remain unresolved; axes and region definitions differ from the legacy inventory screen.

| Case at 9 μs | Fixed ROI liquid (m³) | Interpretation |
| CFD01_L0_A07 | 3.938091e-16 | Preliminary native-field inventory |
| CFD01_L1_A01 | 1.386447e-17 | Preliminary native-field inventory |
| CFD01_L1_A02 | 1.388993e-17 | Preliminary native-field inventory |

## 10 Verification, validation and uncertainty

Evidence classes are used throughout: A denotes independently checked calculations or directly verified numerical evidence; B denotes traceable historical solver/model records; C denotes preliminary observations with unresolved verification; D denotes unexecuted proposals; and E denotes missing experimental validation. A single result can combine B source data with A arithmetic checks while retaining C predictive status. The classification prevents an audit operation from silently upgrading physical credibility.

Mathematical verification tests equations, dimensions and limiting cases. Code verification checks implementation against known solutions or manufactured problems. Solution verification addresses discretization and iterative errors for a particular calculation. Benchmark agreement compares equivalent physical assumptions and output definitions; agreement between unlike models is not a validation measure. Experimental validation requires suitable observations with material identity, loading and measurement uncertainty. None is supplied here for target capsule rupture, healing-agent transport or recovered fracture properties.

Uncertainty arises from elastic constants, shell thickness, nonspherical wall construction, interface strength, crack aperture, liquid grade, contact angle, surface tension, viscosity and numerical resolution. Aperture is especially influential because slit conductance scales as h³. The relation explains sensitivity but is not a quantified uncertainty interval for the present geometry. A contact-angle assumption of 25° in the analytical working point and 60° in CFD represents a material/condition mismatch, not a permissible cross-platform calibration adjustment.

Stage 1's 8 + 5 + 86 MATLAB tests cover finite supply, graph conservation and regression components; they do not prove a 240-case fracture/flow campaign or an experimentally validated multiphysics model. The current manuscript's fresh MATLAB reproduction failed at the symbolic-kernel dependency. The PDE comparison is therefore retained as historical verification evidence. The thirteen native structural matches establish provenance, while finite-element warnings and the capsule-free geometry restrict transfer to the target problem.

![](RESEARCH_FIGURES\figure12_verification_status.png)
Figure 12. Integrated verification status. The complete workflow is not experimentally validated.

| Subsystem | Numerical evidence | Validation status |
| MATLAB elasticity | Historical analytical/PDE comparison | Target experiment unavailable |
| Structural fracture | 13 native capsule-free benchmarks | Capsule rupture uncalibrated |
| Fluent transport | Native fields, conservation, sensitivity | Spatial convergence unresolved |
| 240-case registry | Candidate definitions and tests | Zero new production solves |
| Cure / recovery | Not executed | Experimental evidence unavailable |

## 11 Discussion, limitations and conclusions

The compatible interpretation is that the project has useful verified components but lacks a demonstrated chain from target fracture to recovered properties. Spherical shell stresses depend on bulk/shear mismatch and thickness; crack mode changes displacement and traction components; liquid delivery depends on connected aperture and wetting. These relationships motivate coupled modelling, but the present data do not quantify all their interactions. Mode II or III labels alone cannot establish a closed hydraulic path, nor does a prescribed opening prove mechanically activated access.

The strongest quantitative elasticity observation is the historical 0.476% peak-stress difference under a common spherical boundary-value problem. The historical Mode I finest-grid SIF/J errors of 0.1107%/0.2624% support conditional extraction accuracy in a capsule-free benchmark. The fluid evidence is weaker as a prediction: native transient fields and inventory conservation are traceable, but matched-time L0/L1 transport differs substantially. These are different levels of numerical credibility and must remain separate in cross-platform discussion.

Limitations include incomplete cracked capsule meshes, uncalibrated shell/interface fracture laws, idealized inviscid-core mechanics, unresolved nonspherical shell thickness, missing mechanical-to-Fluent aperture mapping, static assumed wetting, two-dimensional transport, incomplete spatial and timestep convergence, and no calibrated cure kinetics or recovery experiment. The legacy material inputs are conditional fixtures. No numerical confidence levels, optimum capsule concentration or manufacturing recommendations are claimed. Author identities, institutional AI-assistance wording and journal-specific submission declarations require confirmation before submission.

The conclusions are therefore bounded. (1) Preserved MATLAB records support close analytical/PDE agreement for a specified spherical elasticity problem, with a documented angle/quantity distinction and current reproduction dependency. (2) Thirteen historical Structural cases have matching native evidence, but represent capsule-free fracture benchmarks rather than production shell rupture. (3) Fluent fields demonstrate prescribed-opening liquid transport with strong global conservation, yet the 1.7554 μm occupied-length screen fails and the matched L0/L1 discrepancy remains unresolved. (4) The 240 candidate definitions constitute a proposed design space, not completed research simulations. (5) Experimental rupture, transport, cure and healed mechanical tests, together with controlled numerical refinement and actual aperture transfer, are required before predicting self-healing performance.

Data availability and reproducibility. The accompanying source files, figure scripts, bibliography metadata, evidence ledger, verification workbook and figure provenance identify original workspace inputs. Native large solver files remain in their original directories. AI assistance was used to assemble and edit this draft and produce traceable post-processing; responsible authors must review all interpretations and comply with institutional disclosure requirements. No institutional identity or experimental dataset has been invented.

## References

[1] S. R. White; N. R. Sottos; P. H. Geubelle; J. S. Moore; M. R. Kessler; S. R. Sriram; E. N. Brown; S. Viswanathan. Autonomic healing of polymer composites. Nature 2001;409:794-797. https://doi.org/10.1038/35057232

[2] E. N. Brown; M. R. Kessler; N. R. Sottos; S. R. White. In situ poly(urea-formaldehyde) microencapsulation of dicyclopentadiene. Journal of Microencapsulation 2003;20:719-730. https://doi.org/10.1080/0265204031000154160

[3] B.J. Blaiszik; S.L.B. Kramer; S.C. Olugebefola; J.S. Moore; N.R. Sottos; S.R. White. Self-Healing Polymers and Composites. Annual Review of Materials Research 2010;40:179-211. https://doi.org/10.1146/annurev-matsci-070909-104532

[4] M.R Kessler; N.R Sottos; S.R White. Self-healing structural composite materials. Composites Part A: Applied Science and Manufacturing 2003;34:743-753. https://doi.org/10.1016/s1359-835x(03)00138-6

[5] Dong Yang Wu; Sam Meure; David Solomon. Self-healing polymeric materials: A review of recent developments. Progress in Polymer Science 2008;33:479-522. https://doi.org/10.1016/j.progpolymsci.2008.02.001

[6] F.A. Gilabert; D. Garoz; W. Van Paepegem. Macro- and micro-modeling of crack propagation in encapsulation-based self-healing materials: Application of XFEM and cohesive surface techniques. Materials & Design 2017;130:459-478. https://doi.org/10.1016/j.matdes.2017.05.050

[7] Diane Gardner; Anthony Jefferson; Andrea Hoffman; Robert Lark. Simulation of the capillary flow of an autonomic healing agent in discrete cracks in cementitious materials. Cement and Concrete Research 2014;58:35-44. https://doi.org/10.1016/j.cemconres.2014.01.005

[8] Edward W. Washburn. The Dynamics of Capillary Flow. Physical Review 1921;17:273-283. https://doi.org/10.1103/physrev.17.273

[9] J.U Brackbill; D.B Kothe; C Zemach. A continuum method for modeling surface tension. Journal of Computational Physics 1992;100:335-354. https://doi.org/10.1016/0021-9991(92)90240-y

[10] C.W Hirt; B.D Nichols. Volume of fluid (VOF) method for the dynamics of free boundaries. Journal of Computational Physics 1981;39:201-225. https://doi.org/10.1016/0021-9991(81)90145-5

[11] J. R. Rice. A Path Independent Integral and the Approximate Analysis of Strain Concentration by Notches and Cracks. Journal of Applied Mechanics 1968;35:379-386. https://doi.org/10.1115/1.3601206

[12] John Douglas Eshelby. The determination of the elastic field of an ellipsoidal inclusion, and related problems. Proceedings of the Royal Society of London. Series A. Mathematical and Physical Sciences 1957;241:376-396. https://doi.org/10.1098/rspa.1957.0133

[13] F. Erdogan; G. C. Sih. On the Crack Extension in Plates Under Plane Loading and Transverse Shear. Journal of Basic Engineering 1963;85:519-525. https://doi.org/10.1115/1.3656897

[14] Martin D. Hager; Peter Greil; Christoph Leyens; Sybrand van der Zwaag; Ulrich S. Schubert. Self-Healing Materials. Advanced Materials 2010;22:5424-5430. https://doi.org/10.1002/adma.201003036

[15] S. A. McDonald; S. B. Coban; N. R. Sottos; P. J. Withers. Tracking capsule activation and crack healing in a microcapsule-based self-healing polymer. Scientific Reports 2019;9:17773. https://doi.org/10.1038/s41598-019-54242-7

[16] Youyuan Wang; Yudong Li; Zhanxi Zhang; Haisen Zhao; Yanfang Zhang. Repair Performance of Self-Healing Microcapsule/Epoxy Resin Insulating Composite to Physical Damage. Applied Sciences 2019;9:4098. https://doi.org/10.3390/app9194098

[17] Zhong Lv; Junbang Yao; Guojian Cui; Huisu Chen. Geometrical probability of a capsule hitting irregular crack networks: Application to capsule-based self-healing materials. Applied Mathematical Modelling 2022;101:406-419. https://doi.org/10.1016/j.apm.2021.08.031
