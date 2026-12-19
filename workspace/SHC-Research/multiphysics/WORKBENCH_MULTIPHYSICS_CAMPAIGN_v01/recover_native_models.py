"""Index the historical solver and analytical files without writing into their directories."""
from collections import Counter
import csv
import hashlib
import json
import os
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
FAMILY = {
    ".m":"MATLAB", ".mlx":"MATLAB", ".mat":"MATLAB",
    ".wbpj":"Workbench", ".wbpz":"Workbench", ".mechdb":"Mechanical",
    ".mechdat":"Mechanical", ".cdb":"MAPDL", ".db":"MAPDL", ".rst":"MAPDL",
    ".full":"MAPDL", ".inp":"Solver input", ".cas.h5":"Fluent case",
    ".dat.h5":"Fluent data", ".cas":"Fluent case", ".msh.h5":"Fluent mesh", ".msh":"Mesh",
    ".jou":"Fluent journal", ".step":"CAD", ".stp":"CAD", ".scdoc":"CAD",
    ".x_t":"CAD", ".iges":"CAD", ".brep":"CAD", ".xlsx":"Workbook", ".pdf":"PDF",
}

def file_sha(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()

def main():
    counts = Counter()
    with (HERE/"EXISTING_ENGINEERING_FILE_INDEX.csv").open("x", newline="", encoding="utf8") as f:
        writer = csv.writer(f)
        writer.writerow(("family", "path", "bytes"))
        for directory, subdirs, files in os.walk(ROOT):
            subdirs[:] = [d for d in subdirs if not d.startswith(".") and
                          d.lower() not in {"node_modules","__pycache__","private","logs","secrets"}
                          and not (Path(directory)/d).is_symlink()]
            for filename in files:
                p = Path(directory)/filename
                if p.is_symlink():
                    continue
                ext = next((e for e in FAMILY if filename.lower().endswith(e)), None)
                if ext:
                    family = FAMILY[ext]
                    counts[family] += 1
                    writer.writerow((family, p.relative_to(ROOT).as_posix(), p.stat().st_size))
    entries = (
        ("G01 library revision v6 structural STEP", "microcapsule_geometry_library/cad/v6/G01/G01_Mechanical.step",
         "REUSABLE_WITH_VERIFICATION", "Verify variant and topology before remeshing"),
        ("G01 library fluid STEP", "microcapsule_geometry_library/cad/v6/G01/G01_Fluent.step",
         "REJECTED_FOR_PRODUCTION", "CAD alone cannot prove a breach or actual connectivity"),
        ("H3 terminal cracked prism", "multiphysics/v20261118_06C6/NATIVE/PRISM_H3_OPEN/case.rst",
         "REUSE_FOR_POSTPROCESSING_ONLY", "Opening screen passed; perimeter-force screen failed"),
        ("Hertz N08 corrected arc", "multiphysics/v20261118_06C6/NATIVE/HERTZ_AL_N08/case.rst",
         "REUSE_FOR_POSTPROCESSING_ONLY", "Native exact arc and pilot are required for matching"),
        ("CFD01 L1 A02 prescribed-opening solution",
         "MICROCAPSULE_REAL_ANSYS_SIMULATION/08_fluent_cases/CFD01_L1_A02/final.cas.h5",
         "REUSE_FOR_POSTPROCESSING_ONLY", "Finite reservoir with prescribed opening, no source release gate"),
        ("Original analytical routing architecture",
         "imports/analytical-9e20085dd0f6/03_architecture/AGENT_ORCHESTRATION_ARCHITECTURE.md",
         "REUSE_AS_IS", "Archived project documentation"),
        ("240-case identity registry", "multiphysics/v20261118_06C6/CORRECTED_240_CASE_REGISTRY.csv",
         "REUSE_AS_IS", "Evidence-backed case statuses stay separate from homogeneous benchmarks"),
    )
    with (HERE/"EXISTING_MODEL_RECOVERY_REGISTER.csv").open("x", newline="", encoding="utf8") as f:
        writer = csv.writer(f)
        writer.writerow(("model", "source", "classification", "limitation", "bytes", "sha256"))
        for name, rel, status, why in entries:
            p = ROOT/rel
            writer.writerow((name, rel, status if p.exists() else "MISSING", why,
                             p.stat().st_size if p.exists() else None, file_sha(p) if p.exists() else None))
    with (HERE/"FILE_INDEX_COUNTS.json").open("x") as f:
        json.dump(counts,f,indent=2)
    print(dict(counts))

if __name__ == "__main__":
    main()
