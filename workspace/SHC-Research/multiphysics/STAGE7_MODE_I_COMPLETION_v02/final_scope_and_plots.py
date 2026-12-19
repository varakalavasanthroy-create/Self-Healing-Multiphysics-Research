"""Clarify the executed numerical scope and plot unsmoothed native points."""
from pathlib import Path
import hashlib
import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

HERE=Path(__file__).resolve().parent
def read(name):return json.loads((HERE/name).read_text(encoding='utf-8-sig'))
def sha(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

if __name__=='__main__':
    gate=read('STAGE7_ADMISSION.json')
    source=HERE/'independent_review/NATIVE16_64_REVIEW.json'
    assert source.is_file()
    receipt={
      'status':'SCOPE_CLARIFICATION_NO_SCIENTIFIC_ADMISSION_PROMOTION',
      'read_together_with':'STAGE7_ADMISSION.json',
      'matched_summary_metrics_under_5pct':gate['same_parent_trace_integration_5pct_screen'],
      'common_location_full_spatial_field_norms_computed':False,
      'structural_mesh_convergence_established':False,
      'nonzero_damage_evolution_convergence_established':False,
      'paired_cohesive_energy_definition':'Virgin recoverable secant energy; not dissipated fracture work.',
      'native_SEND_DAMAGE_definition':'Raw solver energy output, not dimensionless damage fraction.',
      'native_sampled_maximum_difference_over_5pct_preserved':True,
      'sampled_peak_interpretation':'Different quadrature locations. No pointwise pressure accuracy pass follows.',
      'half_stiffness_specimen_executed':False,
      'physical_Stage7_admitted':False,
      'independent_review_source':{'path':source.as_posix(),'sha256':sha(source)},
      'adapter_correction':{
        'historical_stopped_receipts':['POSTPROCESSING_COMPLETION.json','DELIVERY_COMPLETION.json'],
        'failed_adapter_preserved':'analysis_adapter_failures/certifier_01',
        'defect':'Parent trace mapping incorrectly received the child-element count.',
        'correction':'Use pinned original 881-parent plan; retain native result hashes.',
        'corrected_certificate':'WHOLE_FACE_VECTOR_GAP_CERTIFICATE.json',
        'all_saved_parent_fields_certified':read('WHOLE_FACE_VECTOR_GAP_CERTIFICATE.json')['all_saved_parent_fields_certified'],
        'native_solve_repeated':False},
    }
    with (HERE/'STAGE7_SCOPE_CLARIFICATION.json').open('x',encoding='utf8') as f:json.dump(receipt,f,indent=2)
    points=np.genfromtxt(HERE/'G01_COMPOSITE64_TERMINAL_POINTS.csv',delimiter=',',names=True)
    fig,axes=plt.subplots(1,2,figsize=(12,5.2),layout='constrained')
    for ax,key,label,scale in [(axes[0],'normal_traction_Pa','Native normal traction (MPa)',1e-6),
                               (axes[1],'normal_opening_m','Native normal separation (pm)',1e12)]:
        scatter=ax.scatter(points['reference_x_m']*1e6,points['reference_z_m']*1e6,
                           c=points[key]*scale,s=2,rasterized=True,cmap='viridis')
        fig.colorbar(scatter,ax=ax,label=label)
        ax.set_xlabel('Reference x (um)');ax.set_ylabel('Reference z (um)')
        ax.set_aspect('auto');ax.ticklabel_format(style='plain',axis='x',useOffset=False)
    fig.suptitle('G01 at 50 nm: unsmoothed native Gauss points\nAxes scaled independently to inspect the narrow cohesive band')
    out=HERE/'G01_COMPOSITE64_NATIVE_GAUSS_FIELDS_SCALED_AXES.png'
    assert not out.exists();fig.savefig(out,dpi=200);plt.close(fig)
    print(json.dumps({'scope':receipt['status'],'native_points':len(points),'figure':out.name,
      'x_range_um':[float(points['reference_x_m'].min()*1e6),float(points['reference_x_m'].max()*1e6)],
      'z_range_um':[float(points['reference_z_m'].min()*1e6),float(points['reference_z_m'].max()*1e6)]},indent=2))
