"""Pin the V02 geometry, load, limits and solver guard before V03 setup."""

import hashlib
import json
from pathlib import Path
from shutil import copyfile


HERE = Path(__file__).resolve().parent
V02 = HERE.with_name("v02")
BASE = V02 / "retry_inward"
PROJECT = HERE.parents[1]
DENSITY_SOURCE = (
    PROJECT / "multiphysics/WORKBENCH_MULTIPHYSICS_CAMPAIGN_v11"
    / "G01_COHESIVE_WORKBENCH/g01_v11_cz_reference.inp"
)
DENSITY = "969.90312"


def digest(path):
    with path.open("rb") as data:
        return hashlib.file_digest(data, "sha256").hexdigest()


def write(path, content):
    with path.open("x", encoding="ascii", newline="\n") as stream:
        stream.write(content)


def main():
    source_plan = BASE / "FROZEN_NATIVE_ACCEPTANCE.json"
    plan = json.loads(source_plan.read_text())
    decision = V02 / "NATIVE_SEALED_SLIT_DECISION.json"
    diagnostic = V02 / "NATIVE_VOLUME_MASS_DIAGNOSTIC.json"
    assert json.loads(decision.read_text())["status"] == "FAILED_FIXED_TOPOLOGY"
    assert f"MP,DENS,3,{DENSITY}" in DENSITY_SOURCE.read_text().splitlines()
    assert not any((HERE / filename).exists() for filename in (
        "FROZEN_NATIVE_ACCEPTANCE.json", "MECHANICAL_PREVIEW.dat", "WORKBENCH_CONFIGURATION.log",
    ))
    for filename, sha in plan["hashes"].items():
        assert digest(BASE / filename) == sha

    for filename in ("fixture_import.cdb", "configure_mechanical.py", "g01_guarded_workbench_solve.py", "verify_fixture.py"):
        assert not (HERE / filename).exists()
        copyfile(BASE / filename, HERE / filename)
    for filename in ("configure_fixture.wbjn", "solve_fixture.wbjn"):
        raw = (BASE / filename).read_text()
        assert raw.count("/v02/retry_inward\"") == 1
        write(HERE / filename, raw.replace("/v02/retry_inward\"", "/v03\""))

    command_path = HERE / "SEALED_SLIT_COMMAND.inp"
    command = (BASE / command_path.name).read_text()
    assert command.count("ET,242,HSFLD242\n") == 1
    density = f"MP,DENS,242,{DENSITY}\n"
    write(command_path, command.replace("ET,242,HSFLD242\n", f"ET,242,HSFLD242\n{density}"))
    assert command_path.read_text().replace(density, "") == command

    readback_path = HERE / "SEALED_SLIT_READBACK.inp"
    readback = (BASE / readback_path.name).read_text()
    unchanged = "*CFCLOS\nALLSEL,ALL\nSET,LAST\nFINISH\n"
    assert readback.endswith(unchanged)
    export = """*CFCLOS
ALLSEL,ALL
*CFOPEN,sealed_slit_native_geometry,csv
*VWRITE
('set,node,x_m,y_m,z_m')
SET,FIRST
*DO,s,1,nsets
*IF,s,GT,1,THEN
SET,NEXT
*ENDIF
*DO,n,101,120
*GET,x0,NODE,n,LOC,X
*GET,y0,NODE,n,LOC,Y
*GET,z0,NODE,n,LOC,Z
*GET,dx,NODE,n,U,X
*GET,dy,NODE,n,U,Y
*GET,dz,NODE,n,U,Z
x1=x0+dx
y1=y0+dy
z1=z0+dz
*VWRITE,s,n,x1,y1,z1
(F5.0,',',F5.0,3(',',ES26.17))
*ENDDO
*ENDDO
*CFCLOS
SET,LAST
FINISH
"""
    write(readback_path, readback.removesuffix(unchanged) + export)

    plan["hashes"].update({path.name: digest(path) for path in (command_path, readback_path)})
    plan["v03_change"] = {
        "density_kg_m3": float(DENSITY),
        "density_source": DENSITY_SOURCE.relative_to(PROJECT).as_posix(),
        "density_source_sha256": digest(DENSITY_SOURCE),
        "v02_frozen_plan_sha256": digest(source_plan),
        "v02_failed_decision_sha256": digest(decision),
        "v02_reporting_diagnostic_sha256": digest(diagnostic),
        "gas_and_eos": "Same V02 piecewise-linear pressure-volume table and assumptions",
        "geometry_volume_increment_method": "Closed oriented polyhedral integral of solved, double-precision POST1 nodal positions",
        "raw_TVOL_status": "Measure separately under the original tolerance. Never replace or relabel the historical failure.",
        "mass_precision_status": "Record native TMAS, reported drift, and precision bound. The latter remains open if float32 output can hide excess drift.",
        "scope": "Fixed-topology qualification only. No G01 crack, shell, transport or healing admission.",
    }
    write(HERE / "FROZEN_NATIVE_ACCEPTANCE.json", json.dumps(plan, indent=2) + "\n")
    print(json.dumps({"status": "FROZEN_BEFORE_V03", "v02_limits_unchanged": plan["limits"], "density_kg_m3": float(DENSITY)}))


if __name__ == "__main__":
    main()
