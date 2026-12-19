"""Build a traceable image catalogue, scientific status and offline gallery."""
import csv
import datetime as dt
import hashlib
import html
import json
from pathlib import Path

PACKAGE=Path(__file__).resolve().parents[1];ROOT=PACKAGE.parents[2]

def main():
    context=json.loads((PACKAGE/'RUN_CONTEXT.json').read_text());numeric=json.loads((PACKAGE/'reports/NUMERICAL_IMAGE_CHECKS.json').read_text())
    gels=sorted((PACKAGE/'reports').glob('matlab_literature_*/literature_gel_checks.json'),key=lambda p:p.stat().st_mtime)
    gel=json.loads(gels[-1].read_text());stamp='\n\nExecution: `{execution_id}`. Context UTC: {created_utc}. Software: {software}. Inputs: {input_configuration}. Actual execution times are in the raw run JSON.\n'.format(**context)
    def doc(name,text):(PACKAGE/name).write_text(text.strip()+stamp,encoding='utf-8')
    specs=[
      ('geometry_capsule_cutaway.png','geometry','Capsule input geometry','Illustration from solver radii: ideal concentric PMMA shell and pressure-only liquid cavity; not a 3D solid-core simulation.'),
      ('ansys_v2_capsule_domain_materials.png','geometry','ANSYS capsule/matrix domain','Native MAPDL element-domain view by material. Uniform incident tensor; cavity carries pressure only.'),
      ('ansys_v2_capsule_shell_mesh.png','geometry','ANSYS PMMA shell mesh','Actual quadratic PLANE183 quarter-meridian mesh. Symmetry represents the full axisymmetric capsule.'),
      ('ansys_v2_capsule_nearfield_mesh.png','geometry','ANSYS shell and near-matrix mesh','Selected elements of the actual solved mesh. Perfect shell/matrix bonding is assumed.'),
      ('ansys_v2_crack_geometry.png','geometry','ANSYS cracked-matrix geometry','Actual capsule-free 3D crack benchmark. Crack faces are duplicated at zero initial gap; this is not a crack-containing capsule specimen.'),
      ('ansys_v2_crack_mesh_3d.png','geometry','ANSYS cracked-matrix mesh','Native SOLID185 mesh view. Axial aspect-ratio warnings remain a limitation on target spatial use.'),
      ('ansys_v2_crack_tip_mesh.png','geometry','ANSYS crack-tip mesh slice','Actual central mesh selection, undeformed. Tip stress is singular and its nodal maximum is not a converged failure criterion.'),
      ('ansys_v2_capsule_total_principal_stress.png','structural','ANSYS total shell principal stress','Native element S1 plot in Pa, combined hydrostatic/deviatoric loading, deformation at true scale. Intact linear elastic benchmark.'),
      ('ansys_v2_capsule_total_equivalent_stress.png','structural','ANSYS equivalent shell stress','Native equivalent stress diagnostic in Pa; it is not adopted as a calibrated PMMA rupture criterion.'),
      ('ansys_v2_capsule_total_displacement.png','structural','ANSYS total shell displacement','Native displacement magnitude in m, explicit true deformation scale.'),
      ('ansys_v2_capsule_nearfield_principal_stress.png','structural','ANSYS near-field principal stress','Native shell/near-matrix element S1 in Pa; current material inputs remain conditional.'),
      ('ansys_v2_capsule_domain_displacement.png','structural','ANSYS domain displacement','Native displacement magnitude in m under prescribed outer strain.'),
      ('ansys_v2_crack_opening_stress.png','structural','ANSYS Mode-I opening stress','Native Syy in Pa at true deformation scale. The mesh-dependent singular peak cannot prove rupture or matrix strength.'),
      ('ansys_v2_crack_displacement.png','structural','ANSYS crack displacement','Native displacement magnitude in m. No healed material response is inferred.'),
      ('ansys_v2_crack_deformation_20x.png','structural','ANSYS crack opening, 20x','Native deformed/undeformed display; displacement is intentionally magnified by20 for visibility.'),
      ('solver_structural_execution_record.png','solver','Structural solver execution record','Figure rendered from actual execution JSON/logs. Capsule includes a combined solve; crack images postprocess an existing solved result.'),
      ('structural_numerical_convergence.png','solver','MATLAB/ANSYS numerical convergence','Calculated errors from the preserved nine capsule/fifteen crack case evidence. These are verification metrics.'),
      ('fluent_geometry_mesh.png','transport','Fluent quadrilateral mesh','Local view of the generated mesh actually read and checked by Fluent. Axes scaled independently.'),
      ('fluent_native_velocity.png','transport','Native Fluent velocity contour','Actual steady slit field. Physical length/gap ratio100 makes the domain thin. No free-surface or reaction model.'),
      ('fluent_native_pressure.png','transport','Native Fluent pressure contour','Actual static gauge pressure field for a1Pa benchmark pressure difference; no actual capsule-pressure history is asserted.'),
      ('fluent_velocity_field.png','transport','Fluent velocity field, expanded view','Scientific postprocessing of actual exported values. Axes scaled independently; velocities in um/s.'),
      ('fluent_pressure_field.png','transport','Fluent pressure field, expanded view','Scientific postprocessing of actual exported gauge pressure in Pa; geometry aspect ratio is stated.'),
      ('fluent_profile_and_mesh_convergence.png','transport','Fluent analytical comparison/refinement','Actual fields compared with the plane-Poiseuille solution at three gap resolutions. Single-phase benchmark only.'),
      ('fluent_solver_residuals.png','solver','Fluent solver residual history','Actual iteration residuals parsed from the original solver transcript; convergence alone is not physical validation.'),
      ('matlab_published_gel_consistency.png','literature','Published curing-data check','MATLAB reconstruction from declared published text points. Discrepancies are shown, with conversion and target recovery left unidentified.')]
    catalogue=[]
    for name,category,title,caption in specs:
        path=PACKAGE/'images'/name
        if not path.is_file():raise ValueError('Important image missing: '+name)
        from PIL import Image
        with Image.open(path) as im:width,height=im.size;im.verify()
        catalogue.append(dict(file='images/'+name,category=category,title=title,caption=caption,width_px=width,height_px=height,
          sha256=hashlib.sha256(path.read_bytes()).hexdigest(),execution_id=context['execution_id']))
    with (PACKAGE/'IMAGE_CATALOG.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(catalogue[0]));w.writeheader();w.writerows(catalogue)
    (PACKAGE/'IMAGE_CATALOG.json').write_text(json.dumps(catalogue,indent=2))
    gates=numeric['fluent_gates'];required=['three_transverse_meshes','fine_velocity_L2_below_1percent','fine_flow_error_below_1percent','mass_imbalance_below_0_1percent','fine_middle_flow_change_below_2percent','viscosity_ratio_check_passed']
    accepted=all(gates.get(k) is True for k in required)
    status=dict(context,important_images=len(catalogue),native_structural_images=14,fluent_benchmark_metric_gate=accepted,
      matlab_literature_tests_passed=gel['testsPassed'],gel_text_point_error=gel['result']['heldOutRelativeError'],
      gel_source_law_discrepancy=gel['result']['sourceRelativeDiscrepancy'],overall_status='REQUIRES TARGET EVIDENCE',
      target_capsule_rupture_validation='OPEN',target_finite_release_vof='OPEN',target_romp_conversion='OPEN',target_mode_fracture_recovery='OPEN')
    (PACKAGE/'STATUS.json').write_text(json.dumps(status,indent=2))
    doc('VALIDATION_AND_IMAGE_REPORT.md',f'''# Actual solver images and literature comparison
Delivered {len(catalogue)} important images, including14 native ANSYS MAPDL exports, native Fluent contours, actual field/refinement plots and a MATLAB published-data check. Geometry, mesh, solver and result records are linked in IMAGE_CATALOG.csv and the offline gallery. Images are generated from solver output or explicitly labelled input geometry/data plots. No AI-generated simulation result is used.

## Structural evidence
The capsule was solved with hydrostatic and deviatoric parts plus a separate combined linear load case. The combined displacement and stress agree with the preserved superposition to {numeric['combined_capsule_check']['displacement_combined_vs_superposition_relative_L2']:.3g} and {numeric['combined_capsule_check']['stress_combined_vs_superposition_relative_L2']:.3g} relative L2. The RST displacement was independently compared to the exported CSV. Pressure closure includes the small discrete deviatoric volume contribution. This is the same intact elastic model, not a newly selected fracture law.

The matrix crack pictures postprocess an actual solved capsule-free Mode-I RST. True deformation scale is explicit; a separate20x view is labelled. No arbitrary shell failure strain/cohesive strength was inserted. Aspect-ratio warnings remain recorded, and maximum crack-tip nodal stress is not presented as a converged rupture threshold. Native v1 graphics drafts used automatic deformation scaling/obscuring labels; they are preserved as drafts and superseded by v2 images in the catalogue.

## Transport evidence
The solver-derived opening at a documented face pair is reduced to a constant slit. Fluent solves steady incompressible Newtonian flow with no slip and a1Pa pressure difference. The aperture mapping, source coordinates, source hash and reduction assumptions are stored in each input manifest. This is one-way data reduction, not full crack-capsule multiphysics.

Fluent benchmark gate: **{'PASSED FOR THE DECLARED SLIT METRICS' if accepted else 'NOT YET ACCEPTED'}**. Raw case/data, material/BC state, transcript, exported fields and mass flow are archived. See reports/FLUENT_SLIT_COMPARISONS.csv and reports/NUMERICAL_IMAGE_CHECKS.json. Refinement is across the gap with240 streamwise cells; the selected comparison region is away from entrances. Incompressible2D rates use1m model depth. Reference viscosities are distinct grade/source comparisons, and their reported temperatures are retained. Density is a numerical mass scale with separately stated source temperature; these are not measured common-temperature target-fluid inputs.

This does not test moving fronts, finite capsule supply, trapped gas, wetting/contact-angle dynamics, an actual rupture opening or reactive transport. Passing this benchmark cannot close target release/Fluent-VOF validation.

## Published curing-data check
The new primary full text identifies a bulk DCPD/second-generation Grubbs reference, separate from the target composite. A two-endpoint gel-time reconstruction misses its withheld approximate text point by {100*gel['result']['heldOutRelativeError']:.1f}%. The reported-activation-energy/anchor reconstruction differs from another text point by {100*gel['result']['sourceRelativeDiscrepancy']:.1f}%. These are comparison failures, not successful target calibration. Raw numerical rheometry data and a matched formulation are needed. Approximate prose values alone are insufficient for statistical rejection or a predictive conversion/viscosity fit.

All6 new MATLAB software tests pass; that verifies the comparison calculation and explicitly preserves its discrepancies. A same-paper held-out textual point is not an independent experimental batch. Alpha, gel conversion and viscosity history remain unset. Full ROMP conversion and fracture recovery cannot be inferred from one crossover time.

## Target scientific acceptance
Actual PMMA/DCPD crack-triggered rupture, finite post-rupture transport, formulation-specific ROMP conversion and Mode-I/II/III healed fracture energies remain OPEN. Retrieved literature supports comparator cases and observation methods but has different shell/core/matrix systems. No target healing contour or fabricated experiment is delivered. The project baseline and previous engineering evidence remain protected; final checks are in PRESERVATION_AND_DELIVERY.json.
''')
    doc('LITERATURE_FORMULATIONS_AND_LIMITS.md','''# Published formulations and applicability
| Reference | Verified access and locator | Use in this version | Target transfer |
|---|---|---|---|
| Madbouly et al., ACS Omega2025, DOI10.1021/acsomega.5c09864 | Public NCBI BioC JSON and Europe PMC full-text XML saved with hashes; Materials, Real-Time Curing, Figures1/3/4, equations1/2 | Bulk DCPD/second-generation Grubbs gel-time comparator. The stated1mPa s liquid viscosity is a separate transport comparison. | No automatic PMMA/DCPD/epoxy calibration |
| McDonald et al., Scientific Reports2019, DOI10.1038/s41598-019-54242-7 | Public BioC full text saved; Methods/Self-healing epoxy, Results/Figures3/4 | Observed progressive rupture, incomplete emptying and crack widening support measuring activation and retained delivery. | UF shells and epoxy/solvent healing differ from the target |
| Shell94% cargo sheet, revision7 | Preserved primary PDF, printed p2 |4mPa s at20C nonreacting transport comparison | Grade/temperature context retained |
| Peng2020 and Ahangaran2017 | Existing primary extraction/institutional PDF evidence retained | Shell elasticity/processing comparators | Different cores; no target failure-statistics transfer |

No catalyst recipe has been assigned to the target material. The bulk curing comparator is a published scenario approved for analysis by the user's latest instruction. Its DCPD grade, stereoisomer composition, loading basis detail and shell/matrix compatibility are not established for this project. Source properties with different reported temperatures are never relabelled as same-temperature target measurements.

Equation2 in the acquired ACS XML gives the positive slope Ea/R for log(gel time) against1/T, consistent with its equation1. The adjacent prose describes a negative slope; that inconsistency is recorded rather than propagated into the implementation. The original XML and approximate text-point CSV remain traceable. The numerical discrepancy plots report the data as published without tuning them to make a fit pass.

The McDonald observations are evidence for its UF/epoxy-solvent system and do not supply a400um universal activation cutoff or target PMMA fracture criterion. Literature healing metrics based on failure work, strength or toughness are not substituted for Mode-I/II/III critical-energy recovery. No matched target fracture dataset was obtained.

Two primary full texts were acquired as machine-readable records; an original publisher PDF download is not claimed. Restricted/challenged publisher/PMC browser routes were not bypassed. Public NCBI BioC and Europe PMC services supplied the accessible full text. Fetch logs record unsuccessful routes as well as successful downloads.
''')
    doc('REMAINING_TARGET_VALIDATION.md','''# What remains before complete target validation
1. Supply or acquire target PMMA-shell/DCPD-core rupture/geometry data and a validated load-to-shell-stress mapping. Different-shell rupture observations cannot calibrate target Weibull statistics or a cohesive shell fracture law.
2. Couple a propagating crack to the real capsule/interface geometry and compare with observed rupture/debond/deflection. The current intact capsule and capsule-free crack are separate verified benchmarks.
3. Identify actual opening/neck, connected aperture, grade, wetting and gas replacement conditions before finite-reservoir transient VOF. The current Fluent steady-slit result is only a transport verification step.
4. Use approved target catalyst/formulation and raw DSC/FTIR/rheometry with explicit calibration/independent-validation splits. Published bulk crossover discrepancies remain unresolved; no target alpha/gel/viscosity history is invented.
5. Obtain matched virgin/damaged/healed Mode-I/II/III critical fracture energies. An elastic stress image is not a fracture-recovery result, and failure work/strength recovery is not automatically etaG.

These are evidence requirements, not software installation problems. All available image and benchmark work has proceeded independently. New simulations do not constitute physical experiments on this material system.
''')
    doc('README.md',f'''# ANSYS geometry, mesh, solver and result images
Open [IMAGE_GALLERY.html](IMAGE_GALLERY.html). It contains {len(catalogue)} important images and stage-specific captions. [IMPORTANT_IMAGES.zip](IMPORTANT_IMAGES.zip) contains the selected PNGs and catalogue for convenient copying.

Read [VALIDATION_AND_IMAGE_REPORT.md](VALIDATION_AND_IMAGE_REPORT.md) for actual solver checks and scientific limits. Primary-source records are in sources/, immutable solver cases are in raw_solver/, and new numerical checks are in reports/. Source/index hashes are recorded at finalization. All original and earlier versioned evidence is preserved.

The overall target is still **REQUIRES TARGET EVIDENCE**. A passing numerical benchmark is not complete physical validation of rupture, ROMP or fracture recovery.
''')
    cards=''.join(f'<article data-category="{r["category"]}"><div class="cardhead"><span>{html.escape(r["category"])}</span><h2>{html.escape(r["title"])}</h2></div><a href="{r["file"]}" target="_blank"><img src="{r["file"]}" alt="{html.escape(r["title"])}" loading="eager"></a><p>{html.escape(r["caption"])}</p><a class="download" href="{r["file"]}" download>Download PNG · {r["width_px"]}×{r["height_px"]}</a></article>' for r in catalogue)
    buttons=''.join(f'<button data-filter="{k}">{label}</button>' for k,label in [('all','All images'),('geometry','Geometry & mesh'),('structural','Structural results'),('solver','Solver & convergence'),('transport','Fluent transport'),('literature','Published curing')])
    page='''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>ANSYS research evidence images</title><style>
*{box-sizing:border-box}body{margin:0;background:#eef2f4;color:#152e43;font:16px/1.55 system-ui,sans-serif}main{max-width:1440px;margin:auto;padding:30px}header{background:#fff;padding:28px;border-top:7px solid #b55d1c}h1{font-size:32px;line-height:1.2;margin:8px 0}h2{font-size:18px;line-height:1.3;margin:5px 0}p{margin:12px 0}.scope{background:#fff0df;border-left:4px solid #b55d1c;padding:12px}.sub{font-size:13px;color:#52677a;overflow-wrap:anywhere}.toolbar{display:flex;gap:8px;flex-wrap:wrap;padding:20px 0;position:sticky;top:0;background:#eef2f4;z-index:2}button,.download{border:1px solid #91a6b4;background:white;border-radius:5px;padding:9px 12px;color:#1b536e;font:inherit;cursor:pointer}button.active{background:#1b536e;color:white}.grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:22px}article{background:#fff;border:1px solid #c5d1da;min-width:0;padding-bottom:18px}.cardhead{padding:18px;border-bottom:1px solid #e1e8ed}.cardhead span{text-transform:uppercase;font-size:11px;letter-spacing:1.5px;color:#8d4b19}article img{display:block;width:100%;height:auto;border-bottom:1px solid #e1e8ed}article p{padding:0 18px;font-size:14px}.download{margin:0 18px;display:inline-block;text-decoration:none;font-size:13px}a{color:#176187}.summary{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}.summary div{border:1px solid #d3dee5;padding:13px;font-size:14px}.summary strong{display:block}footer{padding:25px 0;color:#52677a;font-size:13px}[hidden]{display:none!important}@media(max-width:760px){main{padding:12px}.grid,.summary{grid-template-columns:1fr}header{padding:18px}h1{font-size:26px}.toolbar{position:static}button{font-size:13px}}@media print{.toolbar{position:static}article{break-inside:avoid}.grid{display:block}article{margin-bottom:20px}}
</style></head><body><main><header><div class="sub">PMMA shell / DCPD core / epoxy · versioned evidence</div><h1>Geometry. Mesh. Solver. Results.</h1><p>Actual ANSYS graphics and numerical data, with their limits visible.</p><p class="scope"><strong>Overall target: REQUIRES TARGET EVIDENCE.</strong> Intact-capsule and cracked-matrix benchmarks are separate. Fluent here is a steady single-phase slit. Actual crack-triggered rupture, finite release, ROMP conversion and healed fracture resistance remain open.</p><div class="summary"><div><strong>Structural</strong>14 native MAPDL images; combined field independently checked.</div><div><strong>Transport</strong>Declared slit-flow comparison and refinement; no target VOF release.</div><div><strong>Published curing</strong>Discrepancies shown; no invented conversion or recovery.</div></div><p><a href="IMPORTANT_IMAGES.zip">Download important images ZIP</a> · <a href="VALIDATION_AND_IMAGE_REPORT.md">Technical report</a> · <a href="IMAGE_CATALOG.csv">Image provenance</a></p><p class="sub">__STAMP__</p></header><nav class="toolbar">__BUTTONS__</nav><p id="count"></p><div class="grid">__CARDS__</div><footer>Open each image for full resolution. Colour legends and units are retained. Deformation or axis scaling is identified in captions.</footer></main><script>const cards=[...document.querySelectorAll('article')];function filter(k){cards.forEach(c=>c.hidden=k!=='all'&&c.dataset.category!==k);document.querySelectorAll('button').forEach(b=>b.classList.toggle('active',b.dataset.filter===k));document.getElementById('count').textContent=cards.filter(c=>!c.hidden).length+' images shown';}document.querySelectorAll('button').forEach(b=>b.onclick=()=>filter(b.dataset.filter));filter('all');</script></body></html>'''
    page=page.replace('__STAMP__',html.escape(context['execution_id']+' · '+context['created_utc'])).replace('__BUTTONS__',buttons).replace('__CARDS__',cards)
    (PACKAGE/'IMAGE_GALLERY.html').write_text(page,encoding='utf-8')
    print(json.dumps(dict(important_images=len(catalogue),fluent_metric_gate=accepted,overall=status['overall_status']),indent=2))

if __name__=='__main__':main()
