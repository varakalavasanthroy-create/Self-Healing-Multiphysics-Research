
"""Extract the native modified-Newton startup failure without admitting its debug result."""
import json
from pathlib import Path
import re

from audit_pmma_interface import digest

HERE=Path(__file__).resolve().parent

def main():
    base=HERE/"G01_Mode_I_V10_files/dp0/SYS-1/MECH"
    log=HERE/"MECHANICAL_NATIVE_SOLVE.log"
    native=base/"solve.out"
    rst=base/"file.rst"
    text=native.read_text(errors="replace")
    assert "Mechanical completion state: SolveFailed" in log.read_text()
    m=re.search(r"Solution not converged at time ([\d.]+) \(load step (\d+) substep (\d+)\)",text)
    failure_time, load_step, substep=m.groups()
    ref=re.search(r"TIME OF LAST SOLUTION[^\n]*?\s+(\d+\.\d+)\s*\n",text)
    assert ref and "time 1 substep 999999" in text
    before_error=text[:m.start()]
    def last_metric(metric):
        pattern=rf"{metric} CONVERGENCE VALUE\s*=\s*([\dE+\-.]+).*?CRITERION=\s*([\dE+\-.]+)"
        val,limit=map(float,re.findall(pattern,before_error)[-1])
        return {"last_value":val,"limit":limit,"ratio":val/limit}
    vol=last_metric("VOLUME")
    pressure=last_metric("HDSP")
    force=last_metric("FORCE")
    assert vol["ratio"]>100 and force["ratio"]<1 and pressure["ratio"]<1
    factorizations=len(re.findall("EQUIL ITER[^\n]*NEW TRIANG MATRIX",text))
    assert factorizations==1
    s={
        "outcome":"REJECTED_MODIFIED_NEWTON_CONSTITUTIVE_STAGNATION",
        "first_failed_solver_time_s":float(failure_time),"first_failed_load_step":int(load_step),
        "first_failed_substep":int(substep),"last_admitted_solver_time_s":float(ref.group(1)),
        "iteration_limit":22,"new_tangent_factorizations":factorizations,
        "last_volume_residual_m3":vol,"last_pressure_increment_Pa":pressure,
        "last_force_residual_N":force,
        "interpretation":"Only the unloaded reference set completed. An outdated modified Newton tangent was retained after zero volume change. Force and HDSP iteration checks passed while the independent volume convergence test rejected the loaded state. The debug result remains in the native RST as evidence.",
        "readback_scope":"The unconverged result is preserved for diagnosis. No loaded mechanical modality or shell demand is taken from it.",
        "evidence":[{"path":p.relative_to(HERE).as_posix(),"bytes":p.stat().st_size,"sha256":digest(p)}
                    for p in (log,native,rst,base/"file0.err",base/"ds.dat")]}
    with (HERE/"G01_PMMA_MODIFIED_NEWTON_FAILURE.json").open("x",encoding="utf-8") as f:
        json.dump(s,f,indent=2)
        f.write("\n")
    print(json.dumps({"failure_time_s":s["first_failed_solver_time_s"],"relative_volume_error_to_limit":vol["ratio"]}))

if __name__=="__main__":
    main()
