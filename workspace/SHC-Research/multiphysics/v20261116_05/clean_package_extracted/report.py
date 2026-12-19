import json,csv,re,sys,platform,importlib.metadata as metadata
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from common import HERE,ROOT,PRIOR,sha,save,utc
def main():
    s=json.loads((HERE/'J_SUMMARY.json').read_text());fine=[r for r in s if r['level']==2]
    energy=json.loads((HERE/'ENERGY_RELEASE_CHECK.json').read_text());gate=json.loads((HERE/'FRACTURE_ADMISSION.json').read_text())
    meta='Execution stage5_20261116_05;2026-11-16. Python'+platform.python_version()+'; NumPy'+np.__version__+'; native MAPDL2026R1 Build26.1 Academic Research. Inputs: criteria.json, per-export manifest.json, native decks and source SHA256. All reported fracture results are numerical, not experimental.\n\n'
    table='|Mode family|G reference N/m|Independent J mean N/m|Max reference error %|Domain spread %|Fine/middle change %|\n|---|---:|---:|---:|---:|---:|\n'
    for r in fine:table+=f"|{r['family']}|{r['G_reference_N_m']:.9g}|{r['J_mean_N_m']:.9g}|{100*r['max_reference_error']:.6g}|{100*r['domain_spread_max']:.6g}|{100*r['fine_middle_change']:.6g}|\n"
    (HERE/'INDEPENDENT_DOMAIN_J_METHOD.md').write_text('''# Independently implemented domain J

'''+meta+'''Scope: homogeneous stationary small-strain isotropic elasticity; no inertia, body forces, eigenstrain, thermal strain, contact, plasticity or heterogeneous constitutive interfaces. Only straight planar crack fronts and supported SOLID185 HEX8/prism topology are admitted. Curved fronts and other families are explicitly rejected, not approximated silently.

Let G_ki=du_k/dx_i, epsilon=(G+G^T)/2, sigma=lambda tr(epsilon)I+2mu epsilon, W=0.5 sigma:epsilon. Define P_ij=W delta_ij-G_ki sigma_kj. For constant unit extension e, J_h=-[integral_V e_i P_ij q_,j dV]/L_h. Coordinates use extensionX, normalY, frontZ. Reversing extension reverses the signed configurational force. The stationary free-face surface term vanishes for this planar traction-free crack and tangential extension; this simplification is not valid for pressure/contact-loaded faces.

HEX8 shape functions are N_a=(1+s_ax xi)(1+s_ay eta)(1+s_az zeta)/8. The implementation differentiates these functions, computes dx/dxi and its positive determinant, then dN/dx. Displacements come exclusively from actual native RST solutions. Strain, stress and W are independently reconstructed at2x2x2,3x3x3 and4x4x4 Gaussian points. No analytical stress or native K/J enters the integrand. Degenerate straight wedges are supported only in the recorded repeated-node pattern; other degenerations are rejected. Their interpolant is not claimed identical to the enhanced native internal-strain formulation.

q_a=f(rho_a)h(s_a) is defined at real nodes. f=1 inside125um and decreases linearly to0 at250/500/750um. h is a piecewise linear hat at an interior crack-front node, zero at its two neighboring front nodes. L_h=integral_front h ds=(left_length+right_length)/2. Thus the result is a localized front-hat average, not an arbitrary whole-front volume integral or an exact point value. Nodal interpolation also differentiates q in the front direction; that term is retained. A nodal hat is positive at its central front node and integrates to the normalization exactly.

Selected elements are the q-support union on actual connectivity. Face-adjacency checks establish connected support; nonmanifold faces fail. Material1, straight ordered front, orthogonal axes, positive Gaussian Jacobians and vanishing q on external noncrack boundaries are checked. Crack-face duplicates remain distinct. These domains are independent constructions, never labelled native CINT members. Every domain stores element IDs, q-node values, normalization, Gaussian order and signed per-element N/m contributions. Per-order element volumes/quality/energy are CSV; derived full quadrature tensors are stored locally and indexed if excluded from the ZIP. Shapes/Gauss weights and q/geometry reproduce physical weights exactly.

Dimensional check: [P]=Pa, [grad q]=1/m, [dV]=m3, [L_h]=m, hence [J]=Pa m=N/m=J/m2. Native/reference K uses Pa sqrt(m). For this plane-strain leading-field reference, G=[(1-nu2)(KI2+KII2)+(1+nu)KIII2]/E. It is not a heterogeneous or free-surface-end law.

Stage4 enhanced internal modes are user-inaccessible. Their fields are not invented. Stored native ENS/EEL are retained as element-node records, not mislabeled Gauss outputs. Independent nodal-interpolant energy and annular stress means are compared with native ENG/ETABLE, and their discrepancies are explicitly included in admission. The ENG energy schema was checked against a new native ETABLE SENE/VOLU export, with exact stored-value agreement.

Prospective tolerances and rationales are recorded in criteria.json before J evaluation. There are no fitted calibration values in this implementation. It is an independent postprocessor sharing the FE solution with native CINT, not a second physical experiment.

Primary formulation checks: [INL MOOSE fracture-integral theory](https://mooseframework.inl.gov/modules/solid_mechanics/FractureIntegrals.html) and [JIntegral implementation](https://mooseframework.inl.gov/docs/doxygen/modules/JIntegral_8C_source.html) support volume localization and segment normalization. [ANSYS2026R1 fracture guide](https://ansyshelp.ansys.com/public/Views/Secured/corp/v261/en/ans_frac/Hlp_G_STR10_2.html) explains domain restrictions. [SOLID185 reference](https://ansyshelp.ansys.com/public/Views/Secured/corp/v261/en/ans_elem/Hlp_E_SOLID185.html) identifies enhanced internal modes. This source code was written independently, not copied from MOOSE.
''',encoding='utf-8')
    (HERE/'J_MESH_CONVERGENCE_REPORT.md').write_text('# Mesh/domain/quadrature study\n\n'+meta+table+'\n540 independent integrals were evaluated over twelve Stage4 native conditions: four loading families x three meshes x three physical q domains x sampled interior front hats x three Gaussian orders. See full INDEPENDENT_DOMAIN_J_RESULTS.csv and180 order4 comparisons in J_CONTOUR_AND_FRONT_DISTRIBUTIONS.csv. The central domain is not forced equal to native contour3/4/5; their comparison checks the same path-independent quantity, not membership identity.\n\nReference errors decrease from coarse to fine for all independent-J families. Finest-middle changes are small and accompanied by reference agreement, domain stability and separate quadrature tests; no asymptotic convergence rate is inferred. Maximum fine4-vs3 Gaussian change='+str(max(r['quadrature_4_vs_3_max'] for r in fine))+'. Endpoints are excluded; each reported value is a front-hat average. Prescribed analytical displacement BCs mean reference and FE boundary construction are linked.\n\nThe additional plane-strain energy branch uses uniform radial spacing,40um depth,UZ constrained at every node and fixed outer displacements. It adds81 independent domain evaluations across three base meshes; its changed geometry/BCs are separately labelled and not merged into the Stage4 table. Energy-based agreement is reported separately.\n',encoding='utf-8')
    e=energy['checks'][-1]
    (HERE/'ENERGY_RELEASE_CROSSCHECK.md').write_text('# Independent potential-energy perturbation\n\n'+meta+'''Eleven actual new3D native MAPDL solves: three meshes each at crack-tip shifts0,+2um,-2um, plus fine+1um,-1um. The outer cylindrical coordinates and prescribed displacements are identical between perturbations. The crack advances by a smooth interior mesh mapping that is zero before the outer boundary; no physical shell/capsule growth is asserted. UZ=0 throughout supplies a controlled plane-strain problem following the documented VM2563D strategy, without claiming the full VM2563D deck was run.

Control: fixed displacements, no applied-force/traction work. Pi=U. Therefore G=-(U_plus-U_minus)/(2 delta_a B), B=40um. Reaction work is not subtracted from prescribed-displacement Pi. The separate linear identity0.5 R.u=U is verified against native SENE. Native ETABLE SENE values agree exactly with the reader's stored ENG energy values. Mesh coordinates, input decks, native RST/DB, energies, displacements and warnings remain preserved. No stress/reference values substitute for the solved perturbations.

'''+json.dumps(energy,indent=2)+f'\n\nFine energy-release G={e["energy_release_G_N_m"]:.9g} N/m; independently integrated J={e["independent_J_mean_N_m"]:.9g} N/m; difference={100*e["G_vs_J_error"]:.6g}%. Half-step change={100*e["half_step_change"]:.6g}%. The coverage is ModeI; no energy-perturbation validation is claimed for ModeII/III or a heterogeneous capsule.\n',encoding='utf-8')
    official=(HERE/'official_VM256_2D_SET_A02/official_values.txt').read_text()
    (HERE/'NATIVE_CINT_ROOT_CAUSE_REPORT.md').write_text('# Native CINT diagnosis\n\n'+meta+'''Finding: empty activated-element listings do NOT demonstrate invalid native J. Corrected official VM2562D and the homogeneous3D solves return nonzero fracture values that agree with appropriate references and independently integrated FE fields, while their member-list output remains headers only. Exact internal domain identity remains UNPROVED.

New reproducible state finding: the release-matched official2D input subset, regenerated with documented _GEOMGEN=1, entered POST1 without SET. It produced four no-crack-tip-data warnings and zero K/J/MF/TS. That attempt is REJECTED as fracture evidence despite process exit0. A fresh identical solve with only SET,LAST inserted after POST1 returns the expected nonzero values below and retains just the original solid-model/FE-boundary warning. This is a diagnosed POST1 result-loading issue for that attempt, not proof that it caused Stage4 empty element lists: Stage4 already used SET,LAST.

'''+official+'''
The2D diagnostic uses the official psi/inch convention; it is deliberately separate from SI production data. Relative to the official targets K=1 and J=0.303e-7, corrected values agree. The full official3D branches contain SHPP,OFF; they were not executed. No shape guard was disabled. Only the2D branch was run, not claimed a complete official3D verification.

Hypothesis audit:

* Syntax: documented CTNC/NORM/EDIR/NCON/UMM/LIST syntax was checked against release261; no unsupported invented commands were used. CTNC on a planar front is appropriate; the internally listed extension component matching FRONT is not alone invalid.
* POST1 state: diagnosed for official first attempt. PREP7/SOLUTION LIST metadata and POST1 fracture results are distinct.
* Stored domain structures/output visibility: likely limitation or lifetime/state issue; not a confirmed ANSYS defect. All-node/contour, explicit UMM and before/after solve lists were tried. The documented RST CINT format stores tip/contour results but does not document matching activated element sets. Absence of an export is not absence of an integration calculation.
* Front connectivity/material failure: actual RST fronts/connectivity, homogeneous materials, sign/frame tests and independent J give no evidence of such failure in these benchmarks. This inference does not repair heterogeneous capsule contours or loaded contact.
* Genuine invalid domain construction: not supported by these numerical comparisons. Native domain membership remains BLOCKED and is never asserted equal to independent q supports. Homogeneous method admission instead uses the documented independent alternative route with reference, refinement, energy and native comparisons.

Installed help search found no standalone CINT/Fracture Guide pages in the local help tree. Release-matched primary online references were used; installed full-guide access is not claimed. See INSTALLED_HELP_CHECK.json.

Sources: [CINT261](https://ansyshelp.ansys.com/public/Views/Secured/corp/v261/en/ans_cmd/Hlp_C_CINT.html), [official VM256](https://ansyshelp.ansys.com/public/Views/Secured/corp/v261/en/ans_vm/Hlp_V_VM256.html), [official input](https://ansyshelp.ansys.com/public/Views/Secured/corp/v261/en/ans_vm/Hlp_V_VM256TXT.html), [RST CINT format](https://ansyshelp.ansys.com/public/Views/Secured/corp/v261/en/ans_prog/Hlp_P_INT1_2.html). Downloaded original source, its hash and instrumented decks are preserved. No experimental validation follows from these checks.
''',encoding='utf-8')
    quality=json.loads((HERE/'MESH_QUALITY_SUMMARY.json').read_text())
    (HERE/'MESH_QUALITY_DIAGNOSTICS.md').write_text('# Quantified mesh warnings\n\n'+meta+'''Stage4 maximum reported aspect ratios grow245.2 ->978.6 ->2201.0. Warning element IDs, centroid radius, native warning ratios, quadrature Jacobian determinant/conditioning/scaled metric and independently integrated energy are stored in mesh_quality/*.csv. These are actual warned IDs, not estimated element counts. Per-domain signed/absolute contributions are in MESH_QUALITY_SUMMARY.json and per-domain NPZ files.

The warning regions are close to the front; fine3D Jacobian conditioning reaches about15860. Positive Jacobians are necessary, not proof of general mesh quality. Thus neither singular-tip stress nor arbitrary heterogeneous fracture is admitted by these meshes. The bounded domain-J result is supported by separate domain/quadrature/refinement/reference checks and the new energy-release branch.

The quality branch changes radial spacing and axial depth/constraint as well as shape quality. It is a separate controlled plane-strain benchmark, not an isolated causal aspect-ratio experiment. Its fine run has no aspect-ratio warnings, retaining wedge-at-high-gradient recommendations and CHECK,ESEL messages. This distinction prevents claiming that every difference is caused only by aspect ratio. Native .err warnings are never removed or hidden.

A small finest-middle difference alone is not used as mesh independence. In the independently computed J values, reference error, domain spread, quadrature stability, field-reconstruction discrepancy and energy-release agreement all pass the frozen tolerances. This admission is for integral J only. Future near-capsule tip/damage/contact quantities need their own mesh study and appropriate element technology.
''',encoding='utf-8')
    # Integrate new field exports into the source manifest.
    manifest=json.loads((HERE/'NATIVE_FIELD_EXPORT_MANIFEST.json').read_text())
    manifest['energy_exports']=[dict(case=p.parent.name,path=str(p.relative_to(HERE)),sha256=sha(p),source_manifest=str((p.parent/'manifest.json').relative_to(HERE))) for p in (HERE/'energy_independent').glob('*/fields.npz')]
    save(HERE/'NATIVE_FIELD_EXPORT_MANIFEST.json',manifest)
    help_root=Path('C:/Program Files/ANSYS Inc/v261/commonfiles/help/en-us')
    found=[str(p) for p in help_root.rglob('*') if p.is_file() and ('cint' in p.name.lower() or 'fracture' in p.name.lower())]
    save(HERE/'INSTALLED_HELP_CHECK.json',dict(root=str(help_root),specific_standalone_files_found=found,help_not_installed_marker=[str(p) for p in help_root.rglob('helpNotInstalled.html')],fallback='Release261 official primary online documentation; no full installed-guide read claimed'))
    failures=[['official_VM256_2D_POST1','REJECTED','No SET,LAST; native warnings/no crack tip data and zero parameters. Corrected fresh SET_A02 retained separately.','official_VM256_2D/crack.err'],['initial_heavy_guard','BLOCKED_THEN_CLEARED','Two pre-existing Fluent processes were left untouched; later guard recheck passed before any native launch.','INITIAL_RESOURCE_GUARD_FINDING.json'],['native_CINT_membership','BLOCKED','Member lists remain empty; independent alternative qualifies only homogeneous integral method.','FRACTURE_ADMISSION.json'],['historical_contact','BLOCKED','2GPa unqualified shear trials; missing native contact pressure/status; common1.5GPa preparation only.','CONTACT_PREPARATION/historical_gap_screen.json'],['capsule_rupture_release','BLOCKED','Intact6.000078um ligament and no calibrated breach mechanism; no production Fluent.','CONTACT_PREPARATION/workflow.json']]
    with (HERE/'FAILURE_REGISTER.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow(['gate','outcome','reason','evidence']);w.writerows(failures)
    commands=['audit.py','postprocess.py','analyze_j.py','native_energy.py','official_diagnostic.py','official_set_probe.py','analyze_energy.py','decide.py','contact_prepare.py','recompute.py --output multiphysics/v20261116_05/portable_replay_A01','report.py']
    cmds=['rtk proxy .venv\\Scripts\\python.exe multiphysics\\v20261116_05\\'+cmd for cmd in commands]
    native=[]
    for p in list((HERE/'energy_native').glob('*/execution.json'))+[HERE/'official_VM256_2D/execution.json',HERE/'official_VM256_2D_SET_A02/execution.json']:
        record=json.loads(p.read_text());record['attempt_kind']='NEW_NATIVE_HOMOGENEOUS_SOLUTION';record['postprocessing_qualified']=p.parent.name!='official_VM256_2D';native.append(record)
    save(HERE/'EXACT_COMMANDS.json',dict(workdir=str(ROOT),commands=cmds,native_attempts=native))
    (HERE/'STAGE5_EXECUTION_AUDIT.md').write_text('# Stage5 actual execution\n\n'+meta+'''The fresh version was reserved without replacing earlier evidence. Stage4's711-file manifest and ZIP CRC passed;26 native attempts and12 benchmark conditions were independently audited,255 backups and255 live sources matched, and source-specific SIF/J errors were recomputed. Stage4's ten new Python methods were reproduced; its other eight passing methods remain supported by archived logs, not newly rerun here. Historical99 MATLAB passes and two optimizer EXCLUDED tests remain historical; no new MATLAB execution was necessary or performed.

Implemented independent FE interpolation, quadrature, stress/energy reconstruction, front-localized q domains, adjacency validation and per-element contributions. Executed540 old-native domain evaluations and81 new energy-baseline evaluations. Eighteen Stage5 regression methods pass. Initial16/18 test results and corrections are disclosed in INITIAL_TEST_FAILURES.md, not erased.

Actual new MAPDL solves:11 energy-perturbation benchmark attempts and2 official2D diagnostic attempts=13. No new capsule Structural case, contact trial or Fluent run. Two initial external Fluent processes blocked the guard; none was terminated; only a later cleared, locked recheck admitted the native sequence. Native runs used2 SMP CPUs,1024MB startup memory,180s own-process deadline and the shared byte lock. No license bypass or global configuration change occurred. Successful native license checkout is evidenced by Academic Research headers; no license availability is assumed for future runs. The deadline handler never kills a process.

First official diagnostic is REJECTED as fracture evidence because POST1 had not loaded its result set, despite exit0. Fresh SET,LAST resolves its values but not member-list visibility. No false zero values are used in a comparison or calibration.

'''+table+'\nGate: '+gate['homogeneous_benchmark']['outcome']+' only for the explicitly tested homogeneous stationary straight-front J method. Native membership identity, contact, heterogeneous fracture, rupture and production CFD remain separately BLOCKED. Four historical conditional capsule IDs remain four; no homogeneous condition was counted as a production capsule result. Independent experiments/cure/recovery calibration: NONE.\n\nExact commands and cwd, native command arrays, process IDs, exit codes and warnings: EXACT_COMMANDS.json. Every native input/result and exported field is pinned in NATIVE_FIELD_EXPORT_MANIFEST.json or NATIVE_EVIDENCE_MANIFEST.json. Large local scratch/derived quadrature outputs may be omitted from the ZIP only with exact paths, size and SHA256 in the manifest.\n',encoding='utf-8')
    (HERE/'NEXT_EXECUTABLE_ACTIONS.md').write_text('''# Next safe action

stage5_20261116_05;2026-11-16. Homogeneous straight-front domain-J extraction passes the frozen numerical gate via an independently validated alternative. Native activated-set identity remains unresolved. No capsule/contact/CFD physical admission follows.

Next one safe command from SHC-Research:

`rtk proxy .venv\\Scripts\\python.exe multiphysics\\v20261116_05\\recompute.py`

It verifies the packaged native-field export hash and writes a fresh UUID replay directory; it starts no solver and overwrites no research result.

The next mechanics implementation is a small frictionless-contact formulation at the common conditional1.5GPa core parameter, following CONTACT_PREPARATION/workflow.json. Native gap/pressure/status, slip/tearing and local mode mixity plus contact/mesh sensitivity are required. Keep loaded contact outside conventional CINT domains unless negligible-pressure support is demonstrated. The prepared gap assessor is not a contact solver or a qualified contact result.

If further native CINT member visibility is required, reproduce official_VM256_2D_SET_A02 and seek the supported activated-set persistence/export mechanism with the saved deck/RST/logs. Do not label independent q sets native members. All expensive scripts refuse or hash-skip completed attempts; move subsequent scientific changes to a fresh version.

Near-capsule fracture needs a spatially admissible heterogeneous formulation and target or explicitly conditional matrix/shell/interface fracture laws. Confirm native breach and actual core-to-crack topology before aperture transfer/production Fluent. No rupture neck or cure/recovery parameter is invented.
''',encoding='utf-8')
    (HERE/'REPRODUCIBILITY.md').write_text('''# Reproduce the numerical evidence

Python3.12 with existing NumPy, SciPy, PyMAPDL Reader and Matplotlib. No new dependency was installed. NumPy alone suffices for `recompute.py` and the FE tests. The standalone archive includes native-field NPZ exports, q-support contributions, source code/tests, result tables and required manifests. Raw original RST sources outside this increment and oversized scratch/quadrature arrays are indexed by actual path,size,SHA256; native source binaries are not invented on another host.

From SHC-Research run `rtk proxy .venv\\Scripts\\python.exe multiphysics\\v20261116_05\\recompute.py`. Optional `--input` selects an exported fields.npz with its adjacent source manifest; `--output` must not already exist. From a clean extracted package run the same Python executable with `<extracted>/recompute.py --output <new-directory>`. The postprocessor uses package-relative imports and fields; no original absolute path is required for this replay. `SHC_WORKSPACE_ROOT` optionally locates live original evidence for native workflows. Native execution requires the licensed configured local executable and guarded resources, not just the ZIP.

Run the18 methods with `rtk proxy .venv\\Scripts\\python.exe -m unittest discover -s multiphysics\\v20261116_05 -p test_domain_j.py -v`. No actual POSIX-host execution was performed. Do not rerun the campaign-wide postprocess/report builders over populated evidence; use a fresh version or the immutable replay entry point.

Only the homogeneous J extraction scope passes. The four historical conditional capsule IDs, zero qualified capsule fractures, zero ruptures, zero production Fluent and zero experimental validations remain unchanged. Two old optimizer tests stay EXCLUDED.
''',encoding='utf-8')
    figs=HERE/'figures';figs.mkdir(exist_ok=True)
    fig,axes=plt.subplots(1,2,figsize=(10,3.7),layout='constrained')
    for family in ['I','II','III','I_II_III']:
        a=[r for r in s if r['family']==family]
        axes[0].plot([r['level'] for r in a],[r['J_mean_N_m']/r['G_reference_N_m'] for r in a],'o-',label=family)
        axes[1].plot([r['level'] for r in a],[100*r['domain_spread_max'] for r in a],'o-',label=family)
    axes[0].axhline(1,color='black',linewidth=.7);axes[0].set(xlabel='Mesh level',ylabel='Independent J / analytical G')
    axes[1].set(xlabel='Mesh level',ylabel='Domain range / reference [%]')
    for ax in axes:ax.set_xticks([0,1,2]);ax.grid(alpha=.3);ax.legend(fontsize=8)
    fig.suptitle('Independent FE-field domain integral; numerical verification only');fig.savefig(figs/'independent_J_convergence.png',dpi=160);plt.close(fig)
    fig,ax=plt.subplots(figsize=(6,3.7),layout='constrained');ee=energy['checks'];ax.plot([r['level'] for r in ee],[r['energy_release_G_N_m'] for r in ee],'o-',label='Native energy perturbation');ax.plot([r['level'] for r in ee],[r['independent_J_mean_N_m'] for r in ee],'s-',label='Independent domain J');ax.axhline(fine[0]['G_reference_N_m'],color='black',linestyle=':',label='Analytical plane-strain reference');ax.set(xlabel='Mesh level',ylabel='Energy release [N/m]',title='Separate plane-strain Mode I numerical benchmark');ax.legend(fontsize=8);ax.grid(alpha=.3);fig.savefig(figs/'energy_release_comparison.png',dpi=160);plt.close(fig)
    fig,ax=plt.subplots(figsize=(6,3.7),layout='constrained')
    for level in range(3):
        r=next(a for a in quality if a['case']==f'I_L{level}_A02');a=list(csv.DictReader((HERE/'mesh_quality'/f'I_L{level}_A02.csv').open()));a=[v for v in a if v['native_aspect_ratio_warning']]
        ax.scatter([1e6*float(v['centroid_radius_m']) for v in a],[float(v['native_aspect_ratio_warning']) for v in a],s=6,alpha=.3,label=f'L{level}')
    ax.set(xlabel='Element centroid radius [um]',ylabel='Native warned aspect ratio',yscale='log',title='Native warning locations; no point-stress admission');ax.legend();fig.savefig(figs/'native_aspect_warnings.png',dpi=160);plt.close(fig)
    save(HERE/'FIGURE_INDEX.json',[dict(path=str(p.relative_to(HERE)),sha256=sha(p),scope='Numerical benchmark only; not experiment or capsule result') for p in figs.glob('*.png')])
    print('Populated scientific reports,13 native attempt index, separated240-case registry, and3 scientific figures')
if __name__=='__main__':main()
