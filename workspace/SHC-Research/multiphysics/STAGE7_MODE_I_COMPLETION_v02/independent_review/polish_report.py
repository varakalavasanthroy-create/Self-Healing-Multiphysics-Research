"""Preserve the generated draft and edit only the requested Markdown report."""
import hashlib
import json
from pathlib import Path
import shutil

HERE = Path(__file__).resolve().parent
CAMPAIGN = HERE.parent
REPORT = CAMPAIGN / 'EXECUTION_AND_FINDINGS.md'
BACKUP = CAMPAIGN / 'analysis_adapter_failures/report_draft_01.md'


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


FINAL = '''# G01 Stage 7 cohesive integration study

Two native Workbench Mechanical solves reused the original G01 epoxy-PMMA model with 196,982 SOLID187 elements and 4,824 HSFLD242 cavity elements. Each of the 881 parent cohesive faces received either 16 or 64 conforming INTER204 children. Native constraint equations retain the same parent quadratic displacement field and structural degrees of freedom. Both runs belong to the existing unified PMMA research project.

## Native results

| Native quantity at 50 nm support separation | 16 children | 64 children |
|---|---:|---:|
| Cohesive-parent normal opening (pm) | 94.6316418 | 94.5371137 |
| Native sampled normal opening (pm) | 82.1143292 | 88.201238 |
| Native sampled traction (MPa) | 31.99518 | 34.366896 |
| Work-energy relative difference (%) | 0.013708823 | 0.0137088202 |
| Conditional absolute cavity pressure (kPa) | 44.9507858 | 44.9507868 |
| Native-minus-independent EOS pressure (Pa) | 38.7265466 | 38.7265451 |
| Elements with nonzero native SEND:DAMAGE output | 0 | 0 |

These terminal values come from state 5 of `G01_COMPOSITE16_NATIVE_READBACK.json` and `G01_COMPOSITE64_NATIVE_READBACK.json`. `NATIVE_INTEGRATION_COMPARISON.csv` contains the five-state comparison, and `G01_NATIVE_INTEGRATION_COMPARISON.png` plots the saved states. The cohesive-parent openings describe the potential fracture band, separately from the opening of the pre-existing crack.

The retained conditional Mode I-dominated law has an onset opening of 100.091912 pm. Both readbacks pass their ten recorded checks, including the loaded crack-gap, cavity-pressure, mass and work-energy checks. The unloaded arithmetic observation remains separately preserved. No claim about unobserved loading states follows from these saved-state checks.

Across the four loaded states, the largest difference in parent-polynomial peak opening is 0.099990407811%, and the largest difference in paired cohesive energy is 0.0567115017653%, each scaled by the 64-child value. The matched summary quantities therefore pass the frozen 5% screen. This establishes the tested summary sensitivity to cohesive integration on one unchanged structural mesh. Common-location full spatial field norms, structural mesh convergence and local propagating-front accuracy remain unqualified. The separate G01 half-stiffness specimen comparison is prepared and has not been executed.

Native sampled opening and traction maxima change by approximately 6.901%, exceeding 5%. The quadrature locations differ between the two runs. These observed differences remain in the record and establish no matched-point pressure-accuracy pass. The paired cohesive energy is recoverable secant energy on the virgin branch. Fracture dissipation is a separate quantity. Native `SEND:DAMAGE` is an energy output, not a dimensionless damage fraction. Its reported zero values do not qualify convergence of a nonzero damage-evolution or dissipation regime.

The native constraint-equation coupon reproduced the directly prescribed 16-child traction and separation exactly at reported precision. Its external-work relative difference was 5.8234592449e-14. Actual MATLAB MCP calculations and independent Python polynomial integration both recover local trace rank 6 after subdivision. These are mathematical and numerical verification results.

The earlier one-triangle G01 result and fixed-trace hotspot replay are preserved. Subdivision detected damage for that prescribed replay trace. Re-equilibration changes the specimen's displacement response when integration changes, so the replay alone does not predict physical crack growth.

## Whole-face certificate and adapter recovery

The first queued certificate attempt passed a child-element count into the mapper for the original 881 parent faces. That analysis adapter failed on incompatible array sizes after the native solves had completed successfully. Its script and failure log remain in `analysis_adapter_failures/certifier_01`. The historical `POSTPROCESSING_COMPLETION.json` and `DELIVERY_COMPLETION.json` retain their `STOPPED_FOR_REVIEW` statuses.

The corrected adapter uses the pinned original parent plan and preserves both native result hashes. No native solve was repeated. `WHOLE_FACE_VECTOR_GAP_CERTIFICATE.json` now certifies all ten saved fields, five per integration level, with zero uncertified subtriangles. Including the existing 2 fm arithmetic allowance, the largest certified vector-norm upper bounds are 99.0724185 pm for 16 children and 98.9701329 pm for 64 children. Both are below the conditional 100.091912 pm onset. The Bernstein bound covers each complete parent triangle and is sufficient for any unit local normal, without relying on a fixed sampling grid.

`STAGE7_SCOPE_CLARIFICATION.json`, read with `STAGE7_ADMISSION.json` and the corrected certificate, records the current analysis status. It supersedes the queued technical stop as the current result while preserving the failed attempt. This recovery changes no scientific acceptance criterion or physical admission.

## Scientific admission

Physical Stage 7 remains unqualified. The target epoxy batch, hardener, cure and matched fracture calibration remain unidentified. The 39 MPa and 78.071691 J/m² epoxy law retains its conditional literature scope. The shell remains PMMA. Thin-shell failure properties and curved epoxy-PMMA interface calibration remain open.

The cavity retains its conditional sealed gas-liquid pressure-volume law, a 1.5 GPa liquid bulk modulus, initial gas fraction 1e-4 and initial absolute pressure 101325 Pa. These remain assumptions rather than target measurements. Target filling fraction, initial pressure and gas/cavitation response are unresolved physical inputs.

Original Gate 6A remains REJECTED. The existing stationary 10 nm Mode I numerical admission remains within its established scope. No physical crack propagation, PMMA rupture, mechanically generated hydraulic breach, production Fluent release, cure, mechanical recovery or experimental validation is admitted. All 240 candidate records are preserved byte-for-byte.

## Applications, tools and security

The solves used Workbench journals and Mechanical `Solution.Solve(True)`, with supporting APDL command objects. Actual Mechanical MCP calls checked installation and detached-session status. That MCP had no attached model backend, so the solves are attributed to Workbench automation. Actual MATLAB MCP, scientific-evidence MCP and local-agent MCP receipts are in `matlab/` and `tool_use/`. Existing RTK, the detached token optimizer and immutable Axiom graph reads assisted navigation. No increase in account usage limits is claimed.

Execution retained the shared byte-range lock, 12 GiB RAM and 20 GiB disk guards, and two-core solving. `NATIVE_EXECUTION_MANIFEST.json` indexes the native archives and result hashes. Computer-control scope refused the security-prompt interaction. Firewall settings, credentials and global application settings were unchanged. Prefect heavy-worker dispatch remains disabled while authentication is unqualified. This Stage 7 increment did not launch Fluent. The last admitted A03 checkpoint remains 15 ns.

Preserved native warnings cover documented triangular degeneration, inactive shape checking, out-of-core storage and sparse pivoting. Solver convergence does not clear those warnings. Pressure, gap and work checks retain their original limits. Storage recovery records in `tool_use/` index verified inactive archives moved to D: and lossless NTFS compression. Native evidence remains preserved.

## Reproducibility

Editable projects and archives remain in `D:/SHC-Research-Backups/STAGE7_MODE_I_COMPLETION_v02/G01_COMPOSITE16` and `D:/SHC-Research-Backups/STAGE7_MODE_I_COMPLETION_v02/G01_COMPOSITE64`. The portable ZIP contains analysis workers, numerical fields, native contours, inventories, the preserved registry and hash manifests. Large native files are indexed by path, size and SHA-256. Original source trees and credentials are excluded.

The read-only `verify_evidence_package.py` command checks ZIP CRC and every portable file hash. Its `--native` option also hashes the indexed large native files. It cannot launch a solver.
'''


