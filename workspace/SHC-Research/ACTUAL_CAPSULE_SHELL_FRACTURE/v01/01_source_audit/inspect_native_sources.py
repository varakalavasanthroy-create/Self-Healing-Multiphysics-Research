"""Inspect requested source reports and archived native evidence without advancing a solver."""

from hashlib import file_digest
import json
from pathlib import Path
import re

from pypdf import PdfReader

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[2]
PARENT = ROOT.parent
V11 = ROOT / "multiphysics/WORKBENCH_MULTIPHYSICS_CAMPAIGN_v11"
G01 = V11 / "G01_COHESIVE_WORKBENCH"
PDF = (
    PARENT / "ANSYS_ENGINEERING_REPORT/ANSYS_STRUCTURAL_AND_FLOW_ENGINEERING_REPORT.pdf",
    PARENT / "MATLAB_ONLY_REPORT/MATLAB_ENGINEERING_REPORT.pdf",
    PARENT / "SEMINAR_TECHNICAL_REPORT/Self_Healing_Composite_Seminar_Report_Copyedited.pdf",
)
NATIVE = (
    G01 / "G01_Cohesive_V11.wbpj",
    G01 / "G01_Cohesive_V11.wbpz",
    G01 / "G01_V11_MECHANICAL_PREVIEW.dat",
    G01 / "G01_Cohesive_V11_files/dp0/SYS-1/MECH/file.rst",
    V11 / "INTER204_VERIFICATION_02/INTER204_Mode_I_Verification.wbpj",
    V11 / "INTER204_VERIFICATION_02/INTER204_Mode_I_Verification_files/dp0/SYS-1/MECH/file.rst",
    V11 / "SCIENTIFIC_ADMISSION_STATUS_V11.json",
)
SEARCH = re.compile(r"40\.28|PMMA|INTER204|A07|crack growth|CZM|McDonald|Gilabert|Ahangaran|Rule et al|White et al", re.I)


def identity(path):
    with path.open("rb") as stream:
        return {"path": str(path), "bytes": path.stat().st_size, "sha256": file_digest(stream, "sha256").hexdigest()}


def relevant_pages(path):
    result = []
    reader = PdfReader(path)
    for i, page in enumerate(reader.pages, 1):
        lines = (page.extract_text() or "").splitlines()
        hits = [line.strip() for line in lines if SEARCH.search(line)]
        if hits:
            result.append({"page": i, "matched_lines": hits[:9]})
    return {"number_of_pages": len(reader.pages), "pages_with_material_geometry_or_case_evidence": result}


def main():
    entries = [identity(path) for path in NATIVE]
    pinned = json.loads((V11 / "NATIVE_EXECUTION_MANIFEST.json").read_text(encoding="utf8"))["files"]
    lookup = {item["path"]: item["sha256"] for item in pinned}
    for item in entries:
        rel = Path(item["path"]).relative_to(ROOT).as_posix()
        if rel in lookup:
            assert lookup[rel] == item["sha256"], rel
    fluent_root = ROOT / "MICROCAPSULE_REAL_ANSYS_SIMULATION"
    old_cfd = set()
    for folder in fluent_root.rglob("*A07*"):
        if folder.is_dir():
            old_cfd.update(p for p in folder.rglob("*") if p.is_file() and
                           (p.name.endswith((".cas.h5", ".dat.h5")) or p.name in {"execution.json", "settings.json"}))
        elif folder.name.endswith((".cas.h5", ".dat.h5")):
            old_cfd.add(folder)
    result = {"engineering_reports": [{**identity(path), **relevant_pages(path)} for path in PDF],
              "pinned_native_files": entries, "A07_native_evidence": [identity(p) for p in sorted(old_cfd)]}
    with (OUT / "SOURCE_REVIEW.json").open("x", encoding="utf8") as stream:
        json.dump(result, stream, indent=2, ensure_ascii=False)
    print([(item["number_of_pages"], len(item["pages_with_material_geometry_or_case_evidence"]))
           for item in result["engineering_reports"]], f"A07 file count {len(old_cfd)}")


if __name__ == "__main__":
    main()
