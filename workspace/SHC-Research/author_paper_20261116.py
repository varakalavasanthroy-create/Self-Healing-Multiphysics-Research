"""Author the professor-review manuscript from pinned numerical evidence."""
from pathlib import Path
import json,csv,shutil,hashlib,datetime,re,html,os
from docx import Document
from docx.shared import Inches,Pt,RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
R=Path(os.environ.get('SHC_RESEARCH_ROOT',Path(__file__).resolve().parent));O=Path(os.environ.get('SHC_PAPER_OUTPUT',R/'reports/paper_draft/v20261116_01'));P=O/'RESEARCH_FIGURES';D=O/'FLUENT_ROOT_CAUSE_RESULTS'
M=json.loads((O/'MANUSCRIPT_METRICS.json').read_text());C=M['matlab_checks'];F=M['CFD01_L0_A07_final']
TITLE='A Multiphysics Computational Framework for Microcapsule-Based Self-Healing Polymer Composites: Stress Analysis, Mixed-Mode Fracture, and Capillary Transport of Healing Agents'
pages=[]
def page():
 b=[];pages.append(b);return b
def p(b,s):b.append(('p',s))
def head(b,s):b.append(('h',s))
def eq(b,s,tex):b.append(('eq',s,tex))
def table(b,headers,rows):b.append(('table',headers,rows))
def fig(b,name,width=6.5):b.append(('fig',name,width))
b=page();b.append(('title',TITLE));p(b,'Vasanth • MTech research draft • 16 November 2026')
p(b,'Professor-review version | Evidence package paper_draft_v20261116_01 | Numerical framework, not experimentally validated healing')
head(b,'Abstract')
p(b,'A traceable computational framework is developed for microcapsule-based self-healing polymers, separating verified elastic subproblems from unresolved fracture activation, liquid delivery and healing chemistry. Executed MATLAB and ANSYS calculations are assembled without treating prescribed rupture geometry as predicted shell failure. Three-dimensional fixed-crack benchmarks cover Modes I, II and III and four mixed-mode combinations. On the finest pure-mode meshes, maximum normalized stress-intensity errors are 0.111%, 0.172% and 0.069%, respectively; corresponding energy-release-rate errors are 0.262%, 0.322% and 0.037%. An intact bonded core–shell benchmark gives a 0.00979% shell-stress tensor RMS discrepancy, subject to an unresolved negative-pressure/cavitation limitation. A separate transient Fluent demonstration uses a circular liquid cavity, prescribed shell openings and a finite-inventory crack domain. In CFD01_L0_A07, 1,200 time steps advance to 30 µs, with 31 saved states. The centroid-defined crack inventory corresponds to 1.755 µm of fully filled slit, or 0.877% of the crack volume. Independent triangle clipping reduces that inventory by 3.77%. The same-mesh 5 ns/7.5 ns pair differs by 0.150% in crack liquid volume at 9 µs, whereas a combined grid/time-step change produces substantially different entry. Global inventory is conserved to approximately 1.23 × 10⁻¹² relative to its initial value in the recorded L0 fields, but conservation alone does not establish interface accuracy. These findings support elastic code cross-verification and an executed transport diagnostic, not experimentally validated capsule rupture, curing or mechanical recovery.')
p(b,'Keywords: self-healing polymers; core–shell microcapsules; mixed-mode fracture; MATLAB–ANSYS cross-verification; volume of fluid; finite liquid inventory; scientific provenance.')
fig(b,'P01_graphical_abstract',6.4)

b=page();head(b,'1. Introduction and literature review')
p(b,'Microcapsule-assisted healing requires several distinct events: damage must intersect or activate a capsule, the shell or interface must open, liquid must reach accessible crack space, a suitable chemical reaction must occur, and the resulting bond must recover a mechanically relevant property. The original autonomic-healing concept [1] provides a motivation for linking these events; it does not provide universal material constants for every shell, core and matrix formulation. A credible computational study must preserve that distinction at each transition.')
p(b,'Direct observation is especially important for activation. McDonald et al. [2] used time-resolved X-ray tomography to distinguish crack development, capsule discharge and the evolving crack geometry. That study concerns a solvent-based epoxy healing system with urea–formaldehyde shells. Its observations motivate measurements of activation and liquid delivery, but are not a calibration dataset for the present conditional PMMA/DCPD model. The relevant source locations in the retained review are Methods and Figures 3–4 (PDF pp. 4–6).')
p(b,'PMMA shell mechanics also require careful attribution. Peng et al. [3] examined PMMA microcapsules containing n-octadecane by microcompression. The retained extraction reports a fitted modulus of 3.12 ± 0.32 GPa; this is not a measured rupture-strength distribution for PMMA/DCPD capsules. The original PDF is unavailable in the audited subset, so the quantitative extraction remains provisional pending source-page verification. It is used here only to explain the provenance of an inherited verification input, not to certify a target-shell property.')
p(b,'Stajcic et al. [4] investigated coaxially electrospun PMMA-based core–shell fibres. Their preparation uses a catalyst-containing PMMA shell and a DMF/DCPD core mixture. Fibre morphology and solvent-containing chemistry prevent automatic transfer to spherical neat-DCPD capsules. Madbouly [5] studied the formulation dependence of bulk DCPD rheokinetics; such results establish the importance of catalyst concentration and temperature but do not identify the present unapproved capsule formulation. No kinetic constants are imported from those studies into the current CFD runs.')
head(b,'2. Research gap and contribution')
p(b,'The immediate gap is a verified computational chain that retains material specificity while making failures visible. The contribution is therefore a reproducible assembly of elastic benchmarks, finite-inventory analytical transport and native transient CFD diagnostics with source-linked limitations. The title’s mixed-mode scope refers to executed fixed-crack elastic benchmarks; it does not assert mixed-mode crack growth or capsule rupture. The paper reports the limited-entry result rather than modifying the physical parameters to pass an arbitrary advancement screen.')
table(b,['Source group','Evidence relevance','Transfer limitation'],[['White et al. [1]','Autonomic-healing mechanism','Different formulation; no universal constants'],['McDonald et al. [2]','Observed activation and discharge','UF/solvent system; not PMMA/DCPD'],['Peng et al. [3]','PMMA microcompression mechanics','Different core; original PDF review pending'],['Stajcic et al. [4]','PMMA/DCPD chemistry evidence','Fibres and solvent-containing core'],['Madbouly [5]','DCPD catalyst/rheology dependence','Bulk formulation; no crack-bond calibration']])

