"""Pin source variants, prepare figure assets and write the pre-build mapping."""
from pathlib import Path
import csv
import hashlib
import json
import re
import shutil
import zipfile

import pymupdf as fitz
from PIL import Image
from inspect_inputs import (
    ARCHIVE, ATLAS, IMPORTED, INDEX, LOCAL_MODEL, OUT, REPORT, RUN, WORK, atlas_rows, sha,
)

MODEL = 'SHC-Research/models/analytical-v1/engineering_enhancement/'
IMPORT = 'SHC-Research/imports/analytical-9e20085dd0f6/'
DESKTOP = RUN.relative_to(WORK).as_posix() + '/'
CORRECTED = 'corrected_model/'
FRAMEWORK = 'framework/'
FIGURES = OUT / 'figures_extracted'
MAPPING = OUT / 'source_mapping'

# name, report pages, report equations, functions, candidate atlas pages, selected assets,
# evidence, primary result, result file references
STAGES = [
    ('Research Architecture and MATLAB Source Audit', '2', [], ['ProjectConfig', 'parameterEvidenceTable', 'runDesktop18Phases'], [2,203], ['cutaway'],
     'Source audit and conceptual geometry', 'Accepted desktop run 09745c7a-d259-4b67-aef0-2622db4f6605', [DESKTOP+'state.json', DESKTOP+'source_hashes.json']),
    ('MATLAB Execution, Configuration and Reproducibility', '3', [], ['ProjectConfig.configId','runAllPhases','projectPaths','runAllTests','runDesktop18Phases','runImportedVerification','which -all'], [205,32], ['execution'],
     'Desktop software execution and verification', 'MATLAB R2026a Update 5, 18 software phases, 92 required checks, two optimizer exclusions', [DESKTOP+'phase18_report.json',DESKTOP+'phase_status.csv',DESKTOP+'verification/desktop_verification.json']),
    ('Multiphysics MATLAB Computational Framework','4',[],['capsuleGeometry','williamsCrackField','solveThreeRegionHydrostatic','solveThreeRegionDeviatoric','encounterProbability','volumetricWeibull','CapsulePopulation','uncertaintyQuantification','designOptimization','WEIBULL_PARAMETER_ESTIMATION','rompHistory','ROMP_PARAMETER_ESTIMATION','verifyThreeRegionLimits'],[35,36,37,38],['population3d','workflow'],
     'Archived simulated population and desktop workflow schematic', 'One archived RSA realization, 64 of 64 capsules placed, φ = 0.0342', [DESKTOP+'phase_status.csv','SHC-Research/docs/MATLAB_18_PHASES.md']),
    ('Spherical Capsule Geometry and Constitutive Inputs','5',[1,2],['ProjectConfig','capsuleGeometry','elasticToBulkShear'],[2,19,203],['geometry','crosssection'],
     'Archived analytical geometry and editable schematic', 'D = 40.28 µm, h = 2.38 µm, b = 20.14 µm, a = 17.76 µm', [MODEL+CORRECTED+'config/ProjectConfig.m']),
    ('Mode I Crack-Tip Stress and Displacement Fields','6',[3,4,5,6,7,8],['williamsCrackField','principalStresses','finiteFieldValidity'],[3,8,48],['crackfield'],
     'Archived analytical MATLAB curves and configured desktop benchmark', 'K_I = 0.4213 MPa√m, r = 201.4 µm, p ≈ 11.84 MPa', [DESKTOP+'phase_03/phase_results.mat',MODEL+CORRECTED+'config/ProjectConfig.m']),
    ('Core–Shell–Matrix Elastic Stress Solution','7',[9,10,11,12,13],['solveThreeRegionHydrostatic','solveThreeRegionDeviatoric','crackTipShellStress'],[5,6,7],['radial'],
     'Archived numerical curves and accepted desktop analytical output', 'Desktop near-tip core pressure −7.3173277 MPa in model sign convention', [DESKTOP+'phase_04/phase_results.mat','MATLAB_ONLY_REPORT/SAVED_MAT_ARRAY_INDEX.csv']),
    ('Displacement Modes, Stress Assembly and Numerical Integration','7–8',[14,15,16],['threeRegionModeKernels','solveThreeRegionDeviatoric','solveEquilibrated','shellStressCoefficient','shellQuadrature'],[4,6,7,33],['angular'],
     'Archived MATLAB traction reconstruction and analytical integration rule', 'Archived traction C₀ ≈ 8.3718 MPa and C₂ ≈ 0.4960 MPa', [DESKTOP+'phase_04/phase_results.mat',MODEL+FRAMEWORK+'+shm/+mechanics/shellQuadrature.m']),
    ('Probabilistic Rupture and Composite Material Response','9',[17,18,19,20,21],['encounterProbability','weibullFailure','weibullSizeEffect','volumetricWeibull','moriTanaka'],[9,10,11],['rupture'],
     'Archived MATLAB point-Weibull sweep and analytical models', 'P_r = 1−e^(−1) ≈ 0.632 at H = 1', [DESKTOP+'phase_05/phase_results.mat',MODEL+CORRECTED+'config/ProjectConfig.m']),
    ('Monte Carlo Capsule Population and Spatial Distribution','10',[],['CapsulePopulation.sample','monteCarloConvergence','rsaHardCore','pairCorrelation','ripleyK'],[19,20,21,133],['population'],
     'Archived sampling result, report plot from saved MATLAB CSV', 'N = 100,000, mean 40.2036 µm, 95% half-width 0.06205 µm, correlation ≈ 0.589, slope −0.464', [IMPORT+'08_uncertainty_sensitivity_reliability/p7_monteCarloConvergence.csv']),
    ('Latin Hypercube, Morris and Sobol Sensitivity Analysis','11',[22],['uncertaintyQuantification'],[27,28,29,135],['sensitivity'],
     'Archived conditional sensitivity, report plot from saved MATLAB CSVs', 'Sobol ST_m = 0.8619875 and ST_σ0 = 0.5974154. Morris μ*_σ0 = 0.04443 and μ*_m = 0.03307', [IMPORT+'08_uncertainty_sensitivity_reliability/'+name for name in ('p10_sobol.csv','p10_morris.csv')]),
    ('Capsule Design Optimization and Pareto Trade-Offs','12–13',[23,24],['designObjective','designOptimization','fmincon','gamultiobj','shcConditionalGrid'],[22,30,129],['design'],
     'Archived and desktop calculations, report plot from saved MATLAB CSVs', 'Archived D/h/n = 76.3636 µm/6 µm/2×10¹¹ m⁻³, J = −0.0007198022. Desktop 60 µm/7.2 µm/10¹¹ m⁻³, J = −0.0006293867, 27 rows, six nondominated', [IMPORT+'09_optimization_engineering_design/'+n for n in ('gridSearch.csv','paretoObjectives.csv')]+[DESKTOP+'phase_17/'+n for n in ('conditional_candidates.csv','conditional_pareto.csv','phase_summary.json')]),
    ('Weibull Inference and Censored Failure Data','14',[25,26,27],['WEIBULL_PARAMETER_ESTIMATION','exportSyntheticFitFixture','fminsearch'],[9],['censoring'],
     'Desktop synthetic numerical fit and reproduced mathematical illustration', '240 exact synthetic failures, σ₀ = 119.9955024 MPa, m = 4.012323834', [DESKTOP+'phase_11/synthetic_fit_oracle.json']),
    ('Healing-Agent Polymerization and Reaction Kinetics','15',[28,29,30,31],['shm.cure.rompHistory','ode15s','ROMP_PARAMETER_ESTIMATION','MODE_I_II_III_CALIBRATION'],[97,139,204],['cure'],
     'Desktop synthetic ROMP effective-rate test, report plot from saved fit', 'a ≈ 1×10⁻³ s⁻¹, b ≈ 5×10⁻⁴ s⁻¹', [DESKTOP+'phase_13/phase_summary.json',DESKTOP+'phase_14/phase_summary.json']),
    ('Uncertainty Propagation and Numerical Prediction Validation','16',[32],['propagateParameterUncertainty','shcEvidenceCategory','shcHeldOutMetrics'],[27,133,139],['residual'],
     'Desktop held-out synthetic self-consistency test', '40 times, RMSE 1.41607×10⁻¹¹, MAE 1.29594×10⁻¹¹, MARE 2.21358×10⁻¹¹', [DESKTOP+'phase_18/'+n for n in ('synthetic_heldout.csv','phase_summary.json')]),
    ('Analytical Verification, Stress Concentration and Research Findings','17–18',[],['verifyThreeRegionLimits','regressionBenchmarks','shellGridConvergence','solveEquilibrated','principalStresses'],[4,33,131,137,162],['peakfields'],
     'Accepted desktop analytical fields and software verification', '16.8008718 MPa at 0° and 5.5828891 MPa at 90°, both at r/b ≈ 0.8818272. Residuals 5.95784×10⁻¹⁶ and 2.10044×10⁻¹⁶', [DESKTOP+'phase_04/phase_results.mat','MATLAB_ONLY_REPORT/SAVED_SHELL_FIELDS.csv',IMPORT+'10_final_verification_validation_handover/frozen_benchmark_crosscheck.csv']),
]

