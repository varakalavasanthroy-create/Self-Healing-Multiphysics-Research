"""Build an honest deliverable index from preserved execution evidence."""
import csv,datetime,html,json,os
from pathlib import Path
BASE=Path(__file__).resolve().parent;ROOT=BASE.parents[2]

def csv_out(name,fields,rows):
    with (BASE/name).open('w',encoding='utf-8',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=fields);writer.writeheader();writer.writerows(rows)

def run():
    meta={'execution_id':BASE.name,'date':'2026-11-10','software':'ANSYS2026R1;MATLAB26.1Update5;Python3.12.14','input_configuration':'Uncalibrated SI verification fixtures; see FINAL_AUDIT.md'}
    entries=[
    ('01','Literature and material evidence','EXECUTED','Two papers checked at identified source pages; one derived record appended; full original corpus review incomplete','literature/EVIDENCE_APPEND_RESULT.json'),
    ('02','MATLAB analytical framework','VERIFIED','86 available regression tests passed; two optimization tests excluded; target calibration open','matlab_before/checks.json'),
    ('03','Mode I structural model','CROSS_VERIFIED','Three fixed-crack meshes; no crack growth or capsule','mechanical/crack_I_2'),
    ('04','Mode II structural model','CROSS_VERIFIED','Three fixed-crack meshes; nonmonotonic K error; no propagation','mechanical/crack_II_2'),
    ('05','Mode III structural model','CROSS_VERIFIED','Actual 3D antiplane case; three meshes; not SMART growth','mechanical/crack_III_2'),
    ('06','Mixed-mode studies','CROSS_VERIFIED','Four combinations executed at middle mesh only; refinement remains open','matlab_after/matlab_fracture_comparison.csv'),
    ('07','Capsule shell mechanics','CROSS_VERIFIED','Intact axisymmetric three-mesh study; negative-pressure physical gate; no failure law','matlab_after/shell_comparison'),
    ('08','Parametric 3D geometries','EXECUTED','Preserved G01-G12; G06/G11 STEP-equivalence and solver import/feature-resolution issues remain','../../../microcapsule_geometry_library'),
    ('09','Material Designer comparison','BLOCKED','No executed model or verified product entitlement; periodic core-shell setup requires qualification','SCIENTIFIC_GAPS_AND_METHODS.md'),
    ('10','ACP laminate extension','PROPOSED','Not applicable to current isotropic capsule material; no laminate formulation supplied','SCIENTIFIC_GAPS_AND_METHODS.md'),
    ('11','Fluent capillary verification','FAILED','Fine mesh diverged; common endpoint and spatial/time independence not established','../../../simulation_capsule_healing/v20261109_01/fluent/common_fine_03'),
    ('12','Capsule release and filling','BLOCKED','Prerequisite capillary study failed; finite capsule not solved','../../../simulation_capsule_healing/v20261109_01/reports/STRUCTURAL_CFD_HANDOFF.md'),
    ('13','Structural-to-fluid transfer','BLOCKED','Specification exists; no computed rupture geometry to transfer','../../../simulation_capsule_healing/v20261109_01/reports/STRUCTURAL_CFD_HANDOFF.md'),
    ('14','Curing model','BLOCKED','Approved catalyst, conversion/rheology and temperature data missing','SCIENTIFIC_GAPS_AND_METHODS.md'),
    ('15','Mechanical recovery','BLOCKED','No calibrated healed-region law or matched independent measurements','SCIENTIFIC_GAPS_AND_METHODS.md'),
    ('16','Structural publication figures','EXECUTED','Partial requested set; actual elastic fields only; see per-figure register','FIGURE_REQUEST_STATUS.csv'),
    ('17','Fluent publication figures','EXECUTED','Partial requested set; unconverged reservoir slit only; no fabricated release/cure fields','FIGURE_REQUEST_STATUS.csv'),
    ('18','Mesh/time convergence','FAILED','Structural finite-grid checks exist; fluid refinement failed; no blanket convergence claim','FINAL_AUDIT.md'),
    ('19','MATLAB-ANSYS comparisons','CROSS_VERIFIED','Structural benchmarks cross-verified; fluid advance disagreement explicitly reported','matlab_after/matlab_fracture_comparison.csv'),
    ('20','Experimental comparison','BLOCKED','Published systems differ; target physical validation NOT ESTABLISHED','SCIENTIFIC_GAPS_AND_METHODS.md'),
    ('21','Statistical uncertainty','PROPOSED','Historical synthetic Weibull tests preserved; target joint uncertainty/calibration missing','SCIENTIFIC_GAPS_AND_METHODS.md'),
    ('22','Scientific animations','EXECUTED','One actual slit animation; MP4/GIF/51 frames; no rupture or healing animation','../../../simulation_capsule_healing/v20261109_01/animations/common_middle_03_v2'),
    ('23','Editable solver/analytical files','EXECUTED','Native MAPDL inputs/RST; Fluent case/data; MATLAB/Python source and logs','mechanical'),
    ('24','Reproduction instructions','EXECUTED','Versioned source preparation dry-run checked; actual benchmark commands and rollback documented','RECOVERY_AND_REPRODUCTION.md'),
    ('25','Mobile dashboard integration','EXECUTED','Read-only existing component test passed; phone connection/rendering unverified','DASHBOARD_COMPONENT_TEST.json'),
    ('26','Limitations and gaps','EXECUTED','Explicit gates, source applicability, solver limitations and negative findings','SCIENTIFIC_GAPS_AND_METHODS.md')]
    rows=[dict(meta,id=i,deliverable=name,status=status,qualification=note,evidence=path) for i,name,status,note,path in entries]
    csv_out('DELIVERABLE_STATUS.csv',list(rows[0]),rows)
    requests=[
    ('S01','G01-G12 geometry','EXECUTED','Preserved geometry comparison; no new solver qualification','../../../microcapsule_geometry_library/comparisons/twelve_designs.png'),
    ('S02','Core-shell section','CROSS_VERIFIED','Intact axisymmetric fixture','S02_S03_S06_intact_shell'),
    ('S03','Crack/shell meshes','EXECUTED','Actual meshes; warnings and applicability retained','S03_crack_tip_mesh;S02_S03_S06_intact_shell'),
    ('S04','Loading modes','EXECUTED','Actual imposed displacement samples; arrows magnified 100x','S04_boundary_displacements'),
    ('S05','Intact stress','CROSS_VERIFIED','Conditional bonded cell','S05_intact_stress'),
    ('S06','Shell principal stress','CROSS_VERIFIED','Elastic field; no rupture threshold','S02_S03_S06_intact_shell'),
    ('S07','Crack-tip fields','CROSS_VERIFIED','Three pure modes; fixed crack and no capsule','S07_crack_mode_stresses'),
    ('S08','Crack propagation','BLOCKED','No calibrated growth or capsule interaction solve',''),
    ('S09','Debonding/damage','BLOCKED','Interface fracture properties missing',''),
    ('S10','Thickness versus rupture','BLOCKED','No calibrated shell rupture criterion',''),
    ('S11','Diameter versus stress','PROPOSED','No new matched parametric sweep',''),
    ('S12','KI/KII/KIII comparisons','CROSS_VERIFIED','Fixed applied K, three meshes; not load sweep','S12_K_and_J_comparison'),
    ('S13','Load-displacement curves','PROPOSED','Current solves have one static load; no manufactured sequence',''),
    ('S14','Shell versus solid elements','PROPOSED','Not executed',''),
    ('S15','Mesh error','CROSS_VERIFIED','Finite-grid exact-reference errors; no asymptotic GCI','S15_structural_refinement'),
    ('S16','Virgin/damaged/healed','BLOCKED','Matched recovery calibration absent',''),
    ('F01','Capsule fluid geometry','PROPOSED','G12 pre-cut geometry exists; not a verified release problem',''),
    ('F02','Capsule fluid mesh','PROPOSED','No qualified release mesh',''),
    ('F03','Volume fraction times','EXECUTED','Actual middle-grid slit; refinement unresolved','F03_native_volume_fraction'),
    ('F04','Velocity','EXECUTED','Actual final magnitude; not a full vector-direction study','F04_velocity'),
    ('F05','Pressure','EXECUTED','Actual final gauge pressure; unconverged transport','F05_pressure'),
    ('F06','Meniscus advance','EXECUTED','Volume-equivalent front; not local interface shape','F06_F07_F10_front_and_filling'),
    ('F07','MATLAB comparison','EXECUTED','Comparison shows disagreement; not verification pass','F06_F07_F10_front_and_filling'),
    ('F08','Capsule inventory','BLOCKED','Reservoir slit has no capsule',''),
    ('F09','Capsule release','BLOCKED','No finite capsule solve',''),
    ('F10','Filled fraction','EXECUTED','Liquid/full slit volume, not healing efficiency','F06_F07_F10_front_and_filling'),
    ('F11','Contact-angle sweep','PROPOSED','Not executed',''),
    ('F12','Viscosity/tension sweep','PROPOSED','Not executed',''),
    ('F13','Straight/zigzag comparison','BLOCKED','Simple slit verification unresolved',''),
    ('F14','Branch distribution','BLOCKED','Simple slit verification unresolved',''),
    ('F15','Mesh/time independence','FAILED','Two mesh advances plotted; fine diverged; time refinement incomplete','F15_F16_refinement_and_balance'),
    ('F16','Mass error history','EXECUTED','Partial: final integrated residual only, not full time history','F15_F16_refinement_and_balance'),
    ('F17','Cure/species','BLOCKED','Unsupported chemistry; not executed',''),
    ('F18','Geometry filling efficiency','BLOCKED','No verified finite-capsule geometry study','')]
    rr=[dict(meta,id=i,requested_figure=name,status=status,qualification=note,actual_figure_or_path=path) for i,name,status,note,path in requests]
    csv_out('FIGURE_REQUEST_STATUS.csv',list(rr[0]),rr)
    figures=json.loads((BASE/'FIGURE_MANIFEST.json').read_text());esc=html.escape
    def relative(p):return Path(os.path.relpath(p,BASE)).as_posix()
    media=ROOT/'simulation_capsule_healing/v20261109_01/animations/common_middle_03_v2'
    cards=[]
    for f in figures:
        paths=[ROOT/p for p in f['outputs']]
        cards.append('<article><h2>'+esc(f['figure_id'])+'</h2><p class="state">'+esc(f['classification'])+'</p><a href="'+relative(paths[0])+'"><img loading="lazy" src="'+relative(paths[0])+'" alt="'+esc(f['figure_id'])+'"></a><p>'+esc(f['caption'])+'</p><p>'+' | '.join('<a href="'+relative(p)+'">'+p.suffix[1:].upper()+'</a>' for p in paths)+'</p></article>')
    title='Actual ANSYS results · v20261109_01'
    text='''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>'''+title+'''</title><style>body{font:17px/1.5 system-ui,sans-serif;background:#f4f6fa;color:#122137;margin:0}main{max-width:1450px;margin:auto;padding:24px}h1{line-height:1.2}a{color:#005ca9}.notice{background:#fff0d1;border-left:6px solid #a15b00;padding:16px}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,560px),1fr));gap:20px}article{background:white;border:1px solid #cad5e1;padding:18px;border-radius:10px}img,video{max-width:100%;height:auto}h2{font-size:20px;overflow-wrap:anywhere}.state{font-weight:700;color:#395374}code{overflow-wrap:anywhere}nav a{margin-right:16px}footer{margin:28px 0}</style><main><h1>'''+title+'''</h1><p>2026-11-10 · ANSYS 2026 R1 · MATLAB R2026a Update 5 · actual local solver fields</p><div class="notice"><strong>Conditional numerical benchmarks, not experimentally validated healing.</strong> Fixed-crack elastic verification passed inherited checks. Fluent spatial/time verification remains unresolved after fine-grid divergence. No crack growth, capsule rupture, finite-capsule release, curing or mechanical recovery was computed in this package.</div><p>13 figure compositions; native source hashes and captions are in the figure manifest. Open an image for full resolution.</p><nav><a href="FINAL_AUDIT.md">Execution audit</a><a href="SCIENTIFIC_GAPS_AND_METHODS.md">Scientific limits</a><a href="RECOVERY_AND_REPRODUCTION.md">Rerun/rollback</a><a href="DELIVERABLE_STATUS.csv">26 deliverables</a><a href="FIGURE_REQUEST_STATUS.csv">34 requested figures</a><a href="FIGURE_MANIFEST.json">Figure provenance</a></nav><h2>Actual capillary animation</h2><p>Reservoir-fed slit, 3,200 cells, 51 saved states spanning 0–500 microseconds. Playback 12.75 seconds. The liquid advances 24.4563 micrometres from its initial 100-micrometre position. This is not a capsule-release or healing animation.</p><video controls preload="metadata" src="'''+relative(media/'computed_capillary.mp4')+'''"></video><p><a href="'''+relative(media/'computed_capillary.mp4')+'''">MP4</a> | <a href="'''+relative(media/'preview.gif')+'''">GIF preview</a> | <a href="'''+relative(media/'frame_manifest.json')+'''">Saved-frame provenance</a></p><section class="grid">'''+''.join(cards)+'''</section><footer>Local files only. No remote scripts, analytics or public sharing endpoint. The rejected first raster export remains preserved outside this gallery.</footer></main></html>'''
    (BASE/'RESULTS_GALLERY.html').write_text(text,encoding='utf-8')
    print(json.dumps({'deliverables':len(rows),'requested_figures':len(rr),'actual_figure_compositions':len(figures),'gallery':str(BASE/'RESULTS_GALLERY.html')},indent=2))
if __name__=='__main__':run()