b=page();head(b,'3. Mathematical modelling')
head(b,'3.1. Geometry, units and physical inventory')
p(b,'For a spherical capsule with outer diameter D and shell thickness t, valid geometry requires 0 < 2t < D. The cubic-cell expression below uses diameter, rather than radius. It defines a geometric volume fraction only; it is not a homogenization boundary condition or an assertion of a periodic representative volume element (RVE).')
eq(b,'Rᵢ = D/2 − t; Vcore = (4π/3)Rᵢ³; Vshell = (π/6)D³ − Vcore',r'R_i=D/2-t,\quad V_c=\frac{4\pi}{3}R_i^3,\quad V_s=\frac{\pi D^3}{6}-V_c')
eq(b,'L = D[π/(6Vf)]¹ᐟ³; Vcore/Vcapsule = (1 − 2t/D)³',r'L=D\left(\frac{\pi}{6V_f}\right)^{1/3},\qquad \frac{V_c}{V_{cap}}=\left(1-\frac{2t}{D}\right)^3')
p(b,'With the geometry-test inputs D = 180 µm, t = 1.8 µm and Vf = 0.10, L = 312.563825 µm, the core fraction is 0.941192 and the spherical core volume is 2.8740503 × 10⁻¹² m³. The CFD section is two-dimensional. A depth w = 4Rᵢ/3 = 117.6 µm makes its circular inventory equal to the spherical volume, since πRᵢ²w = 4πRᵢ³/3. This accounting choice does not reproduce three-dimensional curvature or hydraulic resistance.')
head(b,'3.2. Isotropic fracture and shell elasticity')
p(b,'For isotropic small-strain elasticity, the mixed-mode energy relation uses a consistent crack-front basis. E′ = E/(1 − ν²) applies to the plane-strain leading field used in the benchmark; plane stress instead uses E′ = E. Mode III contributes through the shear modulus. These expressions are not a mixed-mode damage-evolution law.')
eq(b,'μs = E/[2(1 + ν)]; G = (KⅠ² + KⅡ²)/E′ + KⅢ²/(2μs)',r'\mu_s=\frac{E}{2(1+\nu)},\qquad G=\frac{K_I^2+K_{II}^2}{E^{\prime}}+\frac{K_{III}^2}{2\mu_s}')
p(b,'The intact spherical-shell solution superposes hydrostatic and deviatoric elastic fields with bonded displacement and traction continuity. For its hydrostatic part, uᵣ = cr + d/r² gives σᵣᵣ = 3Kbc − 4μsd/r³ and σθθ = σφφ = 3Kbc + 2μsd/r³, where Kb is the material bulk modulus. The implemented deviatoric field and pressure–volume closure are compared at matching finite-element sample locations. This is a distributed stress comparison, not a mesh-singular peak-stress rupture test.')
head(b,'3.3. Evidence gates')
p(b,'A Weibull hazard could be written Pf = 1 − exp[−∫V(σeff/σ0)ᵐ dV/V0], but σeff, m, σ0 and reference volume require compatible failure observations and a calibrated definition of effective tensile stress. No new Weibull rupture probability is presented here. Likewise, a cohesive or healed-interface model requires independently supported strength and fracture-energy inputs. These gates prevent elastic agreement from being relabelled as capsule activation or healing.')