# Crop bounds are normalized original-image coordinates. Crops are applied only to
# separable panels and retain their axis labels, units, complete data and legends.
ASSETS = {
    'cutaway': (203, (0,.105,.485,.875), 'Cutaway from structural input geometry. Spherical shell and pressure-only core, coordinates in µm.'),
    'population3d': (35, None, 'Archived simulated capsule placement and crack plane in one three-dimensional realization.'),
    'geometry': (2, (0,.19,.495,.82), 'Archived MATLAB crack–capsule section. Coordinates in µm.'),
    'crackfield': (3, None, 'Archived leading Mode I stress components divided by p versus crack angle.'),
    'radial': (7, None, 'Archived superposed three-region shell stress components versus normalized radius at 0° and 90°.'),
    'angular': (6, None, 'Archived outer-shell traction components and Legendre reconstruction versus shell polar angle.'),
    'rupture': (9, None, 'Archived point-Weibull sweep at σ₀ = 120 MPa. Stress in MPa and conditional probability dimensionless.'),
    'population': (133, None, 'Report plot of archived Monte Carlo mean diameter and nominal half-width versus sample count.'),
    'sensitivity': (135, None, 'Report plot of archived rupture Sobol indices and Morris μ* with effect-spread bars.'),
    'design': (129, None, 'Report plot of archived trade-off rows and desktop finite grid. Both axes are percentages and panel scales differ.'),
    'cure': (139, (0,0,.495,1), 'Saved synthetic effective-rate fit. Dimensionless conversion and network progress versus seconds.'),
    'residual': (139, (.489,0,1,1), 'Saved synthetic held-out prediction minus target versus evaluation time in seconds.'),
    'peakfields': (137, None, 'Saved desktop Phase 4 maximum principal stress fields. Crosses show sampled peaks. Independent colour scales in MPa.'),
}

