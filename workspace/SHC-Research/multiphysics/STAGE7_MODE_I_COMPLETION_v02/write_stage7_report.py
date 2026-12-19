"""Render executed measurements and unresolved admissions into the local record."""
import csv
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
def read(name):return json.loads((HERE/name).read_text(encoding='utf-8-sig'))
def text(name,value):
    with (HERE/name).open('x',encoding='utf8') as f:f.write(value.rstrip()+'\n')

if __name__=='__main__':
    a=read('STAGE7_ADMISSION.json')
    result={n:read(f'G01_COMPOSITE{n}_NATIVE_READBACK.json') for n in (16,64)}
    table=['| Native quantity at50nm |16children |64children |','|---|---:|---:|']
    metrics=[('Cohesive-parent normal opening (pm)','max_exact_parent_face_opening_m',1e12),
             ('Native sampled normal opening (pm)','max_native_gauss_opening_m',1e12),
             ('Native sampled traction (MPa)','native_max_normal_traction_Pa',1e-6),
             ('Work-energy relative difference (%)','relative_secant_work_energy_difference',100),
             ('Conditional absolute cavity pressure (kPa)','cavity_absolute_pressure_Pa_conditional',1e-3),
             ('Native-minus-independent EOS pressure (Pa)','native_minus_independent_EOS_pressure_Pa',1),
             ('Nonzero native damage elements','native_nonzero_raw_damage_elements',1)]
    for label,key,factor in metrics:
        table.append('|'+label+'|'+ '|'.join(f'{result[n]["states"][-1][key]*factor:.9g}' for n in (16,64))+'|')
    text('EXECUTION_AND_FINDINGS.md',f'''# G01 Stage7 native cohesive-integration study

Two native Workbench Mechanical specimen solves used the original epoxy-PMMA geometry, the retained196982SOLID187 elements and4824HSFLD242 cavity elements. Each of881 parent cohesive faces received16or64 conforming INTER204 children. Native constraint equations preserve the parent quadratic structural displacement field. These are separate integrations of one structural trial space.

{chr(10).join(table)}

Every value above comes from the matching G01_COMPOSITE16_NATIVE_READBACK.json or G01_COMPOSITE64_NATIVE_READBACK.json state5. The full five-state comparison is NATIVE_INTEGRATION_COMPARISON.csv. Different integration-point locations are identified explicitly. G01_NATIVE_INTEGRATION_COMPARISON.png plots the actual saved states.

The onset is{result[16]['frozen_onset_opening_m']*1e12:.9g}pm under the retained conditional ModeI-dominated cohesive law. Whole-face checks retain exact parent polynomial extrema, unsmoothed native fields and an independent Bernstein vector-norm certificate. The vector bound is sufficient for any unit local normal. It does not rely on a fixed spatial sampling grid.

The5% matched-quantity integration screen returned{a['same_parent_trace_integration_5pct_screen']}. This is a numerical comparison on the unchanged structural mesh. Structural mesh convergence, the prepared half-stiffness specimen comparison and unrestricted propagating-crack accuracy remain distinct requirements. Native zero damage is retained at its actual saved-state scope.

The isolated native CE coupon reproduced the directly prescribed16-child traction and separation exactly at reported precision. Its external-work relative difference was5.8234592449e-14. Independent actual MATLAB MCP calculations and Python polynomial integration both recover full local trace rank6 after subdivision. They are mathematical and numerical verification evidence.

The earlier one-triangle G01 result and the fixed-trace hotspot replay are preserved. Subdivision detected damage for that prescribed replay trace. The equilibrated specimen changes its displacement response after integration changes, so the replay is not a physical crack-growth prediction.

## Scientific admission

Physical Stage7 remains unqualified. The target epoxy batch, hardener, cure and matched fracture calibration remain unidentified. The39MPa and78.071691J/m2 epoxy law retains its conditional literature scope. The capsule remains PMMA. Thin-shell failure and curved epoxy-PMMA interface calibration remain open. The cavity retains its conditional sealed gas-liquid PV law,1.5GPa liquid bulk modulus,initial gas fraction1e-4 and initial absolute pressure101325Pa. These inputs are assumptions, not target measurements.

Original Gate6A remains REJECTED. Existing stationary10nm ModeI numerical admission remains in its established scope. No PMMA rupture, mechanically generated hydraulic breach, production Fluent release, cure, recovery or experimental validation is admitted. All240candidate records are preserved byte-for-byte.

## Applications, tools and security

The native solves used Workbench journals and Mechanical Solution.Solve(True), with supporting APDL command objects. Mechanical MCP installation and detached session diagnostics were actual calls. That MCP had no attached model backend, so the solves are attributed to Workbench automation. Actual MATLAB MCP, scientific evidence and local-agent MCP receipts are in matlab/ and tool_use/. Existing RTK, detached token-optimizer and immutable Axiom graph reads assisted navigation. No account usage-limit increase is claimed.

The existing shared byte-range lock,12GiB RAM and20GiB disk guards and two-core execution were retained. Native archives and result hashes are indexed in NATIVE_EXECUTION_MANIFEST.json. The security prompt interaction was refused by computer-control scope. No firewall settings, credentials or global application settings were changed. Prefect heavy-worker dispatch remains disabled while authentication is unqualified. Fluent was not launched by this Stage7 increment. Its last admitted A03 checkpoint remains15ns.

Native warnings include documented triangular degeneration, inactive shape checking, out-of-core storage and sparse pivoting. Solver convergence does not erase these warnings. Native pressure, gap and work checks retain their original limits. Storage recovery records in tool_use/ index verified inactive archives moved to D: and lossless NTFS compression. Native evidence was preserved.

## Reproducibility

Editable projects and archives remain on D:/SHC-Research-Backups/STAGE7_MODE_I_COMPLETION_v02/G01_COMPOSITE16 and G01_COMPOSITE64. The portable ZIP contains analysis workers, numerical fields, native contours, inventories, the preserved registry and hash manifests. Large native files are referenced by path,size andSHA256. Original source trees and credentials are excluded.

The read-only verify_evidence_package.py command checks ZIP CRC and every portable file hash. Its --native option additionally hashes the indexed large native files. It cannot launch a solver.
''')
    failures=[
      ['HISTORICAL_6A','REJECTED','Original full-patch pressure norms failed; unchanged','../STAGE7_MODE_I_COMPLETION_v01/STAGE7_ADMISSION.json'],
      ['HISTORICAL_SINGLE_TRIANGLE','PRESERVED','Underintegration missed whole-face onset excursions','../STAGE7_MODE_I_COMPLETION_v01/refined/REFINED_COHESIVE_QUADRATURE_DIAGNOSTICS.json'],
      ['TARGET_EPOXY','OPEN','Formulation,cure and matched fracture calibration missing','tool_use/TARGET_MATERIAL_READBACK.json'],
      ['TARGET_SHELL_INTERFACE','OPEN','Thin PMMA and curved interface failure calibration missing','tool_use/TARGET_MATERIAL_READBACK.json'],
      ['STRUCTURAL_MESH_CONVERGENCE','OPEN','Integration refinement retains same structural trial space','STAGE7_ADMISSION.json'],
      ['G01_HALF_STIFFNESS','PREPARED_NOT_EXECUTED','Separate sensitivity remains untested in specimen','G01_COMPOSITE16_HALF_STIFFNESS_PREPARATION.json'],
      ['NATIVE_SHAPE_CHECK','WARNING_PRESERVED','Native shape checking inactive; do not silently clear warning','NATIVE_EXECUTION_MANIFEST.json'],
      ['GUI_SECURITY_PROMPT','SCOPE_REFUSED','Graphical click unavailable; no security change','tool_use/COORDINATOR_TOOL_OBSERVATIONS.json'],
      ['PHYSICAL_PROPAGATION','NOT_ADMITTED','No calibrated target crack-growth or capsule breach evidence','STAGE7_ADMISSION.json']]
    with (HERE/'FAILURE_REGISTER.csv').open('x',encoding='utf8',newline='') as f:
        w=csv.writer(f);w.writerow(['id','status','condition','evidence']);w.writerows(failures)
    text('NEXT_EXECUTABLE_ACTIONS.md','''# Next controlled action

Verify the completed package with verify_evidence_package.py. This is read-only.

The separate G01 half-stiffness comparison is prepared and has no native result. Before dispatch, verify its final deck, unchanged physical properties and constitutive fixture, apply the existing resource guard, and retain the same50nm loading and frozen comparison criteria. The completed16/64 integration comparison does not substitute for this sensitivity or structural mesh convergence.

Physical Stage7 needs the target epoxy formulation,cure,tensile response and matched precracked fracture data. Thin PMMA capsule and curved epoxy-PMMA separation data are required for shell and interface failure. The current conditional no-damage evidence cannot establish capsule rupture or hydraulic connectivity. Preserve Gate6A rejection and the stationary10nm admission scope.
''')
    lines=['Executed checks and evidence:']
    for n,r in result.items():
        lines.extend(f'composite{n}.{k}: {v}' for k,v in r['checks'].items())
    lines.append('whole_face_vector_certificate: '+str(read('WHOLE_FACE_VECTOR_GAP_CERTIFICATE.json')['all_saved_parent_fields_certified']))
    lines.extend(f'CE_coupon.{k}: {v}' for k,v in read('CE_COUPON_03_RESULT.json')['checks'].items())
    lines.append('MATLAB: '+read('matlab/MATLAB_COMPOSITE_TRACE.json')['status'])
    lines.append('Physical Stage7 admitted: False')
    text('TEST_RESULTS.log','\n'.join(lines))
    print('Executed numerical report, failure register and next actions saved.')