b=page();head(b,'4. MATLAB methodology and finite-reservoir transport')
p(b,'The retained MATLAB R2026a Update 5 records contain matched analytical/finite-element comparisons, geometric checks and reproducible regression outputs. The historical R2025a results remain historical evidence; the numerical values used in this draft come from the later executed files. The Stage 1 transport increment adds a bounded finite-supply slit kernel and a saturated slit-network solver without changing the original verification baseline.')
p(b,'For a broad rigid slit of aperture h, width w and wetted length x, laminar resistance is 12μx/(wh³). A constant neck resistance Rn gives Q = Δp/[Rn + 12μx/(wh³)] and Q = wh dx/dt. Integrating from x(0)=0 yields a stable quadratic relation. The dimensions of both terms on the right are Pa·s.')
eq(b,'Δp t = (6μ/h²)x² + (whRn)x; 0 ≤ x ≤ min[Lc, V0/(wh)]',r'\Delta p\,t=\frac{6\mu}{h^2}x^2+(whR_n)x,\quad 0\le x\le \min\left(L_c,\frac{V_0}{wh}\right)')
p(b,'The MATLAB implementation uses the cancellation-resistant positive root, explicitly handles zero pressure/supply, and stops the flow when the inventory or domain limit is reached. It assumes vented gas, constant driving pressure, Newtonian viscosity and no curing or inertial delay. The network module enforces continuity through a graph Laplacian using saturated conductances wh³/(12μL). It does not predict moving interfaces in branched cracks.')
table(b,['Executed fixture input','Value (SI)','Interpretation'],[['h; w; Lc','2 × 10⁻⁶; 1 × 10⁻⁴; 1 × 10⁻³ m','Separate mathematical benchmark'],['μ; Δp','0.004 Pa·s; 16,000 Pa','Assigned test values'],['Rn; V0','1 × 10¹² Pa·s/m³; 1 × 10⁻¹⁴ m³','Finite supply and neck'],['Supply-limited length','50 µm','V0/(wh), not a CFD prediction'],['Computed stop time','0.000938125 s','Executed MATLAB result']])
table(b,['Time (s)','Front (µm)','Filled (m³)','Remaining (m³)'],[[f'{r["time_s"]:g}',f'{r["front_m"]*1e6:.6g}',f'{r["filled_m3"]:.6g}',f'{r["remaining_m3"]:.6g}'] for r in M['finite_fixture']])
p(b,'Eight new MATLAB tests and five legacy capillary tests passed in the retained execution. The portable suite reports 86 passed tests, with two optimizer tests explicitly excluded. The independent Python checks reported by the Stage 1 audit provide an additional implementation check. These tests verify equations, bounds and software contracts; none is an experiment on the target material.')

b=page();head(b,'5. ANSYS Structural methodology')
p(b,'The fixed-crack verification fixture is a cylinder of radius 1 mm and depth 2 mm with a radial crack and straight axial crack front. It contains no capsule. The material is isotropic with E = 3.4 GPa and ν = 0.35. Exact leading-field displacements are applied to the outer cylindrical boundary and both end faces. Each active stress-intensity component is 0.4213 MPa√m. This deliberately controlled boundary-value problem tests the solver/extraction chain rather than a finite-specimen geometry factor.')
p(b,'Three genuine three-dimensional SOLID185 meshes contain 768, 6,144 and 20,736 elements. Mode III is therefore an antiplane response in a 3D solid, not an ordinary 2D plane-strain substitution. ANSYS interaction-integral/CINT outputs are reduced at the central crack-front node over contours 3–6. The native input, output and result files are retained alongside PyDPF field exports and MATLAB reductions. Four additional solves cover I+II, I+III, II+III and I+II+III at one mesh level each.')
fig(b,'S03_crack_tip_mesh',6.2)
p(b,'High axial aspect ratios are preserved as solver warnings and restrict use of the meshes outside this z-invariant fixture. No propagation, cohesive-zone softening, matrix–shell separation or capsule-shell rupture was activated in these runs. The stress maps use corrected element-coordinate mapping from the figures_v2 provenance package; the superseded figure set was excluded. Force equilibrium is evaluated as the norm of the sum of boundary reactions divided by the sum of individual reaction norms.')

b=page();head(b,'6. Structural results and analytical comparison')
table(b,['Pure mode, finest mesh','Normalized K error (%)','J error (%)'],[[r['family'],f'{r["K_max_normalized_error"]*100:.6f}',f'{r["J_relative_error"]*100:.6f}'] for r in C['fracture'] if r['family'] in ['I','II','III'] and r['mesh_level']==2])
p(b,'The finest pure-mode results reproduce the imposed singular-field intensities to below 0.18% in the reported K metric. For opening and sliding, the analytical energy is 45.8090 J/m² per active component; the antiplane expression uses the shear modulus instead. The largest normalized reaction imbalance across the reported comparisons is 5.915 × 10⁻¹⁵. Such near-machine-precision equilibrium is a useful implementation check, but it does not measure physical modelling error.')
fig(b,'S07_crack_mode_stresses',6.4)
p(b,'The signed stress fields are extracted from the mid-thickness adjacent element layer on undeformed coordinates. Different stress components require separate colour scales and units. Crack-tip element means are not failure loads. The one-mesh mixed-mode results confirm linear superposition within the imposed benchmark but cannot establish mixed-mode mesh convergence or crack-path prediction. No numerical result in this section demonstrates capsule rupture.')
p(b,'The maximum normalized K discrepancy and the J discrepancy answer different questions. In particular, decreasing J error does not prove that all local stress fields are converged. The inherited five-percent software criterion is retained in the historical audit, but it is not adopted here as an experimentally justified publication threshold.')

