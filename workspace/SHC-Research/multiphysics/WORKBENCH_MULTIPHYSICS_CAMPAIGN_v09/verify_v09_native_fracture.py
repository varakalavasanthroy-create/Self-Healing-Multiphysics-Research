
"""Resolve the zero-loading arithmetic classification and evaluate native terminal fracture fields."""
from hashlib import file_digest
import importlib.util
import json
from pathlib import Path
import sys

import numpy as np

HERE=Path(__file__).resolve().parent
V08=HERE.with_name("WORKBENCH_MULTIPHYSICS_CAMPAIGN_v08")
basis=HERE/"MATERIAL_FRACTURE/g01_mode_i_interaction_integral.py"
sys.path.insert(0,str(basis.parent))
spec=importlib.util.spec_from_file_location("weighted_mode_i",basis)
worker=importlib.util.module_from_spec(spec)
spec.loader.exec_module(worker)

def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))
def save(name,data):
    with (HERE/name).open("x",encoding="utf-8") as f:
        json.dump(data,f,indent=2,allow_nan=False)
        f.write("\n")
def digest(path):
    with path.open("rb") as f:
        return file_digest(f,"sha256").hexdigest()

a=read(HERE/"MECHANICAL_V09_READBACK.json")
r=a["states"][0]
limits=read(HERE/"MECHANICAL_V09_PLAN.json")["predeclared_acceptance"]
assert r["support_separation_m"]==0 and r["native_reference_volume_m3"]==r["native_cavity_volume_m3"]
assert r["solid_elastic_energy_J"]==0 and abs(r["native_HDSP_Pa"])<limits["initial_hdsp_absolute_max_Pa"]
cert=r["gap_certificate"]
assert not cert["continuum_guarded_nonnegative"] and cert["physical_sample_negative_count"]==0
assert r["max_solid_deformation_m"]<cert["physical_sample_max_vertical_gap_error_guard_m"]
assert all(row["gap_certificate"]["continuum_guarded_nonnegative"] for row in a["states"][1:])
assert all(good for name,good in a["checks"].items() if name!="saved_gap_certificates")
save("MECHANICAL_REFERENCE_GAP_CLASSIFICATION.json",{
   "exact_unloaded_reference":"Compatible paired reference faces and zero displacement constitute an exact stationary equilibrium for the linear elastic body and uniform initial cavity volume.",
   "raw_strict_all_saved_state_gap_screen":False,
   "raw_zero_step_nominal_Bernstein_m":cert["continuum_nominal_min_bernstein_m"],
   "inherited_arithmetic_guard_m":cert["physical_sample_max_vertical_gap_error_guard_m"],
   "raw_reference_max_displacement_m":r["max_solid_deformation_m"],
   "raw_reference_direct_HDSP_Pa":r["native_HDSP_Pa"],
   "positive_opening_saved_states_certified":4,
   "assessment":"Four loaded sets pass the frozen represented-gap screen. The zero reference is not strictly certified on computed displacements. The exact zero-loading reference follows mechanically from matched undeformed crack traces and has no gap sign to resolve at this numerical scale. The frozen raw result remains recorded.",
   "scope":"No admission promotion based on the reference-state classification.",
   "native_readback_sha256":digest(HERE/"MECHANICAL_V09_READBACK.json")})

native=read(V08/"G01_L2_LOCAL_FRACTURE.json")["levels"][0]
archived=read(HERE/"G01_PARTIAL_FILL_BASIS_EXTENSIONS.json")["conditional_partial_fill_interaction"]
source=HERE/"G01_V09_NATIVE_SOLID_U50.npz"
with np.load(source) as fields:
    assert np.array_equal(fields["ids"],np.arange(1,155242))
    profiles=((3.5,0,25),(5.25,0,25))
    records,layout=worker.evaluate(0,native,{},actual_u_override=fields["displacement_m"],profiles_um=profiles)
for row in records:
    previous=next(b for b in archived if b["level"]==0 and b["radius_um"]==row["radius_um"])
    row["archived_basis_KI_Pa_sqrt_m"]=previous["interaction_KI_Pa_sqrt_m"]
    row["relative_difference_from_archived_basis_KI"]=abs(row["interaction_KI_Pa_sqrt_m"]/row["archived_basis_KI_Pa_sqrt_m"]-1)
    assert row["relative_difference_from_archived_basis_KI"]<1e-3
save("MECHANICAL_V09_NATIVE_50NM_FRACTURE.json",{
    "scope":"Two weighted epoxy-only windows on newly solved Workbench terminal displacements. Conditional stationary partial-fill model. Pointwise and propagation remain unqualified.",
    "windows":records,"support":layout,"native_displacements_sha256":digest(source),
    "independent_auxiliary_recovery":worker.analytic_tests()})
print(json.dumps(records,indent=2))