def numeric_table(text):
    rows = []
    for line in text.splitlines():
        if line.startswith('|'):
            cells = [x.strip() for x in line.split('|')[1:-1]]
            if len(cells) == 3:
                try:
                    rows.append(tuple(float(v) for v in cells[1:]))
                except ValueError:
                    pass
    return rows


if __name__ == '__main__':
    old = REPORT.read_text(encoding='utf8')
    original_sha = digest(REPORT)
    assert not BACKUP.exists()
    assert numeric_table(old) == numeric_table(FINAL)
    assert len(numeric_table(FINAL)) == 7
    for name in ('WHOLE_FACE_VECTOR_GAP_CERTIFICATE.json','STAGE7_SCOPE_CLARIFICATION.json',
                 'G01_COMPOSITE16_NATIVE_READBACK.json','G01_COMPOSITE64_NATIVE_READBACK.json'):
        assert (CAMPAIGN/name).is_file()
    certificate=json.loads((CAMPAIGN/'WHOLE_FACE_VECTOR_GAP_CERTIFICATE.json').read_text(encoding='utf8'))
    assert certificate['all_saved_parent_fields_certified'] and len(certificate['states']) == 10
    assert all(x['uncertified_subtriangles'] == 0 for x in certificate['states'])
    BACKUP.parent.mkdir(exist_ok=True)
    shutil.copyfile(REPORT,BACKUP)
    assert digest(BACKUP) == original_sha
    REPORT.write_text(FINAL,encoding='utf8',newline='\n')
    assert numeric_table(REPORT.read_text(encoding='utf8')) == numeric_table(old)
    receipt={
        'status':'REPORT_PROSE_POLISHED_WITH_DRAFT_PRESERVED',
        'original_report_sha256':original_sha,'preserved_draft':BACKUP.as_posix(),
        'preserved_draft_sha256':digest(BACKUP),'polished_report_sha256':digest(REPORT),
        'original_sections_reviewed':4,'sections_unreviewed':[],
        'numeric_table_values_unchanged':True,'native_results_or_other_JSON_changed':False,
        'workbook_changed':False,'native_solver_rerun':False,
        'skill':'C:/Users/Admin/.agents/skills/humanizer/SKILL.md',
    }
    with (HERE/'REPORT_PROSE_REVIEW.json').open('x',encoding='utf8') as stream:
        json.dump(receipt,stream,indent=2);stream.write('\n')
    print(json.dumps(receipt,indent=2))