b=page();head(b,'7. Intact spherical core–shell stress analysis')
p(b,'The separate bonded capsule-cell benchmark uses outer radius 20.14 µm, inner radius 17.76 µm and shell thickness 2.38 µm. Its diameter is 40.28 µm, distinct from the 180 µm CFD demonstration. Shell E = 3.12 GPa and ν = 0.37, matrix E = 3.4 GPa and ν = 0.35, and liquid-core bulk modulus 1.5 GPa are conditional verification inputs. The PMMA modulus provenance does not make the entire fixture a measured target formulation. The finite cell is axisymmetric and is not a periodic homogenization RVE.')
fig(b,'S02_S03_S06_intact_shell',6.3)
table(b,['Mesh level','Displacement L2 error (%)','Stress RMS error (%)','Core-pressure error (%)'],[[str(v['meshLevel']),f'{v["displacementRelativeL2"]*100:.6f}',f'{v["stressCentroidRelativeRMS"]*100:.6f}',f'{v["pressureRelativeError"]*100:.6f}'] for v in C['shell']['capsuleComparisons']])
p(b,'The finest comparison gives a displacement L2 discrepancy of 0.002572%, a stress-tensor RMS discrepancy of 0.009794% and a core-pressure discrepancy of 0.001617%. These are matched-field numerical comparisons. They support the elastic implementation under its prescribed assumptions, but not a calibrated rupture criterion or a thin-shell approximation for arbitrary crack contact.')
p(b,'The analytical core gauge pressure is approximately −7.317 MPa. Initial absolute pressure and a cavitation criterion have not been established. A liquid subjected to that state may violate the assumed intact linear bulk response. Accordingly, excellent mathematical agreement is reported together with an unresolved physical-admissibility gate. This pressure limitation prevents presenting the benchmark as a demonstrated mechanically attainable capsule loading state.')

b=page();head(b,'8. ANSYS Fluent methodology')
p(b,'CFD01 is a separate fixed-wall, finite-inventory demonstration. The 2D fluid domain consists only of the circular core cavity, a prescribed right shell opening, a 200 µm-long crack of nominal aperture 10 µm, and a prescribed 20 µm-wide left gas-access opening. Matrix and shell boundaries are represented geometrically; the entire epoxy rectangle is not a fluid region. Rupture topology was prescribed and was not transferred from a Mechanical failure calculation.')
table(b,['Property or setting','Recorded value','Evidence status'],[['Outer diameter; shell thickness','180 µm; 1.8 µm','Geometry demonstration defaults'],['Crack aperture; effective depth','10 µm; 117.6 µm','Prescribed; 2D inventory convention'],['Liquid density; dynamic viscosity','970 kg/m³; 0.004 Pa·s','Assigned hydrodynamic fixture'],['Surface tension; intended angle','0.032 N/m; 60°','Assigned; not target wetting measurements'],['Phases and walls','Air/liquid VOF; fixed no-slip walls','Native case setup'],['Boundary liquid supply','No liquid inlet; gas-only backflow','Native report definitions retained'],['L0; L1 time step','25 ns; 5 ns','Different meshes; not isolated spatial study']])
fig(b,'P04_native_geometry_mesh',6.4)
p(b,'The pressure-based transient laminar calculation uses Fluent 2026 R1 in double precision on CPU. Native setup snapshots retain the surface-tension, wall-adhesion, interface and solution settings. At initialization the core alone contains liquid; the openings and crack contain gas. The initial mesh-integrated liquid volume is 2.874008575 × 10⁻¹² m³, approximately 0.00145% below the analytic sphere-equivalent inventory because of discretized geometry and initialization. Native data, fields and transcripts are retained at multiple physical times.')

b=page();head(b,'9. Fluent results: limited entry and inventory')
fig(b,'P05_native_VOF_neck',6.25)
p(b,'The completed L0 run advances 1,200 steps at 25 ns to 30 µs and retains 31 field states, including the initial condition. Liquid enters the prescribed opening, but substantial crack filling is not demonstrated. At 30 µs, the centroid-classified crack liquid volume is 2.0643822 × 10⁻¹⁵ m³. Dividing by the defined crack area wh gives 1.755427 µm of fully filled equivalent length; dividing by the complete 200 µm crack volume gives 0.877248%. The farthest α ≥ 0.5 cell centre lies 3.061635 µm beyond the outer capsule radius. These metrics must not be interchanged.')
fig(b,'P07_inventory_and_front',6.25)
p(b,'Core depletion is 4.3157665 × 10⁻¹⁵ m³, or approximately 0.1502% of the initial liquid inventory. Of that amount, 2.2513843 × 10⁻¹⁵ m³ is assigned to the other openings, including the prescribed gas-access region. Thus loss from the core is not synonymous with useful delivery into the crack. The largest absolute global inventory change is about 1.23 × 10⁻¹² of the initial value, consistent with the recorded zero net external liquid supply. The original 4 µm equivalent-entry screen remains failed.')

