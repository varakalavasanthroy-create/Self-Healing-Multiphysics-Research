
"""Independent output checks for archived and newly executed V09 numerical evidence."""
import csv
import json
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile

HERE=Path(__file__).resolve().parent

def load(name):
    return json.loads((HERE/name).read_text(encoding="utf-8-sig"))

def main():
    with ZipFile(HERE/"MATLAB_MECHANICAL_FLUENT_COMPARISON.xlsx") as z:
        assert z.testzip() is None
        m="{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
        for i,count in enumerate([15,17,241],1):
            sheet=ET.fromstring(z.read(f"xl/worksheets/sheet{i}.xml"))
            assert len(sheet.find(m+"sheetData"))==count
            assert not any(c.attrib.get("t")=="e" for c in sheet.iter(m+"c"))
    with (HERE/"UPDATED_240_CASE_REGISTRY.csv").open(encoding="utf-8-sig",newline="") as f:
        cases=list(csv.DictReader(f))
    assert len({r["case_id"] for r in cases})==len(cases)==240
    print("PASS spreadsheet with 14 staged decisions, 16 benchmark rows, 240 unique candidate identities and no error cells.")
    m=load("MECHANICAL_V09_READBACK.json")
    checks=m["checks"]
    assert len(checks)==7 and sum(checks.values())==6 and not checks["saved_gap_certificates"]
    a=load("MECHANICAL_REFERENCE_GAP_CLASSIFICATION.json")
    assert not a["raw_strict_all_saved_state_gap_screen"] and a["positive_opening_saved_states_certified"]==4
    assert m["states"][-1]["pressure_error_Pa"]<50
    assert m["states"][0]["native_cavity_mass_kg"]==m["states"][-1]["native_cavity_mass_kg"]
    print("PASS startup and cavity closure check. Preserved the raw strict-sign aggregate failure on the exact unloaded reference.")
    assert set(r["radius_um"] for r in load("MECHANICAL_V09_NATIVE_50NM_FRACTURE.json")["windows"])=={3.5,5.25}
    assert max(r["relative_difference_from_archived_basis_KI"] for r in load("MECHANICAL_V09_NATIVE_50NM_FRACTURE.json")["windows"])<1e-3
    assert load("MATERIAL_FRACTURE/REFERENCE_INITIATION_SCREEN_V09.json")["maximum_L1_to_L2_KI_change_all_matching_windows"]<.005
    print("PASS native-versus-archived weighted fracture extraction. Local pointwise propagation remains blocked.")
    f=load("FLUENT_FORCE_BALANCE/FLUENT_A03_ADMISSION.json")
    assert f["checks"]["bulk_pressure_jump"] and f["checks"]["continuity_and_momentum"]
    assert not f["checks"]["wall_force_mismatch_reduced"] and f["screen"]=="REJECTED_FOR_A03_TRANSFER"
    t=load("MATLAB_VAPOR_EQUILIBRIUM.json")
    assert t["max_relative_volume_residual"]<5e-13
    assert 0<t["terminal_50nm_vapor_volume_fraction"]<1e-3
    print("PASS force-balance rejection and independent phase-equilibrium conservation check.")
    s=load("SCIENTIFIC_ADMISSION_STATUS.json")
    assert len(s["stages"])==14 and s["Gate_6A_original"]=="REJECTED"
    assert s["experimentally_validated_cases"]==s["production_Fluent_admitted_cases"]==0
    print("PASS historical Gate 6A outcome, case counts, and downstream gate preservation.")

if __name__=="__main__":
    main()
