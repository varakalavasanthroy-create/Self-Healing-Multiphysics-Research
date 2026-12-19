from pathlib import Path
import csv, json, hashlib

ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/'analysis'
def load(name): return json.loads((OUT/name).read_text(encoding='utf-8'))
inventory=list(csv.DictReader((OUT/'source_inventory.csv').open(encoding='utf-8-sig')))
checks={x['Path']:x for x in load('csv_checks.json')}
texts={x['Path']:x for x in load('text_index.json')}
images={x['Path']:x for x in load('image_metadata.json')}
books={x['Path']:x for x in load('workbook_contents.json')}
decks={x['Path']:x for x in load('presentation_contents.json')}
videos={x['name']:x for x in load('video_metadata.json')}
duplicates={p:'; '.join(q for q in group if q!=p) for group in load('inventory_summary.json')['identical_files'] for p in group}
issues={
'00_governance/PROJECT_MASTER_ROADMAP.md':'Stale stage statuses conflict with tracker/final report. Report finding 11.',
'00_governance/PROJECT_POSITION_TRACKER.md':'Current Stage10 summary coexists with stale Stage1 substatus and 8/10 citation count. Findings 7 and 11.',
'00_governance/STAGE_2_CHECKPOINT.md':'8/10 confirmed citation headline disagrees with crosscheck outcomes; historical thickness gap later updated. Findings 7 and 8.',
'01_literature/full_corpus/FULL_CORPUS_SCIENTIFIC_EVIDENCE.xlsx':'Equations rows5-6 shifted; Conflicts_And_Gaps has unheaded populated cells G3:H3; old thickness status. Findings 4 and 8.',
'01_literature/pilot/PILOT_SCIENTIFIC_EVIDENCE.xlsx':'Equations row6 shifted and confidence missing. Finding 4.',
'01_literature/full_corpus/STAGE1_9_SCIENTIFIC_CONSISTENCY_AUDIT.md':'10/39 deep-extraction boundary; material/group attribution and historical thickness evidence need reconciliation. Findings 7 and 8.',
'01_literature/pilot/archived_conflicting_run/run_pilot_extraction.py':'SyntaxError at line12; archived conflicting script. Finding 12.',
'03_architecture/DATA_CONTRACTS.md':'Tier-A promotion should require value/material-level evidence, not merely a crosschecked citation. Finding 7.',
'04_matlab_core/implementation/crackPlaneStressField.m':'Live checks reproduce true validity with missing/invalid geometry and stale far-field note. Finding 2.',
'04_matlab_core/tests/test_crackPlaneStressField.m':'Hardcoded external project path; custom PASS struct; no invalid-option coverage. Findings 1 and 2.',
'04_matlab_core/tests/test_deliveredVolumeScalingVsD18.m':'Hardcoded external dependencies; diagnostic slope check, no pass/fail criterion. Findings 1 and 2.',
'04_matlab_core/implementation/STAGE4_ASSUMPTION_RECORD.md':'Documents recovered 2.38um source evidence and uncalibrated assumptions; heuristic validity is not physical validation. Finding 8.',
'05_integration/literature_freeze_manifest.csv':'33 frozen extracts versus39 now present; original33 hashes match. Finding 7.',
'05_integration/N8N_ARCHITECTURE.md':'Documents external routing skeleton; no local workflow export; not full model integration. Finding 1.',
'05_integration/INTEGRATION_TEST_REPORT.md':'Historical skeleton-run evidence; external service not re-executed in review. Finding 1.',
'06_computational_workflow/VISUALIZATION_MANIFEST.md':'Claims Simulink figure is real RMSE/GREEN comparison, but PNG says NOT EXECUTED; 400-capsule description differs from193 shown. Findings 6 and 10.',
'06_computational_workflow/visualizations/2d_figures/22_MATLAB_Simulink_comparison.png':'NOT EXECUTED placeholder contradicts GREEN result records and manifest. Finding 6.',
'06_computational_workflow/visualizations/2d_figures/29_design_map.png':'Thickness-rupture title says decreasing while plotted curve increases. Finding 6.',
'06_computational_workflow/visualizations/2d_figures/16_transport_sensitivity.png':'Explicitly distinguishes fluid-sensitive transport time from reservoir-limited final extent; relevant to Morris interpretation. Finding 9.',
'06_computational_workflow/visualizations/3d_figures/3D_03_realization_table.csv':'193 capsules;175 unencountered,18 encountered/intact,0 ruptured. One realization only. Finding 10.',
'07_multiphysics_validation/FEA_PDE_TOOLBOX_CROSSCHECK.md':'Historical same-boundary-value-problem verification; peak difference0.476%; does not establish physical validation. Finding 10.',
'08_uncertainty_sensitivity_reliability/SENSITIVITY_ANALYSIS.md':'Factor10 error in micrometer tail conversion; shellE mislabeled matrix modulus; revisit fluid response interpretation. Findings 6 and 9.',
'08_uncertainty_sensitivity_reliability/RELIABILITY_AND_CONFIDENCE_INTERVALS.md':'Distinguishes filling upper bound and sampling CI; mean-diameter CI cannot certify all response uncertainties. Findings 9 and 10.',
'09_optimization_engineering_design/DESIGN_MAPS.md':'Six45-point CSVs called12 points; spacing described as fixed-density effect without density column. Finding 6.',
'09_optimization_engineering_design/DESIGN_OPTIMIZATION_RESULTS.md':'Pareto feasibility gap; acknowledges refinement worse than grid and boundary optimum. Finding 5.',
'09_optimization_engineering_design/paretoObjectives.csv':'16/21 rows violate documented volumeFraction<0.20; max0.8988286. Finding 5.',
'09_optimization_engineering_design/paretoDesigns.csv':'Pair by row with objective table; nondomination does not imply documented engineering feasibility. Finding 5.',
'09_optimization_engineering_design/refined.csv':'Objective -0.0005384913 worse than grid best -0.0007198022. Finding 5.',
'09_optimization_engineering_design/gridSearch.csv':'1620 rows; best objective -0.0007198022, at thickness/density bounds. Finding 5.',
'09_optimization_engineering_design/map_diameterSpacing.csv':'45 paired coordinates, density absent; cannot support fixed-density spacing interpretation. Finding 6.',
'10_final_verification_validation_handover/FINAL_PROJECT_REPORT.md':'Historical evidence summary; terminology/status conflicts and unexecuted validation remain. Findings 10 and 11.',
'10_final_verification_validation_handover/REPRODUCIBILITY_GUIDE.md':'Requires external source and short-path working copy; full model is not packaged here. Finding 1.',
'10_final_verification_validation_handover/UNCERTAINTY_REPORT.md':'Broad Sobol-sum gates do not show estimator convergence; fluid-sensitivity anomaly may be response-dependent. Finding 9.',
'10_final_verification_validation_handover/stage10_fresh_test_results.csv':'29 historical passed records inspected; not a fresh run in this review.',
'10_final_verification_validation_handover/finalGate_table.csv':'A/B/C/G GREEN; D/E/F NOT EXECUTED; H AMBER. Historical gate evidence.',
'research/PAPER_CATALOG.md':'F36-F39 error/zero-length statuses stale relative to existing extracts. Finding 7.',
'research/ASSUMPTION_AND_GAP_REGISTER.md':'Unpopulated template. Finding 7.',
'research/EQUATION_EVIDENCE_REGISTER.csv':'Header only; no evidence records. Finding 7.',
'research/PARAMETER_EVIDENCE_REGISTER.csv':'Header only; no evidence records. Finding 7.',
'ppt/MidTerm_Review_Vasanth_Roy.pptx':'14 slides; objective2 differs from standalone deck; recovered-property model acknowledged future work on slide13. Finding 11.',
'ppt/Slide6_Research_Objectives.pptx':'Standalone planned fracture-FEM objective conflicts with revised midterm objective. Finding 11.',
'ppt/Slide4_Research_Gaps.pptx':'Notes appropriately bound novelty to reviewed papers and identify unreviewed citation. Finding 11.',
'ppt/Slide5_Problem_Statement.pptx':'Planned rupture-filling-recovery chain; does not establish a completed recovery model. Finding 11.',
'ppt/Literature_Review_Analytical_Modeling_Approaches.pptx':'Single-slide literature comparison; broad novelty wording should be bounded to reviewed evidence. Finding 11.',
'ppt/Literature_Review_Foundational_Studies.pptx':'Single-slide foundational literature comparison; check scope of no-mechanics-criterion wording. Finding 11.',
}
image_roles={
'231143':'Capsule distribution and crack-intersection schematic',
'231306':'Capsule rupture, catalyst and polymerization sequence',
'231401':'Crack/spherical-inclusion loading schematic',
'231411':'Ruptured hollow capsule SEM image,20um scale',
'231440':'Capsule population SEM image,200um scale',
'231645':'Epoxy/amine dual-capsule chemistry illustration',
'231901':'Equivalent-cell lattice geometry schematic',
'231913':'Equivalent-cell crack/capsule intersection schematic',
'231957':'Fiber/interface/matrix finite-element mesh illustration',
'232453':'Core-shell-matrix cross-section schematic',
'232618':'Capsule healing process illustration',
'232708':'Microcapsule preparation-process diagram',
'232850':'Time-sequence tomography and crack/healing illustration',
}
records=[]
for item in inventory:
    p=item['Path']; ext=item['Extension']; name=Path(p).name
    role=Path(p).stem.replace('_',' ')
    level=''; assessment=''; limitations=''
    if p in texts:
        t=texts[p]
        if t['headings']: role=t['headings'][0].lstrip('# ').strip()[:200]
        level='Text content indexed; document/source consistency review where cited'
        assessment=f"{t['lines']} lines; {t['characters']} characters."
        limitations='Historical execution claims were not rerun unless explicitly stated in report.'
        if 'extracted_text/' in p or 'PAPER_BY_PAPER_EXTRACTION/' in p or name.startswith('extracted_'):
            role='Extracted literature text: '+name
            level='Text/provenance/duplicate inspection; targeted scientific evidence checks'
            limitations='No new exhaustive peer review or original-page equation verification for this paper.'
    if ext=='.csv':
        c=checks[p]; role='Structured table: '+', '.join(c['header'][:4])
        level='All rows parsed; field-count checks; substantive checks where cited'
        assessment=f"{c['rows']} data rows; {c['columns']} declared columns."
        if c['malformed']: assessment+=' MALFORMED lines '+', '.join(str(x['line']) for x in c['malformed'])+'. See finding3.'
        limitations='Rectangular structure alone does not establish scientific correctness or provenance.'
    elif ext=='.xlsx':
        b=books[p]; role='Scientific evidence workbook'
        level='All worksheet cell values extracted and reviewed'
        assessment='; '.join(f"{s['name']}: {s['rows']-1} data rows" for s in b['sheets'])
        limitations='Read-only values/schema inspection; no Excel rendering or source-PDF equation certification.'
    elif ext=='.pptx':
        d=decks[p]; role='Presentation: '+next((v for v in d['slides'][0]['paragraphs'] if v),'untitled')
        level='All slide text and available notes reviewed'
        assessment=f"{len(d['slides'])} slides; {len(d['notes'])} note parts."
        limitations='PowerPoint visual layout not rendered; literature novelty not independently searched.'
    elif ext=='.png':
        im=images[p]; level='Decoded/integrity checked and visually inspected'
        assessment=f"{im['width']}x{im['height']} pixels; {im['mode']}."
        limitations='Image readability does not verify the generating model or establish an experiment.'
        if p.startswith('images/'):
            role=image_roles.get(name[-10:-4],role)
            for stamp,desc in image_roles.items():
                if stamp in name: role=desc
            limitations='Source screenshot; no dedicated bibliographic figure mapping in images folder.'
        if '/3d_figures/' in p: assessment+=' Pale outer labels reduce legibility on white background.'
    elif ext=='.mp4':
        v=videos[name]; level='All frames decoded; final frame visually sampled'
        assessment=f"{v['framesRead']} frames; {v['duration']} seconds; {v['frameRate']}fps; {v['width']}x{v['height']}."
        limitations='Not a frame-by-frame scientific review; data/schematic/conditional labels must be retained.'
    elif ext=='.m':
        level='Full source read; standalone helper statically and behaviorally checked'
        limitations='External model and historical test suite not rerun.'
    elif ext=='.py':
        level='Source inspection and AST syntax parsing; no execution'
        assessment=next(x['result'] for x in load('python_checks.json') if x['Path']==p)
        limitations='Archived script; external paths/dependencies not executed.'
    if p in issues: assessment+=' '+issues[p]
    records.append({'Path':p,'Role':role,'Inspection':level,'Assessment':assessment,'Limitations':limitations,'Identical_copy':duplicates.get(p,''),'Bytes':item['Bytes']})
with (OUT/'FILE_BY_FILE_REVIEW.csv').open('w',newline='',encoding='utf-8-sig') as f:
    w=csv.DictWriter(f,fieldnames=records[0].keys()); w.writeheader(); w.writerows(records)
changed=[]
for r in inventory:
    if hashlib.sha256((ROOT/r['Path']).read_bytes()).hexdigest()!=r['SHA256']: changed.append(r['Path'])
verification={'review_entries':len(records),'unique_paths':len(set(r['Path'] for r in records)),'original_source_files_changed':changed,'all_original_paths_exist':all((ROOT/r['Path']).is_file() for r in inventory),'malformed_csv_files':sum(bool(c['malformed']) for c in checks.values()),'malformed_csv_rows':sum(len(c['malformed']) for c in checks.values()),'video_frames_decoded':sum(v['framesRead'] for v in videos.values())}
(OUT/'review_verification.json').write_text(json.dumps(verification,indent=2),encoding='utf-8')
print(json.dumps(verification,indent=2))