b=page();head(b,'10. Quantitative root-cause investigation')
fig(b,'P06_native_pressure_speed_VOF',6.35)
p(b,'A new reduction independently integrates the actual triangular cells. Clipping every triangle at the crack boundary x = 90 µm, rather than classifying its full area by its centre, gives 1.9865741 × 10⁻¹⁵ m³ at 30 µs: 3.769% below the historical crack-inventory estimate. This calculation treats the saved α as cell-constant and does not reconstruct an unresolved subcell interface. Its equivalent length is approximately 1.6893 µm. The correction changes the reported metric but cannot explain the much larger difference between L0 and the refined diagnostic.')
p(b,'Phase-area-weighted pressure diagnostics use explicitly defined regions. At 30 µs the circular-core liquid mean is −1,772.02 Pa and the crack-gas mean is −4.52 Pa. In near-opening slices, the core-liquid mean for 80 ≤ x < 88.2 µm and |y| ≤ 5 µm is −1,728.65 Pa, while the gas mean for 90 ≤ x < 100 µm is −23.25 Pa. These spatial means include different phases and interfacial geometry. They are not an effective pressure drop divided by a measured liquid throughput, nor a pointwise Laplace-jump measurement.')
p(b,'For a fully wetted ideal 10 µm slit, 2γ cosθ/h = 3,200 Pa. A uniform 1.8 µm-long neck of the same aperture would have resistance approximately 7.35 × 10¹¹ Pa·s/m³. This is only a scale estimate: entrance curvature, partially wetted cross-section, contact-line pinning and local discretization invalidate treating it as the measured neck resistance. Neither pressure means nor a localized speed maximum establish net liquid delivery.')
p(b,'Native phase-resolved face flux through the rupture neck remains unavailable in the exported cell fields. Two bounded read-only requests were blocked by the existing Windows heavy-solver lock before Fluent launch. The safeguard was preserved. Consequently, no inventory derivative is mislabelled as native face flux, and no conclusive hydraulic/pinning root cause is claimed. The retained wall value is π/3; intended 60° was not changed. A setting-specific state_with_units readback remains required before concluding that a units defect exists.')

b=page();head(b,'11. Numerical verification and remaining tests')
fig(b,'P08_CFD_numerical_sensitivity',6.35)
p(b,'At 10 µs, the completed L0 and L1 records contain 6.13659 × 10⁻¹⁶ and 2.67385 × 10⁻¹⁷ m³ of crack liquid, respectively. Grid, time step and partition changed in that comparison; it is therefore a combined diagnostic, not controlled spatial convergence. For the same L1 mesh and two CPUs, 5 ns and 7.5 ns give 1.5237004 × 10⁻¹⁷ and 1.5259921 × 10⁻¹⁷ m³ at 9 µs, a relative difference of 0.150410%. Two time steps do not establish observed order, an asymptotic regime or GCI.')
fig(b,'P03_structural_mesh_errors',6.15)
p(b,'The later L1 continuation CFD01_L1_A04 was intended to reach 16 µs but stopped at step 2340 for nonlinear nonconvergence. Its last saved state is step 2320 at 11.6 µs. It is a failed continuation, not a completed convergence level. A defensible next study must compare meshes at identical time step, physical end time and solver controls; the temporal sequence must separately fix the mesh. Interface treatment, curvature evaluation and contact-line assumptions should then be varied one at a time, retaining physical properties.')
p(b,'The ideal planar Washburn relation x² = hγcosθ t/(3μ) follows from slit Poiseuille flow, a static wetting angle and constant reservoir pressure [6]. It predicts 20 µm at 30 µs for this assigned fluid. This is a separate ideal reference, not the exact solution of the cavity/neck/vent problem and not evidence that Fluent is necessarily wrong. Surface-force discretization [7], finite inventory, dynamic wetting and gas geometry require independent assessment. Global mass conservation is necessary but insufficient to establish transport accuracy.')