NATIVE = {
    'execution': 'Editable execution workflow derived from the MATLAB drivers and accepted desktop run receipt.',
    'workflow': 'Editable dataflow diagram keyed to the report workflow and accepted software phase numbering.',
    'crosssection': 'Editable schematic of a spherical capsule section, with a, b, D and h labelled.',
    'censoring': 'Reproduced mathematical illustration of exact, right- and interval-censored observations. No experimental data.',
}


def write_json(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def ref(path):
    path = Path(path)
    return path.relative_to(WORK).as_posix() if path.is_relative_to(WORK) else str(path)


def locate_original(rows):
    for kind,name,*_ in rows:
        if kind != 'Local' or '\\reports\\restore' in name:
            continue
        candidate=Path(name)
        for folder in ('SHC-Research','MATLAB_ONLY_REPORT'):
            if folder in candidate.parts:
                rebased=WORK.joinpath(*candidate.parts[candidate.parts.index(folder):])
                if rebased.is_file():
                    return rebased
        if candidate.is_file():
            return candidate
    return None


def prepare_figure(key, atlas, archive, provenance):
    if key in NATIVE:
        return {'id': key, 'original_source_figure_filename': None, 'atlas_page_number': None,
                'local_source_path': None, 'caption': NATIVE[key], 'image_sha256': None,
                'evidence_classification': 'Illustrative generated figure, editable native PowerPoint diagram'}
    page, box, caption = ASSETS[key]
    rows = atlas_rows(page)
    title = atlas[page - 1].get_text().splitlines()[0].split(maxsplit=1)[1]
    origin = locate_original(rows)
    embedded = atlas[page-1].get_images()
    image_ref = embedded[0][0]
    extracted = atlas.extract_image(image_ref)
    proof = FIGURES / f'atlas_{page:03d}_embedded.{extracted["ext"]}'
    proof.write_bytes(extracted['image'])
    source = origin or proof
    dest = FIGURES / f'{key}__{title}'
    with Image.open(source) as im:
        if box:
            coords = tuple(round(a*b) for a, b in zip(box, im.size*2))
            image = im.crop(coords)
            image.save(dest)
            size = image.size
        else:
            shutil.copyfile(source,dest)
            size = im.size
    zip_entry = next((r[1] for r in rows if r[0] == 'Claude ZIP'), None)
    archive_hash = None
    if zip_entry in archive.namelist():
        archive_hash = hashlib.sha256(archive.read(zip_entry)).hexdigest()
    if archive_hash and origin:
        assert archive_hash == sha(origin), f'Original figure variant mismatch: {title}'
    producer_class = ('Conceptual input geometry' if key == 'cutaway' else
                      'Desktop synthetic test, report reconstruction from MATLAB exports' if key in ('cure','residual') else
                      'Desktop MATLAB numerical calculation, report reconstruction from saved field arrays' if key == 'peakfields' else
                      'Archived and desktop MATLAB numerical calculation, report reconstruction from saved CSVs' if key == 'design' else
                      'Archived MATLAB computation, report reconstruction from saved CSVs' if key in ('population','sensitivity') else
                      'Archived MATLAB computation')
    return {
        'id': key, 'original_source_figure_filename': title, 'atlas_page_number': page,
        'local_source_path': ref(origin) if origin else None, 'original_source_sha256': sha(source),
        'archive_entry': zip_entry, 'archive_entry_sha256': archive_hash,
        'atlas_embedded_sha256': sha(proof), 'atlas_embedded_path': proof.relative_to(OUT).as_posix(),
        'prepared_image': dest.relative_to(OUT).as_posix(), 'image_sha256': sha(dest), 'size_px': size,
        'normalized_crop': box, 'caption': caption, 'evidence_classification': producer_class,
        'underlying_data': provenance.get(Path(title).stem, []),
    }


def resolve_functions():
    source_roots = {
        'working_corrected_model': LOCAL_MODEL / CORRECTED,
        'imported_archive_corrected_model': IMPORTED / 'engineering_enhancement' / CORRECTED,
        'accepted_desktop_corrected_snapshot': RUN / 'source_snapshot/engineering_enhancement' / CORRECTED,
        'accepted_framework_snapshot': RUN / 'source_snapshot/engineering_enhancement/framework/+shm',
        'accepted_weibull_snapshot': RUN / 'source_snapshot/engineering_enhancement/phase11_calibration',
        'desktop_driver_and_adapters': WORK / 'SHC-Research/matlab',
    }
    # Expand verification and late-phase functions from their reviewed versioned branches.
    for name in ('phases12_18','formal_verification'):
        source_roots['accepted_'+name] = RUN / 'source_snapshot/engineering_enhancement' / name
    functions = {re.split(r'\.',name)[-1] for stage in STAGES for name in stage[3]}
    functions.update(('ProjectConfig','CapsulePopulation'))
    records = {}
    for role, directory in source_roots.items():
        for path in directory.rglob('*.m'):
            if path.stem in functions and 'regression_snapshot' not in path.parts:
                records.setdefault(path.stem, []).append({'role':role, 'path':ref(path), 'sha256':sha(path)})
    return records


def main():
    FIGURES.mkdir(exist_ok=True)
    MAPPING.mkdir(exist_ok=True)
    figures_provenance = json.loads((WORK/'MATLAB_ONLY_REPORT/FIGURE_PROVENANCE.json').read_text(encoding='utf8'))
    provenance = {figure['figure']:figure['sources'] for figure in figures_provenance}
    for sources in provenance.values():
        for item in sources:
            assert sha(WORK/item['path']) == item['sha256'], item['path']
    with fitz.open(REPORT) as report, fitz.open(ATLAS) as atlas, zipfile.ZipFile(ARCHIVE) as archive:
        assert (len(report),len(atlas)) == (20,213)
        assets = {name:prepare_figure(name,atlas,archive,provenance) for name in (*ASSETS,*NATIVE)}
    mappings = []
    for i,(title,pages,eq,func,candidates,figures,evidence,result,refs) in enumerate(STAGES,1):
        for name in refs:
            assert (WORK/name).is_file(), name
        mappings.append({
            'slide_number': i, 'stage_title': f'Stage {i} — {title}', 'engineering_report_section': f'{i}.1 and {i}' if i in (11,15) else str(i),
            'engineering_report_pdf_pages': pages, 'equation_numbers': eq,
            'unnumbered_models': {1:'Data lineage',2:'Execution and replay',3:'Computational workflow',7:'Legendre modes and scaling',8:'Poisson slab encounter',9:'Gaussian copula, lognormal and Monte Carlo sampling',10:'LHS and Morris',13:'Arrhenius temperature dependence',14:'Covariance propagation',15:'Analytical limits, regression and extremum refinement'}.get(i,''),
            'matlab_functions':func, 'candidate_atlas_pages':candidates, 'figures':[assets[name] for name in figures],
            'evidence_classification':evidence, 'primary_result_value':result,
            'numerical_source_files':[{'path':name,'sha256':sha(WORK/name)} for name in refs],
        })
    write_json(MAPPING/'Equation_Figure_Mapping.json',mappings)
    with (MAPPING/'Equation_Figure_Mapping.csv').open('w',encoding='utf-8-sig',newline='') as handle:
        columns = ['slide_number','stage_title','engineering_report_section','engineering_report_pdf_pages','equation_numbers',
                   'unnumbered_models','matlab_functions','candidate_atlas_pages','original_source_figure_filename','atlas_page_number',
                   'local_source_path','prepared_image','evidence_classification','figure_evidence_classification','primary_result_value',
                   'figure_caption','image_sha256','numerical_source_files']
        data = csv.DictWriter(handle,fieldnames=columns)
        data.writeheader()
        for row in mappings:
            for f in row['figures']:
                fields = {name:row[name] for name in columns if name in row}
                for name in ('equation_numbers','matlab_functions','candidate_atlas_pages'):
                    fields[name] = ', '.join(map(str,fields[name]))
                fields['numerical_source_files'] = ' | '.join(item['path'] for item in row['numerical_source_files'])
                fields.update({name:f.get(name) for name in ('original_source_figure_filename','atlas_page_number','local_source_path','prepared_image','image_sha256')})
                fields.update(figure_caption=f['caption'],figure_evidence_classification=f['evidence_classification'])
                data.writerow(fields)
    sources = {
        'report':{'path':ref(REPORT),'sha256':sha(REPORT),'pages':20,
                  'identical_workspace_copy':ref(WORK/'MATLAB_ONLY_REPORT/MATLAB_ENGINEERING_REPORT.pdf')},
        'atlas':{'path':ref(ATLAS),'sha256':sha(ATLAS),'pages':213,'index_path':ref(INDEX),'index_sha256':sha(INDEX),
                 'workspace_uncompressed_copy':ref(WORK/'MATLAB_IMAGE_ATLAS/ti.pdf'),
                 'workspace_uncompressed_sha256':sha(WORK/'MATLAB_IMAGE_ATLAS/ti.pdf')},
        'existing_crosswalk':{'status':'Unavailable in workspace, attachments and original archive search',
                              'requested_filename':'MATLAB_15_Stage_Equation_Figure_Crosswalk.pdf',
                              'fallback':'User-supplied stage candidates independently verified against supplied PDFs, atlas index and local evidence.'},
        'archive':{'path':ref(ARCHIVE),'sha256':sha(ARCHIVE),'import_path':ref(IMPORTED)},
        'accepted_desktop':{'id':RUN.name,'path':ref(RUN),'release':'MATLAB R2026a Update 5 (26.1.0.3346908)',
                            'source_hashes_sha256':sha(RUN/'source_hashes.json')},
        'function_source_variants':resolve_functions(),
        'figure_assets':assets,
        'evidence_status':{
            'analytical_result':'Equations and limiting cases under stated assumptions.',
            'archived_computation':'Imported MATLAB arrays, tables and figure assets linked by path and hash.',
            'desktop_computation':'Accepted MATLAB run 09745c7a-d259-4b67-aef0-2622db4f6605.',
            'synthetic_test':'Generated fixtures for Weibull inference, cure rates and held-out scoring.',
            'software_verification':'Recorded tolerances, regression results and driver checks.',
            'illustrative_generated_figure':'Editable explanatory diagrams inside the PPTX.',
            'independent_comparison':'Goodier supplies an analytical limit. A matched external-solver comparison is unestablished here.',
            'experimental_observation':'Target formulation measurements unavailable for the reported results.',
            'not_executed':'Simulink comparison in the accepted desktop run.',
        },
        'excluded_figures':{
            'atlas_005':'Angle-dependent hydrostatic invariant includes directional contribution. Stage 6 uses radial component curves.',
            'atlas_032':'Simulink green conflicts with desktop NOT_EXECUTED_TOOLBOX_UNAVAILABLE.',
            'atlas_162':'Historical axisymmetric PDE results are not matched independent evidence for the accepted comparison.',
            'atlas_204':'Published gel consistency screen is a separate scenario. Stage 13 uses the accepted desktop synthetic fit.',
            'atlas_205':'Structural execution record is from ANSYS, not the accepted MATLAB workflow.',
            'atlas_009_on_stage_12':'Forward point-Weibull sweep is not a censored fit. No direct fit visual located.',
        },
        'new_matlab_solve':False,
    }
    write_json(MAPPING/'Presentation_Source_Manifest.json',sources)
    print(f'Wrote a pre-build mapping for {len(mappings)} stages and {len(assets)} selected visual assets.')


if __name__ == '__main__':
    main()