b=page();head(b,'12. Limitations and conclusions')
p(b,'The local audit identifies 39 publication records and text derivatives, but only seven recovered original PDFs in the audited subset. The draft therefore does not claim a complete, original-page review of 39 papers. Paper applicability is formulation-specific; PMMA/n-octadecane capsules, PMMA/DCPD fibres and UF/epoxy solvent capsules are not interchangeable target materials. No measured target wetting law, shell-failure population, catalyst formulation or healed-interface law has been established.')
p(b,'The work demonstrates genuine, reproducible elastic cross-verification for fixed cracks and an intact capsule, plus an executed finite-cavity VOF diagnostic. It does not demonstrate crack growth, shell rupture, coupled Mechanical-to-Fluent geometry transfer, curing or mechanical recovery. The principal transport finding is limited entry with unresolved spatial sensitivity. The 4 µm screen remains failed; its value is a historical screening choice, not a physically guaranteed attainable target. No physical-parameter tuning was used to improve it.')
p(b,'Before predictive claims, the priorities are native neck face-flux readback, units-aware wall-angle verification, controlled spatial/time studies and compatible experimental measurements. Experimental validation is not established. The professor-review value of the present draft is the transparent separation of verified computation, conditional modelling and missing physical evidence.')
head(b,'Data availability and reproducibility')
p(b,'All reported numerical values map to the accompanying RESULT_EVIDENCE_LEDGER.csv and comparison workbook. Native cases remain in the existing project; the paper package contains source hashes, reduction scripts, figures and run identifiers. No raw solver evidence was overwritten. Author affiliation, funding and author-contribution declarations require the researcher’s confirmation before submission. This is a review draft, not a submission-ready claim of validated healing.')
head(b,'References')
refs=[
'[1] White SR et al. Autonomic healing of polymer composites. Nature 409, 794–797 (2001). doi:10.1038/35057232. Mechanistic background; original full text not newly re-reviewed here.',
'[2] McDonald SA, Coban SB, Sottos NR, Withers PJ. Tracking capsule activation and crack healing in a microcapsule-based self-healing polymer. Scientific Reports 9, 17773 (2019). doi:10.1038/s41598-019-54242-7.',
'[3] Peng G, Sun Y, Dou G, Hu Y, Jiang W, Zhang T. Microcompression Method for Determining the Size-Dependent Elastic Properties of PMMA Microcapsules Containing n-Octadecane. Langmuir 36, 5176–5185 (2020). doi:10.1021/acs.langmuir.0c00399. Quantitative extraction provisional; original source-page review pending.',
'[4] Stajcic I et al. Poly(Methyl Methacrylate)-Based Core-Shell Electrospun Fibers: Structural and Morphological Analysis. Coatings 15, 727 (2025). doi:10.3390/coatings15060727.',
'[5] Madbouly S, Doll SR, Boomer KD, Swanberg DJ. Influence of Grubbs Catalyst Concentration on the Rheokinetics, Mechanical, and Thermomechanical Properties of Dicyclopentadiene-Based Networks. ACS Omega 10, 63359–63368 (2025). doi:10.1021/acsomega.5c09864.',
'[6] Washburn EW. The Dynamics of Capillary Flow. Physical Review 17, 273–283 (1921). doi:10.1103/PhysRev.17.273. The planar-slit adaptation is derived in this manuscript.',
'[7] Brackbill JU, Kothe DB, Zemach C. A continuum method for modeling surface tension. Journal of Computational Physics 100, 335–354 (1992). doi:10.1016/0021-9991(92)90240-Y.',
'[8] Ansys. PyFluent documentation: Physical quantities and units. https://fluent.docs.pyansys.com/version/stable/user_guide/units.html. API interpretation checked against installed source; specific wall-angle readback pending.'
]
for s in refs:p(b,s)

figmeta={v['id']:v for v in json.loads((P/'FIGURE_PROVENANCE.json').read_text())}
doc=Document();sec=doc.sections[0];sec.page_width=Inches(8.5);sec.page_height=Inches(11);sec.top_margin=Inches(.65);sec.bottom_margin=Inches(.6);sec.left_margin=sec.right_margin=Inches(.8)
normal=doc.styles['Normal'];normal.font.name='Times New Roman';normal.font.size=Pt(11);normal.paragraph_format.space_after=Pt(6);normal.paragraph_format.line_spacing=1.03
for sty in ['Heading 1','Heading 2','Title']:
 st=doc.styles[sty];st.font.name='Times New Roman';st.font.color.rgb=RGBColor(0,0,0)
doc.styles['Heading 1'].font.size=Pt(13);doc.styles['Heading 1'].paragraph_format.space_before=Pt(6);doc.styles['Heading 1'].paragraph_format.space_after=Pt(6)
doc.styles['Title'].font.size=Pt(17);doc.styles['Title'].font.bold=True
hdr=sec.header.paragraphs[0];hdr.text='SELF-HEALING COMPOSITES  |  PROFESSOR-REVIEW DRAFT';hdr.style='Caption';hdr.runs[0].font.size=Pt(8)
footer=sec.footer.paragraphs[0];footer.alignment=WD_ALIGN_PARAGRAPH.RIGHT;footer.add_run('Evidence package v20261116_01  •  ')
fld=OxmlElement('w:fldSimple');fld.set(qn('w:instr'),'PAGE');footer._p.append(fld)
tex=[r'\documentclass[11pt,letterpaper]{article}',r'\usepackage[margin=0.8in]{geometry}',r'\usepackage{graphicx,amsmath,amssymb,booktabs,tabularx,hyperref}',r'\usepackage[T1]{fontenc}',r'\usepackage[utf8]{inputenc}',r'\setlength{\parindent}{0pt}\setlength{\parskip}{5pt}',r'\begin{document}']
def esc(s):
 pairs={'\\':r'\textbackslash{}','&':r'\&','%':r'\%','_':r'\_','#':r'\#','{':r'\{','}':r'\}','$':r'\$','µ':r'$\mu$','ν':r'$\nu$','α':r'$\alpha$','θ':r'$\theta$','π':r'$\pi$','μ':r'$\mu$','Δ':r'$\Delta$','≥':r'$\ge$','≤':r'$\le$','×':r'$\times$','−':'-','⁻':'-','¹':'1','²':'2','³':'3','√':r'$\sqrt{}$','ᵢ':'i','ᵣ':'r','θ':'theta','φ':'phi','σ':r'$\sigma$','°':r'$^{\circ}$','′':"'",'Ⅰ':'I','Ⅱ':'II','Ⅲ':'III','ᵐ':'m','ᐟ':'/'}
 return ''.join(pairs.get(c,c) for c in s)
counter=0
for pi,blocks in enumerate(pages):
 if pi:doc.add_page_break();tex.append(r'\clearpage')
 for block in blocks:
  kind=block[0]
  if kind=='title':doc.add_paragraph(block[1],'Title');tex.append(r'\begin{center}{\Large\bfseries '+esc(block[1])+r'}\end{center}')
  elif kind=='h':doc.add_heading(block[1],1);tex.append(r'\section*{'+esc(block[1])+'}')
  elif kind=='p':
   para=doc.add_paragraph(block[1]);para.paragraph_format.widow_control=True
   if pi==11 and block[1].startswith('['):
    for run in para.runs:run.font.size=Pt(9)
    para.paragraph_format.space_after=Pt(3)
   tex.append(esc(block[1])+'\n')
  elif kind=='eq':
   para=doc.add_paragraph();para.alignment=WD_ALIGN_PARAGRAPH.CENTER
   om=OxmlElement('m:oMath');mr=OxmlElement('m:r');mt=OxmlElement('m:t');mt.text=block[1];mr.append(mt);om.append(mr);para._p.append(om)
   tex.append(r'\['+block[2]+r'\]')
  elif kind=='table':
   tb=doc.add_table(rows=1,cols=len(block[1]));tb.style='Light Shading Accent 1'
   for cell,st in zip(tb.rows[0].cells,block[1]):cell.text=st
   for row in block[2]:
    for cell,st in zip(tb.add_row().cells,row):cell.text=str(st)
   for ri,row in enumerate(tb.rows):
    for cell in row.cells:
     for para in cell.paragraphs:
      para.paragraph_format.space_after=Pt(3);para.paragraph_format.space_before=Pt(2)
      for run in para.runs:run.font.size=Pt(9);run.font.bold=ri==0
   doc.add_paragraph().paragraph_format.space_after=Pt(1)
   cols='|'+'|'.join(['X']*len(block[1]))+'|';tex.append(r'\begin{tabularx}{\linewidth}{'+cols+'}'+r'\hline')
   for row in [block[1]]+block[2]:tex.append(' & '.join(esc(str(v)) for v in row)+r'\\\hline')
   tex.append(r'\end{tabularx}')
  elif kind=='fig':
   counter+=1;name=block[1];meta=figmeta[name]
   para=doc.add_paragraph();para.alignment=WD_ALIGN_PARAGRAPH.CENTER;para.paragraph_format.space_after=Pt(3);para.add_run().add_picture(str(P/(name+'.png')),width=Inches(block[2]));para.paragraph_format.keep_with_next=True
   cp=doc.add_paragraph(f'Figure {counter}. '+meta['caption']);cp.paragraph_format.space_after=Pt(5)
   for run in cp.runs:run.font.size=Pt(8)
   tex.append(r'\begin{center}\includegraphics[width=\linewidth]{RESEARCH_FIGURES/'+name+r'.png}\\{\small Figure '+str(counter)+'. '+esc(meta['caption'])+r'}\end{center}')
doc.core_properties.title=TITLE;doc.core_properties.subject='Professor-review draft; experimental validation not established';doc.core_properties.author='Vasanth'
doc.save(O/'DRAFT_RESEARCH_PAPER.docx');tex.append(r'\end{document}');(O/'DRAFT_RESEARCH_PAPER.tex').write_text('\n'.join(tex),encoding='utf-8');(O/'MANUSCRIPT_CONTENT.json').write_text(json.dumps(pages,indent=2,ensure_ascii=False));print('DOCX/TEX authored',len(pages),'planned pages',counter,'figures')

missing='''# Missing experimental validation

Execution: paper_draft_v20261116_01. Date: 2026-11-16. MATLAB R2026a Update 5 / Fluent 2026 R1 are source-run versions. Inputs: inherited uncalibrated verification fixtures.

No independent experimental validation is established.

- Target PMMA-shell failure distribution, elastic/rate/temperature response and thickness population: OPEN. PMMA/n-octadecane microcompression cannot establish PMMA/DCPD rupture.
- Matrix/interface fracture strength and energies, crack penetration versus debonding: OPEN. Fixed-crack elasticity is not propagation.
- Target liquid grade, viscosity, surface tension and contact-angle/hysteresis measurements: OPEN. CFD inputs are assigned demonstration values.
- Approved catalyst identity/location/loading, DSC/FTIR conversion and rheological gelation data: OPEN. Bulk DCPD literature is not an approved encapsulated formulation.
- Virgin/damaged/healed matched fracture or stiffness data in each intended mode: OPEN. Liquid filling is not mechanical recovery.
- Independent calibration/validation split and measurement uncertainty: OPEN.

Do not fit and validate on the same measurements. Do not report a predicted rupture, cure or recovery without compatible evidence and formulation approval.
'''
(O/'MISSING_EXPERIMENTAL_VALIDATION.md').write_text(missing)
root='''# Fluent root-cause results — unresolved, quantified

Run: paper_draft_v20261116_01; 2026-11-16. Source: native Fluent 2026 R1 CFD01_L0_A07, L1_A01, L1_A02. Original values and files preserved. No physical parameter changed.

## Current solver and safeguard
The queued L1_A04 continuation is STOPPED_REQUIRES_REVIEW. Step 2340 failed nonlinear convergence; latest saved state 2320 at 11.6 us. It did not reach the planned 16 us. Two new zero-iteration readback requests were blocked before launch by the existing Windows `heavy-solver.lock` byte lock (PermissionError). No lock was bypassed or unrelated process stopped. Prefect flow completion for the diagnostic wrapper does NOT mean the scientific readback succeeded: inspect its RESULT.json, which states FAILED_READBACK. Native face-flux and units-aware angle readback remain BLOCKED.

## Quantitative checks completed
- All 31 source NPZ and corresponding native DAT hashes checked against history; global inventory independently reconstructed as sum(alpha*cell area*effective depth).
- Historical centroid crack volume at 30 us: 2.0643822063e-15 m3. Independent exact triangle clipping at x=90 um gives 1.9865741287e-15 m3 (-3.7691%). This is a cell-constant alpha integration, not geometric interface reconstruction.
- Core depletion splits between crack liquid and other openings; the left gas-access opening can receive liquid. Gas-access design is prescribed and is not evidence that a real capsule vents this way.
- Core-liquid mean pressure -1772.018 Pa, crack-gas mean -4.516 Pa. Near-neck liquid slice -1728.652 Pa versus near-neck gas slice -23.246 Pa. These phase/area-weighted means are not a local curvature pressure jump and do not define hydraulic resistance.
- Ideal 10 um slit capillary scale 3200 Pa; uniform 1.8 um neck resistance estimate 7.347e11 Pa s/m3. Both are separate fully-wetted ideal estimates, not measured face-flux resistance.
- Same L1 grid/2CPU 5 vs 7.5 ns: 0.150410% crack-inventory difference at 9 us. Only two levels: no asymptotic/GCI claim.
- L0 versus L1 differs in grid, dt and partition: large diagnostic difference, NOT an isolated spatial convergence study. Controlled spatial convergence remains unexecuted.

## Cause-by-cause disposition
| Candidate | Finding | Remaining discriminant |
|---|---|---|
| Neck hydraulic resistance | Scale estimated only; actual face flux absent | Native phase-2 face mass flow through an oriented neck face set and local pressure sampling |
| Aperture | 10 um nominal, triangulated topology preserved | Measure local wall-normal widths and resolution in matched meshes |
| Contact angle / units | Stored pi/3 consistent with intended 60-degree Settings SI interpretation; not changed | Native setting.state_with_units() and phase convention verification |
| Surface tension / curvature | 0.032 N/m preserved; pressure/speed/VOF plots exported | Static meniscus pressure-jump benchmark, balanced-force/curvature test one numerical control at a time |
| Gas access | Explicit 20 um vent and gas-only backflow; other-opening inventory quantified | Gas flux/pressure histories; assess physical venting validity |
| Interface pinning | Limited entry and localized speed do not establish cause | Contact-line tracking, native phase face flux and separately controlled refinement |
| VOF resolution/diffusion | Large combined grid/time sensitivity | Same dt/partition/end-time spatial study; document cell widths and interface thickness |
| Boundary pressures/velocities | Fixed walls, no unlimited liquid inlet; phase backflow zero | Native BC units/phase readback after lock available |
| Fluid properties | 970 kg/m3, .004 Pa s, .032 N/m assigned fixture | Target formulation measurements; do not tune to pass |
| Regional inventory | 3.77% centroid/clipping bias quantified | Spatially refined region-cut integration/native zone validation |

## Actual flux requirement remains open
INVENTORY_RATE_NOT_FACE_FLUX.csv contains a finite difference of regional inventories solely as a diagnostic. It is not face flux and is NOT used to claim measured neck transport. No native face-flux plot is fabricated. An internal mesh-face cut must have a consistent orientation and phase-resolved flux; mixture mass flux multiplied by a cell alpha is not automatically Fluent's transported phase flux.

## Controlled studies to execute after the existing slot is available
1. Read-only case/data: verify physical time, angle.value.state_with_units(), phase names, wall/outlet settings and supported phase face-flux fields. Write only into a new inspection directory.
2. Integrate phase-2 face mass flux on an oriented neck section; compare signed cumulative transport with clipped crack inventory and external liquid boundary flux. Retain kg/(m s) versus kg/s distinction for 2D depth conventions.
3. Freeze original physical parameters, time step 5 ns, CPU count and schemes. Compare L1 and one finer neck/interface mesh at common 9 us physical time. Do not reinterpret existing combined runs as this study.
4. Freeze the selected mesh; add a third time-step level only after failed-continuation stability is understood. Assess nonlinear convergence before time-step accuracy.
5. Test one interface/curvature/contact-line numerical assumption at a time; preserve the original 60-degree intended value, viscosity and geometry.

Conclusion: the 4 um screen still fails. Neither its physical attainability nor a unique root cause is established. The draft manuscript is deliverable without changing this status.
'''
(D/'FLUENT_ROOT_CAUSE_REPORT.md').write_text(root)
print('Reports saved')
